// What lies over the picture while one plays: one small slip with life, breath, the steelyard, broth and weight; the name and life of a boss;
// what the hand can do, places entered, dying. Quiet, at the edges, nothing that blinks. All that is painted here is one draw, each piece of text one more.

import { flask as flaskOf, levelPrice, tables } from './gear/gear';
import { FAINT, INK, L, type Screen } from './kit';
import { large, Slip, Stroke, Yard, type Bit } from './slips';
import type { Body } from './types';
import type { World } from './world';

/** A stroke, and a paler one below that dries later, so that one sees how much was lost. */
class Life {
  private a: Stroke; private late: Stroke; private was = 1; private wait = 0;
  constructor(p: Slip, name: 'red' | 'grey', l: number, t: number, w: number, h: number) { p.pic('pale', l, t, w, h, 0.9); this.late = new Stroke(p, name, l, t, w, h, 0.34); this.a = new Stroke(p, name, l, t, w, h); }
  set(k: number, dt: number): void { k = Math.max(0, Math.min(1, k)); if (k < this.was) { this.wait -= dt; if (this.wait <= 0) this.was = Math.max(k, this.was - dt * 0.6); } else { this.was = k; this.wait = 0.5; } this.a.set(k); this.late.set(this.was); }
}
/** A slip that comes when it has something to say and goes when it has not. */
class Note { slip: Slip | null = null; said = ''; private make: (text: string) => Slip; constructor(make: (text: string) => Slip) { this.make = make; } set(text: string): void { if (text === this.said) return; this.said = text; this.slip?.go(); this.slip = text ? this.make(text).come() : null; } }

const gearSort = (id: string): string => tables().weapons[id]?.sort ?? '';
/** Lessons, the most pressing ones first. */
const ORDER = ['move', 'look', 'light', 'roll', 'drink', 'lock', 'guard', 'parry', 'heavy'].map((t) => 'try-' + t);
/** The round buttons bear their names: with a finger these say what for. */
const BORNE = ['try-light', 'try-lock', 'try-heavy', 'try-guard'];
/** The places whose names are written by hand. */
const HAND: Record<string, string> = { gate: 'place', field: 'field', pillar: 'pillar' };

export class Hud {
  private s: Screen; private w: World; private p: Slip; private stop: Slip; private life: Life; private breath: Life; private yard: Yard; private digits: Bit[][] = [[], [], []]; private shown = ['', '', '']; private flask: Bit; private scrap: Bit; private pillow: Bit; private u: number; private kx = 0; private on = true;
  private boss: { slip: Slip; life: Life; body: Body } | null = null; private hint: Note; private told: Note; private lesson: Note; private mood: Note; private saidT = 0; private gradeT = 0;
  /** Set by what makes the hero: burden from 0 upwards, 1 is all he can bear. */
  burden = 0;
  /** What is being learned: what it says, and the mark under which it counts as learned. */
  private tries: string[] = []; private known: Set<string>;

