// Everything between two races: the table with ten hills, the look at the map before the start, the red and the blue
// line afterwards, the notebook, this week's race and flags of one's own.
import type { Actor, Ctx, UIInput } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { pic } from './art';
import { COURSES } from './courses';
import { INK, PAL } from './look';
import { MapView } from './mapview';
import { clock, mates, signPic } from './race';
import { PAR, cost, keep, type Run, type Save, type Thumb } from './save';
import { course, rule, sheet, type Sheet } from './sheet';
import { Page, langOf, say, type Lang, type Line } from './ui';
import { GROUND, LEARN, MATES, NAME, T, TALK, WHAT } from './words';
import { G, dist, groundAt, hash, long, pickFlags, walkTime, world, type P, type World } from './world';

export const RED: [number, number, number] = [226, 42, 34], BLUE: [number, number, number] = [42, 104, 200], VIOLET: [number, number, number] = [138, 44, 150], GLOW: [number, number, number] = [40, 200, 240];
const all = COURSES.reduce((s, c) => s + c.legs.length, 0), firstOf = (h: number): number => COURSES.slice(0, h).reduce((s, c) => s + c.legs.length, 0);

/** The lines a race leaves: drawn into a copy of the map, so they can also be drawn bit by bit. */
export function newRun(kind: Run['kind'], hill: number, set: number, flags: P[], seed: number, more: Partial<Run> = {}): Run { const w = world(COURSES[hill]), net = walkTime(w, [[0, 0], ...flags].flatMap((p, i, l) => (i ? [l[i - 1] as P, p as P] : []))), a = Math.atan2(flags[0][1], flags[0][0]); return { kind, hill, set, flags, seed, leg: 0, t: 0, x: 0, y: 0, a: hill === 0 ? a - 0.35 : a + 2.2, steps: 0, turn: 0, par: Math.round(net / COURSES[hill].ease / 5) * 5, track: [[0, 0, 0]], thumbs: [{ x: 0, y: 0, tx: 0, ty: 0, t: 0, leg: 0, at: 0, auto: true }], plan: [], blind: false, ...more }; }
export const weekNow = (): number => Math.floor((Date.now() / 864e5 + 3) / 7);
export function weekRun(n: number): Run { const hill = Math.floor(hash(n, 7, 3) * 10), w = world(COURSES[hill]); return newRun('week', hill, -1, pickFlags(w, 1000 + n, COURSES[hill].legs.length), n, { week: n }); }

/** Longest stretch on which the last print was wrong. */
export interface Astray { from: number; to: number; m: number; s: number; thumb: Thumb; off: number }
export function astray(r: Run): Astray | null { let best: Astray | null = null; const off = (t: Thumb): number => Math.hypot(t.x - t.tx, t.y - t.ty); r.thumbs.forEach((t, i) => { if (t.auto || off(t) <= 25) return; let j = i + 1; while (j < r.thumbs.length && off(r.thumbs[j]) > 25) j++; const n = r.thumbs[j], from = t.at, to = Math.min(r.track.length - 1, n ? n.at : r.track.length - 1), m = long(r.track.slice(from, to + 1).map((q) => [q[0], q[1]] as P)); if (!best || m > best.m) best = { from, to, m, s: (n ? n.t : r.t) - t.t, thumb: t, off: off(t) }; }); return best; }

