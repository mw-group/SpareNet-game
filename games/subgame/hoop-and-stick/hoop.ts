// Hoop and Stick: how a hoop leans, turns and falls, and the sixteen streets. No pictures here; every street and every
// hoop behaves the same each time.

export type RingId = 'bucket' | 'bike' | 'cart';
/** pace: metres a second on the flat; right: how strongly running holds it up; bump: how much a joint shakes it; slow: how lazily it leans. */
export const RINGS: Record<RingId, { pace: number; right: number; bump: number; slow: number; price: number }> = {
  bucket: { pace: 3.9, right: 1, bump: 1, slow: 1, price: 0 }, bike: { pace: 4.4, right: 1.1, bump: 1.12, slow: 1, price: 330 }, cart: { pace: 3.5, right: 1.05, bump: 0.75, slow: 0.8, price: 480 },
};
export type ToolId = 'hook' | 'soft' | 'bike' | 'cart';
export const TOOLS: ToolId[] = ['hook', 'soft', 'bike', 'cart'];
export const PRICE: Record<ToolId, number> = { hook: 80, soft: 190, bike: 330, cart: 480 };

export interface Street { n: number; long: number; wide: number; bend: number; bump: number; slope: number; pts: [number, number][]; joints: { s: number; side: 1 | -1; k: number }[]; hills: [number, number, number][]; look: number }
const ROW: [number, number, number, number, number, number][] = [
  // length, width, bends, bumps, slopes, look
  [110, 4.2, 1.2, 0, 0, 0], [118, 4.1, 1.3, 0.86, 0, 0], [126, 4.1, 1.5, 0.88, 0.46, 0], [134, 4, 1.6, 0.9, 0.49, 0], [142, 4, 1.7, 0.91, 0.52, 1], [150, 3.9, 1.8, 0.92, 0.55, 1], [158, 3.9, 2, 0.94, 0.58, 1], [166, 3.8, 2.1, 0.95, 0.61, 2],
  [174, 3.8, 2.2, 0.97, 0.64, 2], [182, 3.7, 2.3, 0.98, 0.67, 3], [190, 3.7, 2.5, 1, 0.7, 1], [198, 3.6, 2.6, 1.01, 0.73, 1], [206, 3.6, 2.7, 1.03, 0.76, 3], [214, 3.5, 2.9, 1.04, 0.79, 3], [222, 3.5, 3, 1.06, 0.82, 2], [230, 3.4, 3.1, 1.07, 0.85, 3],
];
const dice = (seed: number) => (): number => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return ((seed ^ (seed >>> 15)) >>> 0) / 4294967296; };
function make(n: number, seed: number, long: number, wide: number, bend: number, bump: number, slope: number, look: number): Street {
  const r = dice(seed), pts: [number, number][] = [[-20, 0], [0, 0], [n ? 9 : 16, 0]], joints: Street['joints'] = [], hills: Street['hills'] = []; let s = pts[2][0], x = 0, side = r() < 0.5 ? 1 : -1; for (let i = 0; i < 6; i++) r();
  while (s < long - 14) { s += 9 + r() * 5; const big = bend * (0.55 + r() * 0.45); const to = r() < 0.72 ? side * big * 0.5 : x * 0.3; if (r() < 0.86) side = -side; x = Math.max(x - bend, Math.min(x + bend, to)); pts.push([Math.min(s, long - 8), x]); } pts.push([long + 4, x * 0.4], [long + 60, x * 0.4]);
  if (bump) { let j = 12 + r() * 4; while (j < long - 8) { joints.push({ s: j, side: r() < 0.5 ? 1 : -1, k: bump * (0.7 + r() * 0.6) }); j += 5.5 + r() * 6 - n * 0.09; } }
  if (slope) { let h = 14; while (h < long - 10) { const l = 16 + r() * 12; hills.push([h, l, slope * (r() < 0.5 ? 1 : -1) * (0.6 + r() * 0.4)]); h += l + 3 + r() * 6; } if (n === 5) hills[1] = [38, 34, slope]; if (n === 6) hills[1] = [38, 34, -slope]; if (n === 8) { hills[1] = [40, 20, slope]; hills[2] = [62, 20, -slope]; } }
  return { n, long, wide, bend, bump, slope, pts, joints, hills, look };
}
const SEEDS = [3, 12, 21, 34, 45, 58, 61, 77, 83, 94, 105, 112, 127, 131, 149, 152];
export const STREETS: Street[] = ROW.map((q, n) => make(n, SEEDS[n] * 7919, ...q));
/** All sixteen streets in one, for the long way. */
export function longWay(): Street & { from: number[] } {
  const all: Street & { from: number[] } = { ...STREETS[0], long: 0, pts: [[-20, 0]], joints: [], hills: [], from: [] };
  for (const s of STREETS) { const a = all.long, x = all.pts[all.pts.length - 1][1]; all.from.push(a); void x; for (const [p, q] of s.pts) if (p >= 0 && p <= s.long) all.pts.push([a + p, q]); for (const j of s.joints) all.joints.push({ ...j, s: j.s + a }); for (const [h, l, k] of s.hills) all.hills.push([h + a, l, k]); all.long += s.long; }
  all.pts.push([all.long + 60, 0]); return all;
}
export const streetAt = (way: { from: number[] }, s: number): number => { let n = 0; while (n < way.from.length - 1 && s >= way.from[n + 1]) n++; return n; };

