// The numbers of the game and everything that can be decided without a picture: wind, the flight of the rope, hauling, the eighteen wrecks, the store, the old man's forty nights.
export type Load = 0 | 1 | 2;
export type Hull = 'cutter' | 'sail' | 'steam' | 'two' | 'three' | 'light' | 'ferry';
/** twist: how many degrees the wind far out differs from the wind at the gun. */
export interface Wreck {
  hull: Hull; tint: number; far: number; wind: number; sway: number; people: number; tide: number; twist: number;
  night?: boolean; snow?: boolean; turns?: boolean; lull?: boolean; swell?: boolean; logs?: boolean; cold?: number; pair?: 'ships' | 'halves'; kids?: number; dim?: boolean;
}
export const WRECKS: Wreck[] = [
  { hull: 'cutter', tint: 0, far: 90, wind: 4, sway: 1, people: 5, tide: 100, twist: 0 },
  { hull: 'cutter', tint: 1, far: 110, wind: 6, sway: 2, people: 6, tide: 110, twist: 8 },
  { hull: 'sail', tint: 0, far: 130, wind: 8, sway: 3, people: 7, tide: 120, twist: 70 },
  { hull: 'steam', tint: 0, far: 150, wind: 8, sway: 5, people: 8, tide: 130, twist: 15 },
  { hull: 'two', tint: 0, far: 130, wind: 12, sway: 4, people: 8, tide: 100, twist: 15 },
  { hull: 'cutter', tint: 2, far: 170, wind: 9, sway: 3, people: 9, tide: 140, twist: 20, night: true },
  { hull: 'sail', tint: 1, far: 180, wind: 11, sway: 4, people: 9, tide: 140, twist: 25, logs: true },
  { hull: 'steam', tint: 1, far: 190, wind: 10, sway: 4, people: 10, tide: 130, twist: 20, cold: 2 },
  { hull: 'cutter', tint: 3, far: 200, wind: 12, sway: 5, people: 10, tide: 120, twist: 25, night: true, swell: true },
  { hull: 'two', tint: 1, far: 170, wind: 15, sway: 5, people: 12, tide: 120, twist: 15, turns: true },
  { hull: 'three', tint: 0, far: 220, wind: 10, sway: 4, people: 11, tide: 140, twist: 30 },
  { hull: 'steam', tint: 2, far: 230, wind: 12, sway: 3, people: 12, tide: 140, twist: 20, night: true, snow: true },
  { hull: 'steam', tint: 3, far: 210, wind: 15, sway: 5, people: 12, tide: 120, twist: 25, pair: 'ships' },
  { hull: 'steam', tint: 0, far: 250, wind: 11, sway: 4, people: 10, tide: 130, twist: 30, night: true },
  { hull: 'sail', tint: 2, far: 240, wind: 14, sway: 5, people: 12, tide: 120, twist: 25, lull: true },
  { hull: 'steam', tint: 4, far: 260, wind: 13, sway: 4, people: 12, tide: 120, twist: 25, pair: 'halves' },
  { hull: 'ferry', tint: 0, far: 280, wind: 12, sway: 3, people: 14, tide: 150, twist: 30, night: true, kids: 6 },
  { hull: 'light', tint: 0, far: 270, wind: 16, sway: 6, people: 16, tide: 180, twist: 35, night: true, dim: true },
];

// ───────── The store ─────────

export type Gear = 'bench' | 'winch' | 'rest' | 'flags' | 'wax' | 'beam' | 'fire' | 'twin';
export const GEAR: { id: Gear; price: number[]; from: number }[] = [
  { id: 'bench', price: [80, 180, 320], from: 1 }, { id: 'winch', price: [90, 200, 360], from: 1 }, { id: 'rest', price: [100, 220], from: 2 }, { id: 'flags', price: [120, 260], from: 4 },
  { id: 'wax', price: [110, 240], from: 5 }, { id: 'beam', price: [150], from: 6 }, { id: 'fire', price: [140, 300], from: 10 }, { id: 'twin', price: [340], from: 13 },
];
export type Own = Record<Gear, number>;
export const BARE: Own = { bench: 0, winch: 0, rest: 0, flags: 0, wax: 0, beam: 0, fire: 0, twin: 0 };
/** Seconds to load; seconds for one trip along the rope; how much the gun trembles; people one rope carries; time of a tide. */
export const reload = (o: Own): number => [10, 8, 6.5, 5][o.bench], trip = (o: Own, far: number, two = false): number => [12, 10, 8.5, 7.5][o.winch] * Math.pow(far / 180, 0.7) * (two ? 1.45 : 1), tremble = (o: Own, wind: number): number => 0.042 * wind * [1, 0.8, 0.65][o.rest], strands = (o: Own): number => [3, 5, 8][o.wax], tideOf = (w: { tide: number }, o: Own): number => w.tide * [1, 1.08, 1.15][o.fire];
export const REPAIRS = [200, 300, 500, 800];
export const pay = (i: number, all: boolean, star: boolean, home: number): number => home * 10 + (all ? 60 + 10 * i : 0) + (star ? 40 : 0);

