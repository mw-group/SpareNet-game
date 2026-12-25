// Hoop and Stick: the front door, sixteen streets, the smith and his hoops, and the long way.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { PICTURES, need } from './art';
import { PRICE, STREETS, pay, sign, type RingId, type ToolId } from './hoop';
import { C, LAYER, load, store, type Store } from './look';
import { Play, type End, type Mode } from './play';
import { Sheet, dress, sk, write } from './sheet';
import { RING, SMITH, STREET, T, TITLE, TOOL, langOf, say, type Words } from './words';

let sheet: Sheet | null = null, play: Play | null = null, s: Store, order = 0;
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const enter = (ctx: Ctx): void => { s = load(ctx); dress(ctx); play = null; sheet?.kill(); sheet = null; };
const pic = (ctx: Ctx, image: string, x: number, y: number, w: number, h: number, layer: number = LAYER.back): Actor => { need(ctx, [image]); return ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); };

// ───────── The front door ─────────
let spin: Actor | null = null;
function title(ctx: Ctx): void {
  enter(ctx); const l = langOf(ctx); pic(ctx, 'title', 0, 0, 760, 1200); pic(ctx, 'under', 74, -122, 90, 26, LAYER.back + 2); spin = pic(ctx, s.ring + '-3', 74, -52, 90, 150, LAYER.back + 3); pic(ctx, 'run-0', -50, -92, 138, 221, LAYER.back + 5); const st = pic(ctx, 'stick', 12, -88, 100, 22, LAYER.back + 4); st.angle = -24; if (s.clean.length) for (let i = 0; i < 16; i++) pic(ctx, s.clean.includes(i) ? 'clean' : 'clean-0', -225 + (i % 8) * 64.3, 118 - Math.floor(i / 8) * 46, 34, 39, LAYER.back + 6);
  const t = write(ctx, 0, 330, say(TITLE, l), l === 'en' ? 76 : 104, C.red, LAYER.hud, { font: 'title', outline: { color: C.pale, width: 14 } }); if (t.width > 500) t.scaleX = t.scaleY = 500 / t.width; const u = write(ctx, 0, 244, say(T.under, l), 24, C.ink, LAYER.hud + 1, { room: 460 }); sk.panel({ x: 0, y: 243, width: u.width * u.scaleX + 44, height: 48, style: 'bar', layer: LAYER.hud }); menu(ctx); ctx.audio.music('door', { volume: 0.35 });
}
function menu(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), first = !s.at && !s.best.length; p.button(0, -276, 340, 86, say(T.begin, l), () => ctx.goto('play', { kind: 'street', n: Math.min(15, s.at) }), 'main', 34); if (first) { p.button(0, -366, 240, 62, say(T.help, l), () => help(ctx, () => menu(ctx)), 'side'); return; }
  p.button(-132, -366, 240, 62, say(T.streets, l), () => ctx.goto('map'), 'side'); p.button(132, -366, 240, 62, say(T.smithy, l), () => smith(ctx, () => menu(ctx)), 'side'); p.button(-132, -436, 240, 56, say(T.help, l), () => help(ctx, () => menu(ctx)), 'quiet', 22); if (s.at >= 16) p.button(132, -436, 240, 56, say(T.long, l), () => longer(ctx), 'side', 22);
}
function help(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), d = ctx.input.device; p.shade(); p.panel(0, 0, 500, 760); p.text(0, 334, say(T.help, l), 34, C.red, { font: 'title' }); [[-150, -20, 'chalk-l'], [150, 20, 'chalk-r']].forEach(([x, a, c]) => { const h = p.image(x as number, 226, 'bucket-2', 84, 140); h.angle = a as number; const q = p.image(x as number, 124, c as string, 66, 66); q.alpha = 1; }); p.image(0, 214, 'run-1', 100, 160);
  for (const x of [-150, 150]) { p.panel(x, 124, 90, 76, 'strip', 1); } p.text(0, -20, say(T.how, l), 23, C.ink, { width: 440 }); p.text(0, -172, say(d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys, l), 22, C.red, { width: 440 });
  const flip = (k: 'steady' | 'turned'): void => { s[k] = !s[k]; store(ctx, s); help(ctx, close); }; p.button(-122, -240, 226, 56, `${say(T.steady, l)}: ${say(s.steady ? T.on : T.off, l)}`, () => flip('steady'), s.steady ? 'picked' : 'quiet', 21); p.button(122, -240, 226, 56, `${say(T.turn, l)}: ${say(s.turned ? T.on : T.off, l)}`, () => flip('turned'), s.turned ? 'picked' : 'quiet', 21); p.button(0, -322, 260, 68, say(T.close, l), close, 'main'); p.back = close;
}
/** The smith: two things for the stick, two more hoops, and which hoop to take. */
function smith(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), again = (): void => smith(ctx, close); p.shade(); p.panel(0, 0, 520, 880); p.image(-178, 346, 'who-3', 104, 189); p.panel(56, 356, 344, 92, 'row'); p.text(56, 356, say(SMITH[(s.at + s.own.length) % 3], l), 21, C.ink, { width: 316 }); p.image(-16, 280, 'copper', 36); p.text(10, 280, String(s.coins), 28, C.ink, { font: 'num', align: 'left' });
  const row = (y: number, image: string, name: Words, what: Words, act: () => void): void => { p.panel(0, y, 480, 112, 'row'); p.image(-184, y, image, 84); p.text(-124, y + 28, say(name, l), 24, C.red, { align: 'left', room: 200 }); p.text(-124, y - 16, say(what, l), 20, C.ink, { align: 'left', width: 204 }).x = -22; act(); };
  const buy = (y: number, id: ToolId): void => { const need_ = PRICE[id] - s.coins; if (need_ > 0) p.text(160, y, say(T.more, l, need_), 21, C.soft, { room: 130 }); else p.button(160, y, 136, 58, `${say(T.buy, l)} ${PRICE[id]}`, () => { s.coins -= PRICE[id]; s.own.push(id); if (id === 'bike' || id === 'cart') s.ring = id; store(ctx, s); ctx.audio.play('anvil', { volume: 0.6 }); ctx.platform.event('buy', { what: id }); again(); }, 'main', 21); };
  (['hook', 'soft'] as const).forEach((id, i) => row(200 - i * 122, 't-' + id, TOOL[id].name, TOOL[id].what, () => { if (s.own.includes(id)) p.text(160, 200 - i * 122, say(T.have, l), 22, C.green); else buy(200 - i * 122, id); }));
  (['bucket', 'bike', 'cart'] as RingId[]).forEach((id, i) => { const y = -44 - i * 122; row(y, 'ring-' + id, RING[id].name, RING[id].what, () => { if (id !== 'bucket' && !s.own.includes(id)) buy(y, id); else if (s.ring === id) p.text(160, y, say(T.used, l), 21, C.green, { room: 130 }); else p.button(160, y, 136, 58, say(T.use, l), () => { s.ring = id; store(ctx, s); ctx.audio.play('joint', { volume: 0.6 }); again(); }, 'side', 20); }); }); p.button(0, -392, 260, 66, say(T.close, l), close, 'main'); p.back = close;
}
function longer(ctx: Ctx): void { const p = open(ctx), l = langOf(ctx), back = (): void => menu(ctx); p.shade(); p.panel(0, 0, 480, 520); p.text(0, 214, say(T.long, l), 34, C.red, { font: 'title' }); p.text(0, 140, say(T.longWhat, l), 23, C.ink, { width: 420 }); if (s.flag) { p.image(-190, 66, 'flag', 38, 70); p.text(20, 66, say(T.best, l, s.flag > 16 ? say(STREET[15].name, l) : say(STREET[s.flag - 1].name, l)), 22, C.ink, { room: 360 }); } if (s.skies) { p.text(0, 6, say(T.time, l), 20, C.soft); say(T.skies, l).split('|').forEach((t, i) => p.button(-148 + i * 148, -46, 138, 56, t, () => { s.sky = i; store(ctx, s); longer(ctx); }, s.sky === i ? 'picked' : 'quiet', 21)); } p.button(0, -134, 300, 76, say(T.begin, l), () => ctx.goto('play', { kind: 'long' }), 'main', 30); p.first(); p.button(0, -212, 200, 52, say(T.close, l), back, 'quiet', 21); p.back = back; }

