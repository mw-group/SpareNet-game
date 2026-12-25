// Breaths, calls, the rope. No pictures and no words here; check-pull.mjs plays the same file. Lengths in centimetres, times in seconds.

export type Place = 'mud' | 'sand' | 'clearing' | 'rails' | 'field';
export type Quirk = 'apron' | 'watch' | 'smith' | 'boat' | 'sand' | 'echo' | 'change' | 'fog' | 'short' | 'halves' | 'fakes' | 'old';
export interface Team { id: string; len: number; inhale: number; power: number; fake: number; quirk: Quirk; place: Place }
const team = (id: string, len: number, inhale: number, power: number, fake: number, quirk: Quirk, place: Place): Team => ({ id, len, inhale, power, fake, quirk, place });
export const TEAMS: Team[] = [
  team('bakery', 4.2, 0.42, 33, 0, 'apron', 'mud'), team('post', 3.9, 0.4, 40, 0, 'watch', 'mud'), team('smith', 3.7, 0.38, 46, 0, 'smith', 'mud'), team('boats', 3.5, 0.37, 47, 0.1, 'boat', 'sand'),
  team('teachers', 3.4, 0.36, 42, 0, 'sand', 'sand'), team('fire', 3.3, 0.34, 47, 0, 'echo', 'field'), team('brewers', 3.2, 0.33, 41, 0.2, 'change', 'field'), team('woods', 3.0, 0.32, 50, 0, 'fog', 'clearing'),
  team('rail', 2.9, 0.3, 50, 0, 'short', 'rails'), team('hills', 2.8, 0.3, 53, 0, 'halves', 'clearing'), team('champions', 2.7, 0.28, 46, 0.3, 'fakes', 'field'), team('old', 2.6, 0.27, 52, 0, 'old', 'field'),
];
export const GOAL = 60, TIME = 60, COST = 14, CALL = 0.9;
export interface Power { strength: number; lungs: number; rest: number }
/** Levels of the three exercises: strength, lungs, rest. */
export const powerOf = (lv: number[]): Power => ({ strength: 10 + 0.9 * lv[0], lungs: 60 + 5 * lv[1], rest: 9 + 0.55 * lv[2] });
export const price = (level: number): number => 4 + 2 * level;
export const wins = (no: number, again = false): number => Math.round((5 + no + 1) * (again ? 0.8 : 1));
export const loses = (no: number): number => 3 + Math.floor(no / 4);

export interface Breath { no: number; at: number; inhale: number; len: number; fake: boolean; hit: boolean; fooled: boolean; quirk: Quirk; long: boolean }
export interface Mark { t: number; x: number; good: number; breath: number; off: number; fake: boolean }
export type Note = { kind: 'inhale' | 'pull' | 'glance' | 'fake' | 'shout' | 'stamp' | 'watch' | 'hit' | 'miss' | 'empty' | 'bell' | 'won' | 'lost'; no?: number };

/** Which old trick the last team shows at a moment. */
const TRICKS: [number, Quirk][] = [[0, 'apron'], [5, 'watch'], [10, 'smith'], [16, 'boat'], [21, 'sand'], [26, 'echo'], [31, 'change'], [36, 'fog'], [41, 'short'], [46, 'halves'], [52, 'fakes']];

