// The round road without any drawing: twenty cells, what stands on them, one runner, laps, milk.
// Every step of a day can be told with two small lists: what was placed where, and when jump or slide was pressed.

export type Thing = 'wall' | 'line' | 'crate' | 'tea' | 'puddle' | 'flower' | 'school' | 'dog' | 'mill' | 'bakery' | 'spring' | 'geese' | 'clock' | 'barn';
export type How = 'jump' | 'slide' | 'far' | 'mill' | 'pass';
export interface Kind {
  from: number; how: How;
  /** What a clean pass adds to the stride. */
  stride: number;
  /** Only for the checking script: how often an ordinary hand fails at first-lap speed. */
  slip: number;
}
export const THINGS: Record<Thing, Kind> = {
  wall: { from: 1, how: 'jump', stride: 1, slip: 0.03 }, line: { from: 1, how: 'slide', stride: 1, slip: 0.03 },
  crate: { from: 1, how: 'pass', stride: 0, slip: 0 }, tea: { from: 1, how: 'pass', stride: 0, slip: 0 },
  puddle: { from: 2, how: 'jump', stride: 2, slip: 0.05 }, flower: { from: 3, how: 'pass', stride: 0, slip: 0 },
  school: { from: 4, how: 'pass', stride: 0, slip: 0 }, dog: { from: 5, how: 'jump', stride: 2, slip: 0.04 },
  mill: { from: 6, how: 'mill', stride: 3, slip: 0.07 }, bakery: { from: 7, how: 'pass', stride: 0, slip: 0 },
  spring: { from: 8, how: 'pass', stride: 0, slip: 0 }, geese: { from: 9, how: 'far', stride: 4, slip: 0.09 },
  clock: { from: 10, how: 'pass', stride: 0, slip: 0 }, barn: { from: 11, how: 'pass', stride: 0, slip: 0 },
};
export const NAMES = Object.keys(THINGS) as Thing[];
export const CELLS = 20;

export interface Village { laps: number; goal: number; has: [Thing, number][] }
const v = (laps: number, goal: number, t: string): Village => ({ laps, goal, has: t.split(' ').map((q) => { const [k, n] = q.split(':'); return [k as Thing, Number(n)]; }) });
export const VILLAGES: Village[] = [
  v(6, 42, 'wall:4 crate:7'),
  v(6, 48, 'wall:3 crate:6 tea:10 line:14'),
  v(7, 92, 'puddle:2 crate:5 wall:8 flower:12 crate:16'),
  v(7, 150, 'line:4 wall:5 school:8 wall:12 crate:14'),
  v(8, 205, 'dog:3 wall:6 crate:10 flower:11 line:15 crate:18'),
  v(8, 205, 'wall:2 mill:5 crate:9 tea:12 mill:15 crate:18'),
  v(8, 320, 'line:3 bakery:6 flower:7 mill:10 wall:13 crate:16'),
  v(9, 420, 'wall:2 line:4 wall:6 crate:8 dog:11 school:14 crate:18'),
  v(9, 460, 'wall:2 geese:5 school:9 mill:11 puddle:14 crate:17'),
  v(10, 680, 'clock:1 dog:4 crate:6 mill:9 line:12 wall:15 school:18'),
  v(10, 690, 'wall:2 barn:4 dog:8 mill:9 school:12 crate:16 puddle:18'),
  v(10, 880, 'wall:3 line:5 crate:6 bakery:7 geese:9 crate:12 mill:15 school:17 flower:18'),
];
export const SILVER = 1.35;
export const gold = (i: number): number => (i < 7 ? 1.9 : 2.2);

export type Ware = 'shoes' | 'button4' | 'drawer4' | 'pads' | 'spikes' | 'button5' | 'drawer5' | 'boots';
export const WARES: { id: Ware; price: number }[] = [{ id: 'shoes', price: 45 }, { id: 'button4', price: 70 }, { id: 'drawer4', price: 100 }, { id: 'pads', price: 130 }, { id: 'spikes', price: 170 }, { id: 'button5', price: 220 }, { id: 'drawer5', price: 270 }, { id: 'boots', price: 330 }];
export const marks = (milk: number, goal: number, first: boolean): number => Math.floor(Math.min(milk, goal * 2) / 7) + (first ? 12 : 0);

