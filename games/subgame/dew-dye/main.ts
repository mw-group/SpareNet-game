// Dew & Dye: a bubble shooter in a morning garden. Every shot dyes the drops it touches.
//
// rules.ts   the field, the flight of a shot, dyeing and popping, without any drawing
// levels.ts  the 30 levels, written by make-levels.mjs and proved by check-levels.mjs
// words.ts   every word in English, Japanese and Chinese
// look.ts    every picture with its size on screen
// effects.ts particles for every event
// keys.ts    the keyboard on buttons
// kit.ts     colours, animation and buttons
// pieces.ts  the garden, panels, help and the saved progress
// bug.ts     the ladybug: walks, opens its wings, flies
// play.ts    the game scene
// main.ts    the title, the list of levels, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { BLUE, CREAM, easeBack, Group, H, INK, L, MOSS, RED, Stage, W } from './kit';
import { NAV } from './keys';
import { LEVELS } from './levels';
import { IMAGES, look, SIZES } from './look';
import { Bug } from './bug';
import { air, branch, garden, nextLevel, progress, showHelp, startMusic, total } from './pieces';
import { playScene } from './play';
import { hear, MUSIC, SOUNDS } from './sounds';

const start = (ctx: Ctx, level: number): void => {
  ctx.platform.event('level_start', { level: level });
  ctx.goto('play', { level: level });
};

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.keys.free = true;
  startMusic(ctx);
  s.pic('bg-title', 0, 0, L.back);
  air(s);
  branch(s, 634);
  const saved = progress(ctx);

  // Dew hanging from the branch, swaying a little.
  'ryb.gop.byr'.split('').forEach((k, i) => {
    if (k === '.') return;
    const x = -330 + i * 66, y = 570 - (i % 3) * 24;
    const g = new Group(ctx, look(k), x, y, L.drop);
    s.each(() => g.at(x + 2 * Math.sin(ctx.time.now + i), y));
  });
  const size = s.lang === 'en' ? 112 : 128;
  const name = s.sign(0, 352, s.say('title'), size, CREAM, L.hud);
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });
  s.text(0, 250, s.say('subtitle'), 31, CREAM, L.hud);

  // A leaf with sleepers on it, and one that is up already.
  s.pic('bigleaf', 0, 20, L.vine + 2).angle = -4;
  ['p', 'l', 'g', 'l', 'o'].forEach((k, i) => {
    const x = -160 + i * 80, y = 62 + (i % 2) * 14 - x * 0.07;
    const g = new Group(ctx, look(k), x, y, L.drop);
    if (k === 'l') s.each(() => { g.scale = 1 + 0.015 * Math.sin(ctx.time.now * 1.2 + i); g.refresh(); });
  });
  // One that is up already strolls along the leaf, flies a round over the garden and comes back.
  const bug = new Bug(s, -205, 34, L.effect, 1.05);
  const day = async (): Promise<void> => {
    for (let side = 1; bug.alive; side = -side) {
      bug.stroll(side > 0 ? -215 : 175, side > 0 ? -175 : 215);
      await s.run(ctx.random.range(4, 6), () => undefined);
      await bug.fly(side * 60, 190, 2, side * -110);
      await bug.fly(side * 195, side > 0 ? 6 : 34, 1.7, side * 90);
    }
  };
  void day();

  const level = nextLevel(saved);
  s.button(0, -150, 460, 110, s.say('play', level), RED, L.hud, 'start', () => start(ctx, level));
  s.button(0, -276, 460, 88, s.say('levels'), BLUE, L.hud, 'levels', () => ctx.goto('levels'));
  s.button(-119, -388, 222, 80, s.say('help'), MOSS, L.hud, 'help', () => showHelp(s, () => undefined));
  s.button(119, -388, 222, 80, s.say('ranking'), MOSS, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -474, s.say('best', total(saved)), 29, CREAM, L.hud);
}

function levelsScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.keys.free = true;
  startMusic(ctx);
  garden(s);
  const saved = progress(ctx);
  s.keys.first = 'level-' + nextLevel(saved);
  s.skin('banner', 0, 622, 520, 104, L.hud - 2);
  s.sign(0, 628, s.say('levels'), 46, CREAM, L.hud);
  LEVELS.forEach((_, i) => {
    const x = -264 + (i % 5) * 132, y = 474 - Math.floor(i / 5) * 164;
    const open = i < saved.open;
    const face = s.pic('tile', x, y, L.hud + 1);
    if (!open) face.alpha = 0.55;
    s.sign(x, y + (open ? 20 : 4), String(i + 1), 46, INK, L.hud + 2).alpha = open ? 1 : 0.5;
    if (open) for (let k = 0; k < 3; k++) {
      const g = new Group(ctx, look(k < (saved.stars[i] || 0) ? 'star' : 'nostar'), x + (k - 1) * 30, y - 34, L.hud + 2);
      g.scale = 0.54;
      g.refresh();
    }
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'level-' + (i + 1)] });
    const go = (): void => {
      hear(ctx, open ? 'tap' : 'nope');
      if (open) start(ctx, i + 1);
    };
    face.onTap(go);
    if (open) s.keys.add(face, 'level-' + (i + 1), ...SIZES['tile'], go);
  });
  s.button(0, -560, 340, 88, s.say('toTitle'), MOSS, L.hud, 'title', () => ctx.goto('title'));
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' },
  },
  actions: {
    left: { kind: 'button', label: '<', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '>', keys: ['ArrowRight', 'KeyD'] },
    shoot: { kind: 'button', label: 'OK', keys: ['Space', 'Enter'] },
    swap: { kind: 'button', label: 'Swap', keys: ['ArrowUp', 'KeyW'] },
    ...NAV,
  },
  start: 'title',
  // Everything can be done with the pointer; the keys are extra, so no pads are drawn.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    levels: { enter: levelsScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});
