// The street, the runner and the dominoes, without any drawing. Units: steps, seconds, push points.
// Nothing is left to chance: the same taps make the same run.

export const SPEED = 4, HEAD_START = 4.2, REACH = 3.2, STAIR_REACH = 2, START_PUSH = 6;
export type HeavyKind = 'box' | 'door' | 'tub' | 'gate';
export const NEED: Record<HeavyKind, number> = { box: 4, door: 8.5, tub: 9.5, gate: 11 };
export interface Thing { kind: HeavyKind | 'ditch' | 'stair' | 'cat' | 'bag'; x: number; w: number }
export interface Slope { from: number; to: number; up: boolean }
export interface Street { n: number; long: number; bag: number; things: Thing[]; slopes: Slope[]; spare: number; close: number; home: boolean; endless?: boolean }

/** What was bought in the shop, and the case chosen on the way home. */
export interface Gear { bag: number; lighter: number; gain: number; reach: number; hand: boolean; wedge: number; slow: number }
export const PLAIN: Gear = { bag: 0, lighter: 0, gain: 0, reach: 0, hand: false, wedge: 0, slow: 1 };

export type End = 'rang' | 'gap' | 'heavy' | 'caught' | 'empty' | 'cat' | 'water';
export interface Domino { x: number; /** Second at which it begins to fall; -1 while it stands. */ falls: number; push: number; gap: number; bad?: boolean; /** It meets something it cannot push over. */ weak?: boolean }

export class Run {
  t = 0; x = 0; left: number; push = START_PUSH;
  readonly dominoes: Domino[] = [{ x: 0, falls: -1, push: START_PUSH, gap: 2 }];
  /** The domino that is falling now, -1 before the start. */
  front = -1; frontX = 0;
  air = 0; airFrom = 0; airTo = 0;
  end: End | null = null; endAt = -1; arrived = 0; lead = 0; bellAt = 0;
  handUsed = false; private hop = 0; ready: Thing | null = null; private late = 0; private passed = new Set<Thing>(); private opened = new Set<Thing>();
  close = 0; private wasClose = false; jumps: number[] = [];
  /** What happened in this step, for sounds and pictures. */
  readonly news: { kind: 'stand' | 'jump' | 'land' | 'fall' | 'push' | 'start' | 'stop' | 'climb' | 'bag'; i?: number; thing?: Thing }[] = [];
  readonly street: Street; readonly gear: Gear;
  constructor(street: Street, gear: Gear = PLAIN) { this.street = street; this.gear = gear; this.left = street.bag + gear.bag; this.dominoes[0].push += gear.gain; }

  get reach(): number { return REACH + this.gear.reach; }
  get startAt(): number { return HEAD_START + this.gear.wedge; }
  get last(): Domino { return this.dominoes[this.dominoes.length - 1]; }
  need(t: Thing): number { return Math.max(1, NEED[t.kind as HeavyKind] - this.gear.lighter); }
  /** How far the next domino after `from` may stand. */
  limit(from: number): number {
    for (const t of this.street.things) if (t.kind === 'stair' && t.x > from && t.x <= from + this.reach) return Math.max(t.x, from + Math.min(this.reach, STAIR_REACH));
    return from + this.reach;
  }
  slope(x: number): number { for (const s of this.street.slopes) if (x >= s.from && x < s.to) return s.up ? 0.85 : 1.15; return 1; }
  private pace(g: number, x: number): number { return Math.max(1.5, 5.6 - 0.8 * Math.min(g, 3.6)) * this.slope(x) * this.gear.slow * (this.street.endless ? 1 + Math.min(0.2, Math.floor(x / 100) * 0.02) : 1); }
  private ditch(): Thing | undefined { return this.street.things.find((t) => t.kind === 'ditch' && t.x > this.x - 0.01 && !this.passed.has(t)); }

  /** Works out how hard every domino will push, from the one at `i` on: known as soon as they stand. */
  private chain(i: number): void {
    for (let k = Math.max(0, i); k < this.dominoes.length - 1; k++) {
      const a = this.dominoes[k], b = this.dominoes[k + 1]; let p = a.push; a.weak = false;
      for (const t of this.street.things) if (t.kind in NEED && t.x > a.x && t.x <= b.x) { if (p < this.need(t) - 1e-6) a.weak = true; p = Math.max(0, p - this.need(t) * 0.3); }
      b.push = p * 0.7 + Math.max(0, REACH - b.gap) * 1.8 + this.gear.gain;
    }
  }
  /** How many of the four kinds of heavy things a push can move: the white dots on a domino. */
  dots(push: number): number { let n = 0; for (const k of ['box', 'door', 'tub', 'gate'] as HeavyKind[]) if (push >= Math.max(1, NEED[k] - this.gear.lighter) - 1e-6) n++; return n; }

