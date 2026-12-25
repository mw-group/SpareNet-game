// No Blue Dot: a map, a compass, a few flags. Nobody will tell you where you are.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { PICTURES, cuts, pic } from './art';
import { COURSES } from './courses';
import { INK, PAL } from './look';
import { After, Book, Desk, End, Own, Plan, Weeks, backdrop, newRun, settle, weekRun } from './pages';
import { Race, stands } from './race';
import { keep, open, type Run, type Save } from './save';
import { SOUNDS } from './sounds';
import { Page, dress, langOf, say, type Line } from './ui';
import { View } from './view';
import { T } from './words';
import { world } from './world';

interface Part { update(dt: number): void; kill(): void }
let part: Part | null = null, sheet: Page | null = null, race: Race | null = null, k: Save, vista: { px: Pixels; view: View; st: ReturnType<typeof stands> } | null = null, age = 0, frame = 0;
const shut = (): void => { sheet?.kill(); sheet = null; part?.kill(); part = null; race?.kill(); race = null; vista = null; };
const base = (ctx: Ctx): void => { dress(ctx); k = open(ctx); age = 0; frame = 0; };
const close = (): void => { sheet?.kill(); sheet = null; };

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.55); p.panel(0, 0, 1160, 680); p.text(0, 292, say(T.how, lang), 44, PAL.violet, { font: 'title' }); let y = 236;
  ([[T.h1, 'icon.left'], [T.h2, 'icon.map'], [T.h3, 'thumb'], [T.h4, 'icon.shoe'], [T.h5, 'icon.find']] as [Line, string][]).forEach(([l, im]) => { const a = p.text(64, 0, say(l, lang), 27, INK, { align: 'left', wrap: 940 }), h = Math.max(74, a.height + 8); a.y = y - h / 2; p.image(-500, a.y, pic(ctx, im), im === 'thumb' ? 0.95 : 1.05); y -= h + 6; });
  p.text(0, -206, say(d === 'touch' ? T.kT : d === 'pad' ? T.kP : T.kK, lang), 25, PAL.soft, { wrap: 1080 }); p.button(0, -286, 300, 76, say(T.back, lang), back, 'main', 32); p.back = back; if (d !== 'touch') p.point(); return p;
}
function pause(ctx: Ctx, at = 0): void {
  const lang = langOf(ctx), p = new Page(ctx, 200), go = (): void => { close(); ctx.platform.mayLeave(false); }; sheet = p; ctx.platform.mayLeave(true); p.shade(0.86); p.panel(0, 0, 760, 600); p.text(0, 238, say(T.paused, lang), 34, PAL.violet, { font: 'title', room: 700 });
  p.button(0, 150, 560, 88, say(T.resume, lang), go, 'main', 36); p.button(0, 52, 560, 76, say(T.how, lang), () => { close(); sheet = how(ctx, () => { close(); pause(ctx, 1); }); }, 'side', 28);
  ([['ears', T.ears], ['snap', T.snap]] as ['ears' | 'snap', Line][]).forEach(([key, l], i) => p.button(0, -38 - i * 84, 640, 74, `${say(l, lang)}　${say(k[key] ? T.on : T.off, lang)}`, () => { k[key] = !k[key]; keep(ctx, k); close(); pause(ctx, 2 + i); }, k[key] ? 'on' : 'side', 26)); p.button(0, -222, 560, 76, say(T.quit, lang), () => { k.run = null; keep(ctx, k); ctx.goto('desk'); }, 'side', 28); p.first(at); p.back = go; if (ctx.input.device !== 'touch') p.point();
}
const begin = (ctx: Ctx, r: Run): void => { k.run = r; keep(ctx, k); ctx.goto('plan'); };
const raceOf = (hill: number, blind: boolean): Run => { const w = world(COURSES[hill]), set = k.ran[hill] % 3; return newRun(blind ? 'blind' : 'race', hill, blind ? 0 : set, w.sets[blind ? 0 : set], hill * 100 + k.ran[hill], { blind }); };

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text.ttf' } } },
  // In this order a gamepad has the buttons on A, X, B, Y, RB, LB, RT, LT; the second stick looks around.
  actions: { move: { kind: 'stick', label: 'Run', keys: 'wasd' }, look: { kind: 'stick', label: 'Look', keys: 'arrows' }, ok: { kind: 'button', label: 'Thumb', keys: ['Enter', 'NumpadEnter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, map: { kind: 'button', label: 'Map', keys: ['Space', 'KeyM'] }, turnr: { kind: 'button', label: 'Turn', keys: ['KeyE'] }, turnl: { kind: 'button', label: 'Turn', keys: ['KeyQ'] }, bigger: { kind: 'button', label: '+', keys: ['WheelUp', 'Equal'] }, smaller: { kind: 'button', label: '-', keys: ['WheelDown', 'Dash'] } },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        base(ctx); ctx.audio.loop('wind', { volume: 0.25 }); const lang = langOf(ctx), f = ctx.screen.full, w = world(COURSES[k.open > 4 ? 8 : 0]); vista = { px: pixels(ctx, { x: 0, y: 0, width: f.width, height: f.height, cols: Math.round((600 * f.width) / 1280), rows: Math.round((600 * f.height) / 1280), layer: -50, smooth: true }), view: new View(w, cuts(ctx)), st: stands(ctx, w) }; far(0);
        const p = new Page(ctx, 60).awake(); p.text(0, 196, say(T.title, lang), lang === 0 ? 118 : 104, '#fffbe8', { font: 'title', room: 1100, outline: { color: '#2f3a5c', width: 14 } }); p.panel(0, 92, lang === 0 ? 900 : 860, 58, 'note', 1); p.text(0, 92, say(T.under, lang), 27, INK, { room: 820 }); p.button(0, -138, 480, 116, say(k.run ? T.resume : T.start, lang), () => { if (k.run) { ctx.goto('race'); return; } if (!k.begun) { k.begun = true; begin(ctx, raceOf(0, false)); return; } ctx.goto('desk'); }, 'main', 46); if (k.begun) p.button(-136, -262, 256, 84, say(T.desk, lang), () => ctx.goto('desk'), 'side', 28); p.button(k.begun ? 136 : 0, -262, 256, 84, say(T.how, lang), () => { sheet = how(ctx, close); }, 'side', 28); if (ctx.input.device !== 'touch') p.point(); part = p;
      },
      update(_ctx, dt) { age += dt; frame++; if (frame % 2 === 0) far(age); if (sheet) sheet.update(dt); else part?.update(dt); }, leave: shut,
    },
    desk: { controls: 'none', enter(ctx, data) { base(ctx); backdrop(ctx); ctx.audio.loop('wind', { volume: 0.14 }); const at = (data as { at?: number } | undefined)?.at ?? k.run?.hill ?? Math.min(9, k.open - 1); part = new Desk(ctx, k, at, { go: (hill, blind) => { if (!blind && k.run && k.run.kind === 'race' && k.run.hill === hill) { ctx.goto('race'); return; } begin(ctx, raceOf(hill, blind)); }, book: () => ctx.goto('book'), week: () => ctx.goto('week'), own: () => ctx.goto('own'), title: () => ctx.goto('title') }); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    plan: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); ctx.audio.loop('wind', { volume: 0.14 }); const r = k.run!; part = new Plan(ctx, k, r, () => { keep(ctx, k); ctx.platform.event('level_start', { level: r.hill, kind: r.kind }); ctx.goto('race'); }, () => { k.run = null; keep(ctx, k); ctx.goto('desk', { at: r.hill }); }); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    race: {
      controls: 'none',
      enter(ctx) { base(ctx); const r = k.run!; race = new Race(ctx, k, r, { pause: () => { if (!sheet) pause(ctx); }, keep: () => keep(ctx, k), done: () => { ctx.platform.event('level_end', { level: r.hill, time: Math.round(r.t), par: r.par }); ctx.goto('after', { r }); } }); },
      update(ctx, dt) { if (sheet) { sheet.update(dt); return; } if (ctx.input.pressed('pause') && race && !race.over) { pause(ctx); return; } race?.update(dt); }, leave: shut,
    },
    after: {
      controls: 'none',
      enter(ctx, data) { base(ctx); backdrop(ctx); const { r } = data as { r: Run }, s = settle(ctx, k, r), end = s.first && r.hill === 9 && !k.ended; if (end) { k.ended = true; keep(ctx, k); } const rest = (fn: () => void): void => { void ctx.platform.ads.break().then(fn); }; part = new After(ctx, k, r, s, { again: () => rest(() => { if (r.kind === 'race' || r.kind === 'blind') begin(ctx, raceOf(r.hill, r.kind === 'blind')); else begin(ctx, newRun(r.kind, r.hill, -1, r.flags, r.seed, { week: r.week })); }), desk: () => rest(() => ctx.goto(r.kind === 'own' ? 'own' : r.kind === 'week' ? 'week' : 'desk', { at: s.opened > 0 ? s.opened : r.hill })), end: end ? () => ctx.goto('end') : null }); }, update(_ctx, dt) { part?.update(dt); }, leave: shut,
    },
    book: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); part = new Book(ctx, k, () => ctx.goto('desk')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    week: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); part = new Weeks(ctx, k, (n) => begin(ctx, weekRun(n)), () => ctx.goto('desk')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    own: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); part = new Own(ctx, k, (flags, hill) => begin(ctx, newRun('own', hill, -1, flags, 5)), () => ctx.goto('desk')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    end: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); ctx.platform.event('game_over', { ended: 1 }); part = new End(ctx, k, () => ctx.goto('desk')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
  },
});
/** The hill behind the title, turning slowly. */
function far(t: number): void { if (!vista) return; const { px, view, st } = vista, high = view.world.c.id === 'ridge'; view.render(px.data, px.cols, px.rows, { x: high ? 300 : 20, y: high ? 20 : -20, a: (high ? 2.4 : -0.4) + Math.sin(t * 0.05) * 0.8, pitch: 0.02 }, st, t); px.paint(); }