  constructor(s: Screen, w: World, known: string[], pause: () => void, read: unknown = null) {
    if (read && typeof read === 'object') for (const [t, n] of Object.entries(read)) if (typeof n === 'number' && n > 0) this.read[t] = n;
    this.s = s; this.w = w; this.known = new Set(known); const touch = s.touch, u = this.u = touch ? 1.32 : 1, e = s.edge, W = 332 * u, H = 112 * u;
    const p = this.p = new Slip(s, e.l + (touch ? 18 : 22) + W / 2, e.t - (touch ? 14 : 18) - H / 2, W, H, -0.7, L.hud); p.pic('slip', 0, 0, W, H);
    this.life = new Life(p, 'red', 16 * u, 11 * u, 226 * u, 20 * u); this.breath = new Life(p, 'grey', 16 * u, 33 * u, 190 * u, 11 * u); this.yard = new Yard(p, 14 * u, 43 * u, 236 * u);
    const z = 26 * u, x = 254 * u; this.flask = p.pic('h-flask', x, 9 * u, z, z); this.scrap = p.pic('h-crumb', x, 40 * u, z, z); this.pillow = p.pic('h-pillow', x, 40 * u, z, z); p.pic('stone', x + 2 * u, 71 * u, 22 * u, 22 * u); this.counted(); p.all();
    const mid = touch ? -26 : 0, note = (text: string, y: number, size: number, more = 0, turn = 0.4): Slip => { const q = new Slip(s, mid, y, 200, size * 2 + 6, turn, L.hud, [0, -16, 1]), b = q.word(0, 0, text, size, INK, { at: 1 }), w = Math.min(900, b.w + 64 + more); q.drop(b); q.w = w; q.pic('slip', 0, 0, w, q.h); q.mid(26, 0, w - 52, q.h - 5, text, size); return q; };
    this.hint = new Note((t) => { const q = note(t, this.hintY, touch ? 30 : 22, 10); q.zone(-20, -14, q.w + 40, q.h + 28, () => { w.wantUse = true; }); return q; });
    this.told = new Note((t) => note(t, this.low, touch ? 28 : 22, 0, -0.5));
    this.lesson = new Note((t) => { const size = touch ? 27 : 20, q = new Slip(s, 0, 0, 200, size * 2 + 6, 0.5, L.hud, [30, 0, 1]), b = q.word(0, 0, t, size, INK, { at: 1 }), most = touch ? 560 : 600, w = Math.min(most, b.w + 58), two = b.w + 58 > most; q.drop(b); q.w = w; if (two) q.h = size * 3.6; q.x = e.r - (touch ? 246 : 96) - w / 2; q.y = e.t - 20 - q.h / 2; q.pic('slip', 0, 0, w, q.h); if (two) { const m = q.fit(w / 2, 0, w - 50, q.h - 10, t, size, INK, { at: 1 }); m.y = q.h / 2 - 3; q.lay(m); } else q.mid(24, 0, w - 48, q.h - 5, t, size); return q; });
    this.mood = new Note((t) => { const size = touch ? 27 : 20, q = new Slip(s, 0, p.y - H / 2 - size - 10, 200, size * 2, 0.6, L.hud, [-20, 0, 1]), b = q.word(0, 0, t, size, INK, { at: 1 }), w = b.w + 44; q.drop(b); q.w = w; q.x = p.x - W / 2 + 12 + w / 2; q.pic('tab', 0, 0, w, q.h); q.mid(14, 0, w - 28, q.h - 4, t, size); return q; });
    // By touch the corner belongs to the topmost round button, the one for throwing: a finger there must not stop the game as well.
    const b = touch ? 62 : 46, m = this.stop = new Slip(s, e.r - (touch ? 170 : 20) - b / 2, e.t - 18 - b / 2, b, b, 1, L.hud); m.pic('chip', 0, 0, b, b); for (const k of [0.27, 0.53]) m.pic('tally', b * k, b * 0.2, b * 0.2, b * 0.6); m.zone(-14, -18, b + 24, b + 24, pause); m.all();
  }
  private count(i: number, y: number, n: number, on = true): void { const t = on ? String(n) : ''; if (t === this.shown[i]) return; this.shown[i] = t; this.p.drop(...this.digits[i]); this.digits[i] = on ? this.p.number(283 * this.u, y * this.u, n, (t.length > 3 ? 15 : 18) * this.u) : []; }
  /** Above the hint, or above the slip of a boss. */
  private get low(): number { const tops = this.s.open ? [] : [this.sale?.slip, this.by].flatMap((o) => (o?.alive ? [o.y + o.h / 2] : [])); if (tops.length) return Math.max(...tops) + 40; return this.boss ? this.hintY + 64 : this.s.touch ? this.hintY + 78 : -258; }
  /** Where the slip that says what the hand can do lies: at the lower edge, or above the slip of a boss, so that it never covers his name and life. */
  private get hintY(): number { const b = this.boss?.slip; return b ? b.y + b.h / 2 + (this.s.touch ? 48 : 38) : this.s.touch ? Math.max(-304, this.s.edge.b + 40) : -318; }
  /** Said when what is being shown has gone. */
  private then: [text: string, seconds: number] | null = null;
  after(text: string, seconds: number): void { this.then = [text, seconds]; }
  tell(text: string, seconds = 2.6): void { if (this.over) return; this.told.set(text); this.saidT = seconds; this.s.hear('ui-slip', 0.8); }
  /** Something was picked up: its picture and its name. */
  got(id: string, text: string): void { const f = large(id); void this.s.take(f).then(() => this.found(id, text, f)); }
  private found(id: string, text: string, file: string): void {
    if (this.over) { this.s.give(file); return; }
    const s = this.s, z = s.touch ? 74 : 60, size = s.touch ? 30 : 24, q = new Slip(s, 0, this.low + 6, 200, z + 14, -0.8, L.hud, [0, -30, 2]), b = q.word(0, 0, text, size, INK, { at: 1 }), sort = gearSort(id), of = sort ? s.say('sort-' + sort) : '', c = of ? q.word(0, 0, of, size - 5, FAINT, { at: 1 }) : null, more = c ? c.w + 26 : 0, w = b.w + z + 80 + more; q.drop(b); if (c) q.drop(c); q.w = w; q.pic('slip', 0, 0, w, q.h); q.big(id, 22, 5, z); q.gone = () => s.give(file); q.mid(z + 34, 0, w - z - 58 - more, q.h - 4, text, size); if (c) q.mid(w - more - 30, 0, more, q.h - 3, of, size - 5, FAINT);
    this.told.set(''); this.told.slip = q.come(); this.told.said = text + id; this.saidT = 3.2; s.hear('ui-slip');
  }
  /** Lead scrap or a pillow went out of the bag. */
  counted(): void { const n = this.thing ? this.w.deeds.bag[this.thing] ?? 0 : 0; this.scrap.off = !n || this.thing !== 'crumb'; this.pillow.off = !n || this.thing !== 'pillow'; this.p.lay(this.scrap); this.p.lay(this.pillow); this.count(1, 41, n, n > 0); }
  private thing: 'crumb' | 'pillow' | '' = 'crumb';
  /** What the button would throw now. */
  tossing(thing: 'crumb' | 'pillow' | ''): void { if (thing !== this.thing) { this.thing = thing; this.counted(); } }
  /** Which of the four grades the burden is in; its name hangs below the steelyard for a while when it changes. */
  private grade = -1;
  graded(n: number): boolean { if (n === this.grade) return false; const first = this.grade < 0; this.grade = n; if (!first) this.gradeT = 3; return !first; }
  /** What a fight asks for comes before what can wait, however early the other was taught. */
  teach(what: string): void { if (this.known.has(what) || this.tries.includes(what)) return; const o = (t: string): number => (ORDER.indexOf(t) + 99) % 99, i = this.tries.findIndex((t) => o(t) > o(what)); this.tries.splice(i < 0 ? this.tries.length : i, 0, what); }
  private lessonT = 0; private taught = ''; private still = 0;
  /** How many seconds each lesson has been seen, over all visits. */
  readonly read: Record<string, number> = {};
  /** One that nobody takes up makes room after a while for the next. */
  private turnOver(dt: number, shown: string): void { if (shown !== this.taught) { this.taught = shown; this.lessonT = 0; } else if (shown && (this.lessonT += dt) > 20 && this.tries.length > 1) this.tries.push(this.tries.shift()!); }
  /** Seen for a minute in all, it is put away: the sheet of the controls still has it. Seconds in which nobody plays do not count. */
  private wearOut(dt: number, shown: string): void { const h = this.w.hero; this.still = h.stance !== 'idle' || Math.hypot(h.vx, h.vz) > 0.2 ? 0 : this.still + dt; if (shown && this.still < 6 && (this.read[shown] = (this.read[shown] ?? 0) + dt) >= 60) this.learned(shown); }
  /** A sheet lies over it: nothing asks to be read. */
  quiet(): void { this.offer(null); this.voice('', '', null); this.lesson.set(''); this.hint.set(''); this.told.set(''); this.mood.set(''); }
  /** Before the last pictures all of it goes, and does not come back. */
  private over = false;
  leave(): void { this.over = true; this.then = null; this.next = []; this.quiet(); this.told.slip?.go(); for (const q of [this.p, this.stop]) { q.x = 9999; q.all(); } }
  learned(what: string): boolean { if (this.known.has(what)) return false; this.known.add(what); this.tries = this.tries.filter((t) => t !== what); return true; }
  get lessons(): string[] { return [...this.known]; }