  /** Stand a domino at the feet. In the air it is remembered for the landing. */
  stand(): boolean {
    if (this.end || this.arrived) return false;
    // A tap a moment after leaving the edge still counts for the edge.
    if (this.air && this.x - this.airFrom < 0.6 && this.left > 0 && this.airFrom - this.last.x >= 0.35) { this.put(this.airFrom); return true; }
    if (this.air) { if (this.airTo - this.x < SPEED * 0.15 + 0.01) this.late = 1; return false; }
    if (this.left <= 0) { return false; }
    let x = this.x;
    if (x - this.last.x < 0.35) return false;
    for (const t of this.street.things) if (t.kind in NEED && Math.abs(x - t.x) < 0.45) x = x < t.x ? t.x - 0.45 : t.x + 0.45;
    this.put(x);
    return true;
  }
  private put(x: number): void {
    const g = x - this.last.x, d: Domino = { x, falls: -1, push: 0, gap: g };
    if (x > this.limit(this.last.x) + 1e-6) d.bad = true;
    this.dominoes.push(d); this.left--; this.chain(this.dominoes.length - 2);
    this.news.push({ kind: 'stand', i: this.dominoes.length - 1 });
    const cat = this.street.things.find((t) => t.kind === 'cat' && Math.abs(t.x - x) < 0.7);
    if (cat) this.stop('cat', this.dominoes.length - 1);
  }
  /** True when the jump over the next ditch begins (or is remembered for a moment). */
  jump(): boolean {
    if (this.end || this.air || this.arrived || this.ready) return false;
    this.hop = 0.18;
    return this.tryJump();
  }
  private tryJump(): boolean {
    const d = this.ditch();
    if (!d || d.x - this.x > 1.5) return false;
    // She runs on to the edge and leaves the ground there, so one more domino can still be stood.
    this.hop = 0; this.ready = d; return true;
  }
  private leap(d: Thing): void {
    this.ready = null; this.air = 1; this.airFrom = this.x; this.airTo = d.x + d.w; this.passed.add(d); this.jumps.push(this.t);
    this.news.push({ kind: 'jump' });
  }
  /** The first gap that is too wide and not reached yet. */
  gapAt(): number { for (let i = Math.max(1, this.front + 1); i < this.dominoes.length; i++) if (this.dominoes[i].bad) return i; return -1; }
  canMend(): boolean { return this.gear.hand && !this.handUsed && !this.end && this.left > 0 && this.dominoes.length > 1; }
  /** Throws one back into the first broken gap, or, if nothing is broken, into the widest one. */
  mend(): number {
    if (!this.canMend()) return -1;
    let i = this.gapAt();
    if (i < 0) { let w = 2.2; for (let k = this.front + 1; k < this.dominoes.length; k++) if (k > 0 && this.dominoes[k].gap > w) { w = this.dominoes[k].gap; i = k; } }
    if (i < 1) return -1;
    const a = this.dominoes[i - 1], b = this.dominoes[i], ditch = this.street.things.find((t) => t.kind === 'ditch' && t.x + t.w > a.x && t.x < b.x);
    let x = (a.x + b.x) / 2; if (ditch && x > ditch.x && x < ditch.x + ditch.w) x = ditch.x - 0.05;
    const stair = this.street.things.find((t) => t.kind === 'stair' && t.x > a.x && t.x <= b.x); if (stair) x = Math.max(a.x + 0.3, stair.x - 0.1);
    if (x - a.x < 0.2) return -1;
    this.dominoes.splice(i, 0, { x, falls: -1, push: 0, gap: x - a.x, bad: x > this.limit(a.x) + 1e-6 });
    b.gap = b.x - x; b.bad = b.x > this.limit(x) + 1e-6;
    this.chain(i - 1);
    this.left--; this.handUsed = true;
    return i;
  }

  private stop(e: End, at: number): void { this.end = e; this.endAt = at; this.news.push({ kind: 'stop', i: at }); }

