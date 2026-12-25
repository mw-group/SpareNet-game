// The rules without a picture: snow, dogs, sled and sleep. A race is a small state that a list of moves (run, stop, feed,
// lead, sleep, wake) drives; the same moves give the same race, so a run can be stored, shown again or sent elsewhere.

/** One dog: what an hour costs it, how hard it pulls, how much more it costs to lead, how well it sleeps. */
export interface Dog { id: string; cost: number; pull: number; lead: number; rest: number }
const D = (id: string, cost: number, pull: number, lead: number, rest: number): Dog => ({ id, cost, pull, lead, rest });
export const DOGS: Dog[] = [D('ash', 0.92, 1, 1.25, 1), D('man', 1, 1.05, 1.35, 1), D('mo', 0.95, 1, 1.3, 1.1), D('dadou', 1.12, 1.18, 2.2, 1), D('erdou', 1.12, 1.18, 2.2, 1), D('yuki', 0.88, 0.92, 1.6, 1.1), D('nail', 1, 1.1, 1.9, 0.9), D('sock', 1, 1, 1.7, 1.15), D('captain', 1.05, 0.85, 1.05, 0.85), D('flint', 1.15, 1.22, 1.9, 1.05), D('grain', 0.85, 0.88, 1.8, 1.1), D('bell', 0.95, 1.02, 1.4, 0.95)];
export const MO = 2, DADOU = 3, ERDOU = 4, SOCK = 7, TEAM = 8;
export const willing = (d: number): boolean => DOGS[d].lead < 1.5;
/** Levels bought: lighter sled, boots, straw. */
export interface Kit { sled: number; boots: number; straw: number }
export const PRICE = [45, 80, 130];
/** Warm or cold weather: from hour to hour after the start, how much softer or harder; `day` = every day from clock to clock. */
export interface Spell { from: number; to: number; by: number; day?: boolean }
export interface Course { id: string; km: number; start: number; limit: number; prize: number; nova: number; spells: Spell[]; woods: [number, number][]; look: string }
const C = (id: string, km: number, start: number, limit: number, prize: number, nova: number, look: string, woods: [number, number][], ...spells: Spell[]): Course => ({ id, km, start, limit, prize, nova, look, woods, spells });
/** Eight races. `woods` are stretches out of the wind: sleep there is worth a sixth more. */
export const RACES: Course[] = [
  C('mouth', 60, 9, 13.5, 60, 10, 'coast', [[24, 31]]),
  C('pines', 100, 9, 18.5, 85, 16, 'pine', [[20, 30], [48, 58], [80, 86]]),
  C('lake', 130, 14, 16, 100, 15, 'lake', [[46, 52], [92, 97]], { from: 0, to: 999, by: 0.3 }),
  C('fog', 160, 18, 30.5, 120, 28, 'fog', [[38, 46], [84, 95], [128, 134]], { from: 6, to: 14, by: -0.25 }),
  C('towns', 200, 6, 28.5, 140, 28, 'town', [[14, 22], [66, 78], [118, 126], [160, 168]], { from: 0, to: 10, by: -0.3 }, { from: 24, to: 999, by: 0.15 }),
  C('river', 240, 9, 35.5, 165, 34, 'river', [[26, 36], [70, 78], [120, 134], [178, 186], [214, 220]], { from: 20, to: 999, by: 0.25 }),
  C('white', 290, 0, 37.5, 190, 36, 'white', [[44, 56], [96, 104], [150, 164], [206, 216], [250, 256]], { from: 8, to: 18, by: -0.2, day: true }),
  C('long', 340, 12, 53, 220, 52, 'long', [[30, 40], [78, 88], [126, 140], [180, 190], [236, 248], [290, 298]], { from: 14, to: 24, by: -0.35 }, { from: 34, to: 999, by: 0.2 }),
];
/** Nova's own strips: when she ran and when she slept, by turns, beginning with a run. */
export const NOVA = [[0, 5, 6], [0, 6, 10], [0, 2, 4, 5, 6], [0, 4, 7, 12.5, 14.5, 18, 21, 22, 23], [0, 5, 8, 10.5, 14.5, 17.5, 18.5], [0, 5, 8, 11, 14, 23, 25, 28.5, 29.5], [0, 8, 10, 14, 17, 20, 23], [0, 2.5, 5.5, 8, 10, 16.5, 17.5, 21, 25, 28.5, 32.5, 39, 41, 47, 48]];
const clamp = (v: number, a = 0, b = 1): number => Math.max(a, Math.min(b, v));
export const clockAt = (c: Course, t: number): number => (((c.start + t) % 24) + 24) % 24;
/** How hard the snow is, 0 to 1: hardest at four in the morning, softest at four in the afternoon; weather comes and goes within an hour. */
export function snowAt(c: Course, t: number): number {
  const k = clockAt(c, t); let v = 0.5 + 0.5 * Math.cos(((k - 4) / 24) * 2 * Math.PI);
  for (const s of c.spells) { const x = s.day ? k : t; v += s.by * clamp(Math.min(x - s.from + (s.from ? 0.5 : 1), s.to - x + 0.5)); } return clamp(v);
}
export const inWoods = (c: Course, km: number): boolean => c.woods.some(([a, b]) => km >= a && km <= b);
/** What the n-th hour of sleep gives back. */
export const SLEEP = [4, 11, 12, 10, 7, 4, 3, 2];
const nth = (h: number): number => SLEEP[Math.min(7, Math.floor(h))];
export const LOAD = 60, TIRED = 60, SOUP = 3, WOODS = 1.16;
export type Mode = 'run' | 'camp' | 'sleep' | 'done';
/** A piece of the time strip: what was done from `at` on. */
export interface Piece { at: number; run: boolean }
export interface State { t: number; km: number; team: number[]; lead: number; e: number[]; mode: Mode; slept: number; plan: number; fed: boolean[]; paw: number; pawed: number; camps: number; ran: number; pieces: Piece[]; sat: number; leads: number[]; soup: number; slack: number; next: number }
export type Move = { do: 'stop' } | { do: 'feed'; dog: number } | { do: 'paw' } | { do: 'lead'; dog: number } | { do: 'sleep'; hours: number } | { do: 'wake' } | { do: 'call'; dog: number };

