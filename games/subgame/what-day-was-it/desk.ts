// The things on the desk and on the wall: the page with the date, the ring of seven keys, the wall of days, of years, of notes, the twelve cards.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, pic } from './art';
import { daysIn, leap, mod7, pinOf, road, sumOf, weekday, yearDay, years, type Ask, type Day } from './rules';
import { write, type More } from './ui';
import { T, dayLong, dayShort, monthWord, say, yearWord, type Lang } from './words';

/** Actors that come and go together, and small things that happen later. */
export class Group {
  dead = false; protected all: Actor[] = []; private later: { t: number; fn: () => void }[] = [];
  constructor(readonly ctx: Ctx, readonly lang: Lang) {}
  img(x: number, y: number, name: string, layer: number, scale = 1): Actor { const a = this.ctx.world.spawn({ x, y, image: pic(this.ctx, name), layer }); a.scaleX = a.scaleY = scale; this.all.push(a); return a; }
  txt(x: number, y: number, text: string, size: number, layer: number, color: string = PAL.ink, more: More = {}): Actor { const a = write(this.ctx, x, y, text, size, color, layer, more); this.all.push(a); return a; }
  add(a: Actor): Actor { this.all.push(a); return a; }
  after(t: number, fn: () => void): void { this.later.push({ t, fn }); }
  drop(a: Actor): void { a.kill(); this.all = this.all.filter((b) => b !== a); }
  update(dt: number): void { for (const l of [...this.later]) if ((l.t -= dt) <= 0) { this.later = this.later.filter((q) => q !== l); if (!this.dead) l.fn(); } }
  kill(): void { this.dead = true; this.later = []; for (const a of this.all) a.kill(); this.all = []; }
}
const tone = (ctx: Ctx, w: number, volume = 0.7): void => ctx.audio.play('day' + mod7(w), { volume });

/** The torn page with the date somebody asks about. */
export class Leaf extends Group {
  private parts: Actor[] = [];
  constructor(ctx: Ctx, lang: Lang, private q: Ask, private x: number, private y: number, private s: number) { super(ctx, lang); this.front(); for (const a of this.parts) { const sx = a.scaleX; a.scaleX = 0.01; void a.tween({ scaleX: sx }, 0.16); } }
  private put(a: Actor): void { this.parts.push(a); }
  private front(): void {
    const { q, x, y, s, lang } = this, L = 30; this.put(this.img(x, y, 'leaf', L, s)); this.put(this.txt(x, y + 127 * s, yearWord(q.y, lang) + (leap(q.y) ? ` · ${say(T.leapTag, lang)}` : ''), 31 * s, L + 1, PAL.paper, { font: 'text', room: 170 * s }));
    this.put(this.txt(x, y + 72 * s, monthWord(q.m, lang), (lang ? 46 : 38) * s, L + 1, PAL.red, { font: 'num', room: 230 * s })); this.put(this.txt(x, y - 24 * s, String(q.d), 150 * s, L + 1, PAL.ink, { font: 'num' })); if (q.way === 'given') this.put(this.txt(x, y - 134 * s, say(T.yearPin, lang, dayShort(yearDay(q.y), lang)), 25 * s, L + 1, PAL.blue, { room: 230 * s }));
  }
  /** Turns the page: on its back a small picture of the month and the weekday. */
  turn(): void {
    const { q, x, y, s, lang, ctx } = this; ctx.audio.play('flip', { volume: 0.7 }); for (const a of this.parts) void a.tween({ scaleX: 0.01 }, 0.13);
    this.after(0.14, () => { for (const a of this.parts) this.drop(a); this.parts = []; const w = weekday(q), b = [this.img(x, y, 'back', 30, s), this.img(x, y + 26 * s, 'month.' + (q.m - 1), 31, 0.92 * s), this.txt(x, y - 122 * s, dayLong(w, lang), 42 * s, 32, PAL.red, { font: 'title', room: 236 * s })]; for (const a of b) { const sx = a.scaleX; a.scaleX = 0.01; void a.tween({ scaleX: sx }, 0.16, 'back'); this.put(a); } });
  }
}

