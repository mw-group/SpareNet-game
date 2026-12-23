// Bramblepost, the land itself: how high it is, what grows on it, where the roads run. Everything is worked out from
// the numbers in this file, so the game, the scripts that make the ground (make-world.mjs) and the checks see the same land.
//
// x is east, z is north, y is up, in metres. The sea lies at height 0; whatever is lower is under water.

export type Kind = 'grass' | 'dry' | 'wood' | 'path' | 'rock' | 'sand' | 'field' | 'thorn' | 'stone';
export interface Road { points: [x: number, z: number, y?: number][]; wide: number }
/** A place where the ground is made level. */
export interface Pad { x: number; z: number; r: number; soft: number; y: number }

/** The first region. */
export const EDGE = 200;
export const CELL = 2;
export const SEA = 0;

const clamp = (v: number, a: number, b: number): number => (v < a ? a : v > b ? b : v);
const mix = (a: number, b: number, t: number): number => a + (b - a) * t;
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

// ───────── places ─────────
export const PADS: Record<string, Pad> = {
  station: { x: -128, z: -122, r: 13, soft: 34, y: 23 },
  village: { x: -38, z: -52, r: 30, soft: 22, y: 9.5 },
  top: { x: 22, z: 48, r: 21, soft: 5, y: 46 },
  sorting: { x: 132, z: 92, r: 27, soft: 15, y: 19 },
  light: { x: 158, z: -142, r: 9, soft: 6, y: 15 },
  hermit: { x: 104, z: -52, r: 7, soft: 10, y: 2.6 },
  shepherd: { x: -146, z: 18, r: 9, soft: 14, y: 21 },
  campWood: { x: -112, z: 112, r: 12, soft: 12, y: 24 },
  campHill: { x: 66, z: -8, r: 11, soft: 10, y: 15 },
  campShore: { x: 34, z: -138, r: 11, soft: 12, y: 4.5 },
  stones: { x: -62, z: 58, r: 10, soft: 14, y: 17 },
  gate: { x: 62, z: 176, r: 10, soft: 10, y: 27 },
};

export const ROADS: Road[] = [
  // From the station to the village, on to the tower, round the mesa up to its top.
  { wide: 1.9, points: [[-120, -118], [-96, -106], [-74, -84], [-56, -66], [-38, -52]] },
  { wide: 1.9, points: [[-38, -52], [-16, -36], [8, -22], [34, -14, 12], [58, 2, 15], [74, 28, 19], [73, 56, 24], [55, 82, 29], [24, 92, 33.5], [-7, 80, 38], [-20, 54, 42], [-8, 42, 45], [8, 45, 46]] },
  { wide: 1.8, points: [[74, 28, 19], [96, 48], [112, 74], [130, 84]] },
  { wide: 1.7, points: [[55, 82, 29], [68, 112], [58, 142], [62, 172]] },
  { wide: 1.7, points: [[-38, -52], [-62, -28], [-92, -10], [-122, 4], [-142, 16]] },
  { wide: 1.6, points: [[-62, -28], [-70, 10], [-64, 52], [-84, 84], [-108, 104]] },
  { wide: 1.8, points: [[-38, -52], [-22, -84], [2, -112], [30, -132], [70, -146], [112, -142], [154, -140]] },
  { wide: 1.5, points: [[-128, -122], [-150, -96], [-158, -60], [-156, -20], [-146, 14]] },
];