  /** How long the one on the screen still stands, and those that wait for it. */
  private bigT = 0; private next: [word: string, long: number, y: number, veil: number][] = [];
  /** Large handwriting, slowly there and slowly gone; one after the other. */
  big(word: string, long = 3, y = 40, veil = 0): void { if (word === 'dead') this.next = []; else if (this.bigT > 0) { this.next.push([word, long, y, veil]); return; } this.bigT = long; const f = `word-${this.s.lang}-${word}`; void this.s.take(f).then(() => (this.over ? this.s.give(f) : this.write(f, long, y, veil))); }
  private write(file: string, long: number, y: number, veil: number): void {
    const s = this.s, touch = s.touch; if (touch) y = Math.min(y, 128); const q = new Slip(s, 0, y, 10, 10, 0, L.big); if (veil) q.pic('dark', -1400, -900, 2800, 1800, veil, 0, -1); const a = s.ctx.world.spawn({ x: 0, y, image: file, layer: L.big }); a.scaleX = a.scaleY = Math.min(0.5, 590 / a.width) * (touch ? 0.8 : 1); const v = q.bits[0]?.a;
    a.alpha = 0; if (v) v.alpha = 0; s.run(long, (k) => { const o = Math.max(0, Math.min(1, k * long * 1.6, (1 - k) * long * 1.3)); a.alpha = o; if (v) v.alpha = o * veil; if (k >= 1) { a.kill(); q.clear(); s.give(file); } });
  }
  private named: Record<string, number> = {}; private clock = 0;
  /** The name of a place. Who goes to and fro over its border does not read it every time. */
  enter(id: string, name: string): void { const was = this.named[id]; this.named[id] = this.clock; if (was !== undefined && this.clock - was < 300) return; if (HAND[id]) this.big(HAND[id], 4.2, 190); else this.tell(name, 4); }