export interface Result { inTime: boolean; gain: number; medal: boolean; opened: number; learned: string; first: boolean }
export function settle(ctx: Ctx, k: Save, r: Run): Result {
  const lang = langOf(ctx), w = world(COURSES[r.hill]), inTime = r.t <= r.par, mine = r.thumbs.filter((t) => !t.auto), worst = Math.max(0, ...mine.map((t) => Math.hypot(t.x - t.tx, t.y - t.ty))), medal = mine.length >= 6 && worst <= 25, gain = r.kind === 'race' ? (inTime ? 10 + 3 * r.hill : 5 + r.hill) : r.kind === 'week' ? 6 : 0; let opened = -1, first = false;
  k.thread += gain; if (r.kind === 'race') { k.ran[r.hill]++; const b = k.best[r.hill]; if (!b || r.t < b) k.best[r.hill] = Math.round(r.t); if (medal) k.medals[r.hill] = true; if (inTime && k.open === r.hill + 1) { k.open++; first = true; if (k.open < 11) opened = r.hill + 1; if (k.open > 10) k.open = 10; } k.lines[r.hill] = r.track.filter((_, i) => i % 4 === 0 || i === r.track.length - 1).map((p) => [Math.round(p[0]), Math.round(p[1])] as P); }
  if (r.kind === 'week' && r.week !== undefined) { const b = k.weeks[r.week]; if (!b || r.t < b) k.weeks[r.week] = Math.round(r.t); } if (r.kind === 'blind') { const b = k.blind[r.hill]; if (inTime && (!b || r.t < b)) k.blind[r.hill] = Math.round(r.t); }
  const a = astray(r), hill = say(COURSES[r.hill].name, lang), near = (p: P): string => { let d = 16, n = 'nothing'; for (const t of w.things) { const q = dist([t.x, t.y], p); if (t.map && WHAT[t.kind] && q < d) { d = q; n = t.kind; } } return n; }; let learned: string; const cap = (s: string): string => s.charAt(0).toUpperCase() + s.slice(1);
  if (a) { const p = near([a.thumb.x, a.thumb.y]), q = near([a.thumb.tx, a.thumb.ty]); learned = p === 'nothing' && q === 'nothing' ? say(LEARN.half, lang, hill, a.thumb.leg + 1, Math.round(a.off)) : p !== q && p !== 'nothing' && q !== 'nothing' ? say(LEARN.took, lang, hill, a.thumb.leg + 1, say(WHAT[q], lang), say(WHAT[p], lang), Math.round(a.off)) : say(LEARN.off, lang, hill, a.thumb.leg + 1, '', say(WHAT[q === 'nothing' ? p : q], lang), Math.round(a.off)); }
  else if (!mine.length) learned = say(LEARN.never, lang, hill, Math.max(0, Math.round(long(r.track.map((q) => [q[0], q[1]] as P)) - long([[0, 0], ...r.flags])))); else learned = say(LEARN.good, lang, hill, mine.length, Math.round(worst)); learned = cap(learned); k.notes.unshift(learned); k.notes.length = Math.min(k.notes.length, 40); k.run = null; keep(ctx, k); return { inTime, gain, medal, opened, learned, first };
}

export function backdrop(ctx: Ctx): Actor { const f = ctx.screen.full, a = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'vista'), layer: -60 }); a.scaleX = a.scaleY = Math.max(f.width / 1700, f.height / 960); return a; }
const point = (p: Page): void => { if (p.ctx.input.device !== 'touch') p.point(); };

