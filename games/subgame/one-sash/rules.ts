// Long-distance relay without any drawing. Speeds are metres a second, time is race time; the game runs it twelve times as fast.
// A leg can be told with small data: who runs, when he started, and when each button went down.

export type Id = 'hatsu' | 'umi' | 'gaku' | 'suzu' | 'mei' | 'sora' | 'kei' | 'nana';
export const IDS: Id[] = ['hatsu', 'umi', 'gaku', 'suzu', 'mei', 'sora', 'kei', 'nana'];
export interface Runner {
  id: Id; /** The pace that can be kept up for ever. */ v: number; /** Breath, in metres that can be run beyond that pace. */ gas: number;
  /** Shares of the loss uphill and in the wind; metres a second won downhill; share of the good of running behind somebody. */
  up: number; wind: number; down: number; draft: number; /** How fast breath goes in the final sprint. */ sprint: number; /** The first 400 metres cost no breath. */ quick: boolean; /** Slow to change lanes. */ shy: boolean;
  tired: number;
}
const r = (id: Id, v: number, gas: number, o: Partial<Runner> = {}): Runner => ({ id, v, gas, up: 1, wind: 1, down: 0.23, draft: 1, sprint: 1, quick: false, shy: false, tired: 0, ...o });
export const START: Runner[] = [r('hatsu', 4.62, 150, { draft: 0.7, quick: true }), r('umi', 4.5, 170, { wind: 0.4, up: 1.1 }), r('gaku', 4.45, 140, { up: 0.5 }), r('suzu', 4.4, 150, { down: 0.3, draft: 1.1 }), r('mei', 4.5, 230, { sprint: 0.6, shy: true }),
  // Those who may come in later years.
  r('sora', 4.62, 190, { wind: 0.7, up: 1.15 }), r('kei', 4.55, 160, { up: 0.7, down: 0.27 }), r('nana', 4.5, 210, { draft: 1.25, wind: 0.8 })];
export const newRunner = (id: Id): Runner => ({ ...START.find((q) => q.id === id)! });

