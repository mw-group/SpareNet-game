// How a dead foe comes to lie where it falls: along stairs and slopes, not into a wall and not out over an edge. Only what is seen: the
// rules, what it drops and when it is gone know nothing of it.

import { DEG, type Body, type Ground } from './types';

/** How a foe lies at the end of `die`. */
interface Lying {
  /** Where its body is then, in metres from its place, along x and z with its face to z: to both sides, behind and before it. None: it lies in the ground or on the ceiling, or hangs, and stays where it is. */
  box?: readonly [x0: number, x1: number, back: number, front: number];
  /** From when to when in `die` its body goes down: then it goes over to where it will lie. */
  down?: readonly [from: number, to: number];
  /** From which second of `die` on it goes when it has its guard open, and when it is stabbed: the pose there is nearest to the one it is in. */
  open?: number; stabbed?: number;
  /** It is gone into the ground so soon, and its shadow with it. */
  sinks?: number;
}
const LYING: Record<string, Lying> = {
  hookarm: { box: [0.19, 1.42, -0.54, 2.09], down: [0.2, 1.6], open: 0.8, stabbed: 0.9 },
  rummager: { box: [-0.26, 0.91, -0.36, 0.61], down: [0.3, 0.9], open: 0.3, stabbed: 0.3 },
  shutin: { box: [-0.49, 0.56, -0.27, 0.28], down: [1.7, 2.1], open: 2.1, stabbed: 2.1 },
  recarver: { box: [-0.25, 0.49, -0.33, 1.36], down: [0.1, 1.5], open: 0.7, stabbed: 0.7 },
  caller: { box: [-1.68, 0.09, -0.11, 0.55], down: [0.9, 1.9], open: 1, stabbed: 0.3 },
  straightener: { box: [-0.48, 0.49, 0.51, 4.75], down: [2.9, 4.3], open: 2.9, stabbed: 3.3 },
  leadback: { box: [-0.65, 0.64, -0.69, 1.4], down: [0.1, 1.3], open: 0, stabbed: 0 },
  leaner: { box: [-0.75, 0.84, -0.39, 1.1], down: [0.25, 1.4], open: 0.7, stabbed: 0.7 },
  catcher: { box: [-0.39, 0.4, -1.72, 0.72], down: [0.35, 1.9] },
  striker: { box: [-0.54, 0.78, -0.59, 1.61], down: [0.8, 2.2], open: 1.7, stabbed: 1.7 },
  ladler: { box: [-0.41, 0.42, -0.77, 1.18], down: [0.3, 1.8], open: 0, stabbed: 0 },
  trimmer: { box: [-0.05, 0.38, -0.42, 0.5], down: [0.1, 1] },
  miscast: { box: [-1.76, 1.76, -0.34, 0.41], down: [1.2, 2.2] },
  paving: { open: 0.7, stabbed: 0.4 },
  turntaker: { box: [-0.9, 0.96, -1.13, 1.19], down: [0.3, 1.9], open: 0.6, stabbed: 0.6 },
  sunk: { sinks: 1.4 },
  weigher: { box: [-0.45, 1.98, -1.56, 1.65], down: [0.25, 1.8], open: 0.8, stabbed: 1.1 },
  underfloor: { sinks: 1.4 },
  hungout: { box: [-1.33, 0.48, -0.98, 1.16], down: [0.6, 2.6], open: 0, stabbed: 0 },
  allbearer: { box: [-0.85, 1.23, -2.48, 1.68], down: [4.2, 6.2], open: 0.6, stabbed: 0.7 },
  inverted: { box: [-0.93, 0.9, -1.33, 0.95], down: [0.6, 1.8] },
  sweeper: { box: [-0.63, 0.59, -0.44, 2.21], down: [0.55, 1.8], open: 0.4, stabbed: 0.8 },
  knotter: { box: [-0.93, -0.14, -0.93, 0.31], down: [0.3, 1.5], open: 0.2, stabbed: 0.3 },
  linkedone: { box: [-0.84, 0.42, -0.7, 1.53], down: [0.5, 1.4] },
  listener: { open: 0, stabbed: 0 },
  scraper: { box: [-0.67, 0.59, -0.07, 0.98], down: [0.15, 1.5], open: 0.2, stabbed: 0.2 },
  unsettled: { box: [-0.8, 0.75, -0.13, 0.52], down: [0.6, 1.2], open: 0, stabbed: 0 },
  planted: { box: [-0.66, 0.91, -0.52, 3.19], down: [0.6, 2.2], open: 1, stabbed: 2.2 },
  copyist: { box: [-0.97, 0.3, -0.35, 0.94], down: [0.15, 1.8], open: 0.7, stabbed: 1.3 },
};
const lying = (b: Body): Lying | undefined => LYING[b.sort];