export class Race {
  readonly c: Course; readonly kit: Kit; readonly seed: number; s: State;
  /** What happened in the last step, for the picture: '' | 'sit' | 'done' | 'up' | 'fox'. */
  event = '';
  constructor(c: Course, kit: Kit, team: number[], lead: number, seed = 1, s: State | null = null) {
    this.c = c; this.kit = kit; this.seed = seed;
    this.s = s ? JSON.parse(JSON.stringify(s)) as State : { t: 0, km: 0, team: [...team], lead, e: team.map(() => 100), mode: 'run', slept: 0, plan: 0, fed: team.map(() => false), paw: -1, pawed: -1, camps: 0, ran: 0, pieces: [{ at: 0, run: true }], sat: -1, leads: [lead], soup: 0, slack: -1, next: 1.4 + (seed % 5) * 0.2 };
  }
  /** The sled gets lighter as food is eaten, and with every level. */
  get load(): number { return 1 + 0.2 * (1 - 0.1 * this.kit.sled) ** 1.6 * (1 - 0.45 * Math.min(1, this.s.t / (this.c.limit > 900 ? this.c.km / 6.5 : this.c.limit))); }
  get snow(): number { return snowAt(this.c, this.s.t); }
  get mean(): number { return this.s.e.reduce((a, v) => a + v, 0) / this.s.e.length; }
  /** Kilometres an hour, now or on other snow. */
  speed(snow = this.snow): number {
    const { s } = this, low = (v: number): number => (v >= TIRED ? 1 : 0.45 + 0.55 * (Math.max(0, v) / TIRED)), pull = s.team.reduce((a, d) => a + DOGS[d].pull, 0) / s.team.length, l = s.e[s.team.indexOf(s.lead)];
    return ((6.5 + 9 * snow) * low(this.mean) * (0.55 + 0.45 * low(l)) * (0.5 + 0.5 * pull) * (s.slack >= 0 ? 0.92 : 1)) / this.load;
  }
  /** What an hour costs a dog on this snow. */
  cost(d: number, snow = this.snow, clock = clockAt(this.c, this.s.t)): number {
    const { s } = this, q = DOGS[d]; let v = (11.5 - 6.5 * snow) * this.load * q.cost * (1 - 0.05 * this.kit.boots); if (d === s.lead) v *= q.lead; if (d === MO && (clock >= 20 || clock < 8)) v *= 0.85; if ((d === DADOU || d === ERDOU) && !(s.team.includes(DADOU) && s.team.includes(ERDOU))) v *= 1.2; if (d === s.pawed) v *= 1.25; return v;
  }
  /** What an hour of sleep gives a dog, `h` hours after lying down. */
  gain(d: number, h: number, clock: number): number { return (d === SOCK && h < 1 ? 11 : nth(h)) * DOGS[d].rest * (1 + 0.08 * this.kit.straw) * (clock >= 9 && clock < 17 ? 1.25 : 1) * (inWoods(this.c, this.s.km) ? WOODS : 1); }
  /** How every dog would wake after so many hours. */
  after(hours: number): number[] { const { s } = this, out = [...s.e]; for (let h = 0; h < hours - 0.01; h += 0.25) s.team.forEach((d, i) => { out[i] = Math.min(100, out[i] + this.gain(d, s.slept + h, clockAt(this.c, s.t + h)) * 0.25); }); return out; }
  private mark(run: boolean): void { const p = this.s.pieces; if (p[p.length - 1].run !== run) p.push({ at: this.s.t, run }); }
  /** A dog that looked after a fox pulls again; the next one looks some hours later. */
  private calm(): void { const { s } = this; s.slack = -1; s.next = s.t + 1.8 + (((this.seed + Math.floor(s.t * 3)) * 7) % 10) * 0.22; }
  private camp(): void { const { s } = this; if (s.slack >= 0) this.calm(); s.mode = 'camp'; s.slept = 0; s.plan = 0; s.camps++; s.fed = s.team.map(() => false); s.pawed = -1; let h = (this.seed * 7919 + s.camps * 104729) >>> 0; h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0; s.paw = s.ran > 2 && h % 100 < 45 ? s.team[(h >>> 8) % s.team.length] : -1; s.ran = 0; }
  move(m: Move): boolean {
    const { s } = this;
    if (m.do === 'stop') { if (s.mode !== 'run') return false; this.camp(); return true; }
    if (m.do === 'call') { if (s.mode !== 'run' || s.slack !== m.dog) return false; this.calm(); return true; }
    if (s.mode !== 'camp' && s.mode !== 'sleep') return false;
    if (m.do === 'feed') { const i = s.team.indexOf(m.dog); if (i < 0 || s.fed[i]) return false; s.fed[i] = true; s.soup++; s.e[i] = Math.min(100, s.e[i] + SOUP); return true; }
    if (m.do === 'paw') { if (s.paw < 0) return false; s.paw = -1; return true; }
    if (m.do === 'lead') { if (!s.team.includes(m.dog)) return false; s.lead = m.dog; if (!s.leads.includes(m.dog)) s.leads.push(m.dog); return true; }
    if (m.do === 'sleep') { if (s.mode !== 'camp') return false; s.mode = 'sleep'; s.plan = m.hours; this.mark(false); return true; }
    if (s.mode === 'camp' && s.sat >= 0) return false; this.up(); return true;
  }
  private up(): void { const { s } = this; s.mode = 'run'; s.pawed = s.paw; s.paw = -1; s.sat = -1; this.mark(true); this.event = 'up'; }
  /** Lets some hours pass. A step is at most a quarter of an hour long. */
  step(dt: number): void {
    const { s, c } = this; this.event = '';
    if (s.mode === 'run') {
      const snow = this.snow, clock = clockAt(c, s.t), v = this.speed(snow), left = c.km - s.km, d = Math.min(dt, left / v); s.team.forEach((q, i) => { s.e[i] = Math.max(0, s.e[i] - this.cost(q, snow, clock) * d); }); s.km += v * d; s.t += d; s.ran += d; if (s.slack >= 0 && s.t > s.next + 1.2) this.calm(); else if (s.slack < 0 && s.t >= s.next && c.km - s.km > 8) { let i = Math.floor(s.t * 13 + this.seed) % s.team.length; if (s.team[i] === s.lead) i = (i + 1) % s.team.length; s.slack = s.team[i]; s.next = s.t; this.event = 'fox'; }
      if (s.km >= c.km - 1e-6) { s.km = c.km; s.mode = 'done'; this.event = 'done'; return; }
      if (c.km - s.km > 20) { const i = s.e.findIndex((e) => e <= 2); if (i >= 0) { this.camp(); s.sat = s.team[i]; this.event = 'sit'; } }
    } else if (s.mode === 'sleep') {
      const clock = clockAt(c, s.t), d = Math.min(dt, s.plan - s.slept); s.team.forEach((q, i) => { s.e[i] = Math.min(100, s.e[i] + this.gain(q, s.slept, clock) * d); }); s.slept += d; s.t += d; if (s.slept >= s.plan - 1e-6) this.up();
    }
  }
}
/** Who should lead now: the willing one with most left for what leading costs it. */
export function fresh(r: Race): number { let best = r.s.lead, v = -1; r.s.team.forEach((d, i) => { const q = (r.s.e[i] - 8) / (DOGS[d].lead * DOGS[d].cost); if (willing(d) && q > v) { v = q; best = d; } }); return best; }
/** Runs a race by a plan: hours to run, hours to sleep, and so on; after the plan ends it goes on with the last pair. */
export function drive(r: Race, plan: number[], change = true, wake: ((r: Race) => void) | null = null): number {
  let k = 0, left = plan[0]; for (let n = 0; n < 2000 && r.s.mode !== 'done'; n++) {
    if (r.s.mode === 'run') { const d = Math.min(0.25, Math.max(0.02, left)); r.step(d); if (r.s.slack >= 0) r.move({ do: 'call', dog: r.s.slack }); left -= d; if (left <= 1e-6 && r.s.mode === 'run' && r.c.km - r.s.km > 1) r.move({ do: 'stop' }); }
    if (r.s.mode === 'camp') { for (const d of r.s.team) r.move({ do: 'feed', dog: d }); r.move({ do: 'paw' }); if (change || !willing(r.s.lead)) r.move({ do: 'lead', dog: fresh(r) }); wake?.(r); r.move({ do: 'sleep', hours: r.s.sat >= 0 ? 4 : plan[Math.min(k + 1, plan.length - 1 - (plan.length % 2))] ?? 4 }); k += 2; left = plan[Math.min(k, plan.length - 1 - ((plan.length + 1) % 2))] ?? 4; } else if (r.s.mode === 'sleep') r.step(0.25);
  } return r.s.t;
}
/** The other sled on the road: runs until his dogs hang their heads, sleeps four hours, and is up again before you. */
export function dunan(c: Course): Race { const r = new Race(c, { sled: 1, boots: 1, straw: 0 }, [0, 1, 11, 5, 6, 9, 10, 7], 0, 3); return r; }
export function rival(r: Race, dt: number): void { if (r.s.mode === 'camp') { for (const d of r.s.team) r.move({ do: 'feed', dog: d }); r.move({ do: 'paw' }); r.move({ do: 'lead', dog: fresh(r) }); r.move({ do: 'sleep', hours: 4 }); } if (r.s.mode === 'run' && r.c.km - r.s.km > 15 && r.mean < 48 && r.s.ran > 2) { r.move({ do: 'stop' }); return; } r.step(dt); if (r.s.slack >= 0) r.move({ do: 'call', dog: r.s.slack }); }
