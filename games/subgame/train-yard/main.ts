// Toy Train Yard: turn switches and signals and bring every train to the station of its colour.
//
// rules.ts   how trains run, in whole ticks, without any drawing
// yards.ts   the 12 yards; days.ts the 24 levels, chosen by make-days.mjs
// solve.mjs  runs the yard; check-days.mjs proves every level with it
// words.ts   every word in English, Japanese and Chinese
// look.ts    rails, trains and stations drawn from shapes, replaced one by one by pictures
// kit.ts     colours, animation and buttons
// pieces.ts  the mat, the rails, panels, help and the saved progress
// play.ts    the game scene
// main.ts    the title, the list of levels, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { DAYS } from './days';
import { BLUE, CREAM, easeBack, GREEN, Group, H, INK, L, PLUM, RED, Stage, W } from './kit';
import { along, CELL, IMAGES, look, rail } from './look';
import { mat, nextLevel, progress, showHelp, startMusic, total } from './pieces';
import { playScene } from './play';

const start = (ctx: Ctx, level: number): void => {
  ctx.platform.event('level_start', { level: level });
  ctx.goto('play', { level: level });
};

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  mat(s);
  const saved = progress(ctx);
  // A ring of rails, four cells wide and three high, with a train that grows and starts anew.
  const ring: [number, number, number, number][] = [];
  for (let x = 1; x < 4; x++) ring.push([x, 0, 3, 1]);
  ring.push([4, 0, 3, 2], [4, 1, 0, 2], [4, 2, 0, 3]);
  for (let x = 3; x > 0; x--) ring.push([x, 2, 1, 3]);
  ring.push([0, 2, 1, 0], [0, 1, 2, 0], [0, 0, 2, 1]);
  const px = (x: number): number => (x - 2) * CELL, py = (y: number): number => 262 - y * CELL;
  for (const [x, y, from, to] of ring) {
    new Group(ctx, rail(from, to, 0, '#a8753a'), px(x), py(y), L.edge);
    new Group(ctx, rail(from, to, 1, '#e8bb7c'), px(x), py(y), L.wood);
    new Group(ctx, rail(from, to, 2, '#b98547'), px(x), py(y), L.groove);
  }
  [0, 1, 2].forEach((n) => new Group(ctx, look('station' + n), (n - 1) * 104, py(1), L.roof));
  for (const [x, y] of [[-300, 300], [300, 250], [-290, 40], [296, 0]]) new Group(ctx, look('tree'), x, y, L.low);
  const cars = [0, 1, 2, 3, 4, 5].map((i) => { const g = new Group(ctx, look(i ? 'car3' : 'engine3'), 5000, 0, L.train); return g; });
  s.each(() => {
    const t = ctx.time.now * 1.5, n = 1 + (Math.floor(t / 6) % 6);
    cars.forEach((g, i) => {
      const at = (((t - i * 0.52) % ring.length) + ring.length) % ring.length, [x, y, from, to] = ring[Math.floor(at)], a = along(from, to, at % 1);
      g.angle = a.angle;
      g.at(i < n ? px(x) + a.x : 5000, py(y) + a.y);
    });
  });

  const size = s.lang === 'en' ? 92 : s.lang === 'ja' ? 80 : 116;
  const back = s.text(4, 486, s.say('title'), size, '#ffffff', L.hud);
  const name = s.text(0, 492, s.say('title'), size, RED, L.hud);
  void s.run(0.5, (k) => { for (const a of [back, name]) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); });
  s.text(0, 396, s.say('subtitle'), 30, '#48624a', L.hud);

  const level = nextLevel(saved);
  s.button(0, -140, 460, 110, s.say('play', level), RED, L.hud, 'start', () => start(ctx, level));
  s.button(0, -266, 460, 88, s.say('levels'), GREEN, L.hud, 'levels', () => ctx.goto('levels'));
  s.button(-119, -378, 222, 80, s.say('help'), PLUM, L.hud, 'help', () => showHelp(s, () => undefined));
  s.button(119, -378, 222, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -470, s.say('total', total(saved)), 29, '#48624a', L.hud);
}

function levelsScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  mat(s);
  const saved = progress(ctx);
  s.box(0, 630, W + 40, 120, BLUE, L.hud - 2);
  s.text(0, 626, s.say('levels'), 44, CREAM, L.hud);
  DAYS.forEach((_, i) => {
    const x = -249 + (i % 4) * 166, y = 462 - Math.floor(i / 4) * 164;
    const open = i < saved.open;
    s.box(x, y - 7, 150, 140, open ? '#a8753a' : '#a9c9a3', L.hud, 18);
    const face = s.box(x, y, 150, 140, open ? CREAM : '#c0dcb9', L.hud + 1, 18);
    s.text(x, y + 20, String(i + 1), 56, open ? INK : '#8fb088', L.hud + 2);
    if (open) for (let k = 0; k < 3; k++) {
      const g = new Group(ctx, look(k < (saved.stars[i] || 0) ? 'star' : 'nostar'), x + (k - 1) * 40, y - 40, L.hud + 2);
      g.scale = 0.7;
      g.refresh();
    }
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'level-' + (i + 1)] });
    face.onTap(() => {
      ctx.audio.play(open ? 'tap' : 'nope');
      if (open) start(ctx, i + 1);
    });
  });
  s.button(0, -578, 340, 88, s.say('toTitle'), PLUM, L.hud, 'title', () => ctx.goto('title'));
}

const sounds: Record<string, string> = {};
for (const name of ['tap', 'nope', 'switch', 'red', 'green', 'train', 'waggon', 'home', 'wrong', 'crash', 'clock', 'star', 'win', 'lose']) sounds[name] = name + '.wav';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: IMAGES, sounds: sounds, music: { yard: 'yard.wav' } },
  actions: {
    left: { kind: 'button', label: '<', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '>', keys: ['ArrowRight', 'KeyD'] },
    use: { kind: 'button', label: 'OK', keys: ['Enter', 'ArrowUp', 'KeyW'] },
    clock: { kind: 'button', label: 'II', keys: ['Space'] },
  },
  start: 'title',
  // Everything can be done with the pointer; the keys are extra, so no pads are drawn.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    levels: { enter: levelsScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});
