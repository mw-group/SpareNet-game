// The Saltwind Isles: where the islands lie, how high the ground is, the landing strips and what stands about.
// No pictures here. Metres; x is east, y up, z north; headings are degrees clockwise from north.
//
// The ground is worked out on a grid of CELL metres and is flat on each triangle of it. blender/isles.py builds its
// models from the same numbers (see make-world.mjs), so a wheel touches exactly what the eye sees.

export type FieldId = 'anchor' | 'sands' | 'meadow' | 'combs' | 'lantern' | 'cinder';
export type IsleId = FieldId | 'needles' | 'islet1' | 'islet2' | 'islet3';

/** A landing strip on its level field. */
export interface Field { id: FieldId; x: number; z: number; y: number; heading: number; length: number; width: number; surface: 'hard' | 'grass' | 'sand' }
interface Hill { x: number; z: number; r: number; h: number; /** 1 is round like a hill, 2 pointed like a mountain. */ sharp?: number; /** Radius of a hole in the top. */ crater?: number; /** Longer one way: factor and direction. */ long?: number; turn?: number }
export interface Isle { id: IsleId; x: number; z: number; rx: number; rz: number; /** Height of the land behind the beach. */ base: number; rough: number; wild: number; seed: number; hills: Hill[]; /** Steep coast instead of a beach. */ cliff?: boolean; lagoon?: number; trees: number }
/** Something that stands up and must not be flown into: a round post. */
export interface Post { x: number; z: number; r: number; top: number; kind: 'lighthouse' | 'needle' | 'tower' | 'mill' }

export const CELL = 40;
const RAD = Math.PI / 180;

export const FIELDS: Field[] = [
  { id: 'anchor', x: 0, z: 0, y: 8, heading: 90, length: 760, width: 30, surface: 'hard' },
  { id: 'sands', x: 3700, z: 900, y: 5, heading: 40, length: 520, width: 26, surface: 'sand' },
  { id: 'meadow', x: -2600, z: 3100, y: 240, heading: 0, length: 600, width: 28, surface: 'grass' },
  { id: 'combs', x: 1400, z: 4300, y: 36, heading: 20, length: 360, width: 22, surface: 'grass' },
  { id: 'lantern', x: 5700, z: 4300, y: 24, heading: 70, length: 380, width: 22, surface: 'hard' },
  { id: 'cinder', x: -4300, z: -1500, y: 10, heading: 150, length: 480, width: 24, surface: 'hard' },
];
export const field = (id: FieldId): Field => FIELDS.find((f) => f.id === id)!;

export const ISLES: Isle[] = [
  { id: 'anchor', x: 40, z: 180, rx: 1150, rz: 820, base: 14, rough: 10, wild: 0.24, seed: 3, trees: 300, hills: [{ x: -520, z: 560, r: 420, h: 130 }, { x: 60, z: 700, r: 380, h: 95 }, { x: 640, z: 520, r: 330, h: 60 }] },
  { id: 'sands', x: 3700, z: 1020, rx: 760, rz: 640, base: 6, rough: 3, wild: 0.2, seed: 8, trees: 120, lagoon: 330, hills: [] },
  { id: 'meadow', x: -2600, z: 3150, rx: 980, rz: 900, base: 236, rough: 14, wild: 0.2, seed: 12, trees: 240, cliff: true, hills: [{ x: -620, z: 160, r: 330, h: 150, sharp: 1.6 }, { x: 560, z: -260, r: 260, h: 60 }] },
  { id: 'combs', x: 1400, z: 4300, rx: 950, rz: 1000, base: 34, rough: 18, wild: 0.22, seed: 21, trees: 280, hills: [{ x: -400, z: 150, r: 300, h: 390, sharp: 1.5, long: 2.2, turn: 20 }, { x: 440, z: -130, r: 300, h: 330, sharp: 1.5, long: 2.2, turn: 20 }] },
  { id: 'lantern', x: 5700, z: 4300, rx: 420, rz: 330, base: 22, rough: 6, wild: 0.18, seed: 30, trees: 30, cliff: true, hills: [] },
  { id: 'cinder', x: -4900, z: -900, rx: 1300, rz: 1250, base: 26, rough: 16, wild: 0.2, seed: 41, trees: 220, hills: [{ x: -80, z: 200, r: 980, h: 800, sharp: 1.9, crater: 150 }] },
  { id: 'needles', x: 1500, z: -3200, rx: 340, rz: 520, base: 8, rough: 10, wild: 0.3, seed: 52, trees: 26, hills: [{ x: 40, z: 60, r: 200, h: 60 }] },
  { id: 'islet1', x: 1900, z: 2100, rx: 220, rz: 170, base: 10, rough: 8, wild: 0.3, seed: 61, trees: 40, hills: [{ x: 0, z: 0, r: 160, h: 40 }] },
  { id: 'islet2', x: -1900, z: -1300, rx: 260, rz: 200, base: 12, rough: 8, wild: 0.3, seed: 66, trees: 46, hills: [{ x: 30, z: 0, r: 180, h: 70, sharp: 1.4 }] },
  { id: 'islet3', x: 3900, z: 3000, rx: 180, rz: 240, base: 10, rough: 6, wild: 0.3, seed: 73, trees: 36, hills: [{ x: 0, z: 30, r: 150, h: 35 }] },
];

