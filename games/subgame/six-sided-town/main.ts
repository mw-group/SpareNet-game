// Six-Sided Town. A small postman walks on all six sides of a box that floats in the sky and pushes parcels
// onto their mats. Over an edge the ground tips: what was ahead becomes "up".
//
// rules.ts holds the rules and the solver without any picture, levels.ts the towns, space.ts the turning,
// look.ts every model, globe.ts the town on the screen, play.ts one level, panel.ts the buttons, text.ts the
// words. make-levels.mjs draws towns, check-levels.mjs proves that each one can be solved.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { Globe } from './globe';
import { LEVELS } from './levels';
import { H, PAL, W } from './look';
import { Panel } from './panel';
import { Play, loadSaved, openTowns } from './play';
import { Town } from './rules';
import { TEXT, langOf } from './text';

let menu: Panel | null = null;
let play: Play | null = null;
let globe: Globe | null = null;
const sfx = ['tap', 'step1', 'step2', 'over', 'push', 'slide', 'bump', 'splash', 'open', 'shut', 'home', 'undo', 'win'];

function menuStep(ctx: Ctx, dt: number): void {
  globe?.spin(dt); globe?.update(dt);
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { sounds: Object.fromEntries(sfx.map((n) => [n, `sfx/${n}.wav`])), music: { town: 'sfx/town.wav' } },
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
        const lang = langOf(ctx), w = TEXT[lang], size = lang === 'zh' ? 104 : lang === 'ja' ? 88 : 66, def = LEVELS[13];
        ctx.audio.music('town', { volume: 0.4 });
        globe = new Globe(ctx, new Town(def), def.size, 0);
        const m = (menu = new Panel(ctx));
        m.text(4, 351, w.title, size, PAL.ink); m.text(0, 355, w.title, size);
        m.plate(0, 268, 460, 46, PAL.bar, 20); m.text(0, 268, w.subtitle, 23, PAL.gold);
        m.button(0, -300, 330, 78, PAL.main, () => { ctx.audio.play('tap'); ctx.goto('map'); }, w.start, 34);
        m.button(0, -394, 330, 68, PAL.side, () => { ctx.audio.play('tap'); ctx.platform.rank.show(); }, w.rank);
      },
      update: menuStep,
      leave() { globe = null; menu = null; },
    },
    map: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], saved = loadSaved(ctx), open = openTowns(saved), colors = ['#5fae4a', '#c06ca0', '#3f8f96', '#6a55b5'];
        ctx.audio.music('town', { volume: 0.4 });
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 4, height: H * 1.5, color: '#bfe3f7' }, layer: -5 });
        const m = (menu = new Panel(ctx));
        m.plate(40, H / 2 - 62, 396, 72, PAL.bar, 22); m.text(40, H / 2 - 62, w.map, 30);
        m.button(-W / 2 + 60, H / 2 - 62, 84, 72, PAL.side, () => { ctx.audio.play('tap'); ctx.goto('title'); }, '←', 34);
        LEVELS.forEach((_, i) => {
          const x = -186 + (i % 4) * 124, y = 318 - Math.floor(i / 4) * 124, on = i < open;
          m.button(x, y, 112, 112, on ? colors[Math.floor(i / 6)] : '#93aec4', () => { ctx.audio.play('tap'); ctx.goto('play', { level: i }); }).on = on;
          m.text(x, y + 14, String(i + 1), 42, on ? PAL.paper : '#c3d5e4');
          if (on) for (let k = 0; k < 3; k++) m.star(x + (k - 1) * 30, y - 32, 9, (saved.stars[i] ?? 0) > k);
        });
        m.plate(0, -H / 2 + 46, 300, 50, PAL.bar, 20);
        m.text(0, -H / 2 + 46, `${w.total} ${saved.stars.reduce((a, b) => a + (b ?? 0), 0)} / ${LEVELS.length * 3}`, 24, PAL.gold);
      },
      update: menuStep,
      leave() { menu = null; },
    },
    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { const d = (data ?? { level: 0 }) as { level: number; help?: boolean }; play = new Play(ctx, d.level, d.help); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
