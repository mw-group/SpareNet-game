// Dew & Dye: a bubble shooter in a morning garden. Every shot dyes the drops it touches.
//
// rules.ts   the field, the flight of a shot, dyeing and popping, without any drawing
// levels.ts  the 30 levels, written by make-levels.mjs and proved by check-levels.mjs
// words.ts   every word in English, Japanese and Chinese
// look.ts    drops, ladybugs and the flower drawn from shapes, replaced one by one by pictures
// kit.ts     colours, animation and buttons
// pieces.ts  the garden, panels, help and the saved progress
// play.ts    the game scene
// main.ts    the title, the list of levels, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { BLUE, CREAM, easeBack, GREEN, Group, H, INK, L, MOSS, RED, Stage, W } from './kit';
import { LEVELS } from './levels';
import { IMAGES, look } from './look';
import { branch, garden, nextLevel, progress, showHelp, startMusic, total } from './pieces';
import { playScene } from './play';

const start = (ctx: Ctx, level: number): void => {
  ctx.platform.event('level_start', { level: level });
  ctx.goto('play', { level: level });
};

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  garden(s);
  branch(s, 640);
  const saved = progress(ctx);

  // Dew hanging from the branch, swaying a little.
  'ryb.gop.byr'.split('').forEach((k, i) => {
    if (k === '.') return;
    const x = -330 + i * 66, y = 570 - (i % 3) * 24;
    const g = new Group(ctx, look(k), x, y, L.drop);
    s.each(() => g.at(x + 3 * Math.sin(ctx.time.now * 1.5 + i), y));
  });
  const size = s.lang === 'en' ? 112 : 124;
  const back = s.text(0, 338, s.say('title'), size, '#ffffff', L.hud);
  const name = s.text(0, 346, s.say('title'), size, GREEN, L.hud);
  void s.run(0.5, (k) => { for (const a of [back, name]) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); });
  s.text(0, 246, s.say('subtitle'), 29, '#4c6b58', L.hud);

  // A leaf with sleepers on it, and one that is up already.
  s.box(0, 24, 470, 150, '#6fb765', L.vine, 75, -4);
  s.box(0, 24, 400, 6, '#569c4f', L.vine, 3, -4);
  ['p', 'l', 'g', 'l', 'o'].forEach((k, i) => {
    const x = -160 + i * 80, y = 62 + (i % 2) * 14 - x * 0.07;
    const g = new Group(ctx, look(k), x, y, L.drop);
    if (k === 'l') s.each(() => { g.scale = 1 + 0.04 * Math.sin(ctx.time.now * 2.2 + i); g.refresh(); });
  });
  const flying = new Group(ctx, look('awake'), 0, 0, L.effect);
  flying.scale = 1.3;
  s.each(() => {
    const t = ctx.time.now * 0.8;
    flying.angle = 10 * Math.sin(ctx.time.now * 20);
    flying.at(270 * Math.cos(t), 165 + 26 * Math.sin(t * 2));
  });

  const level = nextLevel(saved);
  s.button(0, -150, 460, 110, s.say('play', level), RED, L.hud, 'start', () => start(ctx, level));
  s.button(0, -276, 460, 88, s.say('levels'), BLUE, L.hud, 'levels', () => ctx.goto('levels'));
  s.button(-119, -388, 222, 80, s.say('help'), MOSS, L.hud, 'help', () => showHelp(s, () => undefined));
  s.button(119, -388, 222, 80, s.say('ranking'), MOSS, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -474, s.say('best', total(saved)), 29, '#33603f', L.hud);
}

function levelsScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  garden(s);
  const saved = progress(ctx);
  s.box(0, 630, W + 40, 120, MOSS, L.hud - 2);
  s.text(0, 626, s.say('levels'), 44, CREAM, L.hud);
  LEVELS.forEach((_, i) => {
    const x = -264 + (i % 5) * 132, y = 474 - Math.floor(i / 5) * 164;
    const open = i < saved.open;
    s.box(x, y - 6, 112, 136, '#7aa583', L.hud, 26);
    const face = s.box(x, y, 112, 136, open ? CREAM : '#c9dcc0', L.hud + 1, 26);
    s.text(x, y + 22, String(i + 1), 46, open ? INK : '#93ab8d', L.hud + 2);
    if (open) for (let k = 0; k < 3; k++) {
      const g = new Group(ctx, look(k < (saved.stars[i] || 0) ? 'star' : 'nostar'), x + (k - 1) * 32, y - 36, L.hud + 2);
      g.scale = 0.58;
      g.refresh();
    }
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'level-' + (i + 1)] });
    face.onTap(() => {
      ctx.audio.play(open ? 'tap' : 'nope');
      if (open) start(ctx, i + 1);
    });
  });
  s.button(0, -560, 340, 88, s.say('toTitle'), MOSS, L.hud, 'title', () => ctx.goto('title'));
}

const sounds: Record<string, string> = {};
for (const name of ['tap', 'nope', 'shoot', 'bounce', 'stick', 'dye', 'pop', 'fall', 'wake', 'swap', 'star', 'win', 'lose']) sounds[name] = name + '.wav';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: IMAGES, sounds: sounds, music: { morning: 'morning.wav' } },
  actions: {
    left: { kind: 'button', label: '<', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '>', keys: ['ArrowRight', 'KeyD'] },
    shoot: { kind: 'button', label: 'OK', keys: ['Space', 'Enter'] },
    swap: { kind: 'button', label: 'Swap', keys: ['ArrowUp', 'KeyW'] },
  },
  start: 'title',
  // Everything can be done with the pointer; the keys are extra, so no pads are drawn.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    levels: { enter: levelsScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});