  // ───────── What people and foes say ─────────
  private line: Slip[] = [];
  /** One line of a person; '' takes it away. A finger anywhere asks for the next. It lies below, or above where it would cover who speaks (`low`: how low he is seen, in pixels from the middle upwards). */
  speech(text: string, next: (() => void) | null = null, low = 0): void {
    if (text) this.aside([]); const s = this.s, was = this.line.length > 0; for (const a of this.line) a.go(); this.line = []; if (!text) { if (was) s.hear('ui-close', 0.6); return; } const touch = s.touch, e = s.edge, w = touch ? 900 : 760, most = touch ? 35 : 28;
    // What is only a little too long for one line is written a little smaller, so that no mark stands alone in a second one.
    const q = new Slip(s, 0, 0, w, 120, -0.4, L.big, [0, -20, 0.8]), one = q.word(0, 0, text, most, INK, { at: 1, head: true }), over = one.w / (w - 134), size = over > 1 && over < 1.16 ? Math.floor(most / over) : most; q.drop(one); const b = q.word(w / 2, 0, text, size, INK, { at: 1, w: w - 130, head: true }), h = q.h = Math.max(touch ? 118 : 96, b.h + 52); b.y = h / 2 - 4; const up = low < e.b + h + 60; q.y = up ? e.t - 26 - h / 2 : e.b + 24 + h / 2;
    const c = q.pic('slip', 0, 0, w, h); void c; const bw = touch ? 172 : 148, bh = touch ? 62 : 44; q.pic('tab', w - bw + 34, h - bh + 16, bw, bh, 1, 1.6, 0.2); const m = q.mid(w - bw + 42, h - bh + 16, bw - 16, bh - 5, s.press(s.say('next')), touch ? 26 : 18); m.turn = 1.6;
    if (next) q.zone(w / 2 - 1400, h / 2 - 1500, 2800, 3000, next); this.line = [was ? q : q.come()]; q.all(); s.hear(was ? 'ui-page' : 'ui-slip', 0.8);
  }
  private by: Slip | null = null; private lines: string[] = []; private byT = 0; private byOpen = false;
  /** Said in passing: one line after the other, each for as long as it takes to read. It stops nothing and asks for no press. New lines take the place of the old ones, none takes them away. Beside the papers of a lamp it lies on the side of the lamp. */
  aside(lines: string[]): void { this.lines = [...lines]; this.byT = 0; if (!lines.length) { this.by?.go(); this.by = null; } else this.passing(0); }
  /** Those of them that nobody has seen yet. */
  get unsaid(): string[] { return this.lines.slice(this.byT > 0 ? 1 : 0); }
  /** The eyes are still shut: what is said now waits until it can be read. */
  shut = false;
  private passing(dt: number): void {
    if (this.shut) return;
    if (!this.lines.length || (this.bigT > 0 && !this.by)) return; const s = this.s, text = this.lines[0];
    if (this.by && this.byT > 0) { this.byT -= dt; if (this.byT <= 0) { this.lines.shift(); this.by.go(0.25); this.by = null; this.byT = 0; } else if (this.byOpen !== s.open) this.beside(text, false); return; }
    this.byT = Math.min(7.5, Math.max(3.5, 1.4 + [...text].reduce((n, c) => n + (c > '\u2e80' ? 0.17 : 0.062), 0))); this.beside(text, true); s.hear('ui-slip', 0.5);
  }
  private beside(text: string, fresh: boolean): void {
    const s = this.s, e = s.edge, touch = s.touch, open = (this.byOpen = s.open), l = e.l + 664, most = open ? Math.min(560, e.r - 20 - l) : touch ? 800 : 640, size = touch ? 31 : 24; this.by?.go(); this.by = null;
    const q = new Slip(s, 0, 0, most, 100, 0.5, open ? L.sheet + 5 : L.hud, [0, -14, 0.6]), one = q.word(0, 0, text, size, INK, { at: 1, head: true }), rows = Math.ceil(one.w / (most - 80)), w = (q.w = Math.min(most, rows > 1 ? (one.w / rows) * (s.lang === 'zh' ? 1.18 : 1.3) + 84 : one.w + 84)); q.drop(one);
    const b = q.word(w / 2, 0, text, size, INK, { at: 1, w: w - 72, head: true }), h = (q.h = b.h + (touch ? 34 : 30)); b.y = h / 2 - 3; q.x = open ? (l + e.r - 20) / 2 : touch ? -26 : 0; q.y = open ? e.b + 30 + h / 2 : (this.told.said ? this.low + 44 : this.sale?.slip.alive ? this.sale.y + this.sale.slip.h / 2 + 14 : this.boss ? (this.hint.said ? this.hintY + (touch ? 38 : 31) : e.b + 116) : Math.max(e.b + 76, touch ? this.hintY + 38 : e.b)) + h / 2;
    q.pic('slip', 0, 0, w, h); this.by = fresh ? q.come(0, 0.25) : q; q.all();
  }
  private sale: { slip: Slip; said: string; y: number } | null = null;
  /** What the hand in a window holds out, as long as the hero stands before it: picture, name, what it is for, its weight in return. May be asked every frame. A finger on the slip buys. */
  offer(o: { id: string; name: string; use: string; price: number; can: boolean; /** What it would change if he put it on. */ tells?: string } | null): void {
    const said = o ? [o.id, o.price, o.can, this.w.deeds.weight, o.tells].join() : ''; if (said === (this.sale?.said ?? '')) return; const s = this.s, was = this.sale; this.sale = null; if (was) was.slip.go(); if (!o) return;
    const touch = s.touch, W = touch ? 700 : 600, more = o.tells ? (touch ? 36 : 28) : 0, H = (touch ? 150 : 122) + more, z = H - more - 30, y = s.edge.b + 24 + H / 2, q = new Slip(s, touch ? -26 : 0, y, W, H, -0.3, L.hud, [0, -20, 0.8]), f = large(o.id), sale = { slip: q, said, y }; this.sale = sale; q.pic('slip', 0, 0, W, H);
    const l = z + 44, r = W - (touch ? 158 : 134), ink = o.can ? INK : FAINT; q.fit(l, touch ? 16 : 14, r - l, touch ? 42 : 34, o.name, touch ? 31 : 25, INK, { head: true }); q.fit(l, touch ? 62 : 52, r - l, touch ? 76 : 60, o.use, touch ? 23 : 17, FAINT); if (o.tells) q.fit(l, H - more - (touch ? 14 : 12), r - l, more, o.tells, touch ? 23 : 17, INK);
    q.pic('line', r + 6, H / 2 - 2, W - r - 30, 4, 0.4); q.pic('stone', r + 14, touch ? 22 : 18, touch ? 38 : 32, touch ? 38 : 32, o.can ? 1 : 0.5); q.number(r + (touch ? 60 : 52), touch ? 22 : 18, o.price, touch ? 28 : 23);
    q.mid(r + 6, H / 2 + 6, W - r - 26, H / 2 - 18, o.can ? s.press(s.say('buy')) : s.say('short', o.price - this.w.deeds.weight), touch ? 29 : 21, ink); q.zone(-10, -12, W + 20, H + 24, () => { this.w.wantUse = true; });
    void s.take(f).then(() => { if (q.alive) { q.big(o.id, 20, 15, z); q.all(); } q.gone = () => s.give(f); if (!q.alive) { s.give(f); q.gone = null; } }); if (was) q.all(); else { q.come(); s.hear('ui-slip', 0.7); if (this.by && !s.open && this.lines[0]) this.beside(this.lines[0], false); }
  }
  /** He has asked for it and cannot pay: the slip is drawn back a little and held out again. */
  refuse(): void { const o = this.sale; if (!o) return; this.s.hear('ui-move', 0.8); this.s.run(0.45, (k) => { if (!o.slip.alive) return; o.slip.y = o.y - Math.sin(k * Math.PI) * 9; o.slip.all(); }); }