const RING = { x: 0, y: -350, r: 182 };
/** Seven keys in a circle, clockwise. */
export class Ring extends Group {
  private keys: Actor[] = []; private caps: Actor[] = []; private at = -1; private cursor: Actor | null = null; private light: Actor | null = null; private pinned: Actor | null = null; private stick = false; private order: number[]; on = true;
  constructor(ctx: Ctx, lang: Lang, sunday: boolean, private press: (w: number) => void) {
    super(ctx, lang); this.order = Array.from({ length: 7 }, (_, i) => (sunday ? mod7(i - 1) : i));
    this.order.forEach((w, i) => { const [x, y] = this.place(i), a = this.img(x, y, 'key.' + w, 20, 0.98); this.keys.push(a); this.caps.push(this.txt(x, y + 2, dayShort(w, lang), lang ? 50 : 29, 22, PAL.ink, { font: 'num' })); a.onTap(() => { if (this.on) { this.unpoint(); this.choose(i); } }); });
  }
  private place(i: number): [number, number] { const a = Math.PI / 2 - (i * 2 * Math.PI) / 7; return [RING.x + Math.cos(a) * RING.r, RING.y + Math.sin(a) * RING.r]; }
  private choose(i: number): void { const a = this.keys[i]; a.scaleX = a.scaleY = 0.9; void a.tween({ scaleX: 0.98, scaleY: 0.98 }, 0.2, 'back'); this.press(this.order[i]); }
  /** Lights one key, or none. */
  lit(w: number, kind: 'mark' | 'right' = 'mark'): void { if (this.light) this.drop(this.light); this.light = null; if (w < 0) return; const [x, y] = this.place(this.order.indexOf(mod7(w))); this.light = this.img(x, y + 2, kind, 21); }
  pin(w: number): void { if (this.pinned) this.drop(this.pinned); this.pinned = null; if (w < 0) return; const i = this.order.indexOf(mod7(w)), [x, y] = this.place(i); this.pinned = this.txt(RING.x + (x - RING.x) * 0.54, RING.y + (y - RING.y) * 0.54, '●', 30, 24, PAL.red); }
  shade(on: boolean): void { this.on = on; }
  private unpoint(): void { if (this.cursor) this.drop(this.cursor); this.cursor = null; }
  private point(i: number): void { this.at = i; this.unpoint(); const [x, y] = this.place(i); this.cursor = this.img(x, y + 2, 'mark', 23, 1.06); }
  input(): void {
    const { input } = this.ctx; if (!this.on) return; for (let i = 0; i < 7; i++) if (input.pressed('k' + (i + 1))) { this.choose(this.order.indexOf(i)); return; }
    const v = input.stick('move'), far = Math.hypot(v.x, v.y); if (far < 0.4) this.stick = false; else if (input.device === 'pad') { const a = Math.PI / 2 - Math.atan2(v.y, v.x), i = ((Math.round((a * 7) / (2 * Math.PI)) % 7) + 7) % 7; if (i !== this.at || !this.cursor) this.point(i); } else if (!this.stick) { this.stick = true; this.point(this.at < 0 ? 0 : (this.at + (v.x > 0.3 || v.y < -0.3 ? 1 : 6)) % 7); }
    if ((input.pressed('a') || input.pressed('ok')) && this.cursor && this.at >= 0) this.choose(this.at);
  }
}

export interface Step { text: string; w: number }
/** Something on the wall that can be walked with a finger, and that can walk by itself to explain. */
export abstract class Wall extends Group {
  foot: Actor | null = null; protected here: Actor | null = null; done = false; protected free = true; onStep: ((s: Step) => void) | null = null; onGoal: (() => void) | null = null;
  constructor(ctx: Ctx, lang: Lang, protected gy: number) { super(ctx, lang); }
  abstract walk(end: () => void): void;
  touch(): void { /* only some walls listen */ }
  lead(): [number, number][] { return []; }
  protected size = 1;
  /** The foot stands on the corner of a paper, a blue line runs round it. */
  protected stand(x: number, y: number): void { this.here = this.img(x, y, 'here', 13, this.size); this.foot = this.img(x - 35 * this.size, y + 20 * this.size, 'foot', 14, 0.62 * this.size); }
  protected hop(x: number, y: number, big: boolean): void { const f = this.foot, s = this.size, t = big ? 0.24 : 0.17; if (!f) return; f.scaleX = f.scaleY = 0.95 * s; void f.tween({ x: x - 35 * s, y: y + 20 * s, scaleX: 0.62 * s, scaleY: 0.62 * s }, t, 'out'); void this.here?.tween({ x, y }, t, 'out'); }
}