// ───────── The table with the hills ─────────
export class Desk {
  private p!: Page; private lang: Lang;
  constructor(readonly ctx: Ctx, readonly k: Save, private at: number, readonly to: { go(hill: number, blind: boolean): void; book(): void; week(): void; own(): void; title(): void }) { this.lang = langOf(ctx); this.draw(); }
  private draw(place = -1): void {
    this.p?.kill(); const { ctx, k, lang, to } = this, p = this.p = new Page(ctx, 20).awake(), at = this.at, c = COURSES[at], left = -ctx.screen.full.width / 2 + 90 > -560 ? -550 : -550; void left;
    COURSES.forEach((q, i) => { const x = -478 + (i % 2) * 318, y = 262 - Math.floor(i / 2) * 104, open = i < k.open; p.button(x, y, 306, 94, '', () => { if (!open) { ctx.audio.play('no', { volume: 0.4 }); this.tell(say(T.need, lang, say(COURSES[i - 1].name, lang))); return; } this.at = i; this.draw(i); }, i === at ? 'on' : open ? 'side' : 'dull'); p.text(x - 134, y + 14, `${i + 1}`, 30, open ? PAL.violet : '#8a8f94', { align: 'left', font: 'title' }); p.text(x - (i > 8 ? 88 : 98), y + 16, say(q.name, lang), 27, open ? INK : '#6f767c', { align: 'left', room: 186 }); if (!open) p.image(x + 120, y, pic(ctx, 'icon.lock'), 0.9, 4); else { p.text(x - 98, y - 20, k.best[i] ? say(T.best, lang, clock(k.best[i]!)) : say(T.len, lang, Math.round(long([[0, 0], ...q.legs.map((l) => [l.x, l.y] as P)]) / 10) * 10, q.legs.length), 23, PAL.soft, { align: 'left', room: 190 }); if (k.medals[i]) p.image(x + 122, y, pic(ctx, 'icon.medal'), 1, 4); else if (k.best[i] && k.best[i]! <= PAR[i]) p.image(x + 122, y, pic(ctx, 'icon.tick'), 0.9, 4); } });
    p.panel(330, 106, 560, 416); p.text(330, 262, say(c.name, lang), 46, PAL.violet, { font: 'title', room: 500 }); p.text(330, 184, say(c.about, lang), 27, INK, { wrap: 490 }); p.text(330, 112, say(T.len, lang, Math.round(long([[0, 0], ...c.legs.map((l) => [l.x, l.y] as P)]) / 10) * 10, c.legs.length) + '　' + say(T.set, lang, (k.ran[at] % 3) + 1), 25, PAL.soft); p.text(330, 76, say(T.par, lang, clock(PAR[at])) + (k.best[at] ? '　' + say(T.best, lang, clock(k.best[at]!)) : ''), 25, PAL.soft); const go = p.size; const mine = k.run && k.run.hill === at && k.run.kind === 'race'; p.button(k.ended ? 252 : 330, -26, k.ended ? 340 : 420, 104, say(mine ? T.resume : T.go, lang), () => to.go(at, false), 'main', 40); if (k.ended) p.button(518, -26, 170, 104, say(T.noneed, lang) + (k.blind[at] ? '\n' + clock(k.blind[at]!) : ''), () => to.go(at, true), 'side', 24);
    const lv = k.lv, price = cost(lv); p.button(-319, -272, 624, 96, '', () => { if (lv >= 8) return; if (k.thread < price) { ctx.audio.play('no', { volume: 0.4 }); this.tell(say(T.short, lang, price - k.thread)); return; } k.thread -= price; k.lv++; ctx.audio.play('sew', { volume: 0.7 }); keep(ctx, k); this.draw(p.place); }, lv < 8 && k.thread >= price ? 'gold' : 'side'); p.image(-580, -272, pic(ctx, 'icon.shoe'), 1.25, 4); for (let i = 0; i < 8; i++) p.image(-524 + i * 22, -256, pic(ctx, i < lv ? 'icon.thread' : 'icon.minus'), i < lv ? 0.5 : 0.36, 4); p.text(-536, -290, say(lv >= 8 ? T.shoesFull : T.shoesUp, lang), 24, INK, { align: 'left', room: 330 }); p.image(-160, -272, pic(ctx, 'icon.thread'), 0.95, 4); p.text(-128, -271, lv >= 8 ? `${k.thread}` : `${k.thread} / ${price}`, 30, INK, { align: 'left', room: 110 });
    ([[T.book, 'icon.book', () => to.book(), true], [T.week, 'icon.week', () => to.week(), k.open > 2], [T.own, 'icon.pen', () => to.own(), k.open > 3]] as [Line, string, () => void, boolean][]).forEach(([l, im, fn, open], i) => { const x = 128 + i * 202; p.button(x, -236, 190, 168, '', () => { if (open) fn(); else { ctx.audio.play('no', { volume: 0.4 }); this.tell(say(T.need, lang, say(COURSES[i === 1 ? 1 : 2].name, lang))); } }, open ? 'side' : 'dull'); p.image(x, -212, pic(ctx, open ? im : 'icon.lock'), 1.5, 4); p.text(x, -288, say(l, lang), 25, open ? INK : '#6f767c', { room: 172 }); }); p.first(place >= 0 ? place : go); p.back = to.title; point(p);
  }
  private told: Actor[] = []; private toldFor = 0;
  private tell(s: string): void { for (const a of this.told) a.kill(); const t = this.p.text(330, -112, s, 26, PAL.red, { room: 520 }); this.told = [t]; this.toldFor = 3; }
  update(dt: number): void { this.p.update(dt); if (this.toldFor > 0 && (this.toldFor -= dt) <= 0) { for (const a of this.told) a.kill(); this.told = []; } }
  kill(): void { this.p.kill(); }
}