/** Where the middle of the road is, and which way it runs. */
export function middle(w: Street, s: number): { x: number; h: number } {
  const p = w.pts; let i = 0; while (i < p.length - 2 && s > p[i + 1][0]) i++; const [a, x] = p[i], [b, y] = p[i + 1], l = b - a, t = Math.max(0, Math.min(1, (s - a) / l)); return { x: x + (y - x) * t * t * (3 - 2 * t), h: ((y - x) * 6 * t * (1 - t)) / l };
}
/** Height of the ground, and how steep it is (+ uphill). */
export function ground(w: Street, s: number): { y: number; g: number } { let y = 0, g = 0; for (const [a, l, k] of w.hills) { const t = Math.max(0, Math.min(1, (s - a) / l)); y += (k * l * 0.16) * (t - Math.sin(t * 6.2832) / 6.2832); if (t > 0 && t < 1) g += k * 0.16 * (1 - Math.cos(t * 6.2832)); } return { y, g }; }

// ───────── The hoop ─────────
export const FALL = 0.63, PER = 1 / 60, HELP = 3;
export interface Hoop { s: number; x: number; h: number; lean: number; v: number; pull: number; joint: number; down: number; falls: number; time: number; done: boolean; out: boolean; hit: '' | 'joint' | 'wall' | 'fall' | 'up' | 'end'; kick: number }
export const fresh = (w: Street, s = 0): Hoop => ({ s, x: middle(w, s).x, h: 0, lean: 0.006, v: 3.3, pull: 0, joint: w.joints.findIndex((j) => j.s > s + 2), down: 0, falls: 0, time: 0, done: false, out: false, hit: '', kick: 0 });
/** One sixtieth of a second. `u` is the thumb, -1 (left) to 1; leaning to the right is positive. */
export function step(w: Street, o: Hoop, u: number, ring: RingId, own: ToolId[], free = false): void {
  o.hit = ''; o.kick = 0; if (o.done || o.out) return; o.time += PER;
  if (o.down > 0) { o.down -= PER; if (o.down <= 0) { const m = middle(w, o.s); Object.assign(o, { x: m.x, h: m.h, lean: 0, v: 3, pull: 0, down: 0, hit: 'up' }); while (o.joint >= 0 && o.joint < w.joints.length && w.joints[o.joint].s < o.s + 3) o.joint++; } return; }
  const r = RINGS[ring], g = ground(w, o.s), pace = r.pace + (own.includes('hook') ? 0.2 : 0), want = pace * (1 - g.g * 1.15); o.v += (want - o.v) * 0.9 * PER; o.v = Math.max(1.6, o.v);
  o.pull += (Math.max(-1, Math.min(1, u)) - o.pull) * Math.min(1, (own.includes('hook') ? 13 : 11.5) * PER);
  const fast = o.v / 3.9, fallRate = (1.6 - 1.0 * r.right * Math.min(1.5, fast * fast)) * r.slow, grip = 1.75 * r.slow * (1 + Math.max(0, g.g) * 0.9);
  o.lean += (Math.max(0.12, fallRate) * o.lean + grip * o.pull) * PER; const m = middle(w, o.s); o.h += (2.4 * o.lean - 0.6 * (o.h - m.h)) * PER; o.x += o.v * o.h * PER; o.s += o.v * PER;
  const j = w.joints[o.joint]; if (o.joint >= 0 && j && o.s >= j.s) { o.joint++; o.kick = j.side * j.k * 0.165 * r.bump * (own.includes('soft') ? 0.88 : 1); o.lean += o.kick; o.hit = 'joint'; }
  const wall = Math.abs(o.x - middle(w, o.s).x) > w.wide / 2 - 0.18; if (wall || Math.abs(o.lean) > FALL) { o.falls++; o.hit = wall ? 'wall' : 'fall'; o.lean = Math.sign(o.lean || 1) * 1.2; if (!free && o.falls > HELP) o.out = true; else o.down = 2.4; if (free && o.falls >= HELP) o.out = true; return; }
  if (o.s >= w.long) { o.done = true; o.hit = 'end'; }
}
// ───────── Coppers ─────────
/** The time on the sign: the bucket hoop without a fall, less seven in a hundred. */
export const sign = (w: Street): number => Math.round((w.long / 3.9 + 0.6) * 0.945 * 10) / 10;
export function pay(n: number, ok: boolean, quick: boolean): number { const c = 30 + 5 * n; return Math.round(ok ? c * (quick ? 1.2 : 1) : c / 2); }