function map(ctx: Ctx): void {
  enter(ctx); ctx.platform.mayLeave(true); const l = langOf(ctx), p = open(ctx); pic(ctx, 'title', 0, 0, 760, 1200); ctx.audio.music('door', { volume: 0.35 }); p.panel(0, -36, 528, 868); p.key(-228, 432, 70, 70, () => ctx.goto('title'), p.image(-228, 432, 'b-back', 66)); p.back = () => ctx.goto('title'); p.text(0, 434, say(T.streets, l), 34, C.red, { font: 'title', outline: { color: C.pale, width: 10 }, room: 280 }); p.panel(196, 434, 130, 50, 'bar'); p.image(156, 434, 'copper', 34); p.text(182, 435, String(s.coins), 25, C.ink, { font: 'num', align: 'left' });
  STREETS.forEach((w, n) => { const x = n % 2 ? 128 : -128, y = 336 - Math.floor(n / 2) * 97, can = n <= s.at, a = p.panel(x, y, 246, 88, n === s.at ? 'main' : can ? 'row' : 'quiet'), c = n === s.at ? C.pale : C.ink; if (!can) a.alpha = 0.7; p.text(x - 112, y + 16, String(n + 1), 26, n === s.at ? C.pale : can ? C.red : C.soft, { font: 'num', align: 'left' }); p.text(x - 76, y + 17, say(STREET[n].name, l), 22, can ? c : C.soft, { align: 'left', room: 184 }); if (can) { p.text(x - 112, y - 21, s.best[n] ? s.best[n].toFixed(1) : '–', 21, c, { font: 'num', align: 'left' }); p.text(x - 34, y - 21, say(T.sign, l, sign(w).toFixed(1)), 19, n === s.at ? C.pale : C.soft, { align: 'left', room: 100 }); if (s.best[n] && s.best[n] <= sign(w)) p.image(x + 74, y - 18, 'dot', 22); p.image(x + 102, y - 16, s.clean.includes(n) ? 'clean' : 'clean-0', 34, 39); p.key(x, y, 246, 88, () => ctx.goto('play', { kind: 'street', n }), a); if (n === s.at) p.first(); } });
  p.button(0, -434, 260, 56, say(T.smithy, l), () => smith(ctx, () => ctx.goto('map')), 'side', 23);
}

