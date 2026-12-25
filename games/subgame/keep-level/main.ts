// Keep Level: the start page, sixteen matches, the tapes before each, the twelve flags after it, one glance a day.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { PICTURES, need } from './art';
import { MATCHES, feet, rounds, type Kind } from './flag';
import { C, LAYER, load, store, type Side, type Store } from './look';
import { Play, type Call, type Mode } from './play';
import { Sheet, dress, write } from './sheet';
import { CUP, KIND, LOST, MATCH, T, TITLE, langOf, say } from './words';

let sheet: Sheet | null = null, play: Play | null = null, s: Store, seen: Kind[] = [], lost = 0;
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const enter = (ctx: Ctx): void => { s = load(ctx); dress(ctx); play = null; sheet?.kill(); sheet = null; };
const pic = (ctx: Ctx, image: string, x: number, y: number, w: number, h: number, layer: number = LAYER.sky): Actor => { need(ctx, [image]); return ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); };
const mine = (): Side => s.sides[s.side];
/** Which of the eight competitions a match belongs to: its badge comes with its last match. */
const cup = (n: number): number => (n < 12 ? n >> 1 : n < 14 ? 6 : 7), lastOf = (n: number): boolean => n === 15 || cup(n + 1) !== cup(n);
const today = (): string => { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
const edge = (ctx: Ctx): { l: number; r: number } => { const { full, safe } = ctx.screen; return { l: Math.max(-585, -full.width / 2 + safe.left), r: Math.min(585, full.width / 2 - safe.right) }; };

// ───────── The start page ─────────
function title(ctx: Ctx): void {
  enter(ctx); const l = langOf(ctx), x = Math.max(edge(ctx).l + 240, -254); pic(ctx, 'title', 0, 0, 1280, 620); const t = write(ctx, x, 164, say(TITLE, l), l === 'zh' ? 86 : 74, C.ink, LAYER.hud, { font: 'title' }); t.scaleX = l === 'zh' ? 0.92 : 0.8; t.scaleY = 1.12; if (t.width * t.scaleX > 460) t.scaleX = 460 / t.width; write(ctx, x, 96, say(T.under, l), 23, C.ink, LAYER.hud, { room: 440 }); menu(ctx, x); ctx.audio.loop('crowd', { volume: 0.14 });
}
function menu(ctx: Ctx, x: number): void {
  const p = open(ctx), l = langOf(ctx), at = mine().at, first = !at && !mine().best.length && !s.ended, again = (): void => menu(ctx, x); p.button(x, 20, 330, 84, say(T.begin, l), () => (first ? ctx.goto('play', { kind: 'match', n: 0, seen: [] }) : ctx.goto('brief', { n: Math.min(15, at) })), 'main', 34);
  if (first) { p.button(x, -72, 240, 60, say(T.help, l), () => help(ctx, again), 'side'); return; } p.button(x - 86, -72, 160, 60, say(T.list, l), () => ctx.goto('list'), 'side'); p.button(x + 86, -72, 160, 60, say(T.help, l), () => help(ctx, again), 'side');
  if (s.ended) { p.button(x - 86, -148, 160, 60, say(T.glance, l), () => glance(ctx, again), 'side'); p.button(x + 86, -148, 160, 60, say(s.side ? T.sideOn : T.sideOff, l), () => { s.side = s.side ? 0 : 1; store(ctx, s); again(); }, s.side ? 'picked' : 'side', 22); p.panel(x, -210, 420, 38, 'row'); p.text(x, -210, say(T.sideWhat, l), 19, C.ink, { room: 400 }); }
}
function help(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), d = ctx.input.device; p.shade(); p.panel(0, 0, 840, 500); p.text(0, 212, say(T.help, l), 34, C.red, { font: 'title' }); p.panel(-262, 70, 220, 190, 'green'); need(ctx, ['r-day-run0', 'w-day-jog0', 'mark']); p.image(-330, 66, 'w-day-jog0', 176, 124); p.image(-236, 48, 'r-day-run0', 176, 124); p.panel(-330, 70, 4, 186, 'measure', 3); p.image(-330, 142, 'mark', 32, 29, 4);
  p.text(130, 70, say(T.how, l), 21, C.ink, { width: 520 }); p.text(0, -106, say(d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys, l), 21, C.red, { width: 760 }); p.button(0, -196, 240, 66, say(T.close, l), close, 'main'); p.back = close;
}
function glance(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), done = s.day === today(); p.shade(); p.panel(0, 0, 560, 380); p.text(0, 140, say(T.glance, l), 38, C.red, { font: 'title' }); p.text(0, 66, done ? `${say(T.glanceEnd, l, s.score)} · ${say(T.tomorrow, l)}` : say(T.glanceWhat, l), 23, C.ink, { width: 480 }); if (s.top) p.text(0, 4, say(T.best, l, `${s.top}/10`), 22, C.soft); if (!done) { p.button(0, -64, 300, 76, say(T.begin, l), () => ctx.goto('play', { kind: 'glance' }), 'main', 30); p.first(); } p.button(0, -144, 200, 54, say(T.close, l), close, 'side', 22); p.back = close;
}

