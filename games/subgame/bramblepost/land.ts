// Bramblepost, the tools of which every land is made: noise, roads, the net of heights. What each land looks like stands in
// land1.ts and land2.ts; everything is worked out from the numbers there, so the game, the scripts that make the ground (make-world.mjs) and the checks see the same land.
//
// x is east, z is north, y is up, in metres. The sea lies at height 0; whatever is lower is under water.

export type Kind = 'grass' | 'dry' | 'wood' | 'path' | 'rock' | 'sand' | 'field' | 'thorn' | 'stone' | 'heath' | 'peat' | 'slate' | 'snow' | 'ice';
export interface Road { points: [x: number, z: number, y?: number][]; wide: number }
/** A place where the ground is made level. */
export interface Pad { x: number; z: number; r: number; soft: number; y: number }

/** Every land is a square; this is half its side. */
export const EDGE = 200;
export const CELL = 2;
export const SEA = 0;

export const clamp = (v: number, a: number, b: number): number => (v < a ? a : v > b ? b : v);
export const mix = (a: number, b: number, t: number): number => a + (b - a) * t;
/** 0 at a, 1 at b, soft at both ends. */
export const soft = (a: number, b: number, v: number): number => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// ───────── noise ─────────
export function hash(x: number, z: number, seed = 0): number {
  let h = Math.imul(x | 0, 374761393) ^ Math.imul(z | 0, 668265263) ^ Math.imul(seed | 0, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1103515245);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
/** Smooth noise from 0 to 1; `size` is the width of its hills. */
export function noise(x: number, z: number, size: number, seed = 0): number {
  const u = x / size, v = z / size, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j;
  const s = a * a * (3 - 2 * a), t = b * b * (3 - 2 * b);
  return mix(mix(hash(i, j, seed), hash(i + 1, j, seed), s), mix(hash(i, j + 1, seed), hash(i + 1, j + 1, seed), s), t);
}

/** What makes one land different from another in its shape and its ground. */
export interface LandShape {
  pads: Record<string, Pad>; roads: Road[]; fields: Field[];
  /** The land before anybody built on it. */
  wild(x: number, z: number): number;
  /** What the ground is made of, from its height, its steepness and where it lies. */
  kind(x: number, z: number, y: number, steep: number): Kind;
  /** How much of a wood stands here, how long the grass stands, how thick the flowers: each from 0 to 1. */
  woods(x: number, z: number): number; lush(x: number, z: number): number; blooms(x: number, z: number): number;
}
/** The land one is in. regions.ts sets it. */
let now: LandShape;
export let PADS: Record<string, Pad> = {}, ROADS: Road[] = [], FIELDS: Field[] = [];
export function useShape(s: LandShape): void { now = s; PADS = s.pads; ROADS = s.roads; FIELDS = s.fields; feet.clear(); }
const wild = (x: number, z: number): number => now.wild(x, z);
export const woods = (x: number, z: number): number => now.woods(x, z), lush = (x: number, z: number): number => now.lush(x, z), blooms = (x: number, z: number): number => now.blooms(x, z);
export function kindAt(g: Ground, x: number, z: number): Kind { const s = g.slope(x, z, 1.5); return now.kind(x, z, g.at(x, z), Math.hypot(s.x, s.z)); }

export function near(px: number, pz: number, road: Road): { d: number; y: number | null } {
  let best = 1e9, y: number | null = null;
  const p = road.points;
  for (let i = 0; i + 1 < p.length; i++) {
    const [ax, az, ay] = p[i], [bx, bz, by] = p[i + 1], dx = bx - ax, dz = bz - az;
    const t = clamp(((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz), 0, 1), d = Math.hypot(px - ax - dx * t, pz - az - dz * t);
    if (d < best) { best = d; y = ay === undefined && by === undefined ? null : mix(ay ?? footing(ax, az), by ?? footing(bx, bz), t); }
  }
  return { d: best, y };
}
/** Where a graded piece of road meets one that only follows the land, it begins at the height of the land. */
const feet = new Map<string, number>();
function footing(x: number, z: number): number { const k = x + ',' + z; let y = feet.get(k); if (y === undefined) feet.set(k, (y = Math.max(1.1, wildRoad(x, z)))); return y; }
/** Metres to the middle of the nearest road. */
export function roadAt(x: number, z: number): number { let d = 1e9; for (const r of ROADS) d = Math.min(d, near(x, z, r).d - r.wide); return d; }

/** Height of the ground at any point, as the mesh is made from it at every corner of a net two metres wide. */
export function heightAt(x: number, z: number): number {
  let h = wild(x, z);
  for (const p of Object.values(PADS)) { const d = Math.hypot(x - p.x, z - p.z); if (d < p.r + p.soft) h = mix(h, p.y, soft(p.r + p.soft, p.r, d)); }
  const by = ROADS.map((r) => ({ r, n: near(x, z, r) })).filter((q) => q.n.d <= q.r.wide + 7);
  // A road without a height of its own only smooths the ground it crosses, and never leads through water.
  for (const { r, n } of by) if (n.y === null) h = mix(h, Math.max(1.1, wildRoad(x, z)), (h > 1 ? 0.75 : 1) * soft(r.wide + 6, r.wide, n.d));
  // Where several graded roads meet, the nearest counts.
  const graded = by.filter((q) => q.n.y !== null).sort((p, q) => q.n.d - p.n.d);
  for (const { r, n } of graded) h = mix(h, n.y!, soft(r.wide + 3.2, r.wide + 0.9, n.d));
  return h;
}
/** The broad shape of the land under a road. */
function wildRoad(x: number, z: number): number {
  let s = 0;
  for (const [a, b] of [[0, 0], [5, 0], [-5, 0], [0, 5], [0, -5]]) { let h = wild(x + a, z + b); for (const p of Object.values(PADS)) { const d = Math.hypot(x + a - p.x, z + b - p.z); if (d < p.r + p.soft) h = mix(h, p.y, soft(p.r + p.soft, p.r, d)); } s += h; }
  return s / 5;
}

/** The net of heights of one region, read by feet, eyes and scenery alike. */
export class Ground {
  readonly n: number;
  readonly h: Float32Array;
  readonly edge = EDGE;
  constructor() {
    const edge = EDGE;
    this.n = (2 * edge) / CELL + 1;
    this.h = new Float32Array(this.n * this.n);
    for (let j = 0; j < this.n; j++) for (let i = 0; i < this.n; i++) this.h[j * this.n + i] = heightAt(i * CELL - edge, j * CELL - edge);
  }
  corner(i: number, j: number): number { const m = this.n - 1; return this.h[clamp(j, 0, m) * this.n + clamp(i, 0, m)]; }
  /** Height on the very triangles that are drawn: each square is cut from its lower left to its upper right corner. */
  at(x: number, z: number): number {
    const m = this.n - 1.0001, u = clamp((x + this.edge) / CELL, 0, m), v = clamp((z + this.edge) / CELL, 0, m), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j;
    const k = j * this.n + i, p = this.h[k], q = this.h[k + 1], r = this.h[k + this.n], s = this.h[k + this.n + 1];
    return a > b ? p + (q - p) * a + (s - q) * b : p + (r - p) * b + (s - r) * a;
  }
  /** Which way the ground falls: how much it rises to the east and to the north per metre. */
  slope(x: number, z: number, e = 0.7): { x: number; z: number } { return { x: (this.at(x + e, z) - this.at(x - e, z)) / (2 * e), z: (this.at(x, z + e) - this.at(x, z - e)) / (2 * e) }; }
  /** Meets the ground on the way from a to b? Returns how far along (0 to 1), or 1. */
  ray(ax: number, ay: number, az: number, bx: number, by: number, bz: number, over = 0.2): number {
    const d = Math.hypot(bx - ax, bz - az, by - ay), n = Math.max(2, Math.ceil(d / 0.8));
    for (let i = 1; i <= n; i++) { const t = i / n; if (mix(ay, by, t) < this.at(mix(ax, bx, t), mix(az, bz, t)) + over) return (i - 1) / n; }
    return 1;
  }
}

export interface Field { x: number; z: number; w: number; d: number; ry: number; crop: 'wheat' | 'cabbage' }
export function inField(f: Field, x: number, z: number, more = 0): boolean {
  const a = (f.ry * Math.PI) / 180, dx = x - f.x, dz = z - f.z, u = dx * Math.cos(a) - dz * Math.sin(a), v = dx * Math.sin(a) + dz * Math.cos(a);
  return Math.abs(u) < f.w / 2 + more && Math.abs(v) < f.d / 2 + more;
}
