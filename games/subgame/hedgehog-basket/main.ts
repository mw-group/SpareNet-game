// Hedgehog's Basket: read two numbers, find every good mushroom, leave the poisonous ones alone.
//
// rules.ts   the board, the moves and the reasoning, without any drawing
// boards.ts  the 40 boards, chosen by make-boards.mjs and proved by check-boards.mjs
// words.ts   every word in English, Japanese and Chinese
// look.ts    leaves, mushrooms and the hedgehog drawn from shapes, replaced one by one by pictures
// kit.ts     colours, animation and buttons
// pieces.ts  the forest floor, panels, help and the saved progress
// play.ts    the game scene
// main.ts    the title, the list of levels, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { BOARDS } from './boards';
import { BROWN, CREAM, easeBack, GREEN, Group, H, INK, L, PLUM, RED, Stage, W } from './kit';
import { IMAGES, look } from './look';
import { falling, moss, nextLevel, progress, showHelp, startMusic, total } from './pieces';
import { playScene } from './play';

const start = (ctx: Ctx, level: number): void => {
  ctx.platform.event('level_start', { level: level });
  ctx.goto('play', { level: level });
};

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  moss(s);
  falling(s);
  const saved = progress(ctx);
  // The hedgehog walks on the spot with its load.
  const art: [Group, number, number][] = [[new Group(ctx, look('hedgehog'), 0, 0, L.sign), 0, 0]];
  for (const [x, y, k] of [[-74, 78, 0.95], [-6, 116, 1.1], [-124, 14, 0.8]]) { const g = new Group(ctx, look('good'), x, y, L.sign + 1); g.scale = k; art.push([g, x, y]); }
  art[0][0].scale = 1.8;
  s.box(0, 38, 470, 30, '#46633a', L.soil + 1, 15);
  for (const [x, name] of [[-270, 'good'], [262, 'bad']] as const) { const g = new Group(ctx, look(name), x, 74, L.leaf); g.scale = 1.3; g.refresh(); }
  s.each(() => { const t = ctx.time.now * 1.6, up = 3 * Math.sin(t * 2); for (const [g, x, y] of art) { g.angle = Math.sin(t) * 2; g.at(x, 142 + y + up); } });

  const size = s.lang === 'en' ? 78 : s.lang === 'ja' ? 58 : 116;
  const back = s.text(4, 486, s.say('title'), size, INK, L.hud);
  const name = s.text(0, 492, s.say('title'), size, '#ffd27a', L.hud);
  void s.run(0.5, (k) => { for (const a of [back, name]) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); });
  s.text(0, 396, s.say('subtitle'), 29, '#ffffff', L.hud);

  const level = nextLevel(saved);
  s.button(0, -140, 460, 110, s.say('play', level), RED, L.hud, 'start', () => start(ctx, level));
  s.button(0, -266, 460, 88, s.say('levels'), BROWN, L.hud, 'levels', () => ctx.goto('levels'));
  s.button(-119, -378, 222, 80, s.say('help'), PLUM, L.hud, 'help', () => showHelp(s, () => undefined));
  s.button(119, -378, 222, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -470, s.say('total', total(saved)), 29, '#ffffff', L.hud);
}

function levelsScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  moss(s);
  const saved = progress(ctx);
  s.box(0, 630, W + 40, 120, BROWN, L.hud - 2);
  s.text(0, 626, s.say('levels'), 44, CREAM, L.hud);
  BOARDS.forEach((_, i) => {
    const x = -272 + (i % 5) * 136, y = 494 - Math.floor(i / 5) * 128;
    const open = i < saved.open;
    s.box(x, y - 7, 122, 112, open ? '#3f5733' : '#50703f', L.hud, 18);
    const face = s.box(x, y, 122, 112, open ? CREAM : '#6f9158', L.hud + 1, 18);
    s.text(x, y + 16, String(i + 1), 46, open ? INK : '#50703f', L.hud + 2);
    if (open) for (let k = 0; k < 3; k++) {
      const g = new Group(ctx, look(k < (saved.stars[i] || 0) ? 'star' : 'nostar'), x + (k - 1) * 34, y - 32, L.hud + 2);
      g.scale = 0.58;
      g.refresh();
    }
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'level-' + (i + 1)] });
    face.onTap(() => {
      ctx.audio.play(open ? 'tap' : 'nope');
      if (open) start(ctx, i + 1);
    });
  });
  s.button(0, -582, 340, 88, s.say('toTitle'), GREEN, L.hud, 'title', () => ctx.goto('title'));
}

const sounds: Record<string, string> = {};
for (const name of ['tap', 'nope', 'leaf', 'sweep', 'pick', 'sign', 'unsign', 'ouch', 'hint', 'star', 'win', 'lose']) sounds[name] = name + '.wav';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: IMAGES, sounds: sounds, music: { forest: 'forest.wav' } },
  actions: {
    left: { kind: 'button', label: '<', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '>', keys: ['ArrowRight', 'KeyD'] },
    up: { kind: 'button', label: '^', keys: ['ArrowUp', 'KeyW'] },
    down: { kind: 'button', label: 'v', keys: ['ArrowDown', 'KeyS'] },
    use: { kind: 'button', label: 'OK', keys: ['Enter', 'Space'] },
    turn: { kind: 'button', label: '1', keys: ['Digit1'] },
    pick: { kind: 'button', label: '2', keys: ['Digit2'] },
    sign: { kind: 'button', label: '3', keys: ['Digit3'] },
  },
  start: 'title',
  // Everything can be done with the pointer; the keys are extra, so no pads are drawn.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    levels: { enter: levelsScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});
