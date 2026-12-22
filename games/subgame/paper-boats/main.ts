// Paper Boats. Four folded boats race down a stream in the garden. The current is not equally fast everywhere,
// and paper soaks up water: a wet boat is slow until it has been in the sun.
//
// rules.ts holds the rules and the pilots without any picture, streams.ts the eight streams and the rivals,
// look.ts every model, water.ts the stream on the screen, play.ts one race, panel.ts the buttons, text.ts the
// words. check-streams.mjs races every stream by itself.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { H, PAL, W } from './look';
import { Panel } from './panel';
import { Play, clock, loadSaved } from './play';
import { Pilot, Race } from './rules';
import { STREAMS, build, rivals } from './streams';
import { TEXT, langOf } from './text';
import { Water } from './water';

let menu: Panel | null = null;
let play: Play | null = null;
let show: { race: Race; water: Water; pilots: Pilot[] } | null = null;
const sfx = ['tap', 'ready', 'go', 'bump', 'splash', 'glide', 'pad', 'knock', 'dry', 'quack', 'up', 'down', 'win', 'end'];

function menuStep(ctx: Ctx, dt: number): void {
  if (show) {
    // Behind the title the four race by themselves.
    const { race, water, pilots } = show, d = Math.min(dt, 0.05);
    race.step(d, pilots.map((p, i) => p.think(race, i, d)));
    water.update(d, pilots.map((p) => p.dreaming > 0));
    if (race.boats[0].s > race.stream.finish) { ctx.goto('title'); return; }
  }
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { sounds: Object.fromEntries(sfx.map((n) => [n, `sfx/${n}.wav`])), music: { stream: 'sfx/stream.wav' } },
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
        const lang = langOf(ctx), w = TEXT[lang], size = lang === 'zh' ? 104 : lang === 'ja' ? 78 : 84, { random } = ctx, race = new Race(build(1));
        ctx.audio.music('stream', { volume: 0.4 });
        show = { race, water: new Water(ctx, race.stream, 0, race), pilots: [{ ...rivals(1)[0], slip: 99 }, ...rivals(0.6)].map((n) => new Pilot(n, () => random.next())) };
        const m = (menu = new Panel(ctx));
        m.text(4, 336, w.title, size, PAL.ink); m.text(0, 340, w.title, size);
        m.plate(0, 252, 440, 46, PAL.bar, 20); m.text(0, 252, w.subtitle, 24, PAL.gold);
        m.button(0, -322, 330, 74, PAL.main, () => { ctx.audio.play('tap'); ctx.goto('map'); }, w.start, 34);
        m.button(0, -408, 330, 66, PAL.side, () => { ctx.audio.play('tap'); ctx.platform.rank.show(); }, w.rank);
      },
      update: menuStep,
      leave() { show = null; menu = null; },
    },
    map: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], { stars, best } = loadSaved(ctx), colors = ['#3f9fd0', '#3fa06a', '#c9704f', '#4d5aa8'];
        ctx.audio.music('stream', { volume: 0.4 });
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 4, height: H * 1.5, color: '#8fcf74' }, layer: -5 });
        // The stream winds past all the plates.
        for (let i = 0; i < 90; i++) ctx.world.spawn({ x: Math.sin(i * 0.105) * 165, y: 360 - i * 8.6, shape: { kind: 'circle', radius: 44, color: '#5bbde6' }, layer: -4 });
        const m = (menu = new Panel(ctx));
        m.plate(40, H / 2 - 62, 396, 72, PAL.bar, 22); m.text(40, H / 2 - 62, w.map, 30);
        m.button(-W / 2 + 60, H / 2 - 62, 84, 72, PAL.side, () => { ctx.audio.play('tap'); ctx.goto('title'); }, '←', 34);
        STREAMS.forEach((_, i) => {
          const x = i % 2 ? 128 : -128, y = 280 - Math.floor(i / 2) * 186, open = i === 0 || !!stars[i - 1];
          m.button(x, y, 232, 162, open ? colors[Math.floor(i / 2)] : '#8aa3ab', () => { ctx.audio.play('tap'); ctx.goto('play', { level: i }); }).on = open;
          m.text(x, y + 38, String(i + 1), 52, open ? PAL.paper : '#b9cbd1');
          if (!open) return;
          m.text(x, y - 12, best[i] ? clock(best[i]) : '–', 22, PAL.paper);
          for (let k = 0; k < 3; k++) m.star(x + (k - 1) * 46, y - 52, 14, (stars[i] ?? 0) > k);
        });
        m.plate(0, -H / 2 + 46, 300, 50, PAL.bar, 20);
        m.text(0, -H / 2 + 46, `${w.total} ${stars.reduce((a, b) => a + (b ?? 0), 0)} / ${STREAMS.length * 3}`, 24, PAL.gold);
      },
      update: menuStep,
      leave() { menu = null; },
    },
    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { const d = (data ?? { level: 0 }) as { level: number; wax?: boolean }; play = new Play(ctx, d.level, d.wax); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