// ───────── Races ─────────
export type Slope = -1 | 0 | 1;
export interface Leg { m: number; shape: { to: number; s: Slope }[]; wind: number; event: Event; at: number }
export type Event = 'cramp' | 'pair' | 'over' | 'water' | 'bridge';
export interface Race { legs: Leg[]; /** What the third team needs, in seconds. */ third: number }
const EV: Record<string, Event> = { c: 'cramp', p: 'pair', o: 'over', w: 'water', b: 'bridge' };
/** "3 f2u1d1 .2 c" = three kilometres; two parts flat, one up, one down; wind; what happens on the way. */
const leg = (t: string): Leg => {
  const [km, shape, wind, ev] = t.split(' '), parts = [...shape.matchAll(/([fud])(\d)/g)].map((q) => [q[1] === 'u' ? 1 : q[1] === 'd' ? -1 : 0, Number(q[2])] as [Slope, number]), all = parts.reduce((a, q) => a + q[1], 0); let at = 0;
  return { m: Number(km) * 1000, shape: parts.map(([s, n]) => { at += n / all; return { to: at * Number(km) * 1000, s }; }), wind: Number(wind), event: EV[ev[0]], at: Number(ev.slice(1) || 50) / 100 };
};
const race = (third: number, ...legs: string[]): Race => ({ third, legs: legs.map(leg) });
export const RACES: Race[] = [
  race(1230, '2 f1 .1 c50', '2 f1 .2 p45', '2 f1 .1 o40'),
  race(1840, '2 f1 .1 o45', '2.5 f2u1f1d1 .1 c40', '2 f1 .3 w50', '2.5 f1u1f1d1 .2 p60'),
  race(2887, '2.5 f1 .9 p40', '3 f1 .5 b55', '2.5 f1 .6 o35', '3 f1 .9 c50', '3 f1 .6 w60'),
  race(3059, '3 f1 .2 p50', '3 u3f2d1 .2 c55', '3 d3f2u1 .2 o45', '2.5 f1 .3 b40', '3.5 f2u1d1f1 .3 w50'),
  race(3156, '3 u3f1u1d1 .2 c50', '3 f1 .3 o40', '3.5 u4f1d1 .2 p60', '3 d4f1u1 .2 b55', '3 f1u1d1f1 .3 w45'),
  race(3302, '3.5 f1u1d1f1u1d1 .3 o30', '3 u1d1f1u1d1 .3 c65', '3.5 f2u1f1d1 .4 b50', '3 u1f1d1f1 .3 p40', '3.5 d1f1u1f1d1 .4 w60'),
  race(3455, '3.5 f1 .8 p35', '3.5 f1 .7 o50', '3 f1 .9 c60', '3.5 f5u1f1d1 .8 w45', '4 f1 1 b50'),
  race(3440, '3.5 f1u1d1f1 .3 b40', '3.5 f2u4f4 .3 c60', '3 f1d5f1u1 .2 o45', '3.5 f1u1d1f1 .4 p55', '4 f1u1f1d1 .4 w65'),
  race(3716, '4 f1u1f1d1 .6 p45', '3.5 u2d2f1 .2 o55', '4 f2u1f1d1 .7 c40', '3.5 d2u2f1 .3 b60', '4 f1u1d1f1u1 .6 w50'),
  race(3753, '4 f1 .7 o40', '3.5 u3f1d1 .3 c55', '4 f1d2f1u1 .5 p50', '3.5 f1 .9 b45', '4.5 f2u2f1u2f1 .4 w35'),
];
export const PLACES = [0.965, 0.982, 1, 1.008, 1.02, 1.035, 1.055], TEAMS = 8, YEAR = 0.985;
export const slopeAt = (l: Leg, m: number): Slope => (l.shape.find((q) => m < q.to) ?? l.shape[l.shape.length - 1]).s;
/** Third-placed team's time in a year. */
export const thirdOf = (i: number, year = 0): number => RACES[i].third * YEAR ** year;
/** Later years turn the wind to other legs. */
export const legsOf = (i: number, year = 0): Leg[] => RACES[i].legs.map((l, k, all) => (year ? { ...l, wind: all[(k + year) % all.length].wind, event: all[(k + year * 2) % all.length].event } : l));