// ───────── Before the start ─────────
/** The very first leg: the map shows only the start, one flag and what stands beside it. */
export const fresh = (k: Save, r: Run): boolean => r.hill === 0 && r.kind === 'race' && !k.best[0] && r.leg === 0;
export class Plan {
  private p: Page; private map: MapView; private base: Sheet;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly r: Run, go: () => void, back: () => void) {
    const lang = langOf(ctx), c = COURSES[r.hill], p = this.p = new Page(ctx, 60).awake(), n = k.ran[r.hill], list = TALK[c.id], [who, line] = r.kind === 'race' ? list[n % list.length] : list[1]; const new1 = fresh(k, r), flags = new1 ? r.flags.slice(0, 1) : r.flags; this.base = course(sheet(world(c), 2.4, new1 ? flags[0] : null), flags); this.map = new MapView(ctx, { ...this.base, d: this.base.d.slice() }, -236, 0, 770, 660, 20); this.map.fit([[0, 0], ...flags]); this.map.setFlags(flags); this.map.lo = 0.6;
    this.map.onDraw = (q, first) => { if (first || !r.plan.length) r.plan.push([]); const l = r.plan[r.plan.length - 1], b = l[l.length - 1]; if (b && dist(b, q) < 3) return; l.push([Math.round(q[0]), Math.round(q[1])]); if (b) { rule(this.map.sheet, [b, q], 1.8, VIOLET, 0.8); this.map.touch(); } };
    p.panel(402, 196, 452, 292, 'card'); p.image(252, 268, pic(ctx, `face.${who}`), 0.78); p.text(470, 304, say(NAME[who], lang), 25, PAL.violet, { room: 250 }); p.text(470, 262, say(c.name, lang), 27, INK, { font: 'title', room: 270 }); p.text(402, 138, say(line, lang), 24, INK, { wrap: 410, room: 420 }); p.text(402, 6, say(T.plan, lang), 25, INK, { wrap: 430 }); p.panel(402, 6, 452, 84, 'note', -1); p.text(402, -78, say(T.par, lang, clock(r.par)), 30, PAL.violet); p.panel(402, -78, 300, 50, 'note', -1); p.button(402, -186, 420, 116, say(T.go, lang), go, 'main', 44); p.button(296, -298, 208, 82, say(T.back, lang), back, 'side', 28); p.button(508, -298, 208, 82, say(T.wipe, lang), () => { r.plan = []; this.map.sheet.d.set(this.base.d); this.map.touch(); }, 'side', 28); p.back = back; point(p);
  }
  update(dt: number): void { const { input } = this.ctx; if (input.pressed('bigger')) this.map.zoomBy(1.25); if (input.pressed('smaller')) this.map.zoomBy(0.8); if (input.down('turnl')) this.map.turnBy(-dt * 1.4); if (input.down('turnr')) this.map.turnBy(dt * 1.4); this.map.update(dt); this.p.update(dt); }
  kill(): void { this.map.kill(); this.p.kill(); }
}

// ───────── Afterwards: red and blue ─────────
export class After {
  private p: Page; private map: MapView; private base: Sheet; private at = 1; private age = 0; private wrong: Astray | null; private done = false; private mate = -1; private w: World; private lang: Lang; private btn: Actor | null = null;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly r: Run, readonly s: Result, readonly to: { again(): void; desk(): void; end: (() => void) | null }) {
    const lang = this.lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(), c = COURSES[r.hill]; this.w = world(c); this.wrong = astray(r); this.base = course(sheet(this.w), r.flags); for (const l of r.plan) rule(this.base, l, 1.5, VIOLET, 0.55); this.map = new MapView(ctx, { ...this.base, d: this.base.d.slice() }, -236, 0, 770, 660, 20); this.map.setFlags(r.flags); this.map.fit([[0, 0], ...r.flags, ...r.track.filter((_, i) => i % 12 === 0).map((q) => [q[0], q[1]] as P)]); this.map.lo = 0.6;
    p.panel(402, 168, 452, 348, 'card'); p.text(402, 306, say(c.name, lang), 36, PAL.violet, { font: 'title', room: 420 }); p.text(402, 250, clock(r.t), 60, s.inTime ? PAL.good : INK, { font: 'title' }); p.text(402, 200, say(T.par, lang, clock(r.par)), 25, PAL.soft); p.text(402, 146, s.inTime ? say(T.inTime, lang) : say(T.over, lang), 25, INK, { wrap: 420 }); p.text(402, 88, s.opened > 0 ? say(T.opened, lang, say(COURSES[s.opened].name, lang)) : !s.inTime && r.kind === 'race' && k.open === r.hill + 1 && r.hill < 9 ? say(T.overNext, lang, clock(r.par)) : say(T.after, lang), 24, s.opened > 0 ? PAL.good : PAL.soft, { wrap: 420 }); if (s.gain) { p.image(312, 28, pic(ctx, 'icon.thread'), 0.8); p.text(420, 28, say(T.thread, lang, s.gain), 28, INK, { room: 150 }); }
    p.panel(402, -84, 452, 136, 'note'); const lines = s.medal ? say(T.medal, lang, r.thumbs.filter((t) => !t.auto).length) : this.wrong ? say(T.drift, lang, Math.round(this.wrong.m), clock(this.wrong.s)) : r.thumbs.some((t) => !t.auto) ? say(T.sure, lang) : s.learned; p.text(s.medal ? 436 : 402, -84, lines, 25, INK, { wrap: s.medal ? 330 : 410 }); if (s.medal) p.image(220, -84, pic(ctx, 'icon.medal'), 1.2, 4);
    p.button(402, -210, 420, 96, say(to.end ? T.next : T.desk, lang), to.end ?? to.desk, 'main', 38); p.button(296, -308, 208, 78, say(T.again, lang), to.again, 'side', 25); this.btn = p.button(508, -308, 208, 78, '', () => this.other(), 'side', 24); this.label(); p.back = to.desk; point(p);
  }
  private word: Actor | null = null;
  private label(): void { this.word?.kill(); const m = this.mate < 0 ? null : MATES[mates(this.w, this.r.set, this.r.seed)[0].who]; this.word = this.p.text(508, -306, this.mate < 0 ? say(T.mate, this.lang, say(MATES[mates(this.w, this.r.set, this.r.seed)[0].who], this.lang)) : say(T.mine, this.lang), 24, INK, { room: 190 }); void m; void this.btn; }
  /** Shows a fellow runner's line in green, or takes it away again. */
  private other(): void { this.mate = this.mate < 0 ? 0 : -1; this.label(); this.at = this.r.track.length; this.redraw(); }
  private redraw(): void { const s = this.map.sheet; s.d.set(this.base.d); if (this.mate >= 0) rule(s, mates(this.w, this.r.set, this.r.seed)[0].pts, 1.8, [40, 140, 80], 0.9); this.red(1, this.r.track.length); this.finish(); this.map.touch(); }
  private red(a: number, b: number): void { const t = this.r.track; if (b - a < 1) return; rule(this.map.sheet, t.slice(Math.max(0, a - 1), b).map((q) => [q[0], q[1]] as P), 2, RED, 0.95); }
  private finish(): void { const { r } = this, s = this.map.sheet; if (this.wrong) { rule(s, r.track.slice(this.wrong.from, this.wrong.to + 1).map((q) => [q[0], q[1]] as P), 6, GLOW, 0.55); this.red(this.wrong.from + 1, this.wrong.to + 1); } for (const t of r.thumbs) if (!t.auto && Math.hypot(t.x - t.tx, t.y - t.ty) > 8) rule(s, [[t.x, t.y], [t.tx, t.ty]], 1.1, BLUE, 0.9, 5, 4); this.map.setMarks(r.thumbs.filter((t) => !t.auto).map((t) => ({ image: 'thumb', at: [t.x, t.y] as P, size: 0.55 }))); this.done = true; }
  update(dt: number): void {
    this.age += dt; const { input } = this.ctx, t = this.r.track; if (input.pressed('bigger')) this.map.zoomBy(1.25); if (input.pressed('smaller')) this.map.zoomBy(0.8);
    if (!this.done && this.age > 0.5) { const n = Math.min(t.length, Math.ceil(((this.age - 0.5) / 6.5) * t.length)); if (n > this.at) { this.red(this.at, n); const list = this.r.thumbs.filter((q) => !q.auto && q.at < n); this.map.setMarks([...list.map((q) => ({ image: 'thumb', at: [q.x, q.y] as P, size: 0.55 })), { image: 'spot', at: [t[n - 1][0], t[n - 1][1]] as P, size: 0.4 }]); this.at = n; this.map.touch(); } if (n >= t.length) { this.finish(); this.map.touch(); this.ctx.audio.play(this.s.medal ? 'medal' : this.s.first ? 'opened' : 'thumb', { volume: 0.6 }); } } this.map.update(dt); this.p.update(dt);
  }
  kill(): void { this.map.kill(); this.p.kill(); }
}