  step(dt: number): void {
    this.news.length = 0;
    if (this.end) return;
    this.t += dt;
    const { street } = this;
    // The runner
    if (!this.arrived) {
      const was = this.x;
      this.x = Math.min(street.endless ? 1e9 : street.long, this.x + SPEED * dt);
      if (this.air && this.x >= this.airTo) { this.x = Math.max(this.x, this.airTo); this.air = 0; this.news.push({ kind: 'land' }); if (this.late) { this.late = 0; if (this.left > 0) this.put(this.airTo); } }
      if (this.hop > 0) { this.hop -= dt; this.tryJump(); }
      if (this.ready && !this.air && this.x >= this.ready.x - 0.08) { this.x = Math.min(this.x, this.ready.x - 0.01); this.leap(this.ready); }
      if (!this.air) { const d = this.ditch(); if (d && this.x >= d.x) { this.x = d.x; this.stop('water', this.dominoes.length - 1); return; } }
      for (const t of street.things) if (t.x > was && t.x <= this.x) { if (t.kind === 'stair') this.news.push({ kind: 'climb' }); else if (t.kind === 'bag') { this.left += t.w; this.news.push({ kind: 'bag', thing: t }); } }
      if (!street.endless && this.x >= street.long) { this.arrived = this.t; if (street.long > this.limit(this.last.x)) { /* the last one cannot touch the bell */ this.last.bad = this.last.bad ?? false; } }
      if (this.left <= 0 && this.x - this.last.x > this.reach + 0.4 && !this.arrived) { this.stop('empty', this.dominoes.length - 1); return; }
    }
    // The dominoes
    if (this.front < 0) { if (this.t >= this.startAt) { this.front = 0; this.dominoes[0].falls = this.startAt; this.news.push({ kind: 'start' }); } else return; }
    for (let guard = 0; guard < 8; guard++) {
      const a = this.dominoes[this.front], b = this.dominoes[this.front + 1], goal = !b && !!this.arrived;
      const to = b ? b.x : goal ? street.long : Infinity, g = b || goal ? to - a.x : 2, v = this.pace(g, a.x);
      const at = a.falls + g / v;
      this.frontX = b || goal ? a.x + Math.min(1, (this.t - a.falls) / (g / v)) * (to - a.x) : a.x + (this.t - a.falls) * v;
      if (!b && !goal) { if (this.frontX - a.x > this.reach && this.x - a.x > this.reach) { this.stop('gap', this.front); return; } break; }
      if (this.t < at) break;
      // It has fallen: does it reach, and is it strong enough for what stands between?
      if (to > this.limit(a.x) + 1e-6) { this.stop('gap', this.front); return; }
      for (const t of street.things) if (t.kind in NEED && t.x > a.x && t.x <= to && !this.opened.has(t)) {
        if (a.push < this.need(t) - 1e-6) { this.stop('heavy', this.front); return; }
        this.opened.add(t); this.news.push({ kind: 'push', thing: t, i: this.front });
      }
      if (goal) { this.lead = at - this.arrived; this.bellAt = at; this.end = 'rang'; this.endAt = this.front; this.news.push({ kind: 'stop', i: this.front }); return; }
      b.falls = at;
      this.front++; this.news.push({ kind: 'fall', i: this.front });
    }
    const near = (this.x - this.frontX) / SPEED;
    if (!this.arrived && this.frontX >= this.x - 0.15) { this.stop('caught', this.front); return; }
    if (near < 1 && !this.arrived) { if (!this.wasClose) { this.wasClose = true; this.close++; } } else if (near > 1.6) this.wasClose = false;
  }
  /** Seconds between the runner and the falling front. */
  get ahead(): number { return this.front < 0 ? this.startAt : Math.max(0, (this.x - this.frontX) / SPEED); }
  get gone(): ReadonlySet<Thing> { return this.opened; }
  get score(): number { return Math.floor(this.x) + this.close * 20; }
}