/** The days of one month in rows of seven, the known day in the middle column: what stands left and right of it is at most three away. */
export class MonthWall extends Wall {
  private r; private base: number; private row = 0; private col = 0; private top: number; private low: number; private mid: number;
  constructor(ctx: Ctx, lang: Lang, private q: Day, gy: number, private known: boolean, goal = false) {
    super(ctx, lang, gy); this.r = road(q); this.base = yearDay(q.y); const n = daysIn(q.y, q.m), f = this.r.from; this.top = Math.floor((1 - f + 3) / 7); this.low = Math.floor((n - f + 3) / 7); this.mid = (this.top + this.low) / 2;
    for (let d = 1; d <= n; d++) { const [c, w] = this.cell(d), [x, y] = this.spot(w, c), pin = d === f, a = this.img(x, y, pin ? 'pin' : d === q.d && goal ? 'goal' : 'slip', 10); a.angle = ((d * 37) % 5) - 2; const t = this.txt(x - (pin && known ? 17 : 0), y - (pin ? 5 : 0), String(d), 34, 11, pin ? PAL.red : PAL.ink, { font: 'num' }); if (pin && known) this.txt(x + 19, y - 6, dayShort(this.base, lang), lang ? 29 : 18, 11, PAL.ink, { font: 'num', room: 40 }); void t; }
    this.stand(...this.spot(0, 0));
  }
  private cell(d: number): [number, number] { const k = d - this.r.from, w = Math.floor((k + 3) / 7); return [k - w * 7, w]; }
  private spot(w: number, c: number): [number, number] { return [c * 95, this.gy - (w - this.mid) * 60]; }
  private at(w: number, c: number, day: boolean): void {
    if (w === this.row && c === this.col) return; const week = c === this.col; this.row = w; this.col = c; this.hop(...this.spot(w, c), week); if (week) this.ctx.audio.play('week', { volume: 0.6 }); else tone(this.ctx, this.base + c); const s = (n: number): string => (n > 0 ? '+' : n < 0 ? '−' : '') + Math.abs(n);
    this.onStep?.({ text: [w ? s(w * 7) : '', c || !w ? s(c) : ''].filter(Boolean).join('  '), w: day ? mod7(this.base + c) : -1 });
  }
  override touch(): void {
    const p = this.ctx.input.pointer; if (!this.free || !p.down || this.done) return; const c = Math.round(p.x / 95), w = Math.round((this.gy - p.y) / 60 + this.mid); if (Math.abs(c) > 3 || w < this.top || w > this.low || Math.abs(p.y - this.spot(w, 0)[1]) > 32) return; const d = this.r.from + w * 7 + c; if (d < 1 || d > daysIn(this.q.y, this.q.m)) return;
    this.at(w, c, this.known); if (d === this.q.d && this.onGoal) { this.done = true; const f = this.onGoal; this.after(0.35, f); }
  }
  /** One step with keys, for hands without a pointer. */
  nudge(x: number, y: number): void { if (!this.free || this.done) return; const c = this.col + x, w = this.row - y, d = this.r.from + w * 7 + c; if (Math.abs(c) > 3 || d < 1 || d > daysIn(this.q.y, this.q.m)) return; this.at(w, c, this.known); if (d === this.q.d && this.onGoal) { this.done = true; this.after(0.35, this.onGoal); } }
  override lead(): [number, number][] { const { weeks, days } = this.r; return [this.spot(0, 0), this.spot(weeks, 0), this.spot(weeks, days)]; }
  override walk(end: () => void): void {
    this.free = false; const { weeks, days, from } = this.r; let t = 0.45; if (this.row || this.col) { this.row = this.col = 0; this.hop(...this.spot(0, 0), true); t = 0.6; } this.after(t - 0.3, () => this.onStep?.({ text: '', w: this.base }));
    if (weeks) { const d = from + weeks * 7; if (d < 1 || d > daysIn(this.q.y, this.q.m)) { const [x, y] = this.spot(weeks, 0); this.img(x, y, 'ghost', 9); } }
    for (let i = 1; i <= Math.abs(weeks); i++) { const k = i * Math.sign(weeks); this.after(t, () => this.at(k, 0, true)); t += 0.36; } if (weeks) t += 0.3; for (let i = 1; i <= Math.abs(days); i++) { const k = i * Math.sign(days); this.after(t, () => this.at(weeks, k, true)); t += 0.46; } this.after(t + 0.2, end);
  }
}