/** One that dies out of an open guard or a stab: from which second of its fall on it goes. */
export function entry(b: Body, stabbed: boolean): number { const q = lying(b); return (stabbed ? q?.stabbed : q?.open) ?? 1; }

/** How high above its place walls are looked for, how far a body is moved at the most, the steepest it lies, and how much lower than its place the ground may be. */
const CHEST = 0.45, FAR = 1.1, STEEP = 0.75, DROP = 1.3;
/** How quickly it follows, a second: one that is struck down late in its fall does not jump. */
const SOFT = 10;

/** Where a body lies, beside its place: metres, and degrees along its own axes. */
interface Rest { x: number; y: number; z: number; rx: number; rz: number }

function rest(g: Ground, b: Body, [x0, x1, z0, z1]: NonNullable<Lying['box']>): Rest {
  const s = Math.sin(b.face / DEG), c = Math.cos(b.face / DEG), eye = { x: b.x, y: b.y + CHEST, z: b.z }, out: Rest = { x: 0, y: 0, z: 0, rx: 0, rz: 0 };
  const grid = [x0, (x0 + x1) / 2, x1].flatMap((u) => [z0, (z0 + z1) / 2, z1].map((v) => [u, v] as const));
  const world = (u: number, v: number): [number, number] => [u * c + v * s, v * c - u * s];
  // How deep it would be in a wall on each side.
  let left = 0, right = 0, back = 0, front = 0;
  for (const [u, v] of grid) {
    if (Math.hypot(u, v) < 0.15) continue;
    const [x, z] = world(u, v), deep = 1 - g.ray(eye, { x: b.x + x, y: eye.y, z: b.z + z }); if (deep <= 0) continue;
    if (Math.abs(u) >= Math.abs(v) * 0.6) { if (u > 0) right = Math.max(right, deep * u); else left = Math.max(left, -deep * u); }
    if (Math.abs(v) >= Math.abs(u) * 0.6) { if (v > 0) front = Math.max(front, deep * v); else back = Math.max(back, -deep * v); }
  }
  let mu = left && right ? (left - right) / 2 : left - right, mv = back && front ? (back - front) / 2 : back - front;
  const move = (): void => {
    const d = Math.hypot(mu, mv); if (d > FAR) { mu *= FAR / d; mv *= FAR / d; }
    const [x, z] = world(mu, mv), free = d < 0.02 ? 1 : g.ray(eye, { x: b.x + x, y: eye.y, z: b.z + z }, 0.25); out.x = x * free; out.z = z * free;
  };
  const feel = (): [number, number, number | null][] => grid.map(([u, v]) => {
    const [x, z] = world(u, v), y = g.floorAt(b.x + out.x + x, b.z + out.z + z, b.y + 0.7); return [u, v, y === null || y < b.y - DROP ? null : y - b.y];
  });
  move(); let felt = feel();
  // Part of it would lie over an edge: it is drawn back from there.
  const over = felt.filter((p) => p[2] === null), mean = (l: typeof felt, i: 0 | 1): number => l.reduce((n, p) => n + p[i], 0) / l.length;
  if (over.length && over.length < 9) {
    const on = felt.filter((p) => p[2] !== null), du = mean(on, 0) - mean(over, 0), dv = mean(on, 1) - mean(over, 1), d = Math.hypot(du, dv) || 1, by = Math.min(0.7, over.length * 0.18);
    mu += du / d * by; mv += dv / d * by; move(); felt = feel();
  }
  // The plane that fits the ground under it best.
  const on = felt.filter((p): p is [number, number, number] => p[2] !== null), n = on.length; if (n < 4) return out;
  const u0 = mean(on, 0), v0 = mean(on, 1), h0 = on.reduce((t, p) => t + p[2], 0) / n; let uu = 1e-6, vv = 1e-6, uv = 0, uh = 0, vh = 0;
  for (const [u, v, h] of on) { const a = u - u0, e = v - v0; uu += a * a; vv += e * e; uv += a * e; uh += a * (h - h0); vh += e * (h - h0); }
  const det = uu * vv - uv * uv, firm = det > 1e-4 * uu * vv; let a = firm ? (uh * vv - vh * uv) / det : 0, e = firm ? (vh * uu - uh * uv) / det : 0;
  const steep = Math.hypot(a, e); if (steep > STEEP) { a *= STEEP / steep; e *= STEEP / steep; }
  out.y = h0 - a * u0 - e * v0; out.rx = -Math.atan(e) * DEG; out.rz = Math.atan(a) * DEG; return out;
}