// ───────── The season ─────────
function season(ctx: Ctx): void {
  enter(ctx); ctx.platform.mayLeave(true); const p = open(ctx), l = langOf(ctx), m = mine(); pic(ctx, 'title', 0, 0, 1280, 620); p.panel(0, 0, 950, 520, 'paper', -1); p.key(-430, 222, 60, 60, () => ctx.goto('title'), p.image(-430, 222, 'b-back', 60)); p.back = () => ctx.goto('title'); p.text(-120, 224, say(T.list, l), 34, C.red, { font: 'title' }); if (s.ended) p.button(80, 222, 180, 46, say(s.side ? T.sideOn : T.sideOff, l), () => { s.side = s.side ? 0 : 1; store(ctx, s); ctx.goto('list'); }, s.side ? 'picked' : 'quiet', 21); p.image(298, 222, 'tape', 60, 39); p.text(340, 222, say(T.tapes, l, s.tapes), 22, C.ink, { align: 'left', room: 110 });
  MATCHES.forEach((w, n) => { const x = -345 + (n % 4) * 230, y = 144 - Math.floor(n / 4) * 84, can = n <= m.at, now = n === m.at, a = p.panel(x, y, 220, 74, now ? 'main' : can ? 'row' : 'quiet'), c = now ? C.white : C.ink; if (!can) a.alpha = 0.6; p.text(x - 98, y + 14, say(MATCH[n].name, l), 21, can ? c : C.soft, { align: 'left', room: 166 }); if (can) { p.text(x - 98, y - 17, m.best[n] === undefined ? `– / ${w.need}` : `${m.best[n]} / 12`, 21, c, { align: 'left', font: 'title' }); p.image(x + 88, y - 4, m.straight.includes(n) ? 'straight' : 'straight-0', 34, 41); p.key(x, y, 220, 74, () => ctx.goto('brief', { n }), a); if (now) p.first(); } });
  for (let i = 0; i < 8; i++) { const got = m.at > [1, 3, 5, 7, 9, 11, 13, 15][i], x = -402 + i * 115; p.image(x, -196, got ? 'badge-' + i : 'badge-none', 54); p.text(x, -238, say(CUP[i], l), 19, got ? C.ink : C.soft, { room: 106 }); }
}
/** Before the match: what they play, and the tapes. */
function brief(ctx: Ctx, n: number): void {
  const p = open(ctx), l = langOf(ctx), w = MATCHES[n], m = MATCH[n]; p.panel(0, 0, 900, 510, 'paper', -1); p.key(-405, 214, 60, 60, () => ctx.goto('list'), p.image(-405, 214, 'b-back', 60)); p.back = () => ctx.goto('list'); p.text(0, 216, say(m.name, l), 34, C.red, { font: 'title', room: 560 }); p.text(0, 172, `${say(m.news, l)}   ${say(T.need, l, w.need)}`, 21, C.ink, { room: 820 }); p.text(-400, 128, say(T.today, l), 22, C.soft, { align: 'left', room: 300 }); p.image(270, 128, 'tape', 56, 36); p.text(308, 128, say(T.tapes, l, s.tapes), 22, C.ink, { align: 'left', room: 110 });
  w.kinds.forEach(([k, c], i) => { const y = 66 - i * 84, got = seen.includes(k); p.panel(0, y, 820, 76, 'row'); p.image(-348, y, 'k-' + k, 90, 60); p.text(-282, y + (got ? 14 : 0), say(KIND[k].name, l), 26, C.ink, { align: 'left', room: 260 }); if (got) p.text(-282, y - 18, say(KIND[k].tell, l), 20, C.red, { align: 'left', room: 420 }); p.text(180, y, `× ${c}`, 30, C.ink, { font: 'title' }); if (got) p.text(312, y, say(T.seen, l), 23, C.green); else if (s.tapes > 0 && seen.length < 3) p.button(312, y, 150, 56, say(T.watch, l), () => { s.tapes--; store(ctx, s); seen.push(k); ctx.platform.event('tape', { match: n + 1, kind: k }); ctx.goto('play', { kind: 'tape', n, of: k, seen: [...seen] }); }, 'side', 23); });
  if (n > 0) p.text(-190, -204, say(T.tapeWhat, l), 19, C.soft, { width: 430 }); p.button(250, -206, 300, 74, say(T.go, l), () => ctx.goto('play', { kind: 'match', n, seen: [...seen] }), 'main', 31); p.first();
}