export const POSTS: Post[] = [
  { kind: 'lighthouse', x: 1050, z: -250, r: 7, top: 52 },
  { kind: 'lighthouse', x: 5480, z: 4120, r: 7, top: 66 },
  { kind: 'tower', x: -110, z: 105, r: 6, top: 28 },
  { kind: 'mill', x: -2330, z: 3420, r: 8, top: 268 },
  { kind: 'needle', x: 1180, z: -2850, r: 30, top: 150 }, { kind: 'needle', x: 1290, z: -3180, r: 26, top: 120 }, { kind: 'needle', x: 1110, z: -3480, r: 34, top: 175 },
  { kind: 'needle', x: 1330, z: -3760, r: 28, top: 135 }, { kind: 'needle', x: 1840, z: -3700, r: 30, top: 160 }, { kind: 'needle', x: 1960, z: -3330, r: 26, top: 125 }, { kind: 'needle', x: 1850, z: -2900, r: 32, top: 145 },
];

// ───────── Height of the ground ─────────

const smooth = (a: number, b: number, v: number): number => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
function hash(x: number, z: number, seed: number): number {
  let n = Math.imul(x, 374761393) + Math.imul(z, 668265263) + Math.imul(seed, 2147483647 % 99991);
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967295;
}
/** Soft random hills between -1 and 1; one hill is about `size` metres long. */
export function noise(x: number, z: number, size: number, seed: number): number {
  const u = x / size, v = z / size, i = Math.floor(u), j = Math.floor(v), a = smooth(0, 1, u - i), b = smooth(0, 1, v - j);
  const top = hash(i, j, seed) * (1 - a) + hash(i + 1, j, seed) * a, low = hash(i, j + 1, seed) * (1 - a) + hash(i + 1, j + 1, seed) * a;
  return (top * (1 - b) + low * b) * 2 - 1;
}

/** Along and across a strip: metres ahead of its middle, metres to the right of its line. */
export function along(f: Field, x: number, z: number): [number, number] {
  const a = f.heading * RAD, dx = x - f.x, dz = z - f.z;
  return [dx * Math.sin(a) + dz * Math.cos(a), dx * Math.cos(a) - dz * Math.sin(a)];
}
/** The level field around a strip: half its length and half its width. */
export const apron = (f: Field): [number, number] => [f.length / 2 + 40, f.id === 'lantern' || f.id === 'combs' ? 40 : 60];