/** Years side by side; into a leap year it is two steps. */
export class YearWall extends Wall {
  private lo: number; private n: number; private cols: number; private at0: number; private sum = 0;
  constructor(ctx: Ctx, lang: Lang, private from: number, private to: number, gy: number, private known: boolean, goal = true) {
    super(ctx, lang, gy); this.lo = Math.min(from, to); this.n = Math.abs(to - from) + 1; if (this.n < 4) { this.lo -= to > from ? 0 : 4 - this.n; this.n = 4; } this.cols = this.n > 7 ? Math.ceil(this.n / 2) : this.n; this.at0 = from; const z = (this.size = this.n < 5 || (gy > 200 && this.cols < 5) ? 1.65 : 1);
    for (let i = 0; i < this.n; i++) { const y = this.lo + i, [x, v] = this.spot(y), a = this.img(x, v, y === from ? 'pin' : leap(y) ? 'yleap' : y === to && goal ? 'goal' : 'year', 10, 1.06 * z); if (goal && y === to && leap(y)) { const g = this.img(x, v - 2, 'goal', 10.2, 1.06 * z); g.alpha = 0.55; } a.angle = ((y * 37) % 5) - 2; this.txt(x, v - (y === from ? 4 : 3), String(y), 28 * z, 11, y === from ? PAL.red : PAL.ink, { font: 'num' }); if (y === from) this.txt(x, v - 46 * z, dayShort(yearDay(y), lang), (lang ? 32 : 24) * (z > 1 ? 1.3 : 1), 11, PAL.ink, { font: 'num' }); if (leap(y)) this.txt(x, v + 46 * z, '2/29', 22 * (z > 1 ? 1.3 : 1), 11, PAL.red, { font: 'num' }); }
    this.stand(...this.spot(from));
  }
  private spot(y: number): [number, number] { const i = y - this.lo, c = i % this.cols, r = Math.floor(i / this.cols), rows = Math.ceil(this.n / this.cols); return [(c - (this.cols - 1) / 2) * 97 * this.size, this.gy + ((rows - 1) / 2 - r) * 142 * (this.size > 1 ? 1.35 : 1)]; }
  private go(y: number): void { if (y === this.at0) return; for (const s of years(this.at0, y)) this.sum += s.add; this.at0 = y; const two = Math.abs(this.sum) > 0; this.hop(...this.spot(y), two); tone(this.ctx, yearDay(y)); this.onStep?.({ text: (this.sum > 0 ? '+' : this.sum < 0 ? '−' : '') + Math.abs(this.sum), w: this.known ? yearDay(y) : -1 }); }
  override touch(): void { const p = this.ctx.input.pointer; if (!this.free || !p.down || this.done) return; for (let i = 0; i < this.n; i++) { const y = this.lo + i, [x, v] = this.spot(y); if (Math.abs(p.x - x) < 47 * this.size && Math.abs(p.y - v) < 50 * this.size) { this.go(y); this.goal(); return; } } }
  private goal(): void { if (this.at0 === this.to && this.onGoal) { this.done = true; this.after(0.4, this.onGoal); } }
  nudge(x: number): void { if (!this.free || this.done || !x) return; const y = this.at0 + x; if (y < this.lo || y >= this.lo + this.n) return; this.go(y); this.goal(); }
  override lead(): [number, number][] { return [this.spot(this.from), this.spot(this.to)]; }
  override walk(end: () => void): void { this.free = false; let t = 0.5; if (this.at0 !== this.from) { this.sum = 0; this.at0 = this.from; this.hop(...this.spot(this.from), true); t = 0.7; } this.known = true; const l = years(this.from, this.to), gap = l.length > 7 ? 0.34 : 0.46; this.after(t - 0.3, () => this.onStep?.({ text: '', w: yearDay(this.from) })); for (const s of l) { this.after(t, () => this.go(s.to)); t += Math.abs(s.add) > 1 ? gap + 0.16 : gap; } this.after(t + 0.25, end); }
}

