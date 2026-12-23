// Kite Cat. A cat hangs under a kite and glides down a valley. It sinks all the time; warm air over sunny rocks
// and chimneys carries it up again, cold air over ponds pulls it down. The flight ends on a round lawn.
//
// rules.ts holds the flight without any picture, routes.ts the ten routes, look.ts every model, valley.ts the
// valley and the camera, play.ts one flight, panel.ts the buttons, text.ts the words. check-routes.mjs proves
// that every route can be flown.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { H, PAL, W } from './look';
import { Panel } from './panel';
import { Play, loadSaved } from './play';
import { ROUTES, build } from './routes';
import { Autopilot, Flight, hangFish } from './rules';
import { TEXT, langOf } from './text';
import { Valley } from './valley';

let menu: Panel | null = null;
let play: Play | null = null;
let show: { flight: Flight; valley: Valley; pilot: Autopilot } | null = null;
const sfx = ['tap', 'warm', 'cold', 'fish', 'bump', 'win', 'end'];

function menuStep(ctx: Ctx, dt: number): void {
  if (show) {
    // Behind the title the cat flies by itself.
    const { flight, valley, pilot } = show, d = Math.min(dt, 0.05);
    pilot.think(flight, d);
    flight.step(d, pilot.want, 0);
    valley.update(d, 0);
    if (flight.state === 'down' || flight.z > flight.route.goal - 30) { ctx.goto('title'); return; }
  }
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { sounds: Object.fromEntries(sfx.map((n) => [n, `sfx/${n}.wav`])), music: { valley: 'sfx/valley.wav' } },
  actions: {
    left: { kind: 'button', label: '←', keys: ['ArrowLeft', 'KeyA'] }, right: { kind: 'button', label: '→', keys: ['ArrowRight', 'KeyD'] },
    up: { kind: 'button', label: '↑', keys: ['ArrowUp'] }, down: { kind: 'button', label: '↓', keys: ['ArrowDown', 'KeyS'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'Space'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        const lang = langOf(ctx), w = TEXT[lang], size = lang === 'zh' ? 116 : 100, flight = new Flight(hangFish(build(3)));
        ctx.audio.music('valley', { volume: 0.4 });
        show = { flight, valley: new Valley(ctx, flight, 0), pilot: new Autopilot({ pause: 0.5, sloppy: 0, ahead: 45 }, () => ctx.random.next()) };
        const m = (menu = new Panel(ctx));
        m.text(4, 336, w.title, size, PAL.ink); m.text(0, 340, w.title, size);
        m.plate(0, 252, 440, 46, PAL.bar, 20); m.text(0, 252, w.subtitle, 24, PAL.gold);
        m.button(0, -290, 330, 78, PAL.main, () => { ctx.audio.play('tap'); ctx.goto('map'); }, w.start, 34);
        m.button(0, -384, 330, 68, PAL.side, () => { ctx.audio.play('tap'); ctx.platform.rank.show(); }, w.rank);
      },
      update: menuStep,
      leave() { show = null; menu = null; },
    },
    map: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], { stars, best } = loadSaved(ctx), colors = ['#4a9ad8', '#3f9f68', '#d08a35', '#b5607f', '#4b5aa6'];
        ctx.audio.music('valley', { volume: 0.4 });
        const disc = (x: number, y: number, radius: number, color: string, layer: number): void => { ctx.world.spawn({ x, y, shape: { kind: 'circle', radius, color }, layer }); };
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 4, height: H * 1.5, color: '#a9dbf6' }, layer: -6 });
        for (const [x, y, r, c] of [[-190, -420, 330, '#7fc274'], [230, -470, 360, '#93d07c'], [20, -640, 420, '#a9db86']] as const) disc(x, y, r, c, -5);
        for (const [x, y] of [[-200, 330], [210, 190], [-170, -20]]) { disc(x, y, 44, '#ffffff', -4); disc(x + 46, y - 8, 34, '#ffffff', -4); disc(x - 44, y - 10, 30, '#ffffff', -4); }
        const m = (menu = new Panel(ctx));
        m.plate(40, H / 2 - 62, 396, 72, PAL.bar, 22); m.text(40, H / 2 - 62, w.map, 30);
        m.button(-W / 2 + 60, H / 2 - 62, 84, 72, PAL.side, () => { ctx.audio.play('tap'); ctx.goto('title'); }, '←', 34);
        ROUTES.forEach((_, i) => {
          const x = i % 2 ? 128 : -128, y = 296 - Math.floor(i / 2) * 150, open = i === 0 || !!stars[i - 1];
          m.button(x, y, 232, 134, open ? colors[Math.floor(i / 2)] : '#8f9cba', () => { ctx.audio.play('tap'); ctx.goto('play', { level: i }); }).on = open;
          m.text(x, y + 32, String(i + 1), 44, open ? PAL.paper : '#c5cde0');
          if (!open) return;
          m.text(x, y - 8, best[i] ? String(best[i]) : '–', 20, PAL.paper);
          for (let k = 0; k < 3; k++) m.star(x + (k - 1) * 46, y - 42, 13, (stars[i] ?? 0) > k);
        });
        m.plate(0, -H / 2 + 46, 300, 50, PAL.bar, 20);
        m.text(0, -H / 2 + 46, `${w.total} ${stars.reduce((a, b) => a + (b ?? 0), 0)} / ${ROUTES.length * 3}`, 24, PAL.gold);
      },
      update: menuStep,
      leave() { menu = null; },
    },
    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { const d = (data ?? { level: 0 }) as { level: number; higher?: boolean }; play = new Play(ctx, d.level, d.higher); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
