// Paper Boats. Four folded boats race down a stream in the garden. The current is not equally fast everywhere,
// and paper soaks up water: a wet boat is slow until it has been in the sun.
//
// rules.ts holds the rules and the pilots without any picture, streams.ts the eight streams and the rivals,
// look.ts every model, water.ts the stream on the screen, play.ts one race, panel.ts the buttons, text.ts the
// words. check-streams.mjs races every stream by itself.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { H, MODELS, PAL, W } from './look';
import { PETALS } from './effects';
import { Panel, dress } from './panel';
import { Play, clock, loadSaved } from './play';
import { Pilot, Race } from './rules';
import { FONTS, IMAGES } from './skin';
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
    for (const n of race.step(d, pilots.map((p, i) => p.think(race, i, d)))) water.react(n);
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
  assets: { models: MODELS, images: IMAGES, fonts: FONTS, sounds: Object.fromEntries(sfx.map((n) => [n, `sfx/${n}.wav`])), music: { stream: 'sfx/stream.wav' } },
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
        const lang = langOf(ctx), w = TEXT[lang], size = lang === 'zh' ? 124 : lang === 'ja' ? 76 : 74, { random } = ctx, race = new Race(build(1)), fire = dress(ctx);
        ctx.audio.music('stream', { volume: 0.4 });
        show = { race, water: new Water(ctx, race.stream, 0, race, fire), pilots: [{ ...rivals(1)[0], slip: 99 }, ...rivals(0.6)].map((n) => new Pilot(n, () => random.next())) };
        const m = (menu = new Panel(ctx));
        m.title(0, 342, w.title, size, { outline: { color: PAL.ink, width: 9 }, spacing: lang === 'zh' ? 4 : 0 });
        m.board(0, 246, 400, 52, 'plaque'); m.text(0, 247, w.subtitle, 25, PAL.gold);
        m.button(0, -322, 340, 80, 'main', () => { ctx.audio.play('tap'); ctx.goto('map'); }, w.start, 36);
        m.button(0, -408, 340, 74, 'side', () => { ctx.audio.play('tap'); ctx.platform.rank.show(); }, w.rank);
      },
      update: menuStep,
      leave() { show = null; menu = null; },
    },
    map: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], { stars, best } = loadSaved(ctx), fire = dress(ctx, 20);
        ctx.audio.music('stream', { volume: 0.4 });
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 4, height: H * 1.5, color: '#86b865' }, layer: -6 });
        ctx.world.spawn({ x: 0, y: 0, image: 'map-bg', size: { width: W, height: H }, layer: -5 });
        fire.emitter(PETALS, { x: 60, y: H / 2, rate: 1.6 });
        const m = (menu = new Panel(ctx));
        m.board(42, H / 2 - 62, 396, 74, 'plaque'); m.title(42, H / 2 - 61, w.map, 34);
        m.button(-W / 2 + 60, H / 2 - 62, 88, 74, 'side', () => { ctx.audio.play('tap'); ctx.goto('title'); }, '←', 34);
        STREAMS.forEach((_, i) => {
          const x = i % 2 ? 128 : -128, y = 280 - Math.floor(i / 2) * 186, open = i === 0 || !!stars[i - 1];
          const b = m.button(x, y, 236, 168, 'tile', () => { ctx.audio.play('tap'); ctx.goto('play', { level: i }); }), flat = { shadow: undefined };
          b.on = open;
          b.parts.push(m.text(x, y + 34, String(i + 1), 54, open ? PAL.main : '#8fa9ad', 'center', undefined, { font: 'number', ...flat }));
          if (!open) { b.parts[0].alpha = 0.62; return; }
          m.text(x, y - 12, best[i] ? clock(best[i]) : '–', 23, PAL.side, 'center', undefined, flat);
          for (let k = 0; k < 3; k++) m.star(x + (k - 1) * 44, y - 46, 16, (stars[i] ?? 0) > k);
        });
        // Keys begin at the newest open card; the first button is the way back.
        m.first = m.buttons.filter((b) => b.on).length - 1;
        m.board(0, -H / 2 + 46, 300, 56, 'plaque');
        m.text(0, -H / 2 + 46, `${w.total} ${stars.reduce((a, b) => a + (b ?? 0), 0)} / ${STREAMS.length * 3}`, 25, PAL.gold);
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