// ───────── The notebook ─────────
export class Book {
  private p!: Page; private tab = 0; private leaf = 0;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly back: () => void) { this.draw(); }
  private draw(place = 0): void {
    this.p?.kill(); const { ctx, k } = this, lang = langOf(ctx), p = this.p = new Page(ctx, 20).awake(); p.panel(0, -8, 1240, 660); ([T.finds, T.notes, T.signs] as Line[]).forEach((l, i) => p.button(-420 + i * 290, 262, 276, 74, say(l, lang), () => { this.tab = i; this.leaf = 0; this.draw(i); }, i === this.tab ? 'on' : 'side', 26)); p.button(500, 262, 190, 74, say(T.back, lang), this.back, 'main', 28); let leaves = 1;
    if (this.tab === 0) { leaves = 10; const h = this.leaf, c = COURSES[h], n = firstOf(h); p.text(-560, 186, `${say(c.name, lang)}　${c.legs.filter((_, i) => k.finds.includes(n + i)).length}/${c.legs.length}`, 32, PAL.violet, { align: 'left', font: 'title' }); p.text(560, 186, `${k.finds.length}/${all}`, 28, PAL.soft, { align: 'right' }); c.legs.forEach((l, i) => { const got = k.finds.includes(n + i), y = 130 - i * 48; p.text(-560, y, `${i + 1}  ${say(l.name, lang)}`, 25, got ? INK : PAL.soft, { align: 'left', room: 420 }); p.text(-120, y, got ? say(l.find, lang) : say(T.notYet, lang), 25, got ? INK : '#a59f92', { align: 'left', room: 700 }); }); }
    else if (this.tab === 1) { leaves = Math.max(1, Math.ceil(k.notes.length / 5)); const list = k.notes.slice(this.leaf * 5, this.leaf * 5 + 5); if (!list.length) p.text(0, 40, say(T.empty, lang), 28, PAL.soft); list.forEach((s, i) => { p.text(0, 170 - i * 82, s, 25, INK, { wrap: 1120 }); }); }
    else { const kinds = [...GROUND.map((g) => g[0]), ...Object.keys(WHAT).filter((q) => k.seen.includes(q) && !['geese'].includes(q))]; leaves = Math.ceil(kinds.length / 18); kinds.slice(this.leaf * 18, this.leaf * 18 + 18).forEach((q, i) => { const x = -420 + (i % 3) * 400, y = 172 - Math.floor(i / 3) * 74, g = GROUND.find((v) => v[0] === q); p.panel(x - 110, y, 84, 66, 'paper', 1); p.image(x - 110, y, g ? groundPic(ctx, q) : signPic(ctx, q), g ? 1 : 0.8, 3); p.text(x - 56, y, say(g ? g[1] : WHAT[q], lang), 25, INK, { align: 'left', room: 230 }); }); }
    if (leaves > 1) { p.button(-110, -286, 100, 74, '', () => { this.leaf = (this.leaf + leaves - 1) % leaves; this.draw(p.place); }, 'side'); p.text(-110, -284, '<', 36); p.text(0, -286, `${this.leaf + 1} / ${leaves}`, 26, PAL.soft); p.button(110, -286, 100, 74, '', () => { this.leaf = (this.leaf + 1) % leaves; this.draw(p.place); }, 'side'); p.text(110, -284, '>', 36); } p.first(place); p.back = this.back; point(p);
  }
  update(dt: number): void { this.p.update(dt); } kill(): void { this.p.kill(); }
}
const grounds = new Set<string>();
/** A small piece of map with one kind of line or ground on it. */
function groundPic(ctx: Ctx, kind: string): string {
  const id = 'ground.' + kind; if (grounds.has(id)) return id; const W = 150, H = 112, land = kind === 'open' ? [252, 214, 118] : kind === 'thicket' ? [104, 184, 112] : [255, 254, 248], m: Sheet = { s: 1.9, w: W, h: H, d: new Uint8Array(W * H * 4), x0: 0, y1: H / 1.9 }; for (let i = 0; i < W * H; i++) { m.d.set([land[0], land[1], land[2], 255], i * 4); if (kind === 'marsh' && ((i / W) | 0) % 12 < 3) m.d.set([40, 140, 204, 255], i * 4); }
  if (!['open', 'wood', 'thicket', 'marsh'].includes(kind)) { const pts: P[] = Array.from({ length: 17 }, (_, i) => [i * 5, 28 + Math.sin(i * 0.5) * 8] as P); if (kind === 'height') for (const o of [-12, -4, 4, 12]) rule(m, pts.map((q) => [q[0], q[1] + o] as P), 1.3, [166, 92, 36]); else edgePic(m, kind, pts); } paint(ctx).write(id, { width: W, height: H, data: new Uint8ClampedArray(m.d) }, { width: 76, height: 57 }); grounds.add(id); return id;
}
import { edge as edgePic0 } from './sheet';
const edgePic = (m: Sheet, kind: string, pts: P[]): void => edgePic0(m, { kind, pts, map: true, real: true });