/** The fall of one figure: how far it has gone over to where it lies, and where its shadow is meanwhile. */
export class Fall {
  /** What is added to the place and the tilt of the figure now. */
  readonly now: Rest = { x: 0, y: 0, z: 0, rx: 0, rz: 0 };
  /** The middle of the body beside its place, and how much of its shadow is left. */
  readonly shade = { x: 0, y: 0, z: 0, k: 1 };
  private to: Rest | null = null; private from = { x: 0, z: 0, y: 0 }; private gone = 0;
  clear(): void { this.to = null; this.gone = 0; for (const k of ['x', 'y', 'z', 'rx', 'rz'] as const) this.now[k] = 0; this.shade.x = this.shade.y = this.shade.z = 0; this.shade.k = 1; }
  /** Every frame of a dead one on the ground: `t` the second of `die` it is at, `sink` how far it is gone, 0 to 1. */
  update(dt: number, g: Ground, b: Body, t: number, sink: number): void {
    const q = lying(b); if (!q) return; this.shade.k = q.sinks ? Math.max(0, 1 - b.t / q.sinks) : 1 - sink; if (!q.box || b.way !== 'ground') return;
    // The last blow may still push it, or it falls from its rope first: then it lies elsewhere.
    const p = this.from; if (!this.to || Math.hypot(b.x - p.x, b.z - p.z) > 0.15 || Math.abs(b.y - p.y) > 0.1) { this.to = rest(g, b, q.box); p.x = b.x; p.y = b.y; p.z = b.z; }
    const [from, till] = q.down ?? [0.15, 1.1], w = Math.max(0, Math.min(1, (t - from) / (till - from))), soft = 1 - Math.exp(-SOFT * dt), k = this.gone += (w * w * (3 - 2 * w) - this.gone) * soft, { now, to, shade } = this;
    for (const n of ['x', 'y', 'z', 'rx', 'rz'] as const) now[n] += (to[n] * k - now[n]) * soft;
    const [x0, x1, z0, z1] = q.box, u = (x0 + x1) / 2, v = (z0 + z1) / 2, s = Math.sin(b.face / DEG), c = Math.cos(b.face / DEG);
    shade.x = now.x + (u * c + v * s) * k; shade.z = now.z + (v * c - u * s) * k; shade.y = now.y + (Math.tan(now.rz / DEG) * u - Math.tan(now.rx / DEG) * v) * k;
  }
}
