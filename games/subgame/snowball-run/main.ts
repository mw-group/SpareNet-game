// Snowball Run. A snowball rolls down to the village, where a snowman waits for a body. Fluffy snow makes
// the ball grow, warm stones make it small. A big ball smashes fences and ice but steers heavily, a small
// one slips through the gates: the player chooses the size again and again.
//
// rules.ts holds the rules without any picture, levels.ts the twelve slopes, look.ts every model, play.ts
// shows a slope, panel.ts the buttons, text.ts the words. check-levels.mjs plays all slopes by itself.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { PLANS } from './levels';
import { H, PAL, W } from './look';
import { Panel } from './panel';
import { Hill, Play, loadSaved } from './play';
import type { Slope } from './rules';
import { TEXT, langOf } from './text';

let menu: Panel | null = null;
let play: Play | null = null;
let hill: Hill | null = null;
let flakes: { a: Actor; v: number }[] = [];
let time = 0;
const sfx = ['tap', 'bell1', 'bell2', 'bell3', 'bell4', 'bell5', 'bell6', 'gold', 'wood', 'ice', 'dent', 'burst', 'star', 'arrive', 'win', 'odd', 'lose'];

/** An endless empty slope for the title. */
const meadow = (): Slope => ({ half: 6, length: 1e6, speed: 9, start: 1, body: [0.5, 2], blocks: [], bells: [], patches: [] });

function menuStep(ctx: Ctx, dt: number): void {
  time += dt;
  const x = Math.sin(time * 0.7) * 1.6;
  hill?.update(dt, { x, z: time * 9, r: 1.25 + Math.sin(time * 0.5) * 0.45, vx: Math.cos(time * 0.7) * 1.1, safe: 0, on: 'snow', slim: 0 }, 9);
  for (const f of flakes) { f.a.y -= f.v * dt; f.a.x += Math.sin(time + f.v) * 12 * dt; if (f.a.y < -H / 2 - 10) f.a.y = H / 2 + 10; }
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}
function snowfall(ctx: Ctx): void {
  flakes = Array.from({ length: 26 }, () => { const r = ctx.random.range(2, 6); return { a: ctx.world.spawn({ x: ctx.random.range(-W, W), y: ctx.random.range(-H / 2, H / 2), shape: { kind: 'circle' as const, radius: r, color: '#ffffffc0' }, layer: 20 }), v: 25 + r * 12 }; });
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    sounds: Object.fromEntries(sfx.map((n) => [n, `sfx/${n}.wav`])),
    music: { slope: 'sfx/slope.wav' },
  },
  actions: {
    left: { kind: 'button', label: '←', keys: ['ArrowLeft', 'KeyA'] }, right: { kind: 'button', label: '→', keys: ['ArrowRight', 'KeyD'] },
    up: { kind: 'button', label: '↑', keys: ['ArrowUp'] }, down: { kind: 'button', label: '↓', keys: ['ArrowDown'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'Space'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        const lang = langOf(ctx), w = TEXT[lang], size = lang === 'zh' ? 118 : lang === 'ja' ? 62 : 74;
        time = 0;
        ctx.audio.music('slope', { volume: 0.4 });
        hill = new Hill(ctx, 0, meadow());
        snowfall(ctx);
        const m = (menu = new Panel(ctx));
        m.text(4, 295, w.title, size, PAL.ink); m.text(-3, 302, w.title, size, PAL.side); m.text(0, 300, w.title, size);
        m.plate(0, 212, 420, 46, PAL.bar, 20); m.text(0, 212, w.subtitle, 24, PAL.gold);
        m.button(0, -250, 330, 78, PAL.main, () => { ctx.audio.play('tap'); ctx.goto('map'); }, w.start, 34);
        m.button(0, -345, 330, 68, PAL.side, () => { ctx.audio.play('tap'); ctx.platform.rank.show(); }, w.rank);
      },
      update: menuStep,
      leave() { hill = null; menu = null; flakes = []; },
    },

    map: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], { stars, best } = loadSaved(ctx);
        ctx.audio.music('slope', { volume: 0.4 });
        for (const [y, color] of [[0, '#8fb9ea'], [-620, '#c6dcf6'], [-960, '#eef4fd']] as [number, string][]) ctx.world.spawn({ x: 0, y, shape: { kind: 'rect', width: W * 4, height: H * 1.4, color }, layer: -5 });
        snowfall(ctx);
        const m = (menu = new Panel(ctx));
        m.plate(36, H / 2 - 62, 400, 72, PAL.bar, 22);
        m.text(36, H / 2 - 62, w.map, 30);
        m.button(-W / 2 + 56, H / 2 - 62, 84, 72, PAL.side, () => { ctx.audio.play('tap'); ctx.goto('title'); }, '←', 34);
        PLANS.forEach((_, i) => {
          const x = -168 + (i % 3) * 168, y = 268 - Math.floor(i / 3) * 184, open = i === 0 || !!stars[i - 1];
          const b = m.button(x, y, 154, 168, open ? PAL.side : '#7d93bd', () => { ctx.audio.play('tap'); ctx.goto('play', i); });
          b.on = open;
          m.text(x, y + 38, String(i + 1), 50, open ? PAL.paper : '#a9bbdc');
          if (!open) return;
          m.text(x, y - 12, best[i] ? String(best[i]) : '–', 20, PAL.dim);
          for (let k = 0; k < 3; k++) m.star(x + (k - 1) * 38, y - 52, 12, (stars[i] ?? 0) > k);
        });
        m.plate(0, -H / 2 + 50, 300, 52, PAL.bar, 20);
        m.text(0, -H / 2 + 50, `${w.total} ${best.reduce((a, b) => a + (b ?? 0), 0)}`, 24, PAL.gold);
      },
      update: menuStep,
      leave() { menu = null; flakes = []; },
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { play = new Play(ctx, (data as number) ?? 0); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
