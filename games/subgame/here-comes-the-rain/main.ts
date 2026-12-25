// Here Comes the Rain. A tower defence on a roof: rain runs through the gutters towards the town, and
// umbrellas, sponges, stoves and fans catch it on the way. Gates send the water over a wheel, which pays
// coins but is a short cut.
//
// rules.ts holds the rules without any picture, content/ the twelve roofs and the numbers of tools and water
// (kept on the platform, not in the game's files), play.ts shows a level, look.ts
// has everything that is drawn, panel.ts the buttons, text.ts the words. This file has the scenes.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { IMAGES, PAL, Rain, W, Walker, roof, toolFigure } from './look';
import { Panel, dress } from './panel';
import { Play, openRoof, starsOf } from './play';
import { TOOL_KINDS, type LevelDef, type WaterKind } from './rules';
import { FONTS } from './skin';
import { TEXT, langOf } from './text';
import { hear, MUSIC, SOUNDS } from './sounds';

let menu: Panel | null = null;
let rain: Rain | null = null;
let play: Play | null = null;
/** On the title some water walks by along the top of the board. */
let falling: { fig: Walker; x: number }[] = [];

function menuStep(ctx: Ctx, dt: number): void {
  rain?.update(dt, 0.6);
  for (const f of falling) { f.x += 46 * dt; if (f.x > 540) f.x -= 1080; f.fig.update(dt, f.x, 247, 0.8); }
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}

export default defineGame({
  screen: { width: W, height: 540, orientation: 'landscape' },
  assets: {
    images: IMAGES,
    fonts: FONTS,
    sounds: SOUNDS,
    music: MUSIC,
  },
  actions: {
    left: { kind: 'button', label: '←', keys: ['ArrowLeft'] }, right: { kind: 'button', label: '→', keys: ['ArrowRight'] },
    up: { kind: 'button', label: '↑', keys: ['ArrowUp'] }, down: { kind: 'button', label: '↓', keys: ['ArrowDown'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    call: { kind: 'button', label: 'C', keys: ['Space'] }, fast: { kind: 'button', label: 'F', keys: ['KeyF'] },
    gate: { kind: 'button', label: 'G', keys: ['KeyG'] }, gate2: { kind: 'button', label: 'H', keys: ['KeyH'] }, help: { kind: 'button', label: 'R', keys: ['KeyR'] },
    tool1: { kind: 'button', label: '1', keys: ['Digit1'] }, tool2: { kind: 'button', label: '2', keys: ['Digit2'] }, tool3: { kind: 'button', label: '3', keys: ['Digit3'] }, tool4: { kind: 'button', label: '4', keys: ['Digit4'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        const lang = langOf(ctx), w = TEXT[lang], size = lang === 'en' ? 66 : lang === 'ja' ? 104 : 136;
        dress(ctx);
        ctx.audio.music('attic', { volume: 0.5 });
        roof(ctx, 3);
        falling = (['drop', 'mist', 'big', 'mud', 'hail', 'mist', 'drop', 'big'] as WaterKind[]).map((k, i) => ({ fig: new Walker(ctx, k, -480 + i * 135, 247, 52), x: -480 + i * 135 }));
        rain = new Rain(ctx);
        const m = (menu = new Panel(ctx));
        m.board(0, 122, 840, 230);
        m.title(0, 150, w.title, size, { outline: { color: PAL.ink, width: 8 }, spacing: lang === 'zh' ? 8 : 0 });
        m.text(0, 58, w.subtitle, 25, PAL.gold);
        TOOL_KINDS.forEach((k, i) => toolFigure(ctx, k, -135 + i * 90, -36, 51));
        m.button(0, -122, 340, 80, 'main', () => { hear(ctx, 'tap'); ctx.goto('map'); }, w.start, 34);
        m.button(0, -210, 340, 74, 'side', () => { hear(ctx, 'tap'); ctx.platform.rank.show(); }, w.rank);
      },
      update: menuStep,
    },

    map: {
      controls: 'none',
      enter(ctx: Ctx) {
        const lang = langOf(ctx), w = TEXT[lang], open = ctx.content.reached('levels');
        dress(ctx);
        ctx.audio.music('attic', { volume: 0.5 });
        falling = [];
        roof(ctx, 1);
        rain = new Rain(ctx);
        const m = (menu = new Panel(ctx));
        m.board(0, 224, 420, 62, 'plaque');
        m.title(0, 225, w.map, 32);
        m.button(-410, 224, 100, 64, 'side', () => { hear(ctx, 'tap'); ctx.goto('title'); }, '←', 32);
        for (let i = 0; i < ctx.content.count('levels'); i++) {
          const x = -390 + (i % 6) * 156, y = 90 - Math.floor(i / 6) * 200, on = i <= open, stars = starsOf(ctx, i);
          const b = m.button(x, y, 148, 186, 'tile', () => { hear(ctx, 'tap'); void openRoof(ctx, i); });
          b.on = on;
          b.parts.push(m.title(x, y + 44, String(i + 1), 46, { font: 'number', ...(on ? {} : { gradient: ['#aab6cf', '#7685a6'] }) }));
          if (!on) b.parts[0].alpha = 0.7;
          m.text(x, y - 14, w.roofs[i], 18, on ? PAL.paper : '#c9d3ea', 'center', 130);
          if (on) for (let k = 0; k < 3; k++) m.star(x + (k - 1) * 36, y - 60, 14, stars > k);
        }
        // Keys begin at the newest open roof; the first button is the way back.
        m.first = m.buttons.filter((b) => b.on).length - 1;
      },
      update: menuStep,
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { menu = null; rain = null; falling = []; const { n, level } = data as { n: number; level: LevelDef }; play = new Play(ctx, n, level); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