  private heard: { id: string; text: string; slip: Slip } | null = null;
  /** Words from behind a window, one window at a time; `at` is where it is seen on the screen, or null when nothing is to be heard. May be asked every frame. It stays clear of the slip with his life. */
  voice(id: string, text: string, at: { x: number; y: number } | null): void {
    const s = this.s, h = this.heard; if (h && (!at || h.id !== id || h.text !== text)) { h.slip.go(0.25); this.heard = null; } if (!at || !text) return;
    if (!this.heard) { const size = s.touch ? 27 : 21, q = new Slip(s, 0, 0, 100, size * 2 + 4, 0.8, L.hud, [0, -8, 0]), b = q.word(0, 0, text, size, INK, { at: 1, head: true }), w = b.w + 52; q.drop(b); q.w = w; q.pic('slip', 0, 0, w, q.h, 0.86); q.mid(18, 0, w - 36, q.h - 5, text, size, INK, { head: true }); this.heard = { id, text, slip: q.come(0, 0.3) }; }
    const q = this.heard.slip, e = s.edge; q.x = Math.max(e.l + 20 + q.w / 2, Math.min(e.r - (s.touch ? 276 : 20) - q.w / 2, at.x)); q.y = Math.min(q.x - q.w / 2 < this.p.x + this.p.w / 2 + 12 ? this.p.y - this.p.h / 2 - q.h / 2 - 10 : 230, at.y); q.all();
  }
  private cries: { body: Body; it: Slip; t: number }[] = [];
  /** Words over the head of a foe, for as long as one needs to read three of them. */
  cry(body: Body, text: string): void { this.cries = this.cries.filter((c) => { if (c.body === body) c.it.go(); return c.body !== body; }); const size = this.s.touch ? 30 : 23, it = new Slip(this.s, 0, 0, 100, size * 2 + 4, -1.6, L.hud, [0, -10, 0]), b = it.word(0, 0, text, size, INK, { at: 1, head: true }), w = b.w + 56; it.drop(b); it.w = w; it.pic('slip', 0, 0, w, it.h); it.mid(20, 0, w - 40, it.h - 5, text, size, INK, { head: true }); it.show(false); this.cries.push({ body, it: it.come(), t: 0 }); }
  /** `at` tells where on the screen the head of a body is, or that it cannot be seen. */
  hover(dt: number, at: (b: Body) => { x: number; y: number } | null): void {
    this.cries = this.cries.filter((c) => {
      c.t += dt; if (c.t > 1.7 || c.body.stance === 'dead') { c.it.go(0.2); return false; }
      const p = at(c.body); if (p) { c.it.x = p.x; c.it.y = Math.min(250, p.y + 14); } c.it.show(!!p); return true;
    });
  }

