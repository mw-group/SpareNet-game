// Snowball Run. A snowball rolls down to the village, where a snowman waits for a body. Fluffy snow makes
// the ball grow, warm stones make it small. A big ball smashes fences and ice but steers heavily, a small
// one slips through the gates: the player chooses the size again and again.
//
// rules.ts holds the rules without any picture, levels.ts the twelve slopes, look.ts every model, play.ts
// shows a slope, panel.ts the buttons, text.ts the words. check-levels.mjs plays all slopes by itself.
import { defineGame, type Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import { FALL } from './effects';
import { PLANS } from './levels';
import { H, MODELS, PAL, W } from './look';
import { Panel, dress } from './panel';
import { Hill, Play, loadSaved } from './play';
import type { Slope } from './rules';
import { FONTS, IMAGES } from './skin';
import { TEXT, langOf } from './text';

let menu: Panel | null = null;
let play: Play | null = null;
let hill: Hill | null = null;
let time = 0;
const sfx = ['tap', 'bell1', 'bell2', 'bell3', 'bell4', 'bell5', 'bell6', 'gold', 'wood', 'ice', 'dent', 'burst', 'star', 'arrive', 'win', 'odd', 'lose'];

/** An endless empty slope for the title. */
const meadow = (): Slope => ({ half: 6, length: 1e6, speed: 9, start: 1, body: [0.5, 2], blocks: [], bells: [], patches: [] });

function menuStep(ctx: Ctx, dt: number): void {
  time += dt;
  const x = Math.sin(time * 0.7) * 1.6;
  hill?.update(dt, { x, z: time * 9, r: 1.25 + Math.sin(time * 0.5) * 0.45, vx: Math.cos(time * 0.7) * 1.1, safe: 0, on: 'snow', slim: 0 }, 9);
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}
/** Snow over a menu. */
const snowfall = (fire: Fx): void => { fire.emitter(FALL, { x: 0, y: H / 2 + 30, rate: 2.4, layer: 20 }); };

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES, models: MODELS,
    fonts: FONTS,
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
        const lang = langOf(ctx), w = TEXT[lang], size = lang === 'zh' ? 138 : lang === 'ja' ? 66 : 82, fire = dress(ctx, 20);
        time = 0;
        ctx.audio.music('slope', { volume: 0.4 });
        hill = new Hill(ctx, 0, meadow(), fire);
        hill.beside = true;
        snowfall(fire);
        const m = (menu = new Panel(ctx));
        m.title(0, 312, w.title, size, { outline: { color: PAL.side, width: 10 } });
        m.board(0, 206, 400, 52, 'plaque'); m.text(0, 207, w.subtitle, 25, PAL.gold);
        m.button(0, -254, 340, 80, 'main', () => { ctx.audio.play('tap'); ctx.goto('map'); }, w.start, 36);
        m.button(0, -345, 340, 74, 'side', () => { ctx.audio.play('tap'); ctx.platform.rank.show(); }, w.rank);
      },
      update: menuStep,
      leave() { hill = null; menu = null; },
    },

    map: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], { stars, best } = loadSaved(ctx), fire = dress(ctx, 20);
        ctx.audio.music('slope', { volume: 0.4 });
        for (const [y, color] of [[0, '#8fb9ea'], [-620, '#c6dcf6'], [-960, '#eef4fd']] as [number, string][]) ctx.world.spawn({ x: 0, y, shape: { kind: 'rect', width: W * 4, height: H * 1.4, color }, layer: -6 });
        ctx.world.spawn({ x: 0, y: 0, image: 'map-bg', size: { width: W, height: H }, layer: -5 });
        snowfall(fire);
        const m = (menu = new Panel(ctx));
        m.board(40, H / 2 - 62, 396, 74, 'plaque');
        m.title(40, H / 2 - 61, w.map, 33);
        m.button(-W / 2 + 58, H / 2 - 62, 88, 74, 'side', () => { ctx.audio.play('tap'); ctx.goto('title'); }, '←', 34);
        PLANS.forEach((_, i) => {
          const x = -168 + (i % 3) * 168, y = 268 - Math.floor(i / 3) * 184, open = i === 0 || !!stars[i - 1];
          const b = m.button(x, y, 156, 172, 'tile', () => { ctx.audio.play('tap'); ctx.goto('play', i); });
          b.on = open;
          b.parts.push(m.title(x, y + 28, String(i + 1), 50, { font: 'number', gradient: open ? ['#ffffff', '#ffe9c4'] : ['#d6dbe6', '#aab4c8'], outline: { color: '#4a2c17', width: 5 } }));
          if (!open) { b.parts[0].alpha = 0.6; return; }
          m.text(x, y - 18, best[i] ? String(best[i]) : '–', 21, '#fff0d8');
          for (let k = 0; k < 3; k++) m.star(x + (k - 1) * 40, y - 51, 15, (stars[i] ?? 0) > k);
        });
        // Keys begin at the newest open card; the first button is the way back.
        m.first = m.buttons.filter((b) => b.on).length - 1;
        m.board(0, -H / 2 + 50, 300, 56, 'plaque');
        m.text(0, -H / 2 + 50, `${w.total} ${best.reduce((a, b) => a + (b ?? 0), 0)}`, 24, PAL.gold);
      },
      update: menuStep,
      leave() { menu = null; },
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { play = new Play(ctx, (data as number) ?? 0); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