/** The same numbers for the same seed: a day can be played again with the same hands held out. */
export function dice(seed: number): () => number {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
/** What aunt Per holds out: all different, always something to run past and something to collect with. */
export function offer(village: number, many: number, roll: () => number, before: Thing[] = []): Thing[] {
  const all = NAMES.filter((k) => THINGS[k].from <= village), out: Thing[] = [], solid = (k: Thing): boolean => THINGS[k].how !== 'pass';
  const take = (list: Thing[]): void => {
    const l = list.filter((k) => !out.includes(k)); if (!l.length) return;
    // What came last time comes less often now; what is new here comes more often.
    const w = l.map((k) => (before.includes(k) ? 0.5 : 1) * (THINGS[k].from === village ? 2 : 1) * (k === 'tea' || k === 'spring' ? 0.7 : 1)); let r = roll() * w.reduce((a, b) => a + b, 0);
    for (let i = 0; i < l.length; i++) { r -= w[i]; if (r <= 0) { out.push(l[i]); return; } } out.push(l[l.length - 1]);
  };
  take(all.filter(solid)); take(all.filter((k) => !solid(k))); while (out.length < Math.min(many, all.length)) take(all);
  return out.map((k) => [roll(), k] as [number, Thing]).sort((a, b) => a[0] - b[0]).map((q) => q[1]);
}

export const speedAt = (lap: number): number => (lap <= 20 ? 1 + 0.035 * lap : 1.7 * Math.pow(1.02, lap - 20));
/** Seconds one cell takes in lap `lap` (0 is the first). */
export const cellTime = (lap: number): number => 0.9 / speedAt(lap);
export const AIR = 0.45, HOP = 0.13, DUCK = 0.45, EARLY = 0.12, STOP = 0.5;
export const needs = (k: Thing, lap: number): How => { const h = THINGS[k].how; return h === 'mill' ? (lap % 2 === 0 ? 'jump' : 'slide') : h; };

export interface Gear { slack: number; buttons: number; many: number; pads: boolean }
export const gearOf = (has: Ware[]): Gear => ({ slack: (has.includes('shoes') ? 0.03 : 0) + (has.includes('spikes') ? 0.03 : 0) + (has.includes('boots') ? 0.03 : 0), buttons: 3 + (has.includes('button4') ? 1 : 0) + (has.includes('button5') ? 1 : 0), many: 3 + (has.includes('drawer4') ? 1 : 0) + (has.includes('drawer5') ? 1 : 0), pads: has.includes('pads') });

export type News = { what: 'milk' | 'clean' | 'trip' | 'tea' | 'spring' | 'dog' | 'lap' | 'shut' | 'chime' | 'jump' | 'hop' | 'slide' | 'over'; cell: number; n: number };
export class Day {
  cells: (Thing | null)[] = Array(CELLS).fill(null);
  /** Laps finished, place on the round in cells, seconds since the start. */
  lap = 0; pos = 0; time = 0;
  stride = 0; buttons: number; milk = 0; extra = 0; best = 0;
  /** Where somebody tripped: how often, per cell. */
  shoes: number[] = Array(CELLS).fill(0);
  /** Bottles per cell over the whole day, and those of this lap. */
  got: number[] = Array(CELLS).fill(0); lapMilk = 0; topLap = 0;
  jumped = -9; airs = 0; ducked = -9; stopped = 0; skip = 0; chased = 0; wish: 'jump' | 'slide' | null = null; wishAt = -9;
  done = false; news: News[] = [];
  readonly laps: number; readonly gear: Gear;
  constructor(laps: number, gear: Gear, has: [Thing, number][]) { this.laps = laps; this.gear = gear; this.buttons = gear.buttons; for (const [k, n] of has) this.cells[n - 1] = k; }

  get airborne(): boolean { return this.time < this.jumped + this.airs; }
  get low(): boolean { return this.time < this.ducked + DUCK; }
  /** Cells per second. */
  get pace(): number { return (speedAt(this.lap) / 0.9) * (this.chased > 0 ? 1.15 : 1); }
  private tell(what: News['what'], cell = -1, n = 0): void { this.news.push({ what, cell, n }); }

  act(what: 'jump' | 'slide'): void {
    if (this.done) return;
    const at = this.time;
    if (this.stopped > 0 || this.skip > 0) { this.wish = what; this.wishAt = at; return; }
    // A second press in the air stretches the jump, but only when geese are what comes next.
    if (what === 'jump' && this.airborne && this.airs === AIR && at > this.jumped + 0.08 && this.ahead() === 'far') { this.airs = AIR + HOP; this.tell('hop'); return; }
    if (what === 'jump' && this.low && !this.airborne) this.ducked = -9;
    if (this.airborne || this.low) { this.wish = what; this.wishAt = at; return; }
    if (what === 'jump') { this.jumped = at; this.airs = AIR; } else this.ducked = at;
    this.tell(what);
  }
  /** What the nearest thing asks for. */
  private ahead(): How {
    for (let i = Math.ceil(this.pos - 0.6); i <= this.pos + 1.2; i++) { const k = this.cells[((i % CELLS) + CELLS) % CELLS]; if (k && THINGS[k].how !== 'pass') return needs(k, this.lap); }
    return 'pass';
  }

  step(dt: number): void {
    if (this.done) return;
    this.time += dt;
    if (this.wish && !this.airborne && !this.low && this.stopped <= 0 && this.skip <= 0) { const w = this.wish, fresh = this.time - this.wishAt <= EARLY + 0.02; this.wish = null; if (fresh) this.act(w); }
    if (this.stopped > 0) { this.stopped -= dt; return; }
    const was = this.pos, go = dt * this.pace; this.pos += go; if (this.chased > 0) this.chased -= go;
    const c = Math.floor(was + 0.5);
    if (c + 0.5 > was && c + 0.5 <= this.pos && c < CELLS) this.meet(c, this.time - ((this.pos - c - 0.5) / go) * dt);
    if (this.pos >= CELLS) this.round();
  }
  private meet(c: number, at: number): void {
    if (this.skip > 0) { this.skip--; return; }
    const k = this.cells[c]; if (!k) return;
    const how = needs(k, this.lap), t = THINGS[k];
    if (how !== 'pass') {
      const m = (how === 'far' ? 0.18 : k === 'puddle' ? 0.15 : 0.115) - this.gear.slack;
      const ok = how === 'slide' ? at - this.ducked >= m && this.ducked + DUCK - at >= m : at - this.jumped >= m && this.jumped + this.airs - at >= m && (how !== 'far' || this.airs > AIR);
      if (!ok) { this.trip(c); return; }
      this.stride += t.stride; this.best = Math.max(this.best, this.stride); this.tell('clean', c, t.stride);
      if (k === 'dog') { this.chased = 4; this.tell('dog', c); }
      return;
    }
    if (k === 'spring') { this.skip = 2; this.jumped = -9; this.ducked = -9; this.wish = null; this.tell('spring', c); return; }
    if (k === 'tea') { this.buttons = Math.min(this.gear.buttons, this.buttons + 1); this.stride = Math.floor(this.stride * 2 / 3); this.tell('tea', c); return; }
    const n = this.worth(c);
    if (n < 0) { this.tell('shut', c); return; }
    if (n > 0) { this.milk += n; this.lapMilk += n; this.got[c] += n; this.tell('milk', c, n); }
  }
  /** What a cell gives at this moment, -1 for a closed door. */
  worth(c: number, stride = this.stride, lap = this.lap, cells = this.cells, extra = this.extra): number {
    const k = cells[c], s = Math.min(40, stride); if (!k) return 0;
    const near = [cells[(c + 1) % CELLS], cells[(c + CELLS - 1) % CELLS]].filter((q) => q === 'flower').length, f = Math.pow(1.5, near);
    const many = (b: number): number => Math.round((b + extra) * (1 + 0.1 * s) * f * 2) / 2;
    if (k === 'crate') return many(3);
    if (k === 'school') return many(s >= 8 ? 5 : 2);
    if (k === 'bakery') return lap % 2 === 1 ? many(s >= 10 ? 15 : 9) : -1;
    if (k === 'barn') return Math.round((s / 2) * f * 2) / 2;
    return 0;
  }
  private trip(c: number): void {
    this.shoes[c]++; this.buttons--; this.stride = this.gear.pads ? Math.floor(this.stride / 2) : 0;
    this.stopped = STOP; this.jumped = -9; this.ducked = -9; this.wish = null; this.tell('trip', c);
    if (this.buttons <= 0) { this.done = true; this.tell('over'); }
  }
  private round(): void {
    const clocks = this.cells.filter((k) => k === 'clock').length;
    if (clocks && this.buttons >= this.gear.buttons) { this.extra += 0.5 * clocks; this.tell('chime', this.cells.indexOf('clock')); }
    this.pos -= CELLS; this.lap++; this.topLap = Math.max(this.topLap, this.lapMilk); this.tell('lap', -1, this.lapMilk); this.lapMilk = 0;
    if (this.lap >= this.laps) this.done = true;
  }
  /** A thing goes on an empty cell; only when there is none left may it take another's place. */
  free(c: number): boolean { return !this.cells[c] || !this.cells.includes(null); }
  place(k: Thing, c: number): void { this.cells[c] = k; }
}

/** Presses at the best moment, for the front page and for the checking script. */
export class Pilot {
  private hit = new Set<number>(); private hop = new Set<number>();
  forget(): void { this.hit.clear(); this.hop.clear(); }
  step(d: Day): void {
    for (let i = Math.floor(d.pos + 0.5); i <= d.pos + 1.6; i++) {
      const c = ((i % CELLS) + CELLS) % CELLS, k = d.cells[c]; if (!k || THINGS[k].how === 'pass' || d.skip > 0) continue;
      const how = needs(k, i >= CELLS ? d.lap + 1 : d.lap), left = (i + 0.5 - d.pos) / d.pace, lead = how === 'far' ? 0.29 : 0.225;
      if (!this.hit.has(c) && left <= lead && left > 0) { this.hit.add(c); d.act(how === 'slide' ? 'slide' : 'jump'); }
      if (this.hit.has(c) && how === 'far' && !this.hop.has(c) && left <= 0.14) { this.hop.add(c); d.act('jump'); }
    }
  }
}

// ───────── The checking script's hands and heads ─────────

export interface Player { hand: number; head: number }
interface Run { stride: number; milk: number; extra: number; buttons: number; lap: number }
export function slipOf(cells: (Thing | null)[], c: number, lap: number, hand: number, slack: number): number {
  const k = cells[c]; if (!k) return 0;
  const hard = (i: number): boolean => { const q = cells[(i + CELLS) % CELLS]; return !!q && THINGS[q].how !== 'pass'; };
  return Math.min(0.9, THINGS[k].slip * hand * speedAt(lap) ** 3 * (hard(c - 1) ? 1.5 : 1) * (hard(c - 2) ? 1.5 : 1) * Math.pow(0.85, slack / 0.03));
}
/** Runs one lap by chance instead of by hand, or by expectation when there is no die. */
export function lapBy(d: Day, p: Player, roll: (() => number) | null, cells = d.cells, s0: Run = { stride: d.stride, milk: 0, extra: d.extra, buttons: d.buttons, lap: d.lap }): Run {
  let { stride, milk, extra, buttons } = s0, skip = 0; const lap = s0.lap;
  for (let c = 0; c < CELLS; c++) {
    if (skip) { skip--; continue; }
    const k = cells[c]; if (!k) continue; const t = THINGS[k];
    if (t.how !== 'pass') {
      const q = slipOf(cells, c, lap, p.hand, d.gear.slack);
      if (!roll) { stride = (stride + t.stride) * (1 - q) + (d.gear.pads ? stride / 2 : 0) * q; buttons -= q; continue; }
      if (roll() >= q) { stride += t.stride; continue; }
      buttons--; stride = d.gear.pads ? Math.floor(stride / 2) : 0; if (buttons <= 0) return { stride, milk, extra, buttons, lap: lap + 1 };
      continue;
    }
    if (k === 'spring') { skip = 2; continue; }
    if (k === 'tea') { buttons = Math.min(d.gear.buttons, buttons + 1); stride = roll ? Math.floor(stride * 2 / 3) : stride * 2 / 3; continue; }
    milk += Math.max(0, d.worth(c, stride, lap, cells, extra));
  }
  if (cells.includes('clock') && buttons >= d.gear.buttons - (roll ? 0 : 0.25)) extra += 0.5;
  return { stride, milk, extra, buttons, lap: lap + 1 };
}
/** Where a clever head would put one of the things held out. */
export function plan(d: Day, held: Thing[], p: Player, roll: () => number): [Thing, number] {
  const open = d.cells.map((_, c) => c).filter((c) => d.free(c));
  if (roll() > p.head) return [held[Math.floor(roll() * held.length)], open[Math.floor(roll() * open.length)]];
  let best: [Thing, number] = [held[0], open[0]], top = -1e9;
  for (const k of held) for (const c of open) {
    const cells = [...d.cells]; cells[c] = k;
    let s: Run = { stride: d.stride, milk: 0, extra: d.extra, buttons: d.buttons, lap: d.lap }; const far = Math.max(1, Math.min(2, d.laps - d.lap));
    for (let i = 0; i < far; i++) s = lapBy(d, p, null, cells, s);
    const left = Math.max(0, d.laps - s.lap), n = s.milk + (s.milk / far) * left * (0.7 + 0.03 * Math.min(20, s.stride)) - Math.max(0, 1.7 - s.buttons) * (s.milk + 12) * 0.9 + (s.extra - d.extra) * left * 2;
    if (n > top) { top = n; best = [k, c]; }
  }
  return best;
}