  private carried = -1; private hop = 0; private calm: [bit: Bit, x: number, size: number][] = [];
  /** The number of the weight swells once, softly, whenever it changes: some of it can be taken without one's noticing. */
  private swell(dt: number, weight: number): void {
    if (weight !== this.carried) { if (this.carried >= 0) this.hop = this.hop <= 0 ? 1 : Math.max(this.hop, 1 - this.hop); this.carried = weight; this.calm = this.digits[2].map((b) => [b, b.x, b.a.scaleX]); }
    if (this.hop <= 0 || !this.calm.length) return; this.hop = Math.max(0, this.hop - dt / 0.5); const k = 1 + 0.45 * Math.sin(Math.PI * this.hop), x0 = this.calm[0]![1];
    for (const [b, x, size] of this.calm) { b.x = x0 + (x - x0) * k; b.a.scaleX = b.a.scaleY = size * k; this.p.lay(b); }
  }
  private great(boss: { body: Body; name: string } | null): void {
    if (this.boss?.body === boss?.body) return; this.boss?.slip.go(0.4); this.boss = null; if (!boss) return;
    const s = this.s, touch = s.touch, w = touch ? 700 : 640, h = touch ? 88 : 72, q = new Slip(s, touch ? -26 : 0, s.edge.b + 16 + h / 2, w, h, 0.4, L.hud, [0, -40, 0]); q.pic('slip', 0, 0, w, h); q.word(26, touch ? 7 : 8, boss.name, touch ? 28 : 21, INK, { head: true }); const life = new Life(q, 'red', 26, touch ? 45 : 38, w - 52, touch ? 26 : 20); q.pic('half', w - 62, -20, 40, 53, 1, -8); this.boss = { slip: q.come(0, 0.4), life, body: boss.body };
  }

