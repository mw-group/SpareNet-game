// Six-Sided Town. A small postman walks on all six sides of a box that floats in the sky and pushes parcels
// onto their mats. Over an edge the ground tips: what was ahead becomes "up".
//
// rules.ts holds the rules and the solver without any picture, levels.ts what a town is, content/ the towns, which the platform keeps, space.ts the turning,
// look.ts every model, globe.ts the town on the screen, play.ts one level, panel.ts the buttons, text.ts the
// words. make-levels.mjs draws towns, check-levels.mjs proves that each one can be solved.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { AIR } from './effects';
import { Globe } from './globe';
import { openTown, type Visit } from './levels';
import { H, MODELS, PAL, W } from './look';
import { Panel, dress } from './panel';
import { Play, loadSaved } from './play';
import { Town, type Level } from './rules';
import { FONTS, IMAGES } from './skin';
import { TEXT, langOf } from './text';
import { hear, MUSIC, SOUNDS } from './sounds';

/** The town that turns behind the title. It is only a picture: nobody can play it. */
const POSTCARD: Level = { size: [3, 2, 3], map: '.t.w.a..t .tA.t. ..o..t t..w.. .t..B. t.b.@.w.t' };

let menu: Panel | null = null;
let play: Play | null = null;
let globe: Globe | null = null;

function menuStep(ctx: Ctx, dt: number): void {
  globe?.spin(dt); globe?.update(dt);
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: IMAGES, models: MODELS, fonts: FONTS, sounds: SOUNDS, music: MUSIC },
  actions: {
    left: { kind: 'button', label: '←', keys: ['ArrowLeft', 'KeyA'] }, right: { kind: 'button', label: '→', keys: ['ArrowRight', 'KeyD'] },
    up: { kind: 'button', label: '↑', keys: ['ArrowUp', 'KeyW'] }, down: { kind: 'button', label: '↓', keys: ['ArrowDown', 'KeyS'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'Space'] }, undo: { kind: 'button', label: '↶', keys: ['KeyZ', 'Backspace'] },
    look: { kind: 'button', label: 'eye', keys: ['KeyL', 'ShiftLeft'] }, again: { kind: 'button', label: '↻', keys: ['KeyR'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        const lang = langOf(ctx), w = TEXT[lang], size = lang === 'zh' ? 128 : lang === 'ja' ? 84 : 54, fire = dress(ctx, 20);
        ctx.audio.music('sky', { volume: 0.5 });
        globe = new Globe(ctx, new Town(POSTCARD), POSTCARD.size, 0, fire);
        fire.emitter(AIR, { x: 0, y: 0, rate: 4, layer: 10 });
        const m = (menu = new Panel(ctx));
        m.title(0, 362, w.title, size, { outline: { color: PAL.ink, width: 9 }, spacing: lang === 'zh' ? 5 : 0 });
        m.board(0, 266, 450, 52, 'plaque'); m.text(0, 267, w.subtitle, 24, PAL.gold);
        m.button(0, -304, 340, 80, 'main', () => { hear(ctx, 'tap'); ctx.goto('map'); }, w.start, 36);
        m.button(0, -394, 340, 74, 'side', () => { hear(ctx, 'tap'); ctx.platform.rank.show(); }, w.rank);
      },
      update: menuStep,
      leave() { globe = null; menu = null; },
    },
    map: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], saved = loadSaved(ctx), all = ctx.content.count('towns'), starsOf = (i: number): number => (ctx.content.won('towns', i) ? saved.stars[i] || 1 : 0), fire = dress(ctx, 20), colors = ['#3f8f35', '#b0508c', '#22808a', '#5a45a5'];
        ctx.audio.music('sky', { volume: 0.5 });
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 4, height: H * 1.5, color: '#bfe3f7' }, layer: -6 });
        ctx.world.spawn({ x: 0, y: 0, image: 'map-bg', size: { width: W, height: H }, layer: -5 });
        fire.emitter(AIR, { x: 0, y: 0, rate: 4 });
        const m = (menu = new Panel(ctx));
        m.board(42, H / 2 - 62, 396, 74, 'plaque'); m.title(42, H / 2 - 61, w.map, 33);
        m.button(-W / 2 + 60, H / 2 - 62, 88, 74, 'side', () => { hear(ctx, 'tap'); ctx.goto('title'); }, '←', 34);
        for (let i = 0; i < all; i++) {
          const x = -186 + (i % 4) * 124, y = 318 - Math.floor(i / 4) * 124, on = i <= ctx.content.reached('towns');
          const b = m.button(x, y, 116, 116, 'tile', () => { hear(ctx, 'tap'); void openTown(ctx, i); });
          b.on = on;
          b.parts.push(m.text(x, y + 14, String(i + 1), 44, on ? colors[Math.floor(i / 6)] : '#8d86ae', 'center', undefined, { font: 'number', shadow: undefined }));
          if (!on) b.parts[0].alpha = 0.55;
          else for (let k = 0; k < 3; k++) m.star(x + (k - 1) * 28, y - 27, 11, starsOf(i) > k);
        }
        // Keys begin at the newest open card; the first button is the way back.
        m.first = m.buttons.filter((b) => b.on).length - 1;
        m.board(0, -H / 2 + 46, 300, 56, 'plaque');
        m.text(0, -H / 2 + 46, `${w.total} ${Array.from({ length: all }, (_, i) => starsOf(i)).reduce((a, b) => a + b, 0)} / ${all * 3}`, 24, PAL.gold);
      },
      update: menuStep,
      leave() { menu = null; },
    },
    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { play = new Play(ctx, data as Visit); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