function near(px: number, pz: number, road: Road): { d: number; y: number | null } {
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

/** The land before anybody built on it. */
function wild(x: number, z: number): number {
  const w = (noise(x, z, 46, 1) - 0.5) * 26, x1 = x + w, z1 = z + (noise(x, z, 46, 2) - 0.5) * 26;
  let h = 9 + (noise(x1, z1, 92, 3) - 0.5) * 15 + (noise(x, z, 34, 4) - 0.5) * 6 + (noise(x, z, 13, 5) - 0.5) * 1.5;
  // The land climbs to the north and west.
  h += soft(-60, 200, z) * 11 + soft(0, -190, x) * 9;
  // The mesa in the middle: a steep wall with a step half way up.
  const m = Math.hypot(x1 - 22, (z1 - 48) * 1.06) + (noise(x, z, 9, 6) - 0.5) * 3;
  h = Math.max(h, mix(h, 31, soft(47, 40, m)), mix(h, 46 + (noise(x, z, 17, 7) - 0.5) * 2, soft(33, 27.5, m)));
  // Three crags to climb, each with a flat head.
  for (const [cx, cz, r, top] of [[-92, 44, 9, 34], [168, 24, 11, 32], [-20, 148, 13, 41], [-168, -62, 8, 30]] as const) {
    const d = Math.hypot(x1 - cx, z1 - cz) + (noise(x, z, 7, 8) - 0.5) * 3;
    h = Math.max(h, mix(h, top, soft(r + 5, r, d)));
  }
  // The lagoon, its way out to the sea, and the sea to the south and east.
  const lake = Math.hypot((x1 - 104) * 0.86, z1 + 52);
  h = mix(h, -3.6, soft(54, 34, lake));
  const river = near(x1, z1, { wide: 0, points: [[120, -80], [140, -98], [168, -104], [205, -100]] }).d;
  h = mix(h, -2.6, soft(19, 7, river));
  h = mix(h, -7, soft(-158, -188, z1 + (noise(x, z, 30, 9) - 0.5) * 14));
  h = mix(h, -7, soft(172, 194, x1 + (noise(x, z, 30, 10) - 0.5) * 12) * soft(150, 60, z));
  // Walls of rock in the north and west.
  h += soft(166, 188, z + (noise(x, z, 24, 11) - 0.5) * 16) * 34;
  h += soft(-172, -190, x + (noise(x, z, 24, 12) - 0.5) * 14) * soft(-176, -120, z) * 30;
  return h;
}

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

/** What the ground is made of, from its height, its steepness and where it lies. */
export function kindAt(g: Ground, x: number, z: number): Kind {
  const y = g.at(x, z), s = g.slope(x, z, 1.5), steep = Math.hypot(s.x, s.z);
  if ((z > 178 && Math.abs(x - 62) > 13 && y > 36) || (x < -184 && y > 26)) return 'thorn';
  if (steep > 1.15) return 'rock';
  if (y < 1.5 + noise(x, z, 14, 20) * 0.9) return 'sand';
  const v = Math.hypot(x - PADS.sorting.x, z - PADS.sorting.z);
  if (v < 20 + noise(x, z, 6, 21) * 5) return 'stone';
  if (roadAt(x, z) < 0.25 + (noise(x, z, 3, 22) - 0.5)) return 'path';
  for (const f of FIELDS) if (inField(f, x, z)) return 'field';
  if (woods(x, z) > 0.5) return 'wood';
  return noise(x, z, 40, 23) > 0.6 ? 'dry' : 'grass';
}

export interface Field { x: number; z: number; w: number; d: number; ry: number; crop: 'wheat' | 'cabbage' }
export const FIELDS: Field[] = [
  { x: -84, z: -48, w: 20, d: 15, ry: 14, crop: 'wheat' }, { x: -66, z: -96, w: 17, d: 13, ry: -32, crop: 'wheat' }, { x: 4, z: -62, w: 15, d: 13, ry: 8, crop: 'cabbage' },
];
export function inField(f: Field, x: number, z: number, more = 0): boolean {
  const a = (f.ry * Math.PI) / 180, dx = x - f.x, dz = z - f.z, u = dx * Math.cos(a) - dz * Math.sin(a), v = dx * Math.sin(a) + dz * Math.cos(a);
  return Math.abs(u) < f.w / 2 + more && Math.abs(v) < f.d / 2 + more;
}
/** Where the grass stands long, 0 to 1, in broad patches with short turf between them. */
export const lush = (x: number, z: number): number => soft(0.54, 0.64, noise(x, z, 27, 60));
/** Where flowers grow together, 0 to 1. */
export const blooms = (x: number, z: number): number => soft(0.62, 0.7, noise(x, z, 14, 61));
/** How much of a wood stands here, 0 to 1. */
export function woods(x: number, z: number): number {
  let k = 0;
  for (const [cx, cz, r] of [[-112, 118, 66], [-150, 158, 40], [118, 150, 40], [-150, -78, 20], [40, -100, 24], [168, 62, 20]]) k = Math.max(k, soft(r, r * 0.55, Math.hypot(x - cx, z - cz) + (noise(x, z, 22, 30) - 0.5) * 26));
  return k;
}