// ───────── On the line ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
function pause(ctx: Ctx): void {
  if (sheet) return; const p = open(ctx), l = langOf(ctx), m = play!.mode; ctx.platform.mayLeave(true); p.shade(0.55); p.panel(0, 0, 440, 480); p.text(0, 192, say(T.paused, l), 34, C.red, { font: 'title' }); p.button(0, 116, 330, 72, say(T.resume, l), () => shut(ctx), 'main', 28); p.button(0, 34, 330, 58, say(T.help, l), () => help(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }), 'side'); if (m.kind === 'match') { p.button(0, -38, 330, 58, say(T.restart, l), () => ctx.goto('play', m), 'side'); p.button(0, -110, 330, 58, say(T.list, l), () => ctx.goto('list'), 'side'); } p.button(0, -186, 330, 52, say(T.title, l), () => ctx.goto('title'), 'quiet', 22); p.back = () => shut(ctx);
}
function ended(ctx: Ctx, calls: Call[]): void {
  const m = play!.mode; if (m.kind === 'tape') { ctx.goto('brief', { n: m.n, keep: true }); return; } const ok = calls.filter((c) => c.ok).length;
  if (m.kind === 'glance') { s.day = today(); s.score = ok; s.top = Math.max(s.top, ok); store(ctx, s); ctx.platform.event('glance', { right: ok }); result(ctx, calls, true, false, false, false); return; }
  const g = mine(), w = MATCHES[m.n], pass = ok >= w.need, news = pass && m.n === g.at, straight = ok === 12 && !g.straight.includes(m.n), fin = news && m.n === 15 && !s.ended; g.best[m.n] = Math.max(g.best[m.n] ?? 0, ok); if (news) g.at++; if (straight) g.straight.push(m.n); s.tapes += 2; if (fin) s.ended = true; store(ctx, s); seen = []; lost++; ctx.platform.event(pass ? 'level_pass' : 'level_fail', { match: m.n + 1, right: ok, tapes: m.seen.length, feet: calls.filter((c) => !c.ok && feet(c.a, c.me)).length, side: s.side }); result(ctx, calls, pass, news && lastOf(m.n), straight, fin); ctx.audio.play(pass ? 'won' : 'lost', { volume: 0.5 });
}
/** Twelve small flags in a row; the fallen ones can be seen again. */
function result(ctx: Ctx, calls: Call[], pass: boolean, badge: boolean, straight: boolean, fin: boolean): void {
  const p = open(ctx), l = langOf(ctx), m = play!.mode, ok = calls.filter((c) => c.ok).length, bad = calls.filter((c) => !c.ok); ctx.platform.mayLeave(true); p.shade(0.5); p.panel(0, 0, 860, 510); p.text(0, 212, m.kind === 'glance' ? say(T.glanceEnd, l, ok) : `${say(pass ? T.pass : T.fail, l)}`, 36, C.red, { font: 'title', room: 780 });
  const step = 790 / calls.length; calls.forEach((c, i) => { const x = -395 + step * (i + 0.5), a = p.panel(x, 138, step - 8, 70, c.ok ? 'quiet' : 'row'); p.image(x, 138, c.ok ? 'yes' : 'no', 40, c.ok ? 48 : 34); if (!c.ok) p.key(x, 138, step - 8, 70, () => { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); play!.review(c, () => result(ctx, calls, pass, badge, straight, fin)); }, a); }); if (bad.length) p.text(0, 88, say(T.look, l), 20, C.soft, { room: 760 });
  if (m.kind === 'glance') { p.text(0, 10, say(T.tomorrow, l), 25, C.ink); p.button(0, -120, 300, 76, say(T.done, l), () => ctx.goto('title'), 'main', 30); p.first(); p.back = () => ctx.goto('title'); return; }
  const n = m.n, f = bad.filter((c) => feet(c.a, c.me)).length, who = pass ? MATCH[n].who : 'coach', line = pass ? MATCH[n].end : LOST[lost % LOST.length], many = new Map<Kind, number>(); for (const c of bad) many.set(c.a.kind, (many.get(c.a.kind) ?? 0) + 1); const most = [...many].sort((a, b) => b[1] - a[1])[0]; p.image(-346, -6, who, 112, 127); p.panel(-90, 20, 380, 84, 'picked'); p.text(-90, 20, say(line, l), 21, C.white, { width: 346 });
  p.text(142, 42, `${ok}/12`, 44, pass ? C.green : C.red, { font: 'title', align: 'left' }); p.text(272, 46, say(T.need, l, MATCHES[n].need), 19, C.soft, { align: 'left', room: 140 }); p.image(292, 8, 'tape', 44, 29); p.text(322, 8, say(T.two, l), 20, C.ink, { align: 'left', room: 96 }); let y = -50; const note = (t: string, c: string = C.ink): void => { p.text(60, y, t, 21, c, { room: 660 }); y -= 30; };
  if (straight) note(say(T.all, l), C.red); if (badge) { p.image(-242, -72, 'badge-' + cup(n), 56); note(say(T.badge, l, say(CUP[cup(n)], l)), C.red); } if (fin) note(say(T.fin, l), C.green); if (bad.length && !fin) { note([f ? say(T.feet, l, f) : '', bad.length - f ? say(T.eyes, l, bad.length - f) : ''].filter(Boolean).join('   ')); if (!pass && most) note(say(T.most, l, say(KIND[most[0]].name, l))); }
  const next = pass && n < 15, go = next ? (): void => { void ctx.platform.ads.break().then(() => ctx.goto('brief', { n: n + 1 })); } : pass ? (): void => ctx.goto(n === 15 ? 'title' : 'list') : (): void => ctx.goto('brief', { n }); p.button(0, -150, 340, 74, say(next ? T.next : pass ? T.done : T.again, l), go, 'main', 30); p.first(); p.button(-280, -152, 190, 58, say(T.list, l), () => ctx.goto('list'), 'side', 22); if (pass) p.button(280, -152, 190, 58, say(T.redo, l), () => ctx.goto('brief', { n }), 'side', 22); p.button(pass ? 0 : 280, pass ? -220 : -152, 190, pass ? 46 : 58, say(T.title, l), () => ctx.goto('title'), 'quiet', 20); p.back = () => ctx.goto('list');
}

