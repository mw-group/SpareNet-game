// Toy Train Yard: turn switches and signals and bring every train to the station of its colour.
//
// rules.ts   how trains run, in whole ticks, without any drawing
// yards.ts   the 12 yards; days.ts the 24 levels, chosen by make-days.mjs
// solve.mjs  runs the yard; check-days.mjs proves every level with it
// words.ts   every word in English, Japanese and Chinese
// look.ts    rails, and every picture with its size on screen
// effects.ts particles for every event
// keys.ts    the keyboard on buttons
// kit.ts     colours, animation and buttons
// pieces.ts  the mat, the rails, panels, help and the saved progress
// play.ts    the game scene
// main.ts    the title, the list of levels, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { DAYS } from './days';
import * as FX from './effects';
import { CREAM, easeBack, GREEN, Group, H, INK, L, PLUM, RED, Stage, W } from './kit';
import { NAV } from './keys';
import { along, CELL, engine, IMAGES, look, station, SIZES } from './look';
import { dust, layRail, mat, nextLevel, progress, showHelp, startMusic, total } from './pieces';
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
  dust(s);
  const saved = progress(ctx);
  // A ring of rails, four cells wide and three high, with a train that grows and starts anew.
  const ring: [number, number, number, number][] = [];
  for (let x = 1; x < 4; x++) ring.push([x, 0, 3, 1]);
  ring.push([4, 0, 3, 2], [4, 1, 0, 2], [4, 2, 0, 3]);
  for (let x = 3; x > 0; x--) ring.push([x, 2, 1, 3]);
  ring.push([0, 2, 1, 0], [0, 1, 2, 0], [0, 0, 2, 1]);
  const px = (x: number): number => (x - 2) * CELL, py = (y: number): number => 262 - y * CELL;
  for (const [x, y, from, to] of ring) {
    layRail(s, from, to, px(x), py(y));
  }
  [0, 1, 2].forEach((n) => new Group(ctx, station(n), (n - 1) * 104, py(1), L.roof));
  for (const [x, y] of [[-300, 300], [300, 250], [-290, 40], [296, 0]]) new Group(ctx, look('tree'), x, y, L.low);
  const cars = [0, 1, 2, 3, 4, 5].map((i) => { const g = new Group(ctx, i ? look('car3') : engine(3), 5000, 0, L.train); return g; });
  s.fx.emitter(FX.steam, { follow: cars[0].parts[0].a, rate: 3, layer: L.roof - 1 });
  s.each(() => {
    const t = ctx.time.now * 1.2, n = 1 + (Math.floor(t / 6) % 6);
    cars.forEach((g, i) => {
      const at = (((t - i * 0.52) % ring.length) + ring.length) % ring.length, [x, y, from, to] = ring[Math.floor(at)], a = along(from, to, at % 1);
      g.angle = a.angle;
      g.at(i < n ? px(x) + a.x : 5000, py(y) + a.y);
    });
  });

  const size = s.lang === 'en' ? 84 : s.lang === 'ja' ? 74 : 122;
  const name = s.sign(0, 498, s.say('title'), size, CREAM, L.hud);
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });
  s.caption(0, 404, s.say('subtitle'), 29, L.hud);

  const level = nextLevel(saved);
  s.button(0, -140, 460, 110, s.say('play', level), RED, L.hud, 'start', () => start(ctx, level));
  s.button(0, -266, 460, 88, s.say('levels'), GREEN, L.hud, 'levels', () => ctx.goto('levels'));
  s.button(-119, -378, 222, 80, s.say('help'), PLUM, L.hud, 'help', () => showHelp(s, () => undefined));
  s.button(119, -378, 222, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -470, s.say('total', total(saved)), 29, CREAM, L.hud);
}

function levelsScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.keys.free = true;
  startMusic(ctx);
  mat(s);
  const saved = progress(ctx);
  s.keys.first = 'level-' + nextLevel(saved);
  s.skin('banner', 0, 622, 520, 104, L.hud - 2);
  s.sign(0, 628, s.say('levels'), 46, CREAM, L.hud);
  DAYS.forEach((_, i) => {
    const x = -249 + (i % 4) * 166, y = 462 - Math.floor(i / 4) * 164;
    const open = i < saved.open;
    const face = s.pic('tile', x, y, L.hud + 1);
    if (!open) face.alpha = 0.5;
    s.sign(x, y + (open ? 22 : 4), String(i + 1), 54, INK, L.hud + 2).alpha = open ? 1 : 0.5;
    if (open) for (let k = 0; k < 3; k++) {
      const g = new Group(ctx, look(k < (saved.stars[i] || 0) ? 'star' : 'nostar'), x + (k - 1) * 40, y - 34, L.hud + 2);
      g.scale = 0.7;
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
  s.button(0, -578, 340, 88, s.say('toTitle'), PLUM, L.hud, 'title', () => ctx.goto('title'));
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
    use: { kind: 'button', label: 'OK', keys: ['Enter', 'ArrowUp', 'KeyW'] },
    clock: { kind: 'button', label: 'II', keys: ['Space'] },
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
