// A rail in the shop: push a coat into its neighbour, look at the paper pattern, let go; pull the finished one onto a customer.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clamp, H, keep, L, load, Menu, PAPER, pic, rise, text, W } from './kit';
import * as R from './rules';
import { hear } from './sounds';
import { fill, NO, TEXT, type T, WHERE } from './words';

export interface PlayData { day?: number; n?: number; score?: number; empties?: number; fresh?: string[]; size?: number }
export interface Ended { day?: number; score: number; empties: number; fresh: string[]; pay: number; won: boolean; first: boolean; bell: boolean; best: boolean; size?: number; empty?: boolean; left?: number }
const RAIL = 214, FLOOR = -252, FOLK = ['g0', 'g1', 'g2', 'g3', 'g4', 'g5', 'g6', 'g7'];
interface Hung { a: Actor; pin: Actor | null; code: string; id: number }
interface Person { n: number; who: string; x: number; k: number; tx: number; tk: number; dress: number; parts: { a: Actor; dx: number; dy: number; q: number; label: boolean }[]; look: string; cross: number; seen: boolean }
type Aim = { what: 'none' } | { what: 'join'; left: number; made: R.Coat | null } | { what: 'move'; to: number } | { what: 'give'; k: number };

export function enterPlay(ctx: Ctx, raw?: unknown): void {
  const d = (raw ?? {}) as PlayData, lang = L(ctx), s = load(ctx), free = d.size !== undefined, day = d.day ?? 0, n = d.n ?? 0, base = d.score ?? 0; ctx.platform.mayLeave(false);
  if (!free && n === 0) { s.tries[day]++; keep(ctx, s); ctx.platform.event('start', { day: day + 1 }); }
  const lack = free ? (() => { const all: { s: number; c: number; t: number }[] = []; for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) for (const t of R.TRIMS) if (!s.book.includes(R.code({ s: a, c: b, t }))) all.push({ s: a, c: b, t }); return all.length ? all[Math.floor(Math.random() * all.length)] : undefined; })() : undefined;
  const rail = free ? R.make(d.size!, Math.random, lack) : R.read(day, n), lesson = !free && day === 0 && n === 0 && !s.seen.includes('lesson'), pinned = !free && s.tries[day] >= 3 ? R.forTheLast(rail)[0] : -1; let y = R.open(rail, s.gear), pinId = pinned;
  pic(ctx, 'room' + (free ? 2 : [0, 0, 0, 1, 1, 1, 2, 2, 2, 0][day]), 0, 0, 0); const bar = pic(ctx, 'rail', 0, RAIL, 5); ctx.audio.music('song', { volume: 0.26 });
  const fresh: string[] = [...(d.fresh ?? [])]; let t = 0, over = false, paused: Menu | null = null, veil: Actor[] = [], ended = 0;

  // ── The bar on top ──
  pic(ctx, 'bar', 0, 324, 50); text(ctx, -620, 326, free ? TEXT.endless[lang] : fill(TEXT.day, lang, day + 1), lang === 'en' && free ? 30 : 38, 51, { font: 'sign', align: 'left', width: 420 }); if (free) text(ctx, -170, 326, fill(TEXT.size, lang, rail.coats.length), 32, 51); else text(ctx, -300, 326, fill(TEXT.rail, lang, n + 1), 30, 51);
  let score: Actor | null = null, shown = -1; const goal = free ? 0 : R.DAYS[day].pass, points = (): void => { const v = base + y.score; if (v === shown) return; score?.kill(); score = text(ctx, 30, 326, free ? String(v) : `${v} / ${goal}`, 40, 51, { font: 'num', color: v >= goal && !free ? '#8cffd8' : '#ffe28a' }); if (shown >= 0) { score.scaleX = score.scaleY = 1.35; void score.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'out'); } shown = v; };
  points(); const pegs = Array.from({ length: s.gear.hook }, (_, i) => pic(ctx, 'peg', 238 + i * 44, 324, 51, { width: 42, height: 56 }));
  const undoPlate = pic(ctx, 'btn_side', 440, 326, 51, { width: 140, height: 74 }), undoLit = pic(ctx, 'btn_side_on', 440, 326, 51.1, { width: 140, height: 74 }); pic(ctx, 'ripper', 440, 330, 52, { width: 62, height: 54 }); const wait = ctx.world.spawn({ x: 440, y: 292, layer: 52, shape: { kind: 'rect', width: 124, height: 7, color: '#ffe28a' } }); wait.scaleX = 0; const rest = pic(ctx, 'pause', 588, 326, 52, { width: 66, height: 66 });
  undoLit.visible = false; void undoPlate;

  // ── What is said: a face and a line on its own strip ──
  let talk: Actor[] = [], talkEnd = 0; const strip = pic(ctx, 'plate', 0, -46, 48, { width: 940, height: 58 }); strip.visible = false;
  const say = (words: T | string, who = 'boss', time = 5, sound = true): void => { for (const a of talk) a.kill(); const w = typeof words === 'string' ? words : words[lang], size = lang === 'en' ? 28 : 30, len = [...w].reduce((q, c) => q + (c.charCodeAt(0) > 255 ? 1 : 0.55), 0) * size, wide = Math.min(1180, len + 150); strip.visible = true; strip.scaleX = wide / 940; talk = [text(ctx, 34, -44, w, size, 49, { width: wide - 100 }), pic(ctx, who, -wide / 2 + 46, -34, 49, { width: 84, height: 79 })]; talkEnd = t + time; if (sound) hear(ctx, 'say', 0.4); };

  // ── The rail ──
  const hung = new Map<number, Hung>(); let view = 0, from = 0;
  const pitch = (): number => (y.coats.length > 14 ? 92 : Math.min(170, 1236 / Math.max(1, y.coats.length))), size = (): number => clamp(pitch() / 114, 0.82, 1.16), reach = (): number => Math.max(0, (y.coats.length * pitch() - 1236) / 2), home = (i: number): number => (i - (y.coats.length - 1) / 2) * pitch() - view, hang = (): number => RAIL - 90 * size();
  const codeOf = (c: R.Coat): string => (c.s === R.SCISSORS ? 'scissors' : 'c' + (c.s < 0 ? '-' : c.s) + (c.c < 0 ? '-' : c.c) + c.t.toString(16));
  const sync = (at?: number): void => {
    const now = new Set(y.coats.map((c) => c.id)); for (const [id, h] of hung) if (!now.has(id)) { if (at === undefined) from = h.a.x; h.a.kill(); h.pin?.kill(); hung.delete(id); }
    y.coats.forEach((c, i) => { if (hung.has(c.id)) return; const code = codeOf(c), a = pic(ctx, code, at ?? (t ? from : home(i) + 1300), hang(), 10); a.scaleX = a.scaleY = size(); hung.set(c.id, { a, code, id: c.id, pin: c.id === pinId ? pic(ctx, 'pin', a.x, 0, 11) : null }); });
  };
  // A small copy of the whole rail when it is longer than the screen.
  let small: Actor[] = [], frame: Actor | null = null; const map = (): void => { for (const a of small) a.kill(); small = []; frame?.kill(); frame = null; if (!reach()) return; const m = y.coats.length, st = 36; small = y.coats.map((c, i) => pic(ctx, c.s === R.SCISSORS ? 'scissors' : codeOf(c).replace('c', 'm'), (i - (m - 1) / 2) * st, 258, 7, { width: 32, height: 45 })); frame = ctx.world.spawn({ x: 0, y: 258, layer: 6, shape: { kind: 'rect', width: (1236 / pitch()) * st, height: 48, color: '#ffe28a55' } }); };

  // ── The customers ──
  const folk: Person[] = [], seatGap = (): number => (y.seats > 3 ? 216 : y.seats > 2 ? 256 : 290), seatX = (k: number): number => -506 + k * seatGap(), see = [0, 2, 4][s.gear.book];
  const person = (g: R.Guest, no: number): Person => {
    const who = FOLK[(no * 3 + day + n * 2) % 8], p: Person = { n: no, who, x: 760, k: 0.62, tx: 760, tk: 0.62, dress: 0, parts: [], look: who, cross: 0, seen: false }, put = (name: string, dx: number, dy: number, layer: number, q: number, label = false): Actor => { const a = pic(ctx, name, 760, FLOOR, layer); p.parts.push({ a, dx, dy, q, label }); return a; };
    put(who + '_body', -62, 0, 20, 0.92); put(who, -62, 106, 23, 0.92); put('label', 56, 26, 24, 1, true); put(`q${g.s}${g.c < 0 ? '-' : g.c}${g.t.toString(16)}`, 56, 32, 25, 0.84, true); if (g.rush) put('clock', 116, 116, 26, 1, true); if (g.c < 0) { put('plate_s', 56, -72, 26, 0.76, true); const a = text(ctx, 760, FLOOR, TEXT.want[lang], 26, 27); p.parts.push({ a, dx: 56, dy: -70, q: 1, label: true }); } folk.push(p); return p;
  };
  const seat = (): void => { const rest = y.line.length - y.seats, start = seatX(y.seats) - 20, gap = Math.min(128, (610 - start) / Math.max(1, rest)); y.line.forEach((q, k) => { const p = folk.find((f) => f.n === q.n) ?? person(q.g, q.n), sits = k < y.seats; p.tx = sits ? seatX(k) : start + (k - y.seats) * gap; p.tk = sits ? 1 : y.seats > 3 ? 0.52 : 0.62; p.seen = sits || k - y.seats < see; }); };
  const face = (p: Person, f: string): void => { const m = p.who + f; if (p.look === m) return; p.look = m; pic(ctx, m, 0, 900, 0).kill(); p.parts[1].a.setImage(m); };
  const leave = (p: Person, code?: string): void => { p.tk = 1; for (const q of p.parts) if (q.label) q.a.visible = false; if (code) { const a = pic(ctx, 'w' + code, p.x, FLOOR, 22); p.parts.push({ a, dx: -62, dy: 0, q: 0.92, label: false }); face(p, '_glad'); p.dress = 0.01; } else { face(p, '_sad'); p.dress = 0.75; } for (const q of p.parts) q.a.layer += 8; p.n = -1 - p.n; };
  const gone = (list: number[]): void => { for (const no of list) { const p = folk.find((f) => f.n === no); if (p) { say(TEXT.served, p.who); leave(p); } } };

  // ── Doing things ──
  let sel = -1, cur = 0, reachTo = 0, guest = -1, keys = false, ask = -1, drag: { id: number; x: number; y: number; px: number; py: number; far: boolean } | null = null, pan: { x: number; view: number } | null = null, step = lesson ? 0 : 9;
  const drop = (): void => { sel = -1; reachTo = 0; drag = null; }, place = (c: R.Coat): number => y.coats.findIndex((q) => q.id === c.id);
  const calm = (): void => { seat(); map(); points(); cur = clamp(cur, 0, Math.max(0, y.coats.length - 1)); view = clamp(view, -reach(), reach()); ask = -1; if (guest >= Math.min(y.seats, y.line.length)) guest = y.line.length ? 0 : -1; };
  const sew = (i: number): void => { const a = y.coats[i], b = y.coats[i + 1]; if (!a || !b) return; const cut = b.s === R.SCISSORS, x = ((hung.get(a.id)?.a.x ?? 0) + (hung.get(b.id)?.a.x ?? 0)) / 2, c = R.join(y, i); drop(); if (!c) { hear(ctx, 'nope'); say(TEXT.scissors); return; } if (a.id === pinId || b.id === pinId) pinId = c.id; cur = i; sync(x); const h = hung.get(c.id)!; h.a.scaleX = size() * 1.3; void h.a.tween({ scaleX: size() }, 0.3, 'back'); if (cut) hear(ctx, 'snip'); else for (let k = 0; k <= R.bits(c.t); k++) ctx.time.after(k * 0.09, () => { hear(ctx, 'sew', 0.8, 1 + k * 0.08); }); for (let k = 0; k < 8; k++) { const f = pic(ctx, cut ? 'snip' : 'tuft0', x + (Math.random() - 0.5) * 80, hang() + (Math.random() - 0.5) * 120, 30); void f.tween({ x: f.x + (Math.random() - 0.5) * 120, y: f.y - 90, alpha: 0, angle: 160 }, 0.7, 'out').then(() => f.kill()); } if (step === 0) { step = 1; say(TEXT.give, 'boss', 99); } calm(); };
  const give = (i: number, k: number): void => {
    const who = y.line[k], c = y.coats[i]; if (!who || !c || k >= y.seats) { drop(); return; } const p = folk.find((f) => f.n === who.n)!, x = hung.get(c.id)?.a.x ?? 0; drop();
    if (c.s < 0 || !R.fits(c, who.g)) { hear(ctx, 'nope'); face(p, '_sad'); p.cross = 1.6; const w = c.s < 0 ? 'cut' : R.wrong(c, who.g), bad = w === 'more' ? c.t & ~who.g.t : who.g.t & ~c.t; say(w === 'cut' ? TEXT.cut : w === 'color' ? TEXT.color : (w === 'more' ? NO : WHERE)[[1, 2, 4, 8].findIndex((b) => bad & b)], p.who); return; }
    const code = R.code(c), left = R.serve(y, i, k)!; void x; sync(); leave(p, code); hear(ctx, 'wear'); ctx.time.after(0.25, () => hear(ctx, 'glad', 0.5)); if (!s.book.includes(code)) { s.book.push(code); fresh.push(code); keep(ctx, s); } gone(left); if (step === 1) { step = 2; say(TEXT.direct, 'boss', 12); } else if (step === 2) { step = 3; say(TEXT.rule, 'boss', 9); s.seen.push('lesson'); keep(ctx, s); } else if (!left.length && who.g.rush) say(TEXT.perfect, p.who); calm();
  };
  const move = (i: number, to: number): void => { drop(); if (R.rehang(y, i, to)) { hear(ctx, 'hook'); cur = to; pegs.forEach((p, k) => { p.alpha = k < y.hooks ? 1 : 0.25; }); calm(); } };
  const back = (): void => { drop(); from = home(cur); if (R.undo(y)) { hear(ctx, 'undo'); sync(); pegs.forEach((p, k) => { p.alpha = k < y.hooks ? 1 : 0.25; }); calm(); for (const p of folk) if (p.n >= 0 && p.seen) { face(p, '_sad'); p.cross = 0.6; } if (step === 1) { step = 0; say(TEXT.push, 'boss', 99); } } else hear(ctx, 'nope', 0.5); };
  const again = (): void => { ctx.goto('play', { ...d }); };
  const refuse = (k: number): void => { const who = y.line[k]; if (!who) return; const p = folk.find((f) => f.n === who.n)!; R.sorry(y, k); hear(ctx, 'lost', 0.4); say(TEXT.left, p.who); leave(p); calm(); };
  let sorryBtn: Actor[] = []; const offer = (k: number): void => { for (const a of sorryBtn) a.kill(); sorryBtn = []; ask = k; if (k < 0) return; const b = pic(ctx, 'btn_main_on', seatX(k), -300, 40, { width: 238, height: 86 }), w = text(ctx, seatX(k), -296, TEXT.sorry[lang], lang === 'en' ? 25 : 26, 41, { width: 200 }); sorryBtn = [b, w]; hear(ctx, 'tap'); };

  /** What would happen if the coat were let go now. */
  const aimOf = (): Aim => {
    if (drag?.far) {
      const i = y.coats.findIndex((c) => c.id === drag!.id), dx = drag.x - home(i), far = Math.abs(dx) / pitch(); if (i < 0) return { what: 'none' };
      if (drag.y < -70) { const k = y.line.findIndex((_, q) => q < y.seats && Math.abs(drag!.x - seatX(q)) < seatGap() / 2); return k < 0 ? { what: 'none' } : { what: 'give', k }; }
      const j = i + Math.sign(dx); if (far < 0.32 || j < 0 || j >= y.coats.length) return { what: 'none' }; if (far > 1.45 && y.hooks) { const to = clamp(Math.round((drag.x + view) / pitch() + (y.coats.length - 1) / 2), 0, y.coats.length - 1); return to === i ? { what: 'none' } : { what: 'move', to }; } if (far > 1.9) return { what: 'none' }; const l = Math.min(i, j); return { what: 'join', left: l, made: R.sew(y.coats[l], y.coats[l + 1], -1) };
    }
    if (sel >= 0 && guest >= 0) return { what: 'give', k: guest }; if (sel >= 0 && reachTo) { const j = sel + reachTo; if (Math.abs(reachTo) > 1) return { what: 'move', to: j }; const l = Math.min(sel, j); return { what: 'join', left: l, made: R.sew(y.coats[l], y.coats[l + 1], -1) }; } return { what: 'none' };
  };
  const act = (i: number, a: Aim): void => { if (a.what === 'join') sew(a.left); else if (a.what === 'give') give(i, a.k); else if (a.what === 'move') move(i, a.to); };

  // The paper pattern, the marks for keys, the two small patterns beside a chosen coat.
  const paper = pic(ctx, 'paper', 0, 0, 44), noPaper = pic(ctx, 'paper_no', 0, 0, 44), glow = pic(ctx, 'glow', 0, 0, 9), ring = pic(ctx, 'ring', 0, 0, 12), gapPeg = pic(ctx, 'peg', 0, RAIL - 6, 43, { width: 60, height: 80 }), mark = pic(ctx, 'label_on', 0, 0, 27), markNo = pic(ctx, 'label_no', 0, 0, 27), hand = pic(ctx, 'hand', 0, 0, 60, { width: 96, height: 110 }); let model: Actor | null = null, modelCode = '', sides: Actor[] = [], sideKey = '';
  for (const a of [paper, noPaper, glow, ring, gapPeg, mark, markNo, hand]) a.visible = false;
  const showSides = (): void => { const key = sel >= 0 && !drag && !reachTo && guest < 0 ? sel + '/' + y.coats.length + '/' + y.coats[sel]?.id : ''; if (key === sideKey) return; sideKey = key; for (const a of sides) a.kill(); sides = []; if (!key) return; for (const l of [sel - 1, sel]) { const m = y.coats[l] && y.coats[l + 1] ? R.sew(y.coats[l], y.coats[l + 1], -1) : null; if (!m) continue; const x = (home(l) + home(l + 1)) / 2; sides.push(pic(ctx, 'paper', x, 44, 42, { width: 92, height: 124 }), pic(ctx, codeOf(m).replace('c', 'q'), x, 44, 43, { width: 78, height: 109 })); } };

  // ── The end of a rail ──
  const finish = (): void => {
    over = true; ended = t; drop(); ring.visible = glow.visible = mark.visible = false; offer(-1); const left = y.coats.length, empty = left === 0, total = base + y.score, empties = (d.empties ?? 0) + (empty ? 1 : 0); points();
    const big = text(ctx, 0, 110, empty ? TEXT.none[lang] : fill(TEXT.over, lang, left), 60, 70, { font: 'sign', color: empty ? '#ffe28a' : '#ffffff', outline: { color: '#2c1b36', width: 14 } }); big.scaleX = big.scaleY = 0.4; void big.tween({ scaleX: 1, scaleY: 1 }, 0.35, 'back'); const plus = R.LEFT_OVER[left] ?? 0; if (plus) text(ctx, 0, 36, '+' + plus, 48, 70, { font: 'num', color: '#8cffd8', outline: { color: '#2c1b36', width: 12 } });
    if (empty) { hear(ctx, 'bell', 0.8); say(TEXT.swing, 'boss', 9, false); } else hear(ctx, 'hook');
    if (free) { const q = load(ctx); if (empty) { q.best = Math.max(q.best, d.size!); q.size = Math.min(24, d.size! + 1); } const pay = Math.floor(y.score / 10); q.spools += pay; keep(ctx, q); if (empty) ctx.platform.rank.submit(d.size!); ctx.platform.event('extra', { size: d.size!, left }); ctx.time.after(2.2, () => ctx.goto('result', { score: y.score, empties, fresh, pay, won: empty, first: false, bell: false, best: false, size: d.size, empty, left } satisfies Ended)); return; }
    if (empty) { s.empty[day * 3 + n] = true; keep(ctx, s); } ctx.platform.event('rail', { day: day + 1, rail: n + 1, left, score: y.score });
    ctx.time.after(2.2, () => {
      if (n < 2) { ctx.goto('play', { day, n: n + 1, score: total, empties, fresh } satisfies PlayData); return; }
      const q = load(ctx), won = total >= goal, pay = R.dayPay(day, total, won), first = won && q.won <= day, best = total > q.top[day], bell = empties === 3 && !q.bells[day]; q.spools += pay; if (first) q.won = day + 1; if (won) q.tries[day] = 0; q.top[day] = Math.max(q.top[day], total); if (empties === 3) q.bells[day] = true; keep(ctx, q); ctx.platform.event('day', { day: day + 1, score: total, won: won ? 1 : 0 }); if (won) ctx.platform.rank.submit(q.top.reduce((a, b) => a + b, 0)); ctx.goto('result', { day, score: total, empties, fresh, pay, won, first, bell, best } satisfies Ended);
    });
  };

  // ── Pause ──
  const stop = (): void => { if (paused || over) return; hear(ctx, 'tap'); drop(); veil = [ctx.world.spawn({ x: 0, y: 0, layer: 80, shape: { kind: 'rect', width: W + 200, height: H + 200, color: '#1d1126cc' } }), text(ctx, 0, 200, TEXT.pause[lang], 64, 81, { font: 'sign' })]; const go = (): void => { paused?.remove(); paused = null; for (const a of veil) a.kill(); held = 0; quiet = t + 0.25; }; paused = new Menu(ctx, [{ x: 0, y: 70, w: 420, h: 124, size: 40, image: 'btn_main', label: TEXT.on[lang], pick: go }, { x: 0, y: -70, w: 420, h: 124, size: 34, image: 'btn_good', label: TEXT.restart[lang], pick: again }, { x: 0, y: -210, w: 420, h: 124, size: 34, image: 'btn_side', label: TEXT.leave[lang], pick: () => ctx.goto(free ? 'title' : 'days', { at: day }) }], 0, go, 85); };

  let held = 0, quiet = 0.2, was = '', undoing = false; sync(); seat(); map(); for (const p of folk) { p.k = p.tk; }
  const TIPS: (T | null)[][] = [[null, TEXT.ends, null], [TEXT.trims, TEXT.cape, null], [TEXT.ends, TEXT.dont, null], [TEXT.plain, null, TEXT.dont], [TEXT.any, null, null], [TEXT.scissors, TEXT.who, null], [TEXT.jacket, null, TEXT.dont], [TEXT.rush, TEXT.train, null], [TEXT.brass, null, null], [TEXT.last, TEXT.dont, null]];
  ctx.time.after(0.7, () => { if (over) return; if (lesson) say(TEXT.push, 'boss', 99); else if (pinned >= 0) say(TEXT.pinned, 'boy', 7); else if (free) say(TEXT.endTip, 'boy', 7); else if (n === 0 && s.gear.hook && !s.seen.includes('hook')) { say(TEXT.hookTip, 'boss', 8); s.seen.push('hook'); keep(ctx, s); } else { const w = TIPS[day][n]; if (w) say(w, w === TEXT.cape || w === TEXT.who ? 'boy' : w === TEXT.train ? 'g5' : 'boss', 7); } }); hear(ctx, 'door', 0.4);

  ctx.world.spawn({ x: 0, y: 0, update: (_a: Actor, dt: number) => {
    if (paused) { paused.step(dt); return; } t += dt; const p = ctx.input.pointer, I = ctx.input;
    // The coats glide along the rail; the one in the hand follows the hand.
    const k = size(), near = Math.min(1, dt * 13), A = over ? ({ what: 'none' } as Aim) : aimOf(), pushed = A.what === 'join' ? A.left : -9;
    y.coats.forEach((c, i) => { const h = hung.get(c.id); if (!h) return; const lift = i === sel && !drag; let x = home(i), yy = hang() + (lift ? 14 : 0); if (drag?.id === c.id && drag.far) { h.a.x += (drag.x - h.a.x) * Math.min(1, dt * 26); h.a.y += (drag.y - h.a.y) * Math.min(1, dt * 26); h.a.layer = 41; } else { if (pushed === i) x += pitch() * 0.18; if (pushed === i - 1) x -= pitch() * 0.18; const dx = x - h.a.x; h.a.x += dx * near; h.a.y += (yy - h.a.y) * near; h.a.layer = 10 + i * 0.01; h.a.angle = clamp(dx * 0.05, -9, 9) + (over || Math.abs(dx) > 2 ? 0 : Math.sin(t * 1.3 + i) * 0.5); } if (Math.abs(h.a.scaleY - k) > 0.004) { h.a.scaleY += (k - h.a.scaleY) * near; h.a.scaleX = h.a.scaleY; } if (h.pin) { h.pin.x = h.a.x + 26 * k; h.pin.y = h.a.y + 46 * k; h.pin.layer = h.a.layer + 0.005; } });
    if (frame) { const m = y.coats.length; frame.x = (view / pitch()) * 36; void m; }
    // The people.
    for (const q of [...folk]) {
      if (q.n < 0) { q.dress += dt; const u = q.dress; if (u > 1.0) q.x -= dt * 900 * Math.min(1, (u - 1) * 3); if (q.x < -860) { for (const e of q.parts) e.a.kill(); folk.splice(folk.indexOf(q), 1); continue; } } else { q.x += (q.tx - q.x) * Math.min(1, dt * 7); q.k += (q.tk - q.k) * Math.min(1, dt * 7); if (q.cross > 0) { q.cross -= dt; if (q.cross <= 0) face(q, ''); } }
      const turn = q.n < 0 && q.dress < 0.75 && q.dress > 0 ? Math.cos((q.dress / 0.75) * Math.PI * 2) : 1, hop = q.n < 0 && q.dress > 1 ? Math.abs(Math.sin(q.dress * 9)) * 12 : Math.sin(t * 1.6 + q.n) * 1.2, line = clamp((1 - q.k) / 0.38, 0, 1);
      for (const e of q.parts) { const dx = e.label ? e.dx * (1 - line) : e.dx + 62 * line, sx = e.label ? 1 : turn; e.a.x = q.x + dx * q.k * 1; e.a.y = FLOOR + (1 - q.k) * -40 + e.dy * q.k + hop; e.a.scaleX = e.q * q.k * (Math.abs(sx) < 0.08 ? 0.08 : sx); e.a.scaleY = e.q * q.k; if (e.label) e.a.visible = q.n >= 0 && q.seen; else e.a.alpha = q.n >= 0 && line > 0.5 ? 0.86 : 1; }
    }
    if (t > talkEnd && talk.length) { for (const a of talk) a.kill(); talk = []; strip.visible = false; }
    if (over) { bar.angle = y.coats.length ? 0 : Math.sin((t - ended) * 6) * 1.1 * Math.max(0, 1 - (t - ended) / 2); return; }
    if (!y.line.length) { finish(); return; } if (!y.coats.length) { refuse(0); return; }

    // ── Finger and mouse ──
    if (p.pressed && t > quiet) {
      keys = false; if (Math.abs(p.x - 588) < 48 && p.y > 280) { stop(); return; } if (Math.abs(p.x - 440) < 78 && p.y > 280) { undoing = true; held = 0; }
      else if (ask >= 0 && Math.abs(p.x - seatX(ask)) < 122 && p.y < -254 && p.y > -346) { const q = ask; offer(-1); refuse(q); }
      else if (reach() && p.y > 236 && p.y < 284) pan = { x: NaN, view };
      else if (p.y > -16 && p.y < 236) { const i = Math.round((p.x + view) / pitch() + (y.coats.length - 1) / 2), c = y.coats[i]; if (c && Math.abs(p.x - home(i)) < pitch() / 2 + 6) { drag = { id: c.id, x: home(i), y: hang(), px: p.x, py: p.y, far: false }; } else if (reach()) pan = { x: p.x, view }; else drop(); }
      else if (p.y < -70) { const q = y.line.findIndex((_, w) => w < y.seats && Math.abs(p.x - seatX(w)) < seatGap() / 2); if (q >= 0) { if (sel >= 0) give(sel, q); else offer(ask === q ? -1 : q); } else { drop(); offer(-1); } } else { drop(); offer(-1); }
    }
    if (pan) { if (!p.down) pan = null; else view = clamp(Number.isNaN(pan.x) ? (p.x / 36) * pitch() : pan.view - (p.x - pan.x), -reach(), reach()); }
    if (drag) {
      const i = y.coats.findIndex((c) => c.id === drag!.id); if (!drag.far && Math.hypot(p.x - drag.px, p.y - drag.py) > 14) { drag.far = true; sel = -1; offer(-1); hear(ctx, 'lift', 0.7); } if (drag.far) { drag.x = home(i) + p.x - drag.px; drag.y = Math.max(-270, hang() + p.y - drag.py); if (p.y > -20 && Math.abs(p.x) > 575 && reach()) { const v = view; view = clamp(view + Math.sign(p.x) * dt * 420, -reach(), reach()); drag.px -= view - v; } }
      if (!p.down) { const g = drag, a = aimOf(); drag = null; if (g.far) { if (a.what === 'none') hear(ctx, 'drop', 0.5); act(i, a); } else if (sel >= 0 && Math.abs(sel - i) === 1) sew(Math.min(sel, i)); else { sel = sel === i ? -1 : i; cur = i; hear(ctx, 'lift', 0.6); } }
    }

    // ── Keys and pad ──
    const st = I.stick('move'), sx = st.x > 0.5 ? 1 : st.x < -0.5 ? -1 : 0, sy = st.y > 0.5 ? 1 : st.y < -0.5 ? -1 : 0, now = `${sx},${sy}`, seats = Math.min(y.seats, y.line.length);
    if (now !== was && (sx || sy) && !drag) { keys = true; if (ask >= 0) offer(-1); if (sy < 0 && guest < 0) { guest = 0; reachTo = 0; hear(ctx, 'tap', 0.4); } else if (sy > 0 && guest >= 0) { guest = -1; hear(ctx, 'tap', 0.4); } else if (sx) { if (guest >= 0) guest = clamp(guest + sx, 0, seats - 1); else if (sel >= 0) { const m = reachTo + sx; if (sel + m >= 0 && sel + m < y.coats.length && (Math.abs(m) < 2 || y.hooks)) reachTo = m; } else cur = clamp(cur + sx, 0, y.coats.length - 1); hear(ctx, 'tap', 0.35, 1.2); } if (reach()) { const x = home(sel >= 0 ? sel + reachTo : cur); if (Math.abs(x) > 480) view = clamp(view + x - Math.sign(x) * 300, -reach(), reach()); } } was = now;
    if (t > quiet && (I.pressed('ok') || I.pressed('a1')) && !drag) { if (!keys && I.device !== 'touch') keys = true; if (guest >= 0) { if (sel >= 0) { const g = guest; guest = -1; give(sel, g); } else if (ask === guest) { offer(-1); refuse(guest); } else offer(guest); } else if (sel >= 0) { if (reachTo) act(sel, aimOf()); else { drop(); hear(ctx, 'drop', 0.5); } } else { sel = cur; hear(ctx, 'lift', 0.7); } }
    if (I.pressed('back')) { if (ask >= 0) offer(-1); else if (guest >= 0) guest = -1; else if (reachTo) reachTo = 0; else drop(); } if (I.pressed('pause')) { stop(); return; }
    if (I.pressed('undo')) { undoing = true; held = 0; } if (undoing) { held += dt; if (held > 1) { undoing = false; again(); return; } if (!(I.down('undo') || (p.down && Math.abs(p.x - 440) < 90 && p.y > 270))) { undoing = false; if (held < 0.6) back(); held = 0; } } wait.scaleX = undoing && held > 0.2 ? held : 0.001; undoLit.visible = undoing;

    // ── What is shown for all that ──
    const B = aimOf(); paper.visible = B.what === 'join' && !!B.made; noPaper.visible = B.what === 'join' && !B.made; const code = B.what === 'join' && B.made ? codeOf(B.made).replace('c', 'q') : ''; if (code !== modelCode) { modelCode = code; model?.kill(); model = code ? pic(ctx, code, 0, 0, 45) : null; if (code) hear(ctx, 'page', 0.35); }
    if (B.what === 'join') { const x = clamp((home(B.left) + home(B.left + 1)) / 2, -540, 540); for (const a of [paper, noPaper]) { a.x = x; a.y = 92; } if (model) { model.x = x; model.y = 92; model.scaleX = model.scaleY = 0.98; } }
    gapPeg.visible = B.what === 'move'; if (B.what === 'move') gapPeg.x = home(B.to); const kk = B.what === 'give' ? B.k : keys && guest >= 0 ? guest : -1; const holding = drag ? y.coats.find((c) => c.id === drag!.id) : y.coats[sel], good = kk >= 0 && !!holding && holding.s >= 0 && y.line[kk] && R.fits(holding, y.line[kk].g); mark.visible = kk >= 0 && (good || !holding); markNo.visible = kk >= 0 && !!holding && !good; if (kk >= 0) for (const a of [mark, markNo]) { a.x = seatX(kk) + 56; a.y = FLOOR + 26; }
    const g = sel >= 0 ? sel : keys && guest < 0 ? cur : -1; glow.visible = !drag && (sel >= 0 || step === 0 || step === 1); if (glow.visible) { const i = sel >= 0 ? sel : 0; glow.x = home(i); glow.y = hang() + (sel >= 0 ? 14 : 0); glow.scaleX = glow.scaleY = k * 1.06; } ring.visible = g >= 0 && keys; if (g >= 0) { ring.x = home(g); ring.y = RAIL - 4; } showSides();
    // The hand shows the first two moves, and lets go as soon as somebody does something.
    hand.visible = step < 2 && !drag && sel < 0 && t > 1.2; if (hand.visible) { const u = (t % 2.4) / 2.4, e = clamp((u - 0.15) / 0.55, 0, 1), q = e * e * (3 - 2 * e); hand.alpha = clamp(u < 0.12 ? u / 0.12 : u > 0.85 ? (1 - u) / 0.15 : 1, 0, 1); if (step === 0) { hand.x = home(0) + 26 + q * (home(1) - home(0)) * 0.8; hand.y = hang() - 50; } else { hand.x = home(0) + 26 + q * (seatX(0) - home(0)); hand.y = hang() - 50 + q * (FLOOR - hang() + 90); } }
  } });
  void place; rise(ctx);
}