// ───────── This week ─────────
export class Weeks {
  private p: Page;
  constructor(readonly ctx: Ctx, k: Save, go: (n: number) => void, back: () => void) { const lang = langOf(ctx), p = this.p = new Page(ctx, 20).awake(), now = weekNow(); p.panel(0, 0, 1180, 640); p.text(0, 262, say(T.week, lang), 44, PAL.violet, { font: 'title' }); p.text(0, 206, say(T.weekSay, lang), 26, INK, { room: 1100 }); for (let i = 0; i < 11; i++) { const n = now - i, hill = Math.floor(hash(n, 7, 3) * 10), big = i === 0, x = big ? 0 : -432 + ((i - 1) % 5) * 216, y = big ? 116 : -20 - Math.floor((i - 1) / 5) * 114; p.button(x, y, big ? 640 : 206, big ? 112 : 104, '', () => go(n), big ? 'main' : 'side'); p.text(x, y + (big ? 20 : 24), say(big ? T.week : T.weekN, lang, n - 2900) + (big ? '　' + say(COURSES[hill].name, lang) : ''), big ? 34 : 24, big ? PAL.cream : PAL.soft, { room: big ? 600 : 190 }); p.text(x, y - (big ? 26 : 16), big ? say(T.len, lang, Math.round(long([[0, 0], ...COURSES[hill].legs.map((l) => [l.x, l.y] as P)]) / 10) * 10, COURSES[hill].legs.length) + (k.weeks[n] ? '　' + say(T.best, lang, clock(k.weeks[n])) : '') : k.weeks[n] ? clock(k.weeks[n]) : say(COURSES[hill].name, lang), 24, big ? PAL.cream : INK, { room: big ? 600 : 190 }); } p.button(0, -266, 300, 78, say(T.back, lang), back, 'side', 28); p.back = back; point(p); }
  update(dt: number): void { this.p.update(dt); } kill(): void { this.p.kill(); }
}