export class Bout {
  /** Negative while both sides look for their footing. */
  t: number; /** How hard the others really pull: less while somebody learns the first shout. */ ease = 1; x = 0; breath: number; dug = false; over: 0 | 1 | -1 = 0; readonly list: Breath[] = []; marks: Mark[] = []; notes: Note[] = []; busy = -9; fooled = 0; calls = 0; private pulling = 0; private told = new Set<string>(); private patient = false; private trick: Quirk;
  constructor(readonly team: Team, readonly own: Power, private rnd: () => number) { this.t = -team.len; this.breath = own.lungs; this.trick = team.quirk === 'old' ? 'apron' : team.quirk; this.next(this.t); }
  /** The trick that is on now; only the last team changes it. */
  get quirk(): Quirk { return this.trick; }
  private next(at: number): Breath {
    const { team } = this, no = this.list.length; let q = team.quirk; if (q === 'old') { q = 'apron'; for (const [s, k] of TRICKS) if (at >= s - 0.6) q = k; if (q !== this.trick) this.notes.push({ kind: 'stamp', no }); } this.trick = q;
    let len = team.len; const long = q === 'watch' && (team.quirk === 'old' ? !this.list.some((b) => b.long) : no % 4 === 3); if (long) len = team.quirk === 'old' ? 4 : len * 1.45; if (q === 'change' && at >= 30) len *= team.quirk === 'old' ? 1.15 : 0.82; if (q === 'short' && no % 5 === 4) len *= 0.68;
    let inhale = len * team.inhale; if (long) inhale = team.len * team.inhale * 1.35; if (this.patient) { inhale *= 1.2; len += inhale / 6; } this.patient = false;
    const fake = no > 0 && at > 0 && (team.quirk === 'old' ? (q === 'boat' || q === 'fakes') && !this.list[no - 1].fake && this.rnd() < 0.75 : this.rnd() < team.fake);
    const b: Breath = { no, at, inhale, len, fake, hit: false, fooled: false, quirk: q, long }; this.list.push(b); return b;
  }
  get now(): Breath { return this.list[this.list.length - 1]; }
  /** How high the shoulders of one half are, 0 to 1. `half` 1 breathes later when the team has two halves. */
  lift(half = 0): number {
    const b = this.now, q = this.t - b.at, off = b.quirk === 'halves' ? b.inhale * (half ? 0.55 : -0.55) : 0, wide = b.quirk === 'halves' ? b.inhale * 1.1 : 0, a = Math.min(0, off) - 0, u = (q - a - (half && off > 0 ? 0 : 0)) / (b.inhale + wide * 0.5); let v = 0;
    if (b.quirk === 'halves') { const s = half ? 0 : -b.inhale * 0.55, e = half ? b.inhale * 1.55 : b.inhale; v = bump((q - s) / (e - s)); const n = b.at + b.len - this.t; if (!half && n < b.inhale * 0.55) v = Math.max(v, bump((b.inhale * 0.55 - n) / (b.inhale * 1.55))); } else v = bump(u);
    if (b.fake) { const f = this.fakeAt(b), k = (this.t - f) / (b.inhale * 0.8); v = Math.max(v, bump(k)); } return v;
  }
  /** When the pretended breath of this round begins. */
  fakeAt(b: Breath): number { return b.at + b.inhale + (b.len - b.inhale) * 0.42; }
  /** 0 to 1 while the last one looks over. */
  get glance(): boolean { const b = this.now, f = this.fakeAt(b); return b.fake && this.t > f - 0.32 && this.t < f + 0.25; }
  /** Shouts; `ago` is how long the press lies back already. */
  call(ago = 0): Mark | null {
    if (this.over || this.t < 0 || this.t - this.busy < CALL) return null; const b = this.now, q = this.t - ago - b.at, good = !b.hit && q >= -0.03 && q <= b.inhale + 0.05, f = this.fakeAt(b), fake = b.fake && this.t - ago >= f - 0.05 && this.t - ago <= f + b.inhale * 0.8 + 0.05;
    let v = good ? 1 : 0.32; if (this.breath < COST) v *= 0.45 * (this.breath / COST); if ((b.quirk === 'sand') && this.t - this.busy < CALL + 1) v *= 0.5;
    const mid = b.inhale / 2, off = good ? 0 : q < mid ? q : q > b.len / 2 + mid ? q - b.len : q - b.inhale, m: Mark = { t: this.t, x: this.x, good: v, breath: this.breath, off, fake }; this.marks.push(m); this.calls++;
    this.pulling += this.own.strength * 2 * v; this.notes.push({ kind: this.breath < COST ? 'empty' : good ? 'hit' : 'miss' }); this.breath = Math.max(0, this.breath - COST); this.busy = this.t; if (good) b.hit = true; if (fake && !b.fooled) { b.fooled = true; this.fooled++; } return m;
  }
  step(dt: number): void {
    if (this.over) return; this.t += dt; const b = this.now, q = this.t - b.at, say = (k: Note['kind']): void => { const id = k + b.no; if (!this.told.has(id)) { this.told.add(id); this.notes.push({ kind: k, no: b.no }); } };
    if (q >= -0.001) say('inhale'); if (b.quirk === 'echo' && q > b.len - 0.45) say('shout'); if (b.long && q > b.inhale) say('watch'); if (q >= b.inhale) say('pull'); if (b.fake) { const f = this.fakeAt(b); if (this.t > f - 0.3) say('glance'); if (this.t > f) say('fake'); }
    if (this.t > 0) {
      const p = Math.min(this.pulling, Math.max(this.pulling * dt * 7, this.own.strength * 0.4 * dt)); this.pulling -= p; this.x += p;
      if (q >= b.inhale) { const rise = b.quirk === 'smith' ? (this.team.quirk === 'old' ? 0.9 + (this.t - 10) * 0.06 : Math.min(1.35, 0.72 + this.t * 0.0125)) : 1; this.x -= ((this.ease * this.team.power * 1.25 * rise * (b.hit ? 0.35 : 1) * (this.dug ? 0.7 : 1)) / (b.len - b.inhale)) * dt; }
      if (this.t - this.busy > CALL) this.breath = Math.min(this.own.lungs, this.breath + this.own.rest * 0.8 * (this.dug ? 0.5 : 1) * dt);
    }
    if (q >= b.len) { this.patient = b.fake && !b.fooled; const past = b.at + b.len; this.next(past); }
    if (this.x >= GOAL) this.end(1); else if (this.x <= -GOAL) this.end(-1); else if (this.t >= TIME) { this.notes.push({ kind: 'bell' }); this.end(this.x >= 0 ? 1 : -1); }
  }
  private end(w: 1 | -1): void { this.over = w; this.notes.push({ kind: w > 0 ? 'won' : 'lost' }); }
}
const bump = (u: number): number => (u <= 0 || u >= 1 ? 0 : Math.sin(Math.PI * Math.min(1, u)) ** 0.6);

