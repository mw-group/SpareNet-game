// Hedgehog's Basket: read two numbers, find every good mushroom, leave the poisonous ones alone.
//
// rules.ts   the board, the moves and the reasoning, without any drawing
// boards.ts  the 40 boards, chosen by make-boards.mjs and proved by check-boards.mjs
// words.ts   every word in English, Japanese and Chinese
// look.ts    every picture with its size on screen
// effects.ts particles for every event
// keys.ts    the keyboard on buttons
// kit.ts     colours, animation and buttons
// pieces.ts  the forest floor, panels, help and the saved progress
// hog.ts     the hedgehog: walks, hops, points, rolls up
// play.ts    the game scene
// main.ts    the title, the list of levels, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { BOARDS } from './boards';
import { BROWN, CREAM, easeBack, GREEN, Group, H, INK, L, PLUM, RED, Stage, W } from './kit';
import { NAV } from './keys';
import { IMAGES, look, SIZES } from './look';
import { Hog } from './hog';
import { falling, moss, nextLevel, progress, showHelp, startMusic, total } from './pieces';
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
  falling(s);
  const saved = progress(ctx);
  // The hedgehog walks through the clearing with its load, stops, looks round and hops.
  const hog = new Hog(s, -150, 36, L.sign, 1.5);
  for (const n of [1, 2, 3, 4, 8, 9]) hog.carry(n);
  const stroll = async (): Promise<void> => {
    for (let to = 130; ; to = -to) {
      await hog.walk(to, 62);
      await s.run(1.4, () => undefined);
      await hog.hop(20);
      hog.happy = true;
      await s.run(1.6, () => undefined);
      hog.happy = false;
    }
  };
  void stroll();
  for (const [x, name] of [[-270, 'good'], [262, 'bad']] as const) { const g = new Group(ctx, look(name), x, 74, L.leaf); g.scale = 1.3; g.refresh(); }

  const size = s.lang === 'en' ? 64 : s.lang === 'ja' ? 58 : 116;
  const name = s.sign(0, 492, s.say('title'), size, CREAM, L.hud);
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });
  s.text(0, 396, s.say('subtitle'), 31, CREAM, L.hud);

  const level = nextLevel(saved);
  s.button(0, -140, 460, 110, s.say('play', level), RED, L.hud, 'start', () => start(ctx, level));
  s.button(0, -266, 460, 88, s.say('levels'), BROWN, L.hud, 'levels', () => ctx.goto('levels'));
  s.button(-119, -378, 222, 80, s.say('help'), PLUM, L.hud, 'help', () => showHelp(s, () => undefined));
  s.button(119, -378, 222, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -470, s.say('total', total(saved)), 29, CREAM, L.hud);
}

function levelsScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.keys.free = true;
  startMusic(ctx);
  moss(s);
  const saved = progress(ctx);
  s.keys.first = 'level-' + nextLevel(saved);
  s.skin('banner', 0, 622, 520, 104, L.hud - 2);
  s.sign(0, 628, s.say('levels'), 46, CREAM, L.hud);
  BOARDS.forEach((_, i) => {
    const x = -272 + (i % 5) * 136, y = 494 - Math.floor(i / 5) * 128;
    const open = i < saved.open;
    const face = s.pic('tile', x, y, L.hud + 1);
    if (!open) face.alpha = 0.4;
    s.sign(x, y + (open ? 18 : 4), String(i + 1), 42, INK, L.hud + 2).alpha = open ? 1 : 0.55;
    if (open) for (let k = 0; k < 3; k++) {
      const g = new Group(ctx, look(k < (saved.stars[i] || 0) ? 'star' : 'nostar'), x + (k - 1) * 34, y - 32, L.hud + 2);
      g.scale = 0.58;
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
  s.button(0, -582, 340, 88, s.say('toTitle'), GREEN, L.hud, 'title', () => ctx.goto('title'));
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
    up: { kind: 'button', label: '^', keys: ['ArrowUp', 'KeyW'] },
    down: { kind: 'button', label: 'v', keys: ['ArrowDown', 'KeyS'] },
    use: { kind: 'button', label: 'OK', keys: ['Enter', 'Space'] },
    turn: { kind: 'button', label: '1', keys: ['Digit1'] },
    pick: { kind: 'button', label: '2', keys: ['Digit2'] },
    sign: { kind: 'button', label: '3', keys: ['Digit3'] },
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