// ───────── Out on the street ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
function pause(ctx: Ctx): void {
  if (sheet) return; const p = open(ctx), l = langOf(ctx), m = play!.mode; ctx.platform.mayLeave(true); p.shade(0.5); p.panel(0, 0, 420, 560); p.text(0, 224, say(T.paused, l), 34, C.red, { font: 'title' }); p.button(0, 134, 330, 80, say(T.resume, l), () => shut(ctx), 'main', 29); p.button(0, 44, 330, 64, say(T.help, l), () => help(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }), 'side'); p.button(0, -36, 330, 64, say(T.redo, l), () => ctx.goto('play', m), 'side'); p.button(0, -116, 330, 64, say(T.list, l), () => ctx.goto('map'), 'side'); p.button(0, -196, 330, 56, say(T.title, l), () => ctx.goto('title'), 'quiet', 22); p.back = () => shut(ctx);
}
function result(ctx: Ctx, e: End): void {
  const m = play!.mode, l = langOf(ctx); ctx.platform.mayLeave(true); const p = open(ctx); p.shade(0.45); order++; if (m.kind === 'long') { long(ctx, p, e); return; } const n = m.n, c = pay(n, e.ok, e.quick), w = STREETS[n]; let clean = false; s.coins += c; if (e.ok) { s.best[n] = s.best[n] ? Math.min(s.best[n], e.time) : e.time; if (n === s.at) s.at++; if (!e.falls && !s.clean.includes(n)) { s.clean.push(n); clean = true; } if (s.at >= 16) s.skies = true; } store(ctx, s); ctx.platform.event(e.ok ? 'level_pass' : 'level_fail', { street: n + 1, falls: e.falls, time: Math.round(e.time) });
  p.panel(0, 0, 510, 730); p.text(0, 318, say(e.ok ? T.got : T.lost, l), 40, C.red, { font: 'title', room: 460 }); const who = ['who-0', 'who-1', 'who-0', 'who-5', 'who-1', 'who-1', 'who-4', 'who-0', 'who-1', 'who-3', 'who-1', 'who-5', 'who-0', 'who-4', 'who-3', 'who-2'][n];
  if (e.ok) { p.image(-190, 226, 'hello', 84, 134); p.panel(46, 236, 330, 76, 'row'); p.text(46, 236, say(STREET[n].msg, l), 21, C.ink, { width: 300 }); p.image(182, 96, who, 88, 160); p.panel(-46, 98, 340, 100, 'picked'); p.text(-46, 98, say(STREET[n].end, l), 22, C.pale, { width: 304 }); } else { p.image(0, 160, 'sit', 150, 240); }
  p.text(-130, 4, e.time.toFixed(1), 40, e.quick ? C.green : C.ink, { font: 'num' }); p.text(-130, -34, e.quick ? say(T.quick, l) : say(T.sign, l, sign(w).toFixed(1)), 20, e.quick ? C.green : C.soft, { room: 200 }); p.text(20, 0, e.falls ? say(T.falls, l, e.falls) : '0', 24, C.ink, { room: 130 }); if (!e.falls) p.image(20, 0, 'clean', 44, 50); p.image(130, 2, 'copper', 40); p.text(156, 3, `+${c}`, 28, C.ink, { font: 'num', align: 'left' }); if (!e.ok) p.text(156, -34, say(T.half, l), 20, C.soft); if (clean) p.text(0, -78, say(T.once, l), 21, C.red, { width: 440 });
  const next = e.ok && n < 15, go = next ? (): void => { void ctx.platform.ads.break().then(() => ctx.goto('play', { kind: 'street', n: n + 1 })); } : e.ok ? (): void => ctx.goto('map') : (): void => ctx.goto('play', m); p.button(0, -152, 380, 80, say(next ? T.next : e.ok ? T.list : T.again, l), go, 'main', 31); p.first(); p.button(-118, -236, 226, 60, say(e.ok ? T.redo : T.list, l), e.ok ? (): void => ctx.goto('play', m) : (): void => ctx.goto('map'), 'side', 22); p.button(118, -236, 226, 60, say(T.smithy, l), () => smith(ctx, () => ctx.goto('map')), 'side', 22); p.button(0, -308, 220, 50, say(T.title, l), () => ctx.goto('title'), 'quiet', 20); p.back = () => ctx.goto('map'); ctx.audio.play(e.ok ? 'won' : 'lost', { volume: 0.55 });
}
function long(ctx: Ctx, p: Sheet, e: End): void {
  const l = langOf(ctx), far = e.reached > s.flag; if (far) s.flag = e.reached; store(ctx, s); ctx.platform.event('long_way', { reached: e.reached, time: Math.round(e.time) }); p.panel(0, 0, 500, 620); p.text(0, 256, say(T.long, l), 38, C.red, { font: 'title' }); p.image(0, 118, e.ok ? 'tower' : 'flag', e.ok ? 92 : 100, e.ok ? 218 : 186); p.text(0, -24, e.ok ? say(T.all, l) : far ? say(T.flag, l, say(STREET[e.reached - 1].name, l)) : say(T.best, l, say(STREET[Math.min(15, s.flag - 1)].name, l)), 24, C.ink, { width: 430 }); p.text(0, -82, `${Math.floor(e.time / 60)}:${String(Math.floor(e.time % 60)).padStart(2, '0')}`, 30, C.green, { font: 'num' }); p.button(0, -158, 330, 76, say(T.again, l), () => ctx.goto('play', { kind: 'long' }), 'main', 29); p.first(); p.button(0, -242, 260, 56, say(T.title, l), () => ctx.goto('title'), 'side', 22); p.back = () => ctx.goto('title'); ctx.audio.play(e.ok ? 'won' : 'lost', { volume: 0.55 });
}

const SFX = ['tap', 'roll', 'hum', 'joint', 'fall', 'up', 'settle', 'anvil', 'won', 'lost'];
export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait', fill: true },
  assets: { images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), music: { door: 'sfx/door.wav' }, fonts: { num: 'fonts/title.ttf', title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } } },
  actions: { move: { kind: 'stick', label: 'Hook', keys: 'both' }, ok: { kind: 'button', label: 'OK', keys: ['Enter', 'Space', 'NumpadEnter'] }, undo: { kind: 'button', label: 'Back', keys: ['Backspace', 'KeyZ'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(ctx, dt) { sheet?.update(dt); if (spin) spin.angle = Math.sin(ctx.time.now * 1.6) * 7; } },
    map: { controls: 'none', enter(ctx) { map(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: { controls: 'none', enter(ctx, data) { enter(ctx); const m = (data ?? { kind: 'street', n: Math.min(15, s.at) }) as Mode; ctx.platform.event('level_start', { kind: m.kind, street: m.kind === 'street' ? m.n + 1 : 0 }); play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (e) => result(ctx, e) }); ctx.audio.music(null, { fade: 1 }); ctx.audio.play('up', { volume: 0.4 }); }, update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); } },
  },
});