const SFX = ['tap', 'crowd', 'kick', 'flag', 'up', 'right', 'wrong', 'clap', 'cheer', 'boo', 'whistle', 'won', 'lost'];
export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape', fill: true },
  assets: { images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } } },
  actions: { move: { kind: 'stick', label: 'Run', keys: 'both' }, ok: { kind: 'button', label: 'Flag', keys: ['Space', 'Enter', 'NumpadEnter'] }, undo: { kind: 'button', label: 'Back', keys: ['Backspace'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    list: { controls: 'none', enter(ctx) { season(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    brief: { controls: 'none', enter(ctx, data) { enter(ctx); const d = (data ?? { n: Math.min(15, mine().at) }) as { n: number; keep?: boolean }; if (!d.keep) seen = []; ctx.platform.mayLeave(true); pic(ctx, 'title', 0, 0, 1280, 620); brief(ctx, d.n); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: { controls: 'none', enter(ctx, data) { enter(ctx); const m = (data ?? { kind: 'match', n: Math.min(15, mine().at), seen: [] }) as Mode; if (m.kind === 'match') ctx.platform.event('level_start', { match: m.n + 1, side: s.side }); const seed = m.kind === 'glance' ? [...today()].reduce((a, c) => a * 31 + c.charCodeAt(0), 7) | 0 : (Math.random() * 1e9) | 0; ctx.platform.mayLeave(false); play = new Play(ctx, s, m, rounds(seed), { pause: () => pause(ctx), end: (c) => ended(ctx, c) }); }, update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); } },
  },
});