// ───────── Two callers ─────────

/** One side when two people shout at each other: hold to strain, let go to breathe. */
export class Side { breath = 60; hold = false; held = 0; open = 0; free = 0; busy = -9; tired = 0; feint = 0; calls = 0; }
export class Duel {
  t = -2; x = 0; over: 0 | 1 | -1 = 0; sides: [Side, Side] = [new Side(), new Side()]; notes: { kind: 'call' | 'weak' | 'hit' | 'feint' | 'red' | 'won'; who: number }[] = []; private pull = [0, 0];
  /** Shoulders up: that is when a call hurts most. */
  up(i: number): boolean { const s = this.sides[i]; return this.t - s.busy < 0.6 || !s.hold; }
  lift(i: number): number { const s = this.sides[i]; return this.t - s.busy < 0.6 ? 1 : s.hold ? 0 : Math.min(1, (this.t - s.free) / 0.25); }
  hold(i: number, on: boolean): void {
    const s = this.sides[i]; if (this.t < 0) { s.hold = on && s.tired <= this.t; return; } if (on === s.hold || (on && this.t < s.tired)) return; if (on && this.t - s.free < 0.25 && s.held > 0.4) { s.breath = Math.max(0, s.breath - 4); s.feint = this.t; this.notes.push({ kind: 'feint', who: i }); } s.hold = on; if (on) s.open = this.t; else { s.held = this.t - s.open; s.free = this.t; }
  }
  call(i: number): boolean {
    const s = this.sides[i], o = this.sides[1 - i]; if (this.over || this.t < 0 || this.t - s.busy < CALL * 0.7) return false; const full = s.hold && this.t - s.busy > 0.6, hit = this.up(1 - i) && this.t - o.feint > 0.25; let v = full ? 1 : 0.32; if (s.breath < COST) v *= 0.45 * (s.breath / COST); if (hit) v *= 3;
    this.pull[i] += 7 * v; s.breath = Math.max(0, s.breath - COST); s.busy = this.t; s.calls++; if (s.hold) { s.hold = false; s.held = this.t - s.open; s.free = this.t + 0.35; } this.notes.push({ kind: hit && full ? 'hit' : full ? 'call' : 'weak', who: i }); return true;
  }
  step(dt: number): void {
    if (this.over) return; this.t += dt; if (this.t < 0) return;
    this.sides.forEach((s, i) => { if (s.hold) { s.breath = Math.max(0, s.breath - 6 * dt); if (this.t - Math.max(0, s.open) > 5 || s.breath <= 0) { s.hold = false; s.tired = this.t + 0.7; s.free = this.t; s.held = 5; this.notes.push({ kind: 'red', who: i }); } } else if (this.t - s.busy > 0.6) s.breath = Math.min(60, s.breath + 12 * dt); const p = this.pull[i] * Math.min(1, dt * 7); this.pull[i] -= p; this.x += i ? -p : p; });
    if (Math.abs(this.x) >= GOAL || this.t >= TIME) { this.over = this.x >= 0 ? 1 : -1; this.notes.push({ kind: 'won', who: this.over > 0 ? 0 : 1 }); }
  }
}
/** The computer at the other end of a duel. `skill` 0 to 1. */
export class Rival { private want = 0; private wait = 0.6; constructor(private d: Duel, private me: number, private skill: number, private rnd: () => number) {}
  step(dt: number): void { const { d, me } = this, s = d.sides[me], o = d.sides[1 - me]; this.wait -= dt; if (d.t < 0) { d.hold(me, true); return; } if (this.wait > 0) return; const seen = d.up(1 - me) && d.t - o.free > 0.34 - this.skill * 0.18;
    if (s.hold && s.breath >= COST && d.t - s.busy > 0.7 && (seen ? this.rnd() < 0.5 + this.skill * 0.4 : this.rnd() < 0.03)) { d.call(me); this.wait = 0.35 + this.rnd() * 0.4; return; } if (s.hold && (s.breath < 16 || d.t - s.open > 3.2 + this.rnd() * 1.5)) { d.hold(me, false); this.want = 0.5 + this.rnd() * 1.1; this.wait = 0.15; return; } if (!s.hold) { this.want -= dt; if (this.want <= 0 && (s.breath > 34 || this.rnd() < 0.05)) d.hold(me, true); } this.wait = 0.05; }
}