// ───────── The streets ─────────
const T = (kind: Thing['kind'], ...x: number[]): Thing[] => x.map((v) => ({ kind, x: v, w: 0 }));
const D = (x: number, w: number): Thing[] => [{ kind: 'ditch', x, w }];
const S = (n: number, long: number, bag: number, spare: number, close: number, things: Thing[][], slopes: Slope[] = []): Street => ({ n, long, bag, spare, close, things: things.flat().sort((a, b) => a.x - b.x), slopes, home: false });
const down = (from: number, to: number): Slope[] => [{ from, to, up: false }];
export const STREETS: Street[] = [
  S(1, 80, 60, 24, 3.5, [T('box', 25, 58)]),
  S(2, 100, 74, 24, 3, [T('box', 40), T('door', 75)]),
  S(3, 112, 82, 24, 2.5, [D(35, 2.2), T('door', 70)]),
  S(4, 120, 88, 28, 2.2, [T('stair', 30), D(60, 2.4), T('door', 95)]),
  S(5, 128, 92, 32, 2, [T('cat', 30, 100), T('door', 62)], down(70, 95)),
  S(6, 136, 98, 32, 2, [T('stair', 28), T('tub', 55), D(90, 2.4), T('door', 120)]),
  S(7, 140, 100, 32, 2, [T('cat', 30, 115), T('stair', 58), T('tub', 80)], down(90, 120)),
  S(8, 148, 106, 32, 2, [D(25, 2.4), T('door', 50), T('cat', 78), T('tub', 105), T('stair', 130)], [{ from: 20, to: 45, up: true }]),
  S(9, 152, 108, 32, 2, [T('gate', 30), D(65, 2.6), T('cat', 95), T('tub', 125)]),
  S(10, 160, 114, 34, 2, [T('tub', 28), T('cat', 60), T('stair', 85), T('gate', 105), D(140, 2.6)], down(110, 135)),
  S(11, 164, 116, 34, 2, [T('cat', 25, 135), T('gate', 50), D(80, 2.6), T('tub', 105)], down(60, 100)),
  S(12, 172, 122, 34, 2, [T('stair', 25), T('tub', 45), D(75, 2.8), T('gate', 100, 150), T('cat', 125)], down(80, 110)),
];
/** Height of the ground, in steps, only for the eye. */
export function level(s: Street, x: number): number {
  let h = 0;
  for (const t of s.things) if (t.kind === 'stair' && x >= t.x) h += 0.8;
  for (const q of s.slopes) h += (Math.max(q.from, Math.min(q.to, x)) - q.from) * (q.up ? 0.07 : -0.07);
  return h;
}
/** The same street run home: everything mirrored, one cat more. */
export function homeward(s: Street): Street {
  const things = s.things.map((t) => ({ ...t, x: s.long - t.x - (t.kind === 'ditch' ? t.w : 0) }));
  const busy = (x: number): boolean => things.some((t) => Math.abs(t.x - x) < 9) || x < 16 || x > s.long - 12;
  let x = Math.round(s.long * 0.5); for (let k = 0; busy(x) && k < 80; k++) x = Math.round(s.long * 0.5) + (k % 2 ? 1 : -1) * Math.ceil(k / 2);
  return { ...s, home: true, things: [...things, { kind: 'cat' as const, x, w: 0 }].sort((a, b) => a.x - b.x), slopes: s.slopes.map((q) => ({ from: s.long - q.to, to: s.long - q.from, up: !q.up })) };
}
/** The long street of a day: the same for everybody on that day. */
export function longStreet(day: number): Street {
  let r = (day * 2654435761) >>> 0;
  const rnd = (): number => { r = (Math.imul(r ^ (r >>> 15), 2246822519) + 0x9e3779b9) >>> 0; return r / 4294967296; };
  const things: Thing[] = [];
  let x = 26, before = '';
  while (x < 2600) {
    const hard = Math.min(1, x / 700), kinds: [Thing['kind'], number][] = [['box', 1.2 - hard], ['door', 1], ['tub', 0.2 + hard * 0.9], ['gate', Math.max(0, hard - 0.25)], ['ditch', 1], ['cat', 0.7]];
    const all = kinds.filter((k) => k[0] !== before), sum = all.reduce((a, k) => a + k[1], 0);
    let v = rnd() * sum, k = all[0][0]; for (const q of all) if ((v -= q[1]) <= 0) { k = q[0]; break; }
    things.push({ kind: k, x: Math.round(x), w: k === 'ditch' ? 2.2 + 0.2 * Math.floor(rnd() * 4) : 0 }); before = k;
    x += 27 - hard * 8 + rnd() * 9;
  }
  for (let b = 45; b < 2600; b += 45) { let q = b; while (things.some((t) => Math.abs(t.x - q) < 3)) q += 3; things.push({ kind: 'bag', x: q, w: 27 }); }
  return { n: 13, long: 2600, bag: 40, spare: 0, close: 1, things: things.sort((a, b) => a.x - b.x), slopes: [], home: false, endless: true };
}

// ───────── The shop ─────────
export interface Ware { id: string; price: number }
export const WARES: Ware[] = [{ id: 'bag1', price: 60 }, { id: 'heavy', price: 110 }, { id: 'tall', price: 150 }, { id: 'hand', price: 190 }, { id: 'wedge', price: 240 }, { id: 'bag2', price: 280 }, { id: 'lead', price: 330 }];
export type Case = 'none' | 'sunk' | 'light' | 'slow';
export function gearOf(own: string[], box: Case, home: boolean): Gear {
  const has = (i: string): boolean => own.includes(i), g: Gear = { bag: (has('bag1') ? 8 : 0) + (has('bag2') ? 8 : 0), lighter: (has('heavy') ? 1 : 0) + (has('lead') ? 1 : 0), gain: has('heavy') ? 0.3 : 0, reach: has('tall') ? 0.4 : 0, hand: has('hand'), wedge: has('wedge') && !home ? 0.6 : 0, slow: 1 };
  if (home && box === 'sunk') { g.lighter += 2; g.bag -= 12; } else if (home && box === 'light') { g.lighter -= 1; g.bag += 16; } else if (home && box === 'slow') { g.slow = 0.92; g.reach -= 0.3; }
  return g;
}
export const bellPay = (n: number): number => 20 + 5 * (n - 1);
export const stampPay = (n: number): number => 20 + 3 * (n - 1);