function raw(isle: Isle, x: number, z: number): number {
  const dx = x - isle.x, dz = z - isle.z, s = isle.seed;
  const far = Math.hypot(dx / isle.rx, dz / isle.rz) + (noise(x, z, 420, s) * 0.7 + noise(x, z, 170, s + 1) * 0.3) * isle.wild;
  const shore = isle.cliff ? smooth(1.02, 0.86, far) : smooth(1.06, 0.72, far);
  let h = -36 + shore * (36 + isle.base) + shore * (noise(x, z, 260, s + 2) * isle.rough + noise(x, z, 95, s + 3) * isle.rough * 0.35);
  if (!isle.cliff && h > 0) h = h < 12 ? h * 0.55 : h - 5.4;
  for (const k of isle.hills) {
    const a = (k.turn ?? 0) * RAD, ex = dx - k.x, ez = dz - k.z;
    const p = (ex * Math.cos(a) - ez * Math.sin(a)), q = (ex * Math.sin(a) + ez * Math.cos(a)) / (k.long ?? 1);
    const d = Math.hypot(p, q) / k.r * (1 + noise(x, z, 190, s + 5) * 0.11);
    if (d >= 1) continue;
    let up = k.h * (k.sharp ? (1 - d) ** k.sharp * 0.75 + (1 - d * d) ** 2 * 0.25 : (1 - d * d) ** 2);
    if (k.crater) { const c = Math.hypot(p, q) / k.crater; if (c < 1.25) up = Math.min(up, k.h * 0.68 + 45 * c * c); }
    h += up * shore;
  }
  if (isle.lagoon) { const d = Math.hypot(dx + 60, dz - 170) / isle.lagoon; h -= smooth(1, 0.6, d) * 26; }
  // The land comes level towards the landing field and lies a little under its turf.
  for (const f of FIELDS) {
    const [a, c] = along(f, x, z), [hl, hw] = apron(f);
    const out = Math.hypot(Math.max(0, Math.abs(a) - hl - 42), Math.max(0, Math.abs(c) - hw - 42));
    const reach = f.id === 'combs' ? 90 : 170;
    if (out < reach) { const k = smooth(reach, 0, out); h = h * (1 - k) + (f.y - 1.2) * k; }
  }
  return h;
}

/** Corners of the grid of one island: `n` by `m` heights from the corner x0, z0. */
export interface Grid { x0: number; z0: number; n: number; m: number; h: Float32Array }
const grids: Partial<Record<IsleId, Grid>> = {};
export function gridOf(isle: Isle): Grid {
  const known = grids[isle.id];
  if (known) return known;
  const wide = 1.3, x0 = Math.floor((isle.x - isle.rx * wide) / CELL) * CELL, z0 = Math.floor((isle.z - isle.rz * wide) / CELL) * CELL;
  const n = Math.ceil((isle.rx * 2 * wide) / CELL) + 2, m = Math.ceil((isle.rz * 2 * wide) / CELL) + 2, h = new Float32Array(n * m);
  for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) h[j * n + i] = raw(isle, x0 + i * CELL, z0 + j * CELL);
  return (grids[isle.id] = { x0, z0, n, m, h });
}

/** Height of the bare land, below 0 under the sea. */
export function land(x: number, z: number): number {
  let best = -40;
  for (const isle of ISLES) {
    const g = gridOf(isle), u = (x - g.x0) / CELL, v = (z - g.z0) / CELL, i = Math.floor(u), j = Math.floor(v);
    if (i < 0 || j < 0 || i >= g.n - 1 || j >= g.m - 1) continue;
    const a = u - i, b = v - j, k = j * g.n + i, h00 = g.h[k], h10 = g.h[k + 1], h01 = g.h[k + g.n], h11 = g.h[k + g.n + 1];
    // Two triangles, cut from the corner (1, 0) to the corner (0, 1).
    const y = a + b < 1 ? h00 + (h10 - h00) * a + (h01 - h00) * b : h11 + (h01 - h11) * (1 - a) + (h10 - h11) * (1 - b);
    if (y > best) best = y;
  }
  return best;
}

/** The field whose turf lies under a point, if any. */
export function fieldAt(x: number, z: number): Field | null {
  for (const f of FIELDS) { const [a, c] = along(f, x, z), [hl, hw] = apron(f); if (Math.abs(a) <= hl && Math.abs(c) <= hw) return f; }
  return null;
}
/** What a wheel would touch: turf, land, or the sea at 0. */
export function ground(x: number, z: number): { y: number; on: 'strip' | 'turf' | 'land' | 'sea'; field: Field | null } {
  const f = fieldAt(x, z);
  if (f) { const [a, c] = along(f, x, z); return { y: f.y, on: Math.abs(a) <= f.length / 2 && Math.abs(c) <= f.width / 2 + 2 ? 'strip' : 'turf', field: f }; }
  const y = land(x, z);
  return y <= 0 ? { y: 0, on: 'sea', field: null } : { y, on: 'land', field: null };
}