// ───────── Wind ─────────

export const dice = (seed: number): (() => number) => { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; };
/** x: to the right, z: out to sea. */
export interface Air { x: number; z: number }
export interface Weather { force: number; from: number; twist: number; turns: boolean; lull: boolean; seed: number }
/** Every new rope brings a new wind: a quarter more or less, from another side. */
export function weather(w: Wreck, seed: number): Weather {
  const d = dice(seed), side = d() < 0.5 ? -1 : 1, lean = (d() - 0.5) * 1.7; return { force: Math.min(w.dim ? 15.8 : 17.5, w.wind * (0.75 + d() * 0.5)), from: side > 0 ? lean : Math.PI + lean, twist: ((d() < 0.5 ? -1 : 1) * w.twist * (0.7 + d() * 0.3) * Math.PI) / 180, turns: !!w.turns, lull: !!w.lull, seed: Math.floor(d() * 1000) };
}
/** Seconds until the ten quiet ones; 0 while it is quiet. */
export const calmIn = (t: number): number => { const k = t % 50; return k < 34 ? 34 - k : k < 44 ? 0 : 84 - k; };
/** The wind at time t, k of the way out (0 at the gun, 1 at the ship). Ribbon, foam, smoke and the flying rope all read this. */
export function air(q: Weather, t: number, k: number): Air {
  let f = q.force * (1 + 0.1 * Math.sin(t * 0.7 + q.seed) + 0.07 * Math.sin(t * 1.9 + q.seed * 2 + k)), a = q.from + q.twist * k;
  if (q.turns) { const m = t / 60, n = Math.floor(m), s = Math.min(1, Math.max(0, (m - n - 0.88) / 0.12)); a += (n + s * s * (3 - 2 * s)) * (Math.PI / 2); }
  if (q.lull) { const c = t % 50, s = c < 33 ? 1 : c < 34 ? 34 - c : c < 44 ? 0 : c < 45 ? c - 44 : 1; f *= 0.12 + 0.88 * s; }
  return { x: Math.cos(a) * f, z: Math.sin(a) * f * 0.55 };
}

// ───────── The rope in the air ─────────

export const MUZZLE = 25, DECK = 4, SPEED = [62, 85, 112], REACH = [180, 240, 300], WIDE = 9, LOW = 5, HIGH = 20;
export interface Spot { x: number; y: number; z: number }
/** One flight, a point every 0.05 s: up and side in degrees, until it is in the water or 60 m behind the ship. */
export function flight(up: number, side: number, load: Load, t0: number, q: Weather, far: number): Spot[] {
  const e = (up * Math.PI) / 180, a = (side * Math.PI) / 180, v = SPEED[load], dt = 0.01, out: Spot[] = [{ x: 0, y: MUZZLE, z: 0 }]; let x = 0, y = MUZZLE, z = 0, vx = Math.cos(e) * Math.sin(a) * v, vy = Math.sin(e) * v, vz = Math.cos(e) * Math.cos(a) * v, n = 0;
  while (y > 0 && z < far + 60 && n < 1200) {
    const w = air(q, t0 + n * dt, Math.min(1, Math.max(0, z / far))), rx = vx - w.x, ry = vy, rz = vz - w.z, s = Math.hypot(rx, ry, rz), c = (0.0035 + (0.0009 * Math.hypot(x, y - MUZZLE, z)) / 100) * s;
    vx -= c * rx * dt; vy -= (c * ry + 9.8) * dt; vz -= c * rz * dt; x += vx * dt; y += vy * dt; z += vz * dt; if (++n % 5 === 0) out.push({ x, y: Math.max(0, y), z });
  }
  out.push({ x, y: Math.max(0, y), z }); return out;
}
export const PERIOD = 6.5, BACK = 0.12;
/** One thing to shoot at. masts: where they stand, seen from the middle of the ship. */
export interface Mark { x: number; masts: number[]; drift: number }
export function marks(w: Wreck, seed: number): Mark[] {
  const d = dice(seed + 77), off = (d() < 0.5 ? -1 : 1) * (5 + d() * 7) * Math.min(1, w.far / 150), masts = w.hull === 'two' ? [-9, 9] : [0];
  return w.pair === 'ships' ? [{ x: off - 36, masts, drift: 0 }, { x: off + 36, masts, drift: 0 }] : w.pair === 'halves' ? [{ x: off - 27, masts, drift: -0.12 }, { x: off + 27, masts, drift: 0.12 }] : [{ x: off, masts, drift: 0 }];
}
export const lean = (w: { sway: number }, t: number): number => w.sway * Math.sin((t * Math.PI * 2) / PERIOD);
export const middle = (m: Mark, t: number): number => m.x + m.drift * t;
export interface Hit { mark: number; between: boolean; at: number; x: number; y: number }
/** Does this flight, fired at t0, lie over a mast? `at` is the index in the path. */
export function hooks(path: Spot[], w: Wreck, ms: Mark[], t0: number): Hit | null {
  for (let i = 1; i < path.length; i++) {
    const a = path[i - 1], b = path[i]; if (b.z < w.far) continue; const k = (w.far - a.z) / (b.z - a.z || 1), x = a.x + (b.x - a.x) * k, y = a.y + (b.y - a.y) * k, t = t0 + (i - 1 + k) * 0.05; if (y < DECK + LOW || y > DECK + HIGH) return null;
    for (let m = 0; m < ms.length; m++) { const c = middle(ms[m], t) + lean(w, t), xs = ms[m].masts; if (x > c + xs[0] - WIDE && x < c + xs[xs.length - 1] + WIDE) return { mark: m, between: xs.length > 1 && x > c + xs[0] && x < c + xs[1], at: i, x, y }; } return null;
  }
  return null;
}