/** For far years: the sum on five notes, turned over one by one. */
export class SumWall extends Wall {
  private open = 0; private notes: Actor[] = []; private words: string[]; private hold = 0;
  constructor(ctx: Ctx, lang: Lang, private y: number, gy: number, private most = 5) { super(ctx, lang, gy); const s = sumOf(y), c = y >= 2000 ? 2000 : 1900, two = String(s.yy).padStart(2, '0'); this.words = [say(T.sBase, lang, c, dayLong(s.base, lang)), say(T.sYy, lang, two), say(T.sFour, lang, two, s.four), say(T.sSeven, lang, s.left), say(T.sEnd, lang, y, dayLong(yearDay(y), lang))]; const z = (this.size = gy > 200 ? 1.35 : 1); for (let i = 0; i < 5; i++) { const a = this.img(0, gy + (132 - i * 66) * z, 'noteback', 10 + i * 0.01, z); a.angle = ((i * 3) % 4) - 1.5; this.notes.push(a); } }
  /** Turns the next note over. */
  next(): void { if (this.open >= this.most) return; const i = this.open++, a = this.notes[i], s = sumOf(this.y); this.ctx.audio.play('flip', { volume: 0.5 }); void a.tween({ scaleY: 0.01 }, 0.1).then(() => { if (!a.alive || this.dead) return; a.setImage(pic(this.ctx, 'note')); void a.tween({ scaleY: this.size }, 0.16, 'back'); const t = this.txt(0, a.y - 3, this.words[i], 31 * this.size, 11, i === 4 ? PAL.red : PAL.ink, { room: 296 * this.size }); t.angle = a.angle; }); const w = i === 0 ? s.base : i < 4 ? -1 : yearDay(this.y); if (i === 4) tone(this.ctx, yearDay(this.y)); this.onStep?.({ text: '', w }); if (this.open >= this.most && this.onGoal) { this.done = true; this.after(0.8, this.onGoal); } }
  override touch(): void { const p = this.ctx.input.pointer; if (!this.free || !p.pressed || Math.abs(p.x) > 180 * this.size || Math.abs(p.y - this.gy) > 172 * this.size) return; if (this.ctx.time.now - this.hold < 0.25) return; this.hold = this.ctx.time.now; this.next(); }
  nudge(): void { if (this.free) this.next(); }
  override lead(): [number, number][] { return [[60, this.gy + (132 - Math.min(4, this.open) * 66) * this.size]]; }
  override walk(end: () => void): void { this.free = false; this.most = 5; let t = 0.3; for (let i = this.open; i < 5; i++) { this.after(t, () => this.next()); t += 0.75; } this.after(t + 0.3, end); }
}

/** The known days themselves, first with their blank side out. */
export class Cards extends Group {
  private list: { a: Actor; q: Day; open: boolean; s: number }[] = []; onTurn: ((left: number) => void) | null = null; limit = 99; private hold = 0;
  constructor(ctx: Ctx, lang: Lang, days: Day[], gy: number, private weekdayToo = true) { super(ctx, lang); const n = days.length, cols = n > 5 ? 4 : n, rows = Math.ceil(n / cols), s = n > 5 ? 0.8 : n > 4 ? 0.82 : n > 2 ? 1 : 1.35, px = n > 5 ? 158 : n > 4 ? 138 : n > 2 ? 172 : 250; days.forEach((q, i) => { const a = this.img(((i % cols) - (cols - 1) / 2) * px, gy + ((rows - 1) / 2 - Math.floor(i / cols)) * 164, 'card0', 10 + i * 0.01, s); a.angle = ((i * 37) % 5) - 2; this.list.push({ a, q, open: false, s }); a.onTap(() => this.turn(i)); }); }
  get left(): number { return this.list.filter((c) => !c.open).length; }
  where(): [number, number] { const c = this.list.find((q) => !q.open) ?? this.list[0]; return [c.a.x, c.a.y]; }
  turn(i: number): void {
    const c = this.list[i]; if (!c || c.open || this.limit <= 0) return; this.limit--; c.open = true; this.ctx.audio.play('flip', { volume: 0.6 }); const { a, q, s } = c;
    void a.tween({ scaleX: 0.01 }, 0.12).then(() => { if (!a.alive || this.dead) return; a.setImage(pic(this.ctx, 'card1')); void a.tween({ scaleX: s }, 0.18, 'back'); const w = weekday(q); this.txt(a.x, a.y + 20 * s, `${q.m}/${q.d}`, 48 * s, 12, PAL.ink, { font: 'num', room: 132 * s }); if (this.weekdayToo) this.txt(a.x, a.y - 44 * s, this.lang ? dayLong(w, this.lang) : dayShort(w, 0), 32 * s, 12, PAL.red, { font: 'title', room: 130 * s }); tone(this.ctx, w); this.onTurn?.(this.left); });
  }
  next(): void { if (this.ctx.time.now - this.hold < 0.2) return; this.hold = this.ctx.time.now; this.turn(this.list.findIndex((c) => !c.open)); }
  /** All that are left, one after the other. */
  rest(): void { this.limit = 99; let t = 0; this.list.forEach((c, i) => { if (!c.open) { this.after(t, () => this.turn(i)); t += 0.22; } }); }
}
export { pinOf };
