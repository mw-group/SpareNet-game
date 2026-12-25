// Two Paces Short: houses do not lie. If the number is wrong, somebody is standing in it.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PICTURES, pic } from './art';
import { Game, newStay } from './game';
import { INK, PAL } from './look';
import { After, Box, Desk, Draw, End, Out, Shop, WEEK_KIT, Weeks, backdrop, ownPlan, weekPlan, type Won } from './pages';
import { HOUSES, pay, seeded } from './rules';
import { keep, open, type Save, type Stay } from './save';
import { RoomView } from './scene';
import { SOUNDS } from './sounds';
import { Page, dress, langOf, say, type Line } from './ui';
import { BARE } from './rules';
import { T } from './words';

interface Part { update(dt: number): void; kill(): void }
let part: Part | null = null, sheet: Page | null = null, game: Game | null = null, view: RoomView | null = null, k: Save;
const shut = (): void => { sheet?.kill(); sheet = null; part?.kill(); part = null; game?.kill(); game = null; view?.kill(); view = null; };
const base = (ctx: Ctx): void => { dress(ctx); k = open(ctx); };
const close = (): void => { sheet?.kill(); sheet = null; };

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.55); p.panel(0, 0, 1180, 690); p.text(0, 300, say(T.how, lang), 42, PAL.title, { font: 'title' }); let y = 254;
  ([[T.h1, 'icon.walk'], [T.h2, 'icon.pencil'], [T.h3, 'icon.candle'], [T.h4, 'icon.board'], [T.h5, 'icon.sun']] as [Line, string][]).forEach(([l, im]) => { const a = p.text(56, 0, say(l, lang), 26, INK, { align: 'left', wrap: 970 }), h = Math.max(76, a.height + 10); a.y = y - h / 2; p.image(-520, a.y, pic(ctx, im), 1); y -= h + 6; });
  p.text(0, -222, say(d === 'touch' ? T.kT : d === 'pad' ? T.kP : T.kK, lang), 25, PAL.soft, { wrap: 1080 }); p.button(0, -296, 300, 74, say(T.back, lang), back, 'main', 32); p.back = back; if (d !== 'touch') p.point(); return p;
}
function pause(ctx: Ctx, at = 0): void {
  const lang = langOf(ctx), p = new Page(ctx, 200), go = (): void => { close(); ctx.platform.mayLeave(false); }; sheet = p; ctx.platform.mayLeave(true); p.shade(0.8); p.panel(0, 0, 800, 610); p.text(0, 244, say(T.paused, lang), 34, PAL.title, { font: 'title', room: 740 }); p.button(0, 154, 560, 88, say(T.resume, lang), go, 'main', 36); p.button(0, 56, 560, 76, say(T.how, lang), () => { close(); sheet = how(ctx, () => { close(); pause(ctx, 1); }); }, 'side', 28);
  ([['dots', T.dots], ['marks', T.marks]] as ['dots' | 'marks', Line][]).forEach(([key, l], i) => p.button(0, -36 - i * 86, 700, 76, `${say(l, lang)}　${say(k[key] ? T.on : T.off, lang)}`, () => { k[key] = !k[key]; keep(ctx, k); close(); pause(ctx, 2 + i); }, k[key] ? 'on' : 'side', 26)); p.button(0, -222, 560, 76, say(T.quit, lang), () => { keep(ctx, k); ctx.goto('desk'); }, 'side', 28); p.first(at); p.back = go; if (ctx.input.device !== 'touch') p.point();
}
const rand = (ctx: Ctx) => (): number => ctx.random.next();
/** Goes into a house; one that was begun goes on where it was. */
function enter(ctx: Ctx, kind: Stay['kind'], n: number): void {
  if (!(k.stay && k.stay.kind === kind && k.stay.n === n && kind !== 'own')) { if (kind === 'house') k.stay = newStay(kind, n, HOUSES[n], k.kit, rand(ctx), n === 0 && !k.best[0] ? { at: [1], sp: [2] } : {}); else if (kind === 'week') k.stay = newStay(kind, n, weekPlan(n), WEEK_KIT, seeded(n + 77)); else k.stay = newStay(kind, 0, ownPlan(k.own), BARE, rand(ctx), { at: [...k.own.at] }); keep(ctx, k); }
  ctx.platform.event('level_start', { level: n, kind }); ctx.goto('house');
}
function settle(ctx: Ctx): Won {
  const stay = k.stay!, days = stay.before + stay.day, early = Math.max(0, stay.plan.days - stay.day); let wage = 0, first = false; if (stay.kind === 'house') { const n = stay.n; first = n >= k.done; if (first) { wage = pay(n, stay.plan, stay.day); k.money += wage; k.done = n + 1; } if (!k.best[n] || days < k.best[n]!) k.best[n] = days; } else if (stay.kind === 'week' && (!k.weeks[stay.n] || days < k.weeks[stay.n])) k.weeks[stay.n] = days; k.stay = null; keep(ctx, k); ctx.platform.event('level_end', { level: stay.n, days, kind: stay.kind }); return { stay, days, wage, early: first ? early : 0, first };
}

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text.ttf' } } },
  // In this order a gamepad has the buttons on A, X, B; the keys 1 to 9 write numbers.
  actions: { move: { kind: 'stick', label: 'Walk', keys: 'wasd' }, look: { kind: 'stick', label: 'Choose', keys: 'arrows' }, ok: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, go: { kind: 'button', label: 'Walk', keys: ['Space'] }, ...Object.fromEntries([1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => ['n' + n, { kind: 'button' as const, label: String(n), keys: [`Digit${n}`, `Numpad${n}`] }])) },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        base(ctx); ctx.audio.loop('house', { volume: 0.4 }); const lang = langOf(ctx); view = new RoomView(ctx, { wide: 5, plan: 7, kind: 'parlour', paper: 0, floor: 0, boards: [false, false], light: 0.6 }); view.stand(true); view.cam -= 60; const p = new Page(ctx, 60).awake(); p.text(-40, 206, say(T.title, lang), lang === 0 ? 104 : 116, PAL.cream, { font: 'title', room: 1160, outline: { color: '#1a120c', width: 12 } }); p.panel(-40, 96, lang === 0 ? 1080 : 900, 60, 'note', 1); p.text(-40, 96, say(T.under, lang), 26, INK, { room: lang === 0 ? 1040 : 860 });
        const stay = k.stay; p.button(-40, -150, 480, 112, say(stay ? T.resume : T.start, lang), () => { if (stay) { ctx.goto('house'); return; } if (!k.begun) { k.begun = true; enter(ctx, 'house', 0); return; } ctx.goto('desk'); }, 'main', 42); if (k.begun) p.button(-180, -272, 264, 82, say(T.desk, lang), () => ctx.goto('desk'), 'side', 28); p.button(k.begun ? 100 : -40, -272, 264, 82, say(T.how, lang), () => { sheet = how(ctx, close); }, 'side', 28); if (ctx.input.device !== 'touch') p.point(); part = p;
      },
      update(_ctx, dt) { view?.update(dt); if (sheet) sheet.update(dt); else part?.update(dt); }, leave: shut,
    },
    desk: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); ctx.audio.loop('house', { volume: 0.25 }); part = new Desk(ctx, k, { go: (n) => enter(ctx, 'house', n), page: (n) => ctx.goto(n), title: () => ctx.goto('title') }); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    house: {
      controls: 'none',
      enter(ctx) { base(ctx); ctx.audio.loop('house', { volume: 0.4 }); const st = k.stay!; game = new Game(ctx, k, st, { pause: () => { if (!sheet) pause(ctx); }, keep: () => keep(ctx, k), won: () => ctx.goto('after', settle(ctx)), out: () => { const fare = st.kind === 'house' && st.n >= k.done ? 8 : 0; k.money += fare; const n = newStay(st.kind, st.n, st.plan, st.kind === 'house' ? k.kit : st.kit, rand(ctx), { tries: st.tries + 1, before: st.before + st.day, ...(st.kind === 'own' ? { at: [...k.own.at] } : {}) }, st.at); k.stay = n; keep(ctx, k); ctx.platform.event('game_over', { level: st.n }); ctx.goto('out', { fare }); } }); },
      update(ctx, dt) { if (sheet) { sheet.update(dt); return; } game?.update(dt); }, leave: shut,
    },
    after: { controls: 'none', enter(ctx, data) { base(ctx); backdrop(ctx); const w = data as Won, end = w.stay.kind === 'house' && w.stay.n === 11 && !k.ended; ctx.audio.play('item', { volume: 0.5 }); if (end) { k.ended = true; keep(ctx, k); } part = new After(ctx, k, w, () => { void ctx.platform.ads.break().then(() => ctx.goto(end ? 'end' : w.stay.kind === 'week' ? 'week' : w.stay.kind === 'own' ? 'own' : 'desk')); }); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    out: { controls: 'none', enter(ctx, data) { base(ctx); backdrop(ctx); part = new Out(ctx, (data as { fare: number }).fare, () => ctx.goto('house'), () => ctx.goto('desk')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    shop: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); part = new Shop(ctx, k, () => ctx.goto('desk')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    box: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); part = new Box(ctx, k, () => ctx.goto('desk')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    week: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); part = new Weeks(ctx, k, (n) => enter(ctx, 'week', n), () => ctx.goto('desk')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    own: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); part = new Draw(ctx, k, () => enter(ctx, 'own', 0), () => ctx.goto('desk')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    end: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); ctx.platform.event('game_over', { ended: 1 }); part = new End(ctx, k, () => ctx.goto('desk')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
  },
});