// ───────── Hauling ─────────

export const REEFS = [0.34, 0.68], GAP = 2.4, ZONE = 0.055, BURST = 0.75;
/** The crest breaks over the first reef at these times and GAP seconds later over the second. */
export function crests(seed: number, end = 400): number[] { const d = dice(seed + 5), o: number[] = []; let t = 3 + d() * 3; while (t < end) { o.push(t); t += 4.6 + d() * 2.6; } return o; }
/** How far the ship leans out, 0 to 1; above TAUT the rope is a straight line. */
export const strain = (t: number): number => Math.max(0, Math.sin((t * Math.PI * 2) / PERIOD)), TAUT = 0.86;
/** One trip along the rope: p goes from 0 (ship) to 1 (shore). */
export class Trip {
  p = 0; wear = 0; wet = 0; pulled = 0; private hitBy = new Set<number>(); private o: { secs: number; two: boolean; waves: number[] };
  constructor(o: { secs: number; two: boolean; waves: number[] }) { this.o = o; }
  /** Returns what happened in this step. */
  step(dt: number, t: number, pull: number): 'wave' | null {
    if (pull > 0.05) { this.p = Math.min(1, this.p + (dt / this.o.secs) * pull); if (strain(t) > TAUT) { this.wear += dt * pull * (this.o.two ? 0.26 : 0.15); this.pulled += dt; } }
    for (let r = 0; r < 2; r++) for (let i = 0; i < this.o.waves.length; i++) { const s = t - this.o.waves[i] - r * GAP; if (s < -1) break; if (s >= 0 && s < BURST && Math.abs(this.p - REEFS[r]) < ZONE && !this.hitBy.has(i * 2 + r)) { this.hitBy.add(i * 2 + r); this.wear += this.o.two ? 0.6 : 0.35; this.wet++; return 'wave'; } }
    return null;
  }
  get done(): boolean { return this.p >= 1; }
}

// ───────── Forty nights of the old man ─────────

export interface Night { page: number; wreck: Wreck; ropes: number; seed: number }
export function nightOf(page: number): Night {
  const d = dice(page * 131 + 9), far = Math.round((95 + page * 3.6 + d() * 30) / 5) * 5, hull = (['cutter', 'sail', 'steam', 'two', 'three', 'light'] as Hull[])[Math.floor(d() * 6)], last = page === 39, k = page % 8;
  const wreck: Wreck = { hull: last ? 'light' : hull, tint: Math.floor(d() * 3), far: last ? 270 : Math.min(275, far), wind: last ? 15 : Math.round(5 + page * 0.18 + d() * 3), sway: last ? 6 : 2 + Math.floor(d() * 4), people: 3 + Math.floor(page / 13) + (last ? 1 : 0), tide: 120, twist: 10 + d() * 30, night: last || k === 2 || k === 6, snow: k === 6, turns: k === 3 && page > 8, lull: k === 5 && page > 8, swell: k === 7 && page > 8 };
  return { page, wreck, seed: page * 977 + 31, ropes: last ? 4 : 3 + Math.floor(page / 16) + (wreck.people > 4 ? 1 : 0) };
}

export type Kind = 'grown' | 'child' | 'cold';
export function aboard(w: Wreck): Kind[] { return Array.from({ length: w.people }, (_, i) => (w.kids && i % 2 === 1 && i < w.kids * 2 ? 'child' : w.cold && (i === 3 || i === 6) ? 'cold' : 'grown')); }
/** On which of two ships somebody waits. */
export const deckOf = (w: Wreck, i: number): number => (w.pair ? i % 2 : 0);
export const COLD_AT = 40, COLD_MORE = 8;