// ───────── Flags of one's own ─────────
export const pack = (o: { hill: number; flags: P[] }): string => { const w = world(COURSES[o.hill]), b = (v: number): string => Math.max(0, Math.round(v)).toString(36).padStart(2, '0'); return 'abcdefghij'[o.hill] + o.flags.map((p) => b(p[0] - w.x0) + b(p[1] - w.y0)).join(''); };
export function unpack(s: string): { hill: number; flags: P[] } | null { const t = s.trim().toLowerCase().replace(/\s/g, ''), hill = 'abcdefghij'.indexOf(t[0] ?? '?'), n = (t.length - 1) / 4; if (hill < 0 || !Number.isInteger(n) || n < 4 || n > 8 || !/^[a-z0-9]+$/.test(t)) return null; const w = world(COURSES[hill]), flags: P[] = []; for (let i = 0; i < n; i++) flags.push([parseInt(t.slice(1 + i * 4, 3 + i * 4), 36) + w.x0, parseInt(t.slice(3 + i * 4, 5 + i * 4), 36) + w.y0]); return flags.every((p, i) => fits(w, p, i ? flags[i - 1] : [0, 0])) ? { hill, flags } : null; }
const fits = (w: World, p: P, before: P): boolean => { const g = groundAt(w, p[0], p[1]); return p[0] > w.x0 + 8 && p[1] > w.y0 + 8 && p[0] < w.x0 + w.w - 8 && p[1] < w.y0 + w.h - 8 && g !== G.water && g !== G.cliff && dist(p, before) >= 58; };
export class Own {
  private p!: Page; private map: MapView | null = null; private field: UIInput | null = null; private lang: Lang; private note = '';
  constructor(readonly ctx: Ctx, readonly k: Save, readonly go: (flags: P[], hill: number) => void, readonly back: () => void) { this.lang = langOf(ctx); this.draw(); }
  private paper(): Sheet { const s = sheet(world(COURSES[this.k.own.hill])); return this.k.own.flags.length ? course(s, this.k.own.flags) : s; }
  private draw(place = -1): void {
    this.p?.kill(); const { ctx, k, lang } = this, o = k.own, p = this.p = new Page(ctx, 60).awake(), w = world(COURSES[o.hill]); if (!this.map) { this.map = new MapView(ctx, this.paper(), -236, 0, 770, 660, 20); this.map.lo = 0.6; this.map.fit([[w.x0 + 40, w.y0 + 40], [w.x0 + w.w - 40, w.y0 + w.h - 40]]); this.map.onTap = this.map.onHold = (q) => this.tap(q); } else { this.map.sheet = this.paper(); this.map.touch(); } this.map.setFlags(o.flags);
    const turn = (d: number): void => { o.hill = (o.hill + d + k.open) % k.open; o.flags = []; this.map?.kill(); this.map = null; this.note = ''; this.draw(p.place); }; p.button(214, 296, 76, 80, '', () => turn(-1), 'side'); p.text(214, 298, '<', 36); p.button(590, 296, 76, 80, '', () => turn(1), 'side'); p.text(590, 298, '>', 36); p.panel(402, 296, 288, 80, 'note'); p.text(402, 296, say(COURSES[o.hill].name, lang), 28, INK, { font: 'title', room: 260 }); p.panel(402, 194, 452, 96, 'note'); p.text(402, 194, this.note || say(T.ownSay, lang), 25, this.note ? PAL.red : INK, { wrap: 420 });
    const ok = o.flags.length >= 4, run = p.size; p.button(402, 82, 420, 100, say(T.ownRun, lang) + `　${o.flags.length}/8`, () => { if (ok) this.go(o.flags.map((q) => [...q] as P), o.hill); else ctx.audio.play('no', { volume: 0.4 }); }, ok ? 'main' : 'dull', 34); if (ok) { p.panel(402, -24, 452, 84, 'card'); p.text(402, -6, say(T.ownCode, lang), 24, PAL.soft); p.text(402, -40, pack(o), 24, INK, { room: 430 }); } p.text(402, -98, say(T.ownType, lang), 25, INK); p.panel(402, -98, 452, 46, 'note', -1); this.field ??= ctx.ui.input({ anchor: 'center', dx: 402, dy: -154, width: 420, height: 56, size: 26, max: 40, color: INK, background: '#fffdf4', onEnter: () => this.read() }); p.button(296, -228, 208, 76, 'OK', () => this.read(), 'side', 28); p.button(508, -228, 208, 76, say(T.wipe, lang), () => { o.flags = []; this.note = ''; this.draw(p.place); }, 'side', 26); p.button(402, -314, 420, 74, say(T.back, lang), this.back, 'side', 28); p.first(place < 0 ? run : place); p.back = this.back; point(p);
  }
  private tap(q: P): void { const { k, ctx } = this, o = k.own, w = world(COURSES[o.hill]); let at: P = q, d = 14; for (const t of w.things) if (t.map && t.real && t.kind !== 'start') { const e = dist([t.x, t.y], q); if (e < d) { d = e; at = [t.x, t.y]; } } const hit = o.flags.findIndex((f) => dist(f, q) < 14); if (hit >= 0) { o.flags.splice(hit); this.note = ''; } else if (o.flags.length >= 8) { ctx.audio.play('no', { volume: 0.4 }); return; } else if (!fits(w, at, o.flags[o.flags.length - 1] ?? [0, 0])) { this.note = say(T.ownNear, this.lang); ctx.audio.play('no', { volume: 0.4 }); } else { o.flags.push([Math.round(at[0]), Math.round(at[1])]); this.note = ''; ctx.audio.play('thumb', { volume: 0.6 }); } keep(ctx, k); this.draw(this.p.place); }
  private read(): void { const v = unpack(this.field?.value ?? ''); if (!v) { this.note = say(T.ownBad, this.lang); this.ctx.audio.play('no', { volume: 0.4 }); this.draw(this.p.place); return; } this.k.own = v; this.note = ''; this.map?.kill(); this.map = null; this.draw(); }
  update(dt: number): void { const { input } = this.ctx; if (!this.field?.focused) { const l = input.stick('look'); if (this.map && input.device === 'pad' && Math.hypot(l.x, l.y) > 0.2) { this.map.aiming = true; this.map.pan(-l.x * dt * 400, -l.y * dt * 400); } if (input.pressed('map') && this.map?.aiming) this.tap(this.map.centre()); if (input.pressed('bigger')) this.map?.zoomBy(1.25); if (input.pressed('smaller')) this.map?.zoomBy(0.8); this.p.update(dt); } this.map?.update(dt); }
  kill(): void { this.map?.kill(); this.field?.remove(); this.p.kill(); }
}

