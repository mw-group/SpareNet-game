// Here Comes the Rain. A tower defence on a roof: rain runs through the gutters towards the town, and
// umbrellas, sponges, stoves and fans catch it on the way. Gates send the water over a wheel, which pays
// coins but is a short cut.
//
// rules.ts holds the rules without any picture, levels.ts the twelve roofs, play.ts shows a level, look.ts
// has everything that is drawn, panel.ts the buttons, text.ts the words. This file has the scenes.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { LEVELS } from './levels';
import { Figure, IMAGES, PAL, Rain, W, roof, toolFigure, waterFigure } from './look';
import { Panel } from './panel';
import { Play, loadStars } from './play';
import { TOOL_KINDS, type WaterKind } from './rules';
import { TEXT, langOf } from './text';

let menu: Panel | null = null;
let rain: Rain | null = null;
let play: Play | null = null;
let falling: { fig: Figure; v: number }[] = [];
const sfx = ['tap', 'no', 'build', 'upgrade', 'sell', 'hit', 'heat', 'blow', 'dry', 'wet', 'coin', 'gate', 'shower', 'thunder', 'win', 'lose'];

function menuStep(ctx: Ctx, dt: number): void {
  rain?.update(dt, 0.6);
  for (const f of falling) { f.fig.set(f.fig.x, f.fig.y < -330 ? 330 : f.fig.y - f.v * dt); }
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}

export default defineGame({
  screen: { width: W, height: 540, orientation: 'landscape' },
  assets: {
    images: IMAGES,
    sounds: Object.fromEntries(sfx.map((n) => [n, `sfx/${n}.wav`])),
    music: { roof: 'sfx/roof.wav' },
  },
  actions: {
    left: { kind: 'button', label: '←', keys: ['ArrowLeft'] }, right: { kind: 'button', label: '→', keys: ['ArrowRight'] },
    up: { kind: 'button', label: '↑', keys: ['ArrowUp'] }, down: { kind: 'button', label: '↓', keys: ['ArrowDown'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    call: { kind: 'button', label: 'C', keys: ['Space'] }, fast: { kind: 'button', label: 'F', keys: ['KeyF'] },
    gate: { kind: 'button', label: 'G', keys: ['KeyG'] }, gate2: { kind: 'button', label: 'H', keys: ['KeyH'] },
    tool1: { kind: 'button', label: '1', keys: ['Digit1'] }, tool2: { kind: 'button', label: '2', keys: ['Digit2'] }, tool3: { kind: 'button', label: '3', keys: ['Digit3'] }, tool4: { kind: 'button', label: '4', keys: ['Digit4'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        const lang = langOf(ctx), w = TEXT[lang], size = lang === 'en' ? 70 : lang === 'ja' ? 104 : 116;
        ctx.audio.music('roof', { volume: 0.45 });
        roof(ctx, 3);
        falling = (['drop', 'mist', 'big', 'mud', 'hail', 'mist', 'drop', 'big'] as WaterKind[]).map((k, i) => ({ fig: waterFigure(ctx, k, -420 + i * 120, ctx.random.range(-250, 300)), v: ctx.random.range(60, 120) }));
        rain = new Rain(ctx);
        const m = (menu = new Panel(ctx));
        m.plate(0, 120, 860, 200, '#1b2540c8', 30);
        m.text(4, 142, w.title, size, PAL.ink); m.text(0, 146, w.title, size);
        m.text(0, 56, w.subtitle, 24, PAL.gold);
        TOOL_KINDS.forEach((k, i) => toolFigure(ctx, k, -135 + i * 90, -20, 51));
        m.button(0, -110, 320, 76, PAL.main, () => { ctx.audio.play('tap'); ctx.goto('map'); }, w.start, 32);
        m.button(0, -200, 320, 66, PAL.side, () => { ctx.audio.play('tap'); ctx.platform.rank.show(); }, w.rank);
      },
      update: menuStep,
    },

    map: {
      controls: 'none',
      enter(ctx: Ctx) {
        const lang = langOf(ctx), w = TEXT[lang], { stars } = loadStars(ctx);
        ctx.audio.music('roof', { volume: 0.45 });
        falling = [];
        roof(ctx, 1);
        rain = new Rain(ctx);
        const m = (menu = new Panel(ctx));
        m.plate(0, 224, 420, 58, PAL.bar, 20);
        m.text(0, 224, w.map, 30);
        m.button(-410, 224, 100, 62, PAL.side, () => { ctx.audio.play('tap'); ctx.goto('title'); }, '←', 32);
        LEVELS.forEach((_, i) => {
          const x = -390 + (i % 6) * 156, y = 90 - Math.floor(i / 6) * 200, open = i === 0 || stars[i - 1] !== undefined;
          const b = m.button(x, y, 144, 180, open ? PAL.side : '#2a3650', () => { ctx.audio.play('tap'); ctx.goto('play', i); });
          b.on = open;
          m.text(x, y + 44, String(i + 1), 46, open ? PAL.paper : '#66759a');
          m.text(x, y - 14, w.roofs[i], 17, open ? PAL.dim : '#66759a', 'center', 130);
          if (open) for (let k = 0; k < 3; k++) m.star(x + (k - 1) * 36, y - 62, 11, (stars[i] ?? 0) > k);
        });
      },
      update: menuStep,
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { menu = null; rain = null; falling = []; play = new Play(ctx, (data as number) ?? 0); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