  update(dt: number, boss: { body: Body; name: string } | null, playing: boolean, open: boolean): void {
    const w = this.w, h = w.hero, s = this.s; this.clock += dt; this.bigT -= dt; if (this.bigT <= 0 && this.next.length) this.big(...this.next.shift()!); this.passing(dt); if (open === this.on) { this.on = !open; this.p.show(this.on); this.stop.show(this.on); if (this.on) { this.counted(); } }
    this.life.set(h.hp / h.hpMax, dt); this.breath.set(h.stamina / h.staminaMax, dt); { const has = !!flaskOf(w.deeds); this.count(0, 10, h.drinks, has); this.flask.off = !has; this.flask.o = h.drinks ? 1 : 0.35; this.p.lay(this.flask); } this.count(2, 72, w.deeds.weight); this.swell(dt, w.deeds.weight);
    this.kx += (this.burden - this.kx) * (1 - Math.exp(-6 * dt)); this.yard.set(this.kx);
    this.gradeT -= dt; this.mood.set(this.gradeT > 0 && !open ? s.say('b' + this.grade) : ''); this.great(open ? null : boss); if (this.boss) this.boss.life.set(this.boss.body.hp / this.boss.body.hpMax, dt);
    const n = playing ? w.near : null; this.hint.set(n ? s.press(s.say('do-' + (w.away(n) ? 'call' : n.id === 'chain-cable' ? 'seat' : n.what === 'rest' && w.deeds.weight >= levelPrice(w.deeds) ? 'rest-full' : n.what))) : ''); { const q = this.hint.slip, y = this.hintY; if (q && q.y !== y) { q.y = y; q.all(); } } this.saidT -= dt; if (this.saidT <= 0) { this.told.set(''); if (this.then && this.saidT < -0.3) { const [a, b] = this.then; this.then = null; this.tell(a, b); } }
    const t = this.tries[0], now = !!t && playing && !boss && this.bigT <= 0 && !this.lines.length; this.turnOver(dt, now ? t : ''); this.wearOut(dt, now ? t : ''); this.lesson.set(now ? s.say(t.endsWith('-lay') && w.deeds.done.includes('guide-lay') ? 'just-lay' : s.ctx.input.device === 'touch' && BORNE.includes(t) ? t + '-touch' : t, s.key(t.slice(4))) : ''); void FAINT;
  }
}