// ───────── The map that took thirty years ─────────
export class End {
  private p: Page; private age = 0; private last: Actor;
  constructor(readonly ctx: Ctx, k: Save, go: () => void) {
    const lang = langOf(ctx), p = this.p = new Page(ctx, 20).awake(); p.panel(0, 88, 1200, 500, 'paper'); let last: Actor | null = null; COURSES.forEach((c, i) => { const w = world(c), s = Math.min(218 / w.w, 212 / w.h) * 1.6, m = sheet(w, s); if (k.lines[i].length > 1) rule(m, k.lines[i], 1.8, RED, 0.95); const id = `end.${i}`; paint(ctx).write(id, { width: m.w, height: m.h, data: new Uint8ClampedArray(m.d) }, { width: m.w / 1.6, height: m.h / 1.6 }); const a = p.image(-460 + (i % 5) * 230, 202 - Math.floor(i / 5) * 228, id, 1, 2); if (i === 9) { a.alpha = 0; last = a; } }); this.last = last!;
    p.image(-540, -240, pic(ctx, 'face.afan'), 1.05); p.panel(40, -222, 940, 104, 'note'); p.text(40, -200, say(T.end, lang), 32, PAL.violet, { font: 'title', room: 900 }); p.text(40, -244, say(T.endSay, lang), 24, INK, { room: 900 }); p.text(-120, -312, say(T.total, lang, (k.dist / 1000).toFixed(1), k.prints), 25, INK, { room: 560 }); p.panel(-120, -312, 600, 52, 'note', -1); p.button(400, -314, 260, 76, say(T.desk, lang), go, 'main', 32); point(p);
  }
  update(dt: number): void { const was = this.age; this.age += dt; if (this.age > 1.4) { if (was <= 1.4) this.ctx.audio.play('opened', { volume: 0.7 }); this.last.alpha = Math.min(1, (this.age - 1.4) / 2.2); } this.p.update(dt); }
  kill(): void { this.p.kill(); }
}
