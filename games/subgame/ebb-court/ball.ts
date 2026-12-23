// The ball in the air. A flight is worked out once, when the ball is struck, so that everybody can see at once where it
// will come down, and machines far apart draw the same one.
//
// x runs along the court (team 0 plays at x < 0, team 1 at x > 0), y is up, z runs across it, away from the viewer.

/** Half the length and half the width of the court, height of the net, radius of the ball. */
export const LONG = 6.8, WIDE = 3.6, NET = 2.2, R = 0.2;
export interface P3 { x: number; y: number; z: number }
export interface Path {
  o: P3; v: P3; g: number;
  /** Seconds until it touches the sand. */
  end: number;
  /** Where it runs into the net, if it does. */
  net: { t: number; x: number; y: number; z: number } | null;
}

export function fly(o: P3, v: P3, g: number): Path {
  const y = (t: number): number => o.y + v.y * t - (g / 2) * t * t;
  let end = (v.y + Math.sqrt(Math.max(0, v.y * v.y + 2 * g * (o.y - R)))) / g, net: Path['net'] = null;
  const t = v.x ? -o.x / v.x : -1;
  if (t > 0.01 && t < end) {
    const h = y(t);
    if (h < NET + R * 0.5) { net = { t, x: Math.sign(o.x) * R * 1.1, y: h, z: o.z + v.z * t }; end = t + Math.sqrt((2 * Math.max(0.01, h - R)) / 9); }
  }
  return { o, v, g, end, net };
}
/** Where the ball is after t seconds. On the sand it hops once more and lies still. */
export function spot(p: Path, t: number): P3 {
  if (t > p.end) {
    const a = spot(p, p.end), k = Math.min(t - p.end, 1.1), slow = p.net ? 0.15 : 0.32, far = k - (k * k) / 2.2;
    const up = Math.min(1.7, 0.28 * Math.abs(p.net ? 2 : p.v.y - p.g * p.end)), hop = up * k - 4.5 * k * k;
    return { x: a.x + (p.net ? Math.sign(a.x) * 0.5 : p.v.x * slow) * far, y: R + Math.max(0, hop), z: a.z + p.v.z * slow * far };
  }
  if (p.net && t > p.net.t) { const k = t - p.net.t; return { x: p.net.x + Math.sign(p.o.x) * Math.min(0.45, k * 0.9), y: Math.max(R, p.net.y - 4.5 * k * k), z: p.net.z + p.v.z * 0.1 * k }; }
  return { x: p.o.x + p.v.x * t, y: p.o.y + p.v.y * t - (p.g / 2) * t * t, z: p.o.z + p.v.z * t };
}
/** When the ball comes down through this height, or -1. */
export function falls(p: Path, height: number): number {
  const d = p.v.y * p.v.y + 2 * p.g * (p.o.y - height);
  if (d < 0) return -1;
  const t = (p.v.y + Math.sqrt(d)) / p.g;
  return t > 0.02 && (!p.net || t < p.net.t) ? t : -1;
}
export const top = (p: Path): number => (p.v.y > 0 ? p.o.y + (p.v.y * p.v.y) / (2 * p.g) : p.o.y);
export const speed = (p: Path): number => Math.hypot(p.v.x, p.v.z);

/** A high ball from `o` that comes down at (x, z) after rising to `apex`. */
export function lob(o: P3, x: number, z: number, apex: number, g = 8.4): Path {
  let a = Math.max(apex, o.y + 0.25);
  for (let i = 0; ; i++) {
    const vy = Math.sqrt(2 * g * (a - o.y)), t = vy / g + Math.sqrt((2 * (a - R)) / g), v = { x: (x - o.x) / t, y: vy, z: (z - o.z) / t };
    const p = fly(o, v, g);
    if (!p.net || i > 12) return p;
    a += 0.25;
  }
}
/** A driven ball: it reaches (x, z) after `t` seconds, or later if it would not clear the net by `gap`. */
export function drive(o: P3, x: number, z: number, t: number, g: number, gap: number): Path {
  for (let i = 0; ; i++, t += 0.025) {
    const v = { x: (x - o.x) / t, y: (R - o.y) / t + (g * t) / 2, z: (z - o.z) / t }, n = v.x ? -o.x / v.x : -1;
    if (n <= 0 || n >= t || i > 60 || o.y + v.y * n - (g / 2) * n * n > NET + gap) return fly(o, v, g);
  }
}
