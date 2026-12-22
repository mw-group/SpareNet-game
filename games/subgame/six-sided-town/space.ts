// Turning things in space. A Frame is where "right", "up" and "ahead" of something point, in the town's own axes.
import type { V } from './rules';

export type Frame = [V, V, V];
/** A turn as x, y, z, w. */
export type Q = [number, number, number, number];

export const dot = (a: V, b: V): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const mix = (a: V, b: V, t: number): V => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
/** The frame of something that stands along `up` and looks `ahead`. */
export const frame = (up: V, ahead: V): Frame => [cross(up, ahead), up, ahead];

/** The turn that brings the axes to the frame. */
export function turnOf([r, u, f]: Frame): Q {
  const t = r[0] + u[1] + f[2];
  let q: Q;
  if (t > 0) { const s = Math.sqrt(t + 1) * 2; q = [(u[2] - f[1]) / s, (f[0] - r[2]) / s, (r[1] - u[0]) / s, s / 4]; }
  else if (r[0] > u[1] && r[0] > f[2]) { const s = Math.sqrt(1 + r[0] - u[1] - f[2]) * 2; q = [s / 4, (r[1] + u[0]) / s, (f[0] + r[2]) / s, (u[2] - f[1]) / s]; }
  else if (u[1] > f[2]) { const s = Math.sqrt(1 + u[1] - r[0] - f[2]) * 2; q = [(r[1] + u[0]) / s, s / 4, (u[2] + f[1]) / s, (f[0] - r[2]) / s]; }
  else { const s = Math.sqrt(1 + f[2] - r[0] - u[1]) * 2; q = [(f[0] + r[2]) / s, (u[2] + f[1]) / s, s / 4, (r[1] - u[0]) / s]; }
  return q;
}
export const back = (q: Q): Q => [-q[0], -q[1], -q[2], q[3]];
export const times = (a: Q, b: Q): Q => [
  a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
  a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2],
];
export const about = (axis: V, angle: number): Q => { const s = Math.sin(angle / 2); return [axis[0] * s, axis[1] * s, axis[2] * s, Math.cos(angle / 2)]; };
export function between(a: Q, b: Q, t: number): Q {
  let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3];
  const k = d < 0 ? -1 : 1;
  d = Math.min(1, d * k);
  const o = Math.acos(d), s = Math.sin(o), p = s < 1e-4 ? 1 - t : Math.sin((1 - t) * o) / s, r = (s < 1e-4 ? t : Math.sin(t * o) / s) * k;
  const q: Q = [a[0] * p + b[0] * r, a[1] * p + b[1] * r, a[2] * p + b[2] * r, a[3] * p + b[3] * r], n = Math.hypot(...q);
  return [q[0] / n, q[1] / n, q[2] / n, q[3] / n];
}
export function moved(q: Q, v: V): V {
  const u: V = [q[0], q[1], q[2]], c = cross(u, v), d = cross(u, c);
  return [v[0] + 2 * (q[3] * c[0] + d[0]), v[1] + 2 * (q[3] * c[1] + d[1]), v[2] + 2 * (q[3] * c[2] + d[2])];
}

/** The angles of the 3D stage (it turns around x, then z, then y). */
export function angles(q: Q): { rx: number; ry: number; rz: number } {
  const [x, y, z] = [moved(q, [1, 0, 0]), moved(q, [0, 1, 0]), moved(q, [0, 0, 1])], deg = 180 / Math.PI;
  const rz = Math.asin(Math.max(-1, Math.min(1, x[1])));
  if (Math.abs(x[1]) > 0.99999) return { rx: Math.atan2(y[2], z[2]) * deg, ry: 0, rz: rz * deg };
  return { rx: Math.atan2(-z[1], y[1]) * deg, ry: Math.atan2(-x[2], x[0]) * deg, rz: rz * deg };
}