export function dice(seed: number): () => number {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const STEP = 20;
/** How somebody who runs a leg in a given time is spread over it: seconds at every 20 metres. */
function spread(l: Leg, time: number, roll: () => number): number[] {
  const n = Math.round(l.m / STEP), at = [0], ph = roll() * 6.3, base = l.m / time; let t = 0; for (let k = 0; k < n; k++) { const s = slopeAt(l, k * STEP); t += STEP / (base * (1 + 0.022 * Math.sin(ph + k * 0.33)) + (s > 0 ? -0.55 : s < 0 ? 0.25 : 0)); at.push(t); } return at.map((q) => (q * time) / t);
}
/** What all the other teams do in a race: fixed before the start, whoever runs against them. */
export interface Field { start: number[][]; at: number[][][]; total: number[] }
export function field(i: number, year = 0): Field {
  const roll = dice(i * 131 + 7 + year * 977), legs = legsOf(i, year), sum = legs.reduce((a, l) => a + weight(l), 0), T = thirdOf(i, year), f: Field = { start: [], at: [], total: [] };
  for (let k = 0; k < PLACES.length; k++) { const w = legs.map(() => 1 + (roll() - 0.5) * 0.03), all = legs.reduce((a, l, j) => a + weight(l) * w[j], 0) / sum; let t = 0; f.start.push([]); f.at.push([]); legs.forEach((l, j) => { const time = (T * PLACES[k] * weight(l) * w[j]) / sum / all; f.start[k].push(t); f.at[k].push(spread(l, time, roll)); t += time; }); f.total.push(t); }
  return f;
}
/** A leg's length with its hills counted in. */
const weight = (l: Leg): number => { let a = 0, m = 0; for (const q of l.shape) { a += (q.to - m) / (4.7 + (q.s > 0 ? -0.6 : q.s < 0 ? 0.23 : -0.1 * l.wind)); m = q.to; } return a; };
export const legTime = (i: number, j: number, year = 0): number => { const legs = legsOf(i, year); return (thirdOf(i, year) * weight(legs[j])) / legs.reduce((a, l) => a + weight(l), 0); };
const along = (at: number[], t: number): number => { if (t <= 0) return t * 4.6; let k = Math.min(at.length - 2, Math.floor((t / at[at.length - 1]) * (at.length - 1))); while (k > 0 && at[k] > t) k--; while (k < at.length - 2 && at[k + 1] < t) k++; return (k + (t - at[k]) / (at[k + 1] - at[k])) * STEP; };
export const passes = (at: number[], m: number): number => { const k = Math.min(at.length - 2, Math.floor(m / STEP)); return at[k] + (at[k + 1] - at[k]) * (m / STEP - k); };

// ───────── One leg ─────────
export const FAST = 12, LANES = 3, EASE = 0.92, HOLD = 0.99, PUSH = 1.1, SPRINT = 1.18, BLOWN = 0.76, LAST = 400;
export type Mode = 'hold' | 'ease' | 'push' | 'sprint';
export interface Other { team: number; /** Metres on this leg. */ x: number; v: number; lane: number; to: number; base: number; ph: number; slow: number; pair: boolean; gone: boolean }
export interface Note { what: 'behind' | 'free' | 'cramp' | 'over' | 'water' | 'bridge' | 'empty' | 'back' | 'last' | 'up' | 'down' | 'flat' | 'done' }
export class Run {
  x = 0; v = 0; t = 0; gas: number; readonly full: number; lane = 1; to = 1; mode: Mode = 'hold'; empty = false; sheltered = 0; stuck: Other | null = null; done = false; news: Note[] = [];
  readonly others: Other[] = []; readonly leg: Leg; readonly who: Runner; readonly T0: number; /** Breath every fiftieth of the way, for the picture afterwards. */ trace: number[] = []; shadow = 0; blown = 0;
  private slope: Slope = 0; private told = new Set<string>(); private near = 0;
  constructor(leg: Leg, who: Runner, T0: number, nominal: number, f: { start: number; at: number[] }[], seed: number) {
    this.leg = leg; this.who = who; this.T0 = T0; this.gas = this.full = who.gas; const roll = dice(seed), vn = leg.m / nominal; this.v = who.v; this.rivals = f;
    f.forEach((q, k) => { const s = T0 - q.start; this.others.push({ team: k, x: along(q.at, s), v: vn, lane: k % 3, to: k % 3, base: 0, ph: 0, slow: 0, pair: false, gone: s < -90 }); });
    const n = 7 + Math.round(leg.m / 700); for (let k = 0; k < n; k++) { const meet = ((k + 0.35 + roll() * 0.5) / n) * nominal, q = 0.965 + 0.062 * roll(); this.put(vn, q, meet, Math.floor(roll() * 3), roll); }
    const at = leg.at * nominal; if (leg.event === 'pair') { const l = roll() < 0.5 ? 0 : 1; for (const d of [0, 1]) { const o = this.put(vn, 0.955, at, l + d, roll); o.pair = true; o.ph = 0; } } if (leg.event === 'over') this.put(vn, 1.045, at, 2, roll);
  }
  readonly rivals: { start: number; at: number[] }[];
  private put(vn: number, share: number, meet: number, lane: number, roll: () => number): Other { const base = vn * share, o: Other = { team: -1, x: (vn - base) * meet, v: base, lane, to: lane, base, ph: roll() * 6.3, slow: 0, pair: false, gone: false }; this.others.push(o); return o; }
  get left(): number { return this.leg.m - this.x; }
  get now(): Slope { return this.slope; }
  /** The free pace of a mode here, with or without somebody in front. */
  pace(mode: Mode, sheltered = this.stuckTo() !== null): number { const w = this.who, e = this.empty ? BLOWN : { hold: HOLD, ease: EASE, push: PUSH, sprint: SPRINT }[mode]; return this.fit() * (e / (sheltered ? this.share() : 1)) + this.ground(sheltered); void w; }
  private fit(): number { return this.who.v * (1 - 0.012 * Math.max(0, this.who.tired - 3)); }
  private share(): number { return 1 - (0.085 + 0.03 * this.leg.wind) * Math.min(1.4, this.who.draft); }
  private ground(sheltered: boolean): number { const w = this.who, s = this.slope; return (s > 0 ? -0.7 * w.up : s < 0 ? w.down : 0) - (sheltered ? 0 : 0.2 * this.leg.wind * w.wind); }
  /** The one right in front in the same lane, near enough to break the wind. */
  stuckTo(): Other | null { let best: Other | null = null; for (const o of this.others) if (!o.gone && Math.abs(o.lane - this.lane) < 0.45 && o.x - this.x > 0.2 && o.x - this.x < 3.6 && (!best || o.x < best.x)) best = o; return best; }
  /** Whether a lane beside is open. */
  open(lane: number): boolean { if (lane < 0 || lane >= LANES) return false; const e = this.leg.event, a = this.leg.at * this.leg.m; if (e === 'bridge' && lane === 2 && this.x > a - 40 && this.x < a + 260) return false; if (e === 'water' && lane === 0 && Math.abs(this.x - a) < 26) return false; return !this.others.some((o) => !o.gone && Math.abs(o.lane - lane) < 0.6 && Math.abs(o.x - this.x) < 1.5); }
  move(d: 1 | -1): boolean { const l = this.to + d; if (l < 0 || l >= LANES) return false; this.to = l; return true; }
  private tell(what: Note['what'], once = true): void { if (once && this.told.has(what)) return; this.told.add(what); this.news.push({ what }); }
  step(dt: number): void {
    if (this.done) return; this.t += dt; const s = slopeAt(this.leg, this.x); if (s !== this.slope) { this.slope = s; this.tell(s > 0 ? 'up' : s < 0 ? 'down' : 'flat', false); } if (this.left < LAST) this.tell('last'); if (this.mode === 'sprint' && this.left > LAST) this.mode = 'push';
    // Everybody else.
    const at = this.leg.at * this.leg.m, e = this.leg.event; for (const o of this.others) {
      const was = o.x; if (o.team >= 0) { const q = this.rivals[o.team], w = this.T0 + this.t - q.start; o.gone = w < 0 || w > q.at[q.at.length - 1]; o.x = along(q.at, w); if (dt > 0) o.v = (o.x - was) / dt; }
      else { o.gone = o.x > this.leg.m || o.x < 0; o.slow = Math.max(0, o.slow - dt); const sl = slopeAt(this.leg, Math.max(0, o.x)); let v = o.base * (1 + (o.pair ? 0 : 0.018) * Math.sin(o.ph + this.t / 26)) + (sl > 0 ? -0.55 : sl < 0 ? 0.24 : 0) * 0.8; if (o.slow > 0) v *= 0.84; if (e === 'water' && Math.abs(o.x - at) < 40) v *= 0.93; o.v = v; o.x += v * dt; }
      if (o.lane !== o.to) o.lane += Math.sign(o.to - o.lane) * Math.min(Math.abs(o.to - o.lane), dt / 8);
      else if (!o.pair && !o.gone) { const f = this.others.find((q) => q !== o && !q.gone && q.lane === o.lane && q.x > o.x && q.x - o.x < 3 && q.v < o.v) ?? (Math.round(this.lane) === o.lane && this.x > o.x && this.x - o.x < 3 && this.v < o.v ? this : null); if (f || (e === 'bridge' && o.lane === 2 && o.x > at - 60 && o.x < at + 260)) { const l = [o.lane + 1, o.lane - 1].find((q) => q >= 0 && q < LANES && !(e === 'bridge' && q === 2 && Math.abs(o.x - at) < 260) && !this.others.some((z) => z !== o && !z.gone && Math.abs(z.lane - q) < 0.6 && Math.abs(z.x - o.x) < 2) && !(Math.abs(this.lane - q) < 0.6 && Math.abs(this.x - o.x) < 2)); if (l !== undefined) o.to = l; } }
    }
    if (e === 'cramp' && !this.told.has('cramp') && this.x > at) { const o = this.others.filter((q) => q.team < 0 && !q.gone && q.x > this.x && q.x - this.x < 30).sort((a, b) => a.x - b.x)[0]; if (o) { o.slow = 100; this.tell('cramp'); } } if (e === 'over' && this.others.some((o) => o.base > this.leg.m / 1e9 && o.team < 0 && o.v > this.v * 1.02 && Math.abs(o.x - this.x) < 4)) this.tell('over'); if (e === 'water' && this.x > at - 60) this.tell('water'); if (e === 'bridge' && this.x > at - 90) this.tell('bridge');
    if (e === 'bridge' && this.to === 2 && this.x > at - 60 && this.x < at + 260) this.to = 1; if (e === 'water' && this.to === 0 && Math.abs(this.x - at) < 34) this.to = 1;
    if (this.lane !== this.to) { const next = this.lane + Math.sign(this.to - this.lane); if (Math.abs(this.lane - this.to) < 1 || this.open(Math.round(next))) this.lane += Math.sign(this.to - this.lane) * Math.min(Math.abs(this.to - this.lane), dt / (this.who.shy ? 13 : 7)); }
    // The runner.
    const f = this.stuckTo(), w = this.fit(); if (f && !this.stuck) this.tell('behind', false); else if (!f && this.stuck && this.near > 20) this.tell('free', false); this.near = f ? this.near + dt : 0; this.stuck = f; this.sheltered = f ? 1 : 0; if (f) this.shadow += dt;
    let mode = this.mode; if (this.empty) mode = 'hold'; let v = this.pace(mode, !!f), used = this.empty ? BLOWN : { hold: HOLD, ease: EASE, push: PUSH, sprint: SPRINT }[mode]; if (f && f.x - this.x < 0.95 && v > f.v) { v = f.v; used = Math.max(EASE, ((v - this.ground(true)) / w) * this.share()); }
    const d = w * (used - 1); if (d > 0) { const free = this.who.quick && this.x < 400; this.gas -= free ? 0 : d * dt * (mode === 'sprint' ? this.who.sprint : 1); } else this.gas -= d * dt * (this.empty ? 0.5 : f ? 1.2 : this.slope < 0 ? 1.6 : 0.5); this.gas = Math.min(this.full, this.gas);
    if (this.gas <= 0 && !this.empty) { this.gas = 0; this.empty = true; this.blown += 1; this.tell('empty', false); } else if (this.empty && this.gas > this.full * 0.2) { this.empty = false; this.tell('back', false); }
    this.v += (v - this.v) * Math.min(1, dt * 0.35); this.x += this.v * dt; while (this.trace.length < (this.x / this.leg.m) * 50) this.trace.push(this.gas / this.full);
    if (this.x >= this.leg.m) { this.t -= (this.x - this.leg.m) / this.v; this.x = this.leg.m; this.done = true; this.tell('done'); }
  }
}
export const wasted = (q: Run): boolean => q.gas <= q.full * 0.08 && q.blown === 0;
/** Seconds to the nearest team in front and behind at this moment, and our place. */
export function standing(q: Run, legNo: number, f: Field): { place: number; ahead: number | null; behind: number | null } {
  const T = q.T0 + q.t; let place = 1, ahead: number | null = null, behind: number | null = null;
  for (let k = 0; k < f.start.length; k++) { const his = f.start[k][legNo] + passes(f.at[k][legNo], Math.min(q.x, q.leg.m - 0.01)), d = T - his; if (d > 0) { place++; ahead = ahead === null ? d : Math.min(ahead, d); } else behind = behind === null ? -d : Math.min(behind, -d); } return { place, ahead, behind };
}

// ───────── Training ─────────
export type Work = 'long' | 'fast' | 'up' | 'down' | 'pair' | 'wind' | 'rest';
export const WORKS: Work[] = ['long', 'fast', 'up', 'down', 'pair', 'wind', 'rest'];
export function train(w: Runner, k: Work): void {
  if (k === 'long') w.v += Math.max(0.007, (0.06 * (5.75 - w.v)) / 1.25); if (k === 'fast') w.gas += Math.max(1.8, (12 * (330 - w.gas)) / 180); if (k === 'up') w.up = Math.max(0.3, w.up * 0.88); if (k === 'down') w.down = Math.min(0.5, w.down * 1.12); if (k === 'pair') w.draft = Math.min(1.4, w.draft + 0.12); if (k === 'wind') w.wind = Math.max(0.2, w.wind * 0.88);
  w.tired = k === 'rest' ? Math.max(0, w.tired - 3) : w.tired + 1;
}
export const week = (all: Runner[]): void => { for (const w of all) w.tired = Math.max(0, w.tired - 1.5); };
export const slots = (place: number, time: number, third: number): number => (place > 3 ? 8 : 12) + (place <= 3 && time < third * 0.985 ? 2 : 0);
/** Ability on the scale the levels were made with. */
export const power = (w: Runner): number => (w.v - 4) * 100;
/** What the teacher would write on the board: the weakest first, breath now and then, and what the next race asks for. */
export function planOf(team: Runner[], n: number, next: Leg[]): { id: Id; work: Work }[] {
  const t = team.map((w) => ({ ...w })), out: { id: Id; work: Work }[] = [], windy = next.reduce((a, l) => a + l.wind, 0) / next.length > 0.6, hills = next.filter((l) => l.shape.some((q) => q.s > 0)).length > 2; let k = 0;
  while (out.length < n) { const w = t.filter((q) => q.tired < 3.5).sort((a, b) => a.v + a.gas / 900 - (b.v + b.gas / 900))[0]; if (!w) { const x = [...t].sort((a, b) => b.tired - a.tired)[0]; train(x, 'rest'); out.push({ id: x.id, work: 'rest' }); continue; } k++; const work: Work = k % 5 === 4 ? (windy && w.wind > 0.5 ? 'wind' : hills && w.up > 0.5 ? 'up' : 'fast') : k % 3 === 2 ? 'fast' : 'long'; train(w, work); out.push({ id: w.id, work }); } return out;
}
/** Who fits which leg: tried by numbers alone. */
export function bestOrder(team: Runner[], legs: Leg[]): Id[] {
  const cost = (w: Runner, l: Leg, j: number): number => { let a = 0, m = 0; for (const q of l.shape) { a += (q.to - m) / (w.v + (q.s > 0 ? -0.7 * w.up : q.s < 0 ? w.down : 0) - 0.12 * l.wind * w.wind); m = q.to; } return a - w.gas / w.v - (j === legs.length - 1 && w.id === 'mei' ? 6 : 0) + (j === 0 && w.shy ? 6 : 0); };
  let best: Id[] = [], top = 1e9; const go = (left: Runner[], j: number, sum: number, got: Id[]): void => { if (sum >= top) return; if (j === legs.length) { top = sum; best = got; return; } for (const w of left) go(left.filter((q) => q !== w), j + 1, sum + cost(w, legs[j], j), [...got, w.id]); }; go(team, 0, 0, []); return best;
}

// ───────── Somebody who runs, for the checking script and the front page ─────────
export interface Hand { /** How well it follows, spreads its breath and thinks ahead, 0 to 1. */ skill: number }
export class Bot {
  wait = 0; readonly h: Hand; readonly roll: () => number;
  constructor(h: Hand, roll: () => number) { this.h = h; this.roll = roll; }
  step(q: Run, dt: number): void {
    this.wait -= dt; if (this.wait > 0) return; this.wait = 6 + (1 - this.h.skill) * 26 * this.roll(); const s = this.h.skill, rest = q.left / q.leg.m, share = q.gas / q.full;
    if (q.empty) { q.mode = 'ease'; return; } if (q.left < LAST) { const cost = q.who.v * 0.18 * (q.left / (q.who.v * 1.15)) * q.who.sprint; q.mode = q.gas > cost * (0.75 + 0.35 * s) || q.left < 120 * s + 60 ? (q.gas > 3 ? 'sprint' : 'hold') : 'push'; return; }
    if (this.roll() < (1 - s) * 0.45) { q.mode = this.roll() < 0.75 ? 'push' : 'hold'; return; }
    // The pace that would use up all breath just at the line; whoever runs faster than that is worth following.
    const up = q.now > 0, down = q.now < 0, wish = q.pace('hold', false) + (q.gas / (q.left / q.v)) * (0.7 + 0.3 * s), f = q.stuck, sees = this.roll() < 0.08 + 0.92 * s, worth = (o: Other): boolean => o.v > wish * (0.955 + 0.04 * s);
    if (f && worth(f)) { q.mode = share > 0.97 && s > 0.8 && f.v < wish * 1.004 ? 'push' : 'hold'; return; }
    const cand = q.others.filter((o) => !o.gone && o !== f && o.x - q.x > 0.4 && o.x - q.x < 8 + 22 * s && worth(o)).sort((a, b) => a.x - b.x)[0];
    if (sees && cand) { const l = Math.round(cand.lane); if (l !== q.to) q.to = q.open(q.to + Math.sign(l - q.to)) ? q.to + Math.sign(l - q.to) : q.to; q.mode = share > 0.1 ? 'push' : 'hold'; return; }
    if (sees && f) { const l = [q.to + 1, q.to - 1].filter((v) => q.open(v)).sort((a, b) => this.gapIn(q, b) - this.gapIn(q, a))[0]; if (l !== undefined) q.to = l; }
    if (this.roll() > 0.3 + 0.7 * s) { q.mode = this.roll() < 0.6 ? 'push' : 'hold'; return; } q.mode = share > rest * (up ? 0.55 : down ? 1.2 : 0.96) ? 'push' : down && share < 0.9 ? 'ease' : 'hold';
  }
  private gapIn(q: Run, l: number): number { return Math.min(99, ...q.others.filter((o) => !o.gone && Math.round(o.lane) === l && o.x > q.x).map((o) => o.x - q.x)); }
}
/** Runs a whole race by a bot; the script and the "ten legs" table use it. */
export function relay(i: number, team: Runner[], order: Id[], hand: Hand, roll: () => number, year = 0): { time: number; place: number; runs: Run[] } {
  const f = field(i, year), legs = legsOf(i, year), runs: Run[] = []; let T = 0; legs.forEach((l, j) => { const q = new Run(l, team.find((w) => w.id === order[j])!, T, legTime(i, j, year), f.start.map((s, k) => ({ start: s[j], at: f.at[k][j] })), seedOf(i, j, year)), b = new Bot(hand, roll); while (!q.done && q.t < 4000) { b.step(q, 0.4); q.step(0.4); } T += q.t; runs.push(q); });
  return { time: T, place: 1 + f.total.filter((t) => t < T).length, runs };
}
export const seedOf = (i: number, j: number, year: number): number => i * 100 + j * 7 + 3 + year * 5000;
/** The order of races 1 to 3 is given. */
export const GIVEN: Id[][] = [['hatsu', 'umi', 'mei'], ['hatsu', 'gaku', 'umi', 'mei'], ['umi', 'hatsu', 'gaku', 'suzu', 'mei']];
export const teamAt = (i: number): Id[] => (i === 0 ? ['hatsu', 'umi', 'mei'] : i === 1 ? ['hatsu', 'umi', 'mei', 'gaku'] : ['hatsu', 'umi', 'gaku', 'suzu', 'mei']);
