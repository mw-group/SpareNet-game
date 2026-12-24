// The law of the road, without pictures: an old truck, one litre, hills that lend and give back.
// Metres, seconds, kilograms, newtons. The player's second is five of the truck's.

export const WARP = 5, FULL = 1000, SPARK = 12;
export interface Zone { from: number; to: number; /** km/h */ limit: number }
/** Wind in m/s: against the truck is positive. */
export interface Wind { from: number; to: number; v: number }
export interface Road { /** Length and slope in percent, one after another. */ parts: [number, number][]; limit: number; zones: Zone[]; winds: Wind[]; time: number; need: number; mass?: number; roll?: number }
export interface Kit { tyres: number; nose: number; body: number }
export const PLAIN: Kit = { tyres: 0, nose: 0, body: 0 };
const POWER = 34000, PUSH = 9000, RATE = POWER / 0.3 / 32e6 * 1000, G = 9.81, BRAKE = 2.6;
/** Millilitres that burn in one second of the truck. */
export const BURN = RATE;

export class Track {
  readonly len: number;
  readonly road: Road;
  private h: Float64Array;
  private s: Float64Array;
  constructor(road: Road) {
    // Slopes run into each other over eighty metres, so crests and feet are round.
    this.road = road; this.len = road.parts.reduce((s, p) => s + p[0], 0); const n = Math.ceil(this.len / 5) + 121, raw = new Float64Array(n), at = (x: number): number => { let q = x; for (const [l, p] of road.parts) { if (q < l) return p / 100; q -= l; } return 0; };
    for (let i = 0; i < n; i++) raw[i] = at(i * 5); this.s = new Float64Array(n); this.h = new Float64Array(n); for (let i = 0; i < n; i++) { let s = 0, c = 0; for (let j = -8; j <= 8; j++) { const w = 9 - Math.abs(j); s += w * raw[Math.max(0, Math.min(n - 1, i + j))]; c += w; } this.s[i] = s / c; } for (let i = 1; i < n; i++) this.h[i] = this.h[i - 1] + ((this.s[i] + this.s[i - 1]) / 2) * 5;
  }
  private get(a: Float64Array, x: number): number { const u = Math.max(0, Math.min(a.length - 1.001, x / 5)), i = Math.floor(u), f = u - i; return a[i] * (1 - f) + a[i + 1] * f; }
  slope(x: number): number { return x < 0 ? 0 : this.get(this.s, x); }
  height(x: number): number { return x < 0 ? 0 : this.get(this.h, x); }
  limit(x: number): number { for (const z of this.road.zones) if (x >= z.from && x < z.to) return z.limit; return this.road.limit; }
  wind(x: number): number { for (const w of this.road.winds) if (x >= w.from && x < w.to) return w.v; return 0; }
  /** The next sign ahead that asks for less than now. */
  ahead(x: number): Zone | null { let best: Zone | null = null; for (const z of this.road.zones) if (z.from > x && (!best || z.from < best.from)) best = z; return best; }
}
export class Truck {
  x = 0;
  v = 0;
  fuel = FULL;
  t = 0;
  on = false;
  /** The mate brakes because of a sign. */
  mate = false;
  braking = false;
  /** Stretches in which the engine burnt. */
  burnt: [number, number][] = [];
  sparks = 0;
  readonly track: Track;
  readonly mass: number;
  private roll: number;
  private drag: number;
  constructor(track: Track, kit: Kit = PLAIN) { this.track = track; this.mass = 3500 - 150 * kit.body + (track.road.mass ?? 0); this.roll = 0.011 * (track.road.roll ?? 1) * 0.93 ** kit.tyres; this.drag = 0.6 * 3.2 * 0.91 ** kit.nose; }
  /** What the hill, the tyres and the wind do to it, in m/s². */
  pull(x = this.x, v = this.v): number { const s = this.track.slope(x), w = v + this.track.wind(x); return -G * s - (v > 0.01 ? G * this.roll : 0) - (this.drag * w * Math.abs(w)) / this.mass; }
  get push(): number { return Math.min(PUSH, POWER / Math.max(1, this.v)) / this.mass; }
  /** dt in seconds of the truck. */
  step(dt: number, burn: boolean, brake = false): void {
    if (this.fuel <= 0) burn = false;
    if (burn && !this.on) { this.fuel = Math.max(0, this.fuel - SPARK); this.sparks++; this.burnt.push([this.x, this.x]); }
    this.on = burn; this.t += dt; let a = this.pull(); if (burn) { this.fuel = Math.max(0, this.fuel - RATE * dt); a += this.push; }
    const cap = this.track.limit(this.x) / 3.6; this.mate = this.v > cap + 0.15; this.braking = brake && this.v > 0; if (brake) a -= BRAKE;
    let v = this.v + a * dt; if (this.mate) v = Math.max(cap, Math.min(v, this.v - BRAKE * dt)); else if (this.v <= cap + 0.15 && v > cap) v = Math.max(cap, Math.min(v, this.v)); // At the limit the mate holds it there.
    if (v > cap && !this.mate) v = cap; if (v < 0) v = 0; this.x += ((this.v + v) / 2) * dt; this.v = v; if (burn && this.burnt.length) this.burnt[this.burnt.length - 1][1] = this.x;
  }
  get still(): boolean { return this.v < 0.05; }
  /** How far it would roll from here with the engine off, at most `most` metres. */
  reach(most = 3000): number { const c = new Truck(this.track); Object.assign(c, { x: this.x, v: this.v, fuel: 0, mass: this.mass, roll: this.roll, drag: this.drag }); while (c.x < this.x + most && c.x < this.track.len + 300) { c.step(0.25, false); if (c.still) break; } return c.x; }
}
