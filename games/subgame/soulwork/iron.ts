// Sheets of iron: what sounds on one of them is heard all over it, and stops where the ground is soft. No picture, no sound.

import type { Area, Dust, Floor, Ground, Spot } from './types';

/** Floors whose look begins with this ring. */
const IRON = 'iron';
/** So near to each other, sideways and in height, two of them are one sheet. */
const SEAM = 0.15, STEP = 0.6;
/** A shake that runs through the iron is looked after at every half metre. */
const EVERY = 0.5;

type P = readonly [x: number, z: number, y: number];
/** Metres from x, z to a convex outline, 0 inside. */
function off(p: readonly P[], x: number, z: number): number {
  let side = 0, inside = true, near = Infinity;
  for (let i = 0; i < p.length; i++) {
    const a = p[i], b = p[(i + 1) % p.length], dx = b[0] - a[0], dz = b[1] - a[1], s = dx * (z - a[1]) - dz * (x - a[0]); if (s && side && s > 0 !== side > 0) inside = false; if (s) side = s;
    const k = Math.min(1, Math.max(0, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1))); near = Math.min(near, Math.hypot(a[0] + dx * k - x, a[1] + dz * k - z));
  }
  return inside ? 0 : near;
}
/** Height of a flat slab over x, z. */
function high(p: readonly P[], x: number, z: number): number {
  const [a, b, c] = p, ux = b[0] - a[0], uz = b[1] - a[1], uy = b[2] - a[2], vx = c[0] - a[0], vz = c[1] - a[1], vy = c[2] - a[2], d = ux * vz - uz * vx; if (!d) return a[2];
  const s = ((x - a[0]) * vz - (z - a[1]) * vx) / d, t = (ux * (z - a[1]) - uz * (x - a[0])) / d; return a[2] + uy * s + vy * t;
}
/** Between which heights and lines a floor lies: two that are far apart need no closer look. */
const span = (f: Floor): number[] => [0, 1, 2].flatMap((i) => { const v = f.p.map((q) => q[i]); return [Math.min(...v), Math.max(...v)]; }), SPANS = new WeakMap<Floor, number[]>();
const spanOf = (f: Floor): number[] => { let s = SPANS.get(f); if (!s) SPANS.set(f, s = span(f)); return s; };
function touch(a: Floor, b: Floor): boolean {
  const s = spanOf(a), o = spanOf(b); for (let i = 0; i < 6; i += 2) { const gap = i < 4 ? SEAM + 0.01 : STEP + 0.5; if (s[i] > o[i + 1] + gap || o[i] > s[i + 1] + gap) return false; }
  for (const [p, q] of [[a.p, b.p], [b.p, a.p]]) for (let i = 0; i < p.length; i++) {
    const s = p[i], e = p[(i + 1) % p.length], n = Math.max(1, Math.ceil(Math.hypot(e[0] - s[0], e[1] - s[1])));
    for (let k = 0; k < n; k++) { const x = s[0] + (e[0] - s[0]) * k / n, z = s[1] + (e[1] - s[1]) * k / n, y = s[2] + (e[2] - s[2]) * k / n; if (off(q, x, z) <= SEAM && Math.abs(high(q, x, z) - y) <= STEP) return true; }
  }
  return false;
}
/** Which sheet each iron floor belongs to, counted from 1. */
export function sheets(areas: readonly Area[]): Map<Floor, number> {
  const all = areas.flatMap((a) => a.floors.filter((f) => f.look.startsWith(IRON))), of = new Map<Floor, number>(); let n = 0;
  for (const first of all) {
    if (of.has(first)) continue; of.set(first, ++n);
    for (const row = [first]; row.length;) { const a = row.pop()!; for (const b of all) if (!of.has(b) && touch(a, b)) { of.set(b, n); row.push(b); } }
  }
  return of;
}
export function plateAt(of: ReadonlyMap<Floor, number>, g: Ground, at: Spot): number | null { const u = of.size ? g.under?.(at.x, at.z, at.y + 0.1) : null; return (u && Math.abs(u.y - at.y) < 0.4 && of.get(u.floor)) || null; }
/** Whether it runs from a to b without leaving the sheet. A felt that lies in between stops it. */
export function carries(plate: (at: Spot) => number | null, a: Spot, b: Spot): boolean {
  const p = plate(a); if (p === null || plate(b) !== p) return false;
  const n = Math.ceil(Math.hypot(b.x - a.x, b.z - a.z) / EVERY); for (let i = 1; i < n; i++) if (plate({ x: a.x + (b.x - a.x) * i / n, y: a.y + (b.y - a.y) * i / n, z: a.z + (b.z - a.z) * i / n }) !== p) return false;
  return true;
}

/** Clouds of rust, at most six of them: the oldest goes first. */
const CLOUDS = 6; let clouds = 0;
export function dusty(all: readonly Dust[], dt: number, more: readonly { x: number; y: number; z: number; r: number; secs: number }[] = []): Dust[] {
  const left = all.filter((d) => (d.left -= dt) > 0); for (const q of more) left.push({ id: ++clouds, ...q, left: q.secs }); return left.slice(-CLOUDS);
}
