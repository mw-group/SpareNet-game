// A small painter for pictures made by the program: filled and drawn shapes with smooth edges, gradients, soft shadows, paper grain.
// Coordinates are those of the picture: x right, y DOWN, 0, 0 in the upper left corner. `scale` pixels are kept for each unit.
import type { PixelData } from '../../../engine/api/paint';

/** Points of one outline: x0, y0, x1, y1, ... */
export interface Line { p: number[]; closed: boolean }
export type Shape = Line[];
type RGBA = [number, number, number, number];
export type Tint = string | { from: [number, number]; to: [number, number]; stops: [number, string][] } | { at: [number, number]; r: number; stops: [number, string][] };

// ───────── Shapes ─────────

export function oval(x: number, y: number, rx: number, ry = rx, turn = 0): Shape {
  const p: number[] = [], n = Math.max(20, Math.min(90, Math.round(Math.max(rx, ry) * 1.2))), c = Math.cos(turn * Math.PI / 180), s = Math.sin(turn * Math.PI / 180);
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2, u = Math.cos(a) * rx, v = Math.sin(a) * ry;
    p.push(x + u * c - v * s, y + u * s + v * c);
  }
  return [{ p: p, closed: true }];
}
/** A box with its upper left corner at x, y. */
export function box(x: number, y: number, w: number, h: number, r = 0): Shape {
  const p: number[] = [], q = Math.min(r, w / 2, h / 2), n = q > 0 ? 8 : 0;
  const corner = (cx: number, cy: number, a: number): void => { for (let i = 0; i <= n; i++) { const t = (a + 90 * (n ? i / n : 0)) * Math.PI / 180; p.push(cx + Math.cos(t) * q, cy + Math.sin(t) * q); } };
  corner(x + w - q, y + q, -90); corner(x + w - q, y + h - q, 0); corner(x + q, y + h - q, 90); corner(x + q, y + q, 180);
  return [{ p: p, closed: true }];
}
export const poly = (p: number[], closed = true): Shape => [{ p: p, closed: closed }];
/** A smooth line through the points. */
export function flow(q: number[], closed = false): Shape {
  const n = q.length / 2, p: number[] = [], at = (i: number): [number, number] => { const k = closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i)); return [q[k * 2], q[k * 2 + 1]]; };
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2);
    for (let j = 0; j < 12; j++) {
      const t = j / 12, t2 = t * t, t3 = t2 * t;
      for (const k of [0, 1]) p.push(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t2 + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t3));
    }
  }
  if (!closed) p.push(q[q.length - 2], q[q.length - 1]);
  return [{ p: p, closed: closed }];
}
/** The letters of SVG paths, absolute only: M L Q C Z. */
export function path(d: string): Shape {
  const all: Shape = [], bits = d.match(/[MLQCZ]|-?\d*\.?\d+/g) ?? [];
  let i = 0, now: Line = { p: [], closed: false }, x = 0, y = 0, op = '';
  const num = (): number => Number(bits[i++]);
  while (i < bits.length) {
    if (/[A-Z]/.test(bits[i])) op = bits[i++];
    if (op === 'Z') { now.closed = true; continue; }
    if (op === 'M') { now = { p: [], closed: false }; all.push(now); x = num(); y = num(); now.p.push(x, y); op = 'L'; continue; }
    if (op === 'L') { x = num(); y = num(); now.p.push(x, y); continue; }
    const three = op === 'C', a = num(), b = num(), c = three ? num() : 0, e = three ? num() : 0, u = num(), v = num();
    for (let k = 1; k <= 14; k++) {
      const t = k / 14, s = 1 - t;
      if (three) now.p.push(s * s * s * x + 3 * s * s * t * a + 3 * s * t * t * c + t * t * t * u, s * s * s * y + 3 * s * s * t * b + 3 * s * t * t * e + t * t * t * v);
      else now.p.push(s * s * x + 2 * s * t * a + t * t * u, s * s * y + 2 * s * t * b + t * t * v);
    }
    x = u; y = v;
  }
  return all;
}

// ───────── Colours and noise ─────────

export function rgba(c: string): RGBA {
  const v = (i: number): number => parseInt(c.slice(i, i + 2), 16);
  return [v(1), v(3), v(5), c.length > 7 ? v(7) / 255 : 1];
}
export function mix(a: string, b: string, k: number): string {
  const x = rgba(a), y = rgba(b), h = (v: number): string => Math.round(v).toString(16).padStart(2, '0');
  return '#' + h(x[0] + (y[0] - x[0]) * k) + h(x[1] + (y[1] - x[1]) * k) + h(x[2] + (y[2] - x[2]) * k) + h((x[3] + (y[3] - x[3]) * k) * 255);
}
const hash = (x: number, y: number, s: number): number => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(s, 974711); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
/** Smooth noise, 0 to 1. */
export function noise(x: number, y: number, seed = 1): number {
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  const p = hash(i, j, seed), q = hash(i + 1, j, seed), r = hash(i, j + 1, seed), t = hash(i + 1, j + 1, seed);
  return p + (q - p) * a + (r - p) * b + (p - q - r + t) * a * b;
}
/** The same numbers every time: for scattering things. */
export function dice(seed: number): () => number { let n = 0; return () => hash(++n, 7, seed); }

// ───────── The painter ─────────

export class Brush {
  readonly w: number;
  readonly h: number;
  readonly data: Uint8ClampedArray;
  private m = [1, 0, 0, 1, 0, 0];
  private kept: number[][] = [];
  private hold: Uint8Array | null = null;

  constructor(readonly width: number, readonly height: number, readonly scale = 2) {
    this.w = Math.ceil(width * scale); this.h = Math.ceil(height * scale);
    this.data = new Uint8ClampedArray(this.w * this.h * 4);
    this.m = [scale, 0, 0, scale, 0, 0];
  }
  pixels(): PixelData { return { width: this.w, height: this.h, data: this.data }; }

  /** Everything inside `fn` is moved, turned (degrees, clockwise) and sized. */
  at(x: number, y: number, fn: () => void, turn = 0, sx = 1, sy = sx): this {
    const [a, b, c, d, e, f] = this.m, k = Math.cos(turn * Math.PI / 180), s = Math.sin(turn * Math.PI / 180);
    this.kept.push(this.m);
    this.m = [(a * k + c * s) * sx, (b * k + d * s) * sx, (c * k - a * s) * sy, (d * k - b * s) * sy, a * x + c * y + e, b * x + d * y + f];
    fn();
    this.m = this.kept.pop() as number[];
    return this;
  }
  /** What `fn` paints stays inside the shape. */
  inside(shape: Shape, fn: () => void): this {
    const old = this.hold, mask = this.cover(shape), next = new Uint8Array(this.w * this.h);
    for (let y = Math.max(0, mask.y0); y < Math.min(this.h, mask.y1); y++) for (let x = Math.max(0, mask.x0); x < Math.min(this.w, mask.x1); x++) { const i = y * this.w + x, v = mask.a[(y - mask.y0) * mask.w + x - mask.x0]; next[i] = Math.round(v * (old ? old[i] : 255)); }
    this.hold = next;
    fn();
    this.hold = old;
    return this;
  }

  fill(shape: Shape, tint: Tint, alpha = 1): this { return this.lay(this.cover(shape), tint, alpha); }
  /** A drawn line with round ends. `hand` lets its width live a little, 0 to 1. */
  line(shape: Shape, width: number, tint: Tint, alpha = 1, hand = 0): this { return this.lay(this.trace(shape, width, hand), tint, alpha); }
  /** Filled, then outlined. */
  ink(shape: Shape, tint: Tint, pen: string, width = 3, hand = 0.35): this { return this.fill(shape, tint).line(shape, width, pen, 1, hand); }
  /** The blurred shape, for shadows (dy down) and glows. */
  shade(shape: Shape, color: string, dx: number, dy: number, blur: number, alpha = 1): this {
    const b = Math.max(1, Math.round(blur * this.scale / 2)), k = this.cover(shape, dx, dy, b * 3 + 2);
    if (k.w < 1 || k.h < 1) return this;
    for (let i = 0; i < 3; i++) smear(k.a, k.w, k.h, b);
    return this.lay(k, color, alpha);
  }
  /** A round light that fades out. */
  glow(x: number, y: number, r: number, color: string, alpha = 1): this {
    const clear = color.slice(0, 7) + '00';
    return this.fill(oval(x, y, r), { at: [x, y], r: r, stops: [[0, color], [0.5, mix(color, clear, 0.6)], [1, clear]] }, alpha);
  }
  /** Lets the brightness of what is painted wander: `size` in units, `amount` 0 to 1. */
  grain(amount: number, size: number, seed = 3, sx = 1): this {
    const { data, w, h } = this, f = 1 / (size * this.scale);
    for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i += 4) {
      if (!data[i + 3] || (this.hold && !this.hold[i >> 2])) continue;
      const v = 1 + (noise(x * f * sx, y * f, seed) - 0.5) * 2 * amount;
      data[i] *= v; data[i + 1] *= v; data[i + 2] *= v;
    }
    return this;
  }
  /** Lays a second colour over the first in soft patches, like water colour. */
  wash(color: string, amount: number, size: number, seed = 5): this {
    const { data, w, h } = this, f = 1 / (size * this.scale), c = rgba(color);
    for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i += 4) {
      if (!data[i + 3] || (this.hold && !this.hold[i >> 2])) continue;
      const n = noise(x * f, y * f, seed) * 0.65 + noise(x * f * 2.7, y * f * 2.7, seed + 1) * 0.35, k = Math.max(0, Math.min(1, (n - 0.35) * 2.4)) * amount;
      for (let j = 0; j < 3; j++) data[i + j] += (c[j] - data[i + j]) * k;
    }
    return this;
  }

  // ───────── Inside ─────────

  private put(shape: Shape, dx = 0, dy = 0): Line[] {
    const [a, b, c, d, e, f] = this.m;
    return shape.map((l) => {
      const p = new Array<number>(l.p.length);
      for (let i = 0; i < p.length; i += 2) { const x = l.p[i] + dx, y = l.p[i + 1] + dy; p[i] = a * x + c * y + e; p[i + 1] = b * x + d * y + f; }
      return { p: p, closed: l.closed };
    });
  }
  private cover(shape: Shape, dx = 0, dy = 0, pad = 1): Mask {
    const lines = this.put(shape, dx, dy), k = new Mask(lines, pad, this.w, this.h, pad > 1);
    if (k.w < 1 || k.h < 1) return k;
    const { a, w, h, x0, y0 } = k, sum = new Float32Array(w * h + 2);
    for (const l of lines) {
      const n = l.p.length;
      for (let i = 0; i < n; i += 2) {
        const j = (i + 2) % n;
        edge(sum, w, h, l.p[i] - x0, l.p[i + 1] - y0, l.p[j] - x0, l.p[j + 1] - y0);
      }
    }
    for (let y = 0; y < h; y++) { let v = 0; for (let x = 0, i = y * w; x < w; x++, i++) { v += sum[i]; const t = Math.abs(v); a[i] = t > 1 ? 1 : t < 0.003 ? 0 : t; } }
    return k;
  }
  private trace(shape: Shape, width: number, hand: number): Mask {
    const [m0, m1, m2, m3] = this.m, lines = this.put(shape), half = Math.max(0.45, width * Math.sqrt(Math.abs(m0 * m3 - m1 * m2)) / 2), k = new Mask(lines, half + 2, this.w, this.h, false);
    if (k.w < 1 || k.h < 1) return k;
    let run = 0;
    for (const l of lines) {
      const n = l.p.length, end = l.closed ? n : n - 2;
      if (n === 2) dab(k, l.p[0], l.p[1], l.p[0], l.p[1], half);
      for (let i = 0; i < end; i += 2) {
        const j = (i + 2) % n, x0 = l.p[i], y0 = l.p[i + 1], x1 = l.p[j], y1 = l.p[j + 1], far = Math.hypot(x1 - x0, y1 - y0), bits = hand ? Math.max(1, Math.round(far / (half * 6))) : 1;
        for (let b = 0; b < bits; b++) {
          const u = b / bits, v = (b + 1) / bits, r = hand ? half * (1 + (noise(run / (half * 14), 3, 11) - 0.5) * hand) : half;
          dab(k, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, x0 + (x1 - x0) * v, y0 + (y1 - y0) * v, r);
          run += far / bits;
        }
      }
    }
    return k;
  }
  private lay(k: Mask, tint: Tint, alpha: number): this {
    const { data, w, h, hold } = this, flat = typeof tint === 'string' ? rgba(tint) : null, table = flat ? null : ramp((tint as { stops: [number, string][] }).stops);
    // Gradients are given in the picture's units: go back from pixels.
    const [a, b, c, d, e, f] = this.m, det = a * d - b * c || 1, lin = !flat && 'from' in (tint as object) ? tint as { from: [number, number]; to: [number, number] } : null, rad = !flat && !lin ? tint as { at: [number, number]; r: number } : null;
    const gx = lin ? lin.to[0] - lin.from[0] : 0, gy = lin ? lin.to[1] - lin.from[1] : 0, gg = gx * gx + gy * gy || 1;
    for (let y = Math.max(0, k.y0); y < Math.min(h, k.y1); y++) {
      for (let x = Math.max(0, k.x0); x < Math.min(w, k.x1); x++) {
        let v = k.a[(y - k.y0) * k.w + x - k.x0] * alpha;
        if (v <= 0) continue;
        const i = y * w + x;
        if (hold) { v *= hold[i] / 255; if (v <= 0) continue; }
        let r: number, g: number, l: number;
        if (flat) { r = flat[0]; g = flat[1]; l = flat[2]; v *= flat[3]; }
        else {
          const px = x + 0.5 - e, py = y + 0.5 - f, ux = (d * px - c * py) / det, uy = (a * py - b * px) / det;
          let t = lin ? ((ux - lin.from[0]) * gx + (uy - lin.from[1]) * gy) / gg : Math.hypot(ux - rad!.at[0], uy - rad!.at[1]) / rad!.r;
          t = t < 0 ? 0 : t > 1 ? 255 : (t * 255) | 0;
          r = table![t * 4]; g = table![t * 4 + 1]; l = table![t * 4 + 2]; v *= table![t * 4 + 3];
        }
        const j = i * 4, under = data[j + 3] / 255, out = v + under * (1 - v);
        if (out <= 0) continue;
        const q = under * (1 - v) / out, s = v / out;
        data[j] = r * s + data[j] * q; data[j + 1] = g * s + data[j + 1] * q; data[j + 2] = l * s + data[j + 2] * q; data[j + 3] = out * 255;
      }
    }
    return this;
  }
}

class Mask {
  x0: number; y0: number; x1: number; y1: number; w: number; h: number; a: Float32Array;
  constructor(lines: Line[], pad: number, W: number, H: number, loose: boolean) {
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const l of lines) for (let i = 0; i < l.p.length; i += 2) { x0 = Math.min(x0, l.p[i]); x1 = Math.max(x1, l.p[i]); y0 = Math.min(y0, l.p[i + 1]); y1 = Math.max(y1, l.p[i + 1]); }
    const room = loose ? pad * 2 : 2;
    // Far outside to the right nothing is seen; to the left the outline must be followed.
    this.x0 = Math.floor(x0 - pad); this.x1 = Math.min(W + room, Math.ceil(x1 + pad) + 1);
    this.y0 = Math.max(-Math.ceil(room), Math.floor(y0 - pad)); this.y1 = Math.min(H + Math.ceil(room), Math.ceil(y1 + pad) + 1);
    this.x1 = Math.ceil(this.x1);
    this.w = Math.max(0, this.x1 - this.x0); this.h = Math.max(0, this.y1 - this.y0);
    this.a = new Float32Array(this.w * this.h);
  }
}

/** Adds what one edge covers to the running sums of its rows. */
function edge(sum: Float32Array, w: number, h: number, ax: number, ay: number, bx: number, by: number): void {
  if (ay === by) return;
  const dir = ay < by ? 1 : -1;
  if (dir < 0) { let t = ax; ax = bx; bx = t; t = ay; ay = by; by = t; }
  const slope = (bx - ax) / (by - ay);
  let x = ax;
  if (ay < 0) { x -= ay * slope; ay = 0; }
  const last = Math.min(h, Math.ceil(by)), wall = w - 1.001;
  for (let y = Math.floor(ay); y < last; y++) {
    const row = y * w, dy = Math.min(y + 1, by) - Math.max(y, ay);
    if (dy <= 0) continue;
    const next = x + slope * dy, d = dy * dir;
    let l = Math.min(x, next), r = Math.max(x, next);
    x = next;
    if (l >= wall) continue;
    l = Math.max(0, l); r = Math.max(l, Math.min(wall, r));
    const lf = Math.floor(l), rc = Math.ceil(r);
    if (rc <= lf + 1) { const m = 0.5 * (l + r) - lf; sum[row + lf] += d - d * m; sum[row + lf + 1] += d * m; }
    else {
      const s = 1 / (r - l), u = l - lf, a0 = 0.5 * s * (1 - u) * (1 - u), v = r - rc + 1, am = 0.5 * s * v * v;
      sum[row + lf] += d * a0;
      if (rc === lf + 2) sum[row + lf + 1] += d * (1 - a0 - am);
      else {
        const a1 = s * (1.5 - u);
        sum[row + lf + 1] += d * (a1 - a0);
        for (let i = lf + 2; i < rc - 1; i++) sum[row + i] += d * s;
        const a2 = a1 + (rc - lf - 3) * s;
        sum[row + rc - 1] += d * (1 - a2 - am);
      }
      sum[row + rc] += d * am;
    }
  }
}
/** One straight piece of a line with round ends. */
function dab(k: Mask, ax: number, ay: number, bx: number, by: number, r: number): void {
  const x0 = Math.max(k.x0, Math.floor(Math.min(ax, bx) - r - 1)), x1 = Math.min(k.x1, Math.ceil(Math.max(ax, bx) + r + 1)), y0 = Math.max(k.y0, Math.floor(Math.min(ay, by) - r - 1)), y1 = Math.min(k.y1, Math.ceil(Math.max(ay, by) + r + 1));
  const dx = bx - ax, dy = by - ay, dd = dx * dx + dy * dy;
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    const px = x + 0.5 - ax, py = y + 0.5 - ay;
    let t = dd ? (px * dx + py * dy) / dd : 0;
    t = t < 0 ? 0 : t > 1 ? 1 : t;
    const ex = px - dx * t, ey = py - dy * t, v = r + 0.5 - Math.sqrt(ex * ex + ey * ey);
    if (v <= 0) continue;
    const i = (y - k.y0) * k.w + x - k.x0;
    if (v > k.a[i]) k.a[i] = v > 1 ? 1 : v;
  }
}
function smear(a: Float32Array, w: number, h: number, r: number): void {
  const n = 2 * r + 1, row = new Float32Array(Math.max(w, h));
  const run = (start: number, step: number, count: number): void => {
    let s = 0;
    for (let i = -r; i <= r; i++) s += i >= 0 && i < count ? a[start + i * step] : 0;
    for (let i = 0; i < count; i++) {
      row[i] = s / n;
      s += (i + r + 1 < count ? a[start + (i + r + 1) * step] : 0) - (i - r >= 0 ? a[start + (i - r) * step] : 0);
    }
    for (let i = 0; i < count; i++) a[start + i * step] = row[i];
  };
  for (let y = 0; y < h; y++) run(y * w, 1, w);
  for (let x = 0; x < w; x++) run(x, w, h);
}
function ramp(stops: [number, string][]): Float32Array {
  const t = new Float32Array(1024);
  for (let i = 0; i < 256; i++) {
    const k = i / 255;
    let j = 0;
    while (j < stops.length - 2 && k > stops[j + 1][0]) j++;
    const last = stops[Math.min(j + 1, stops.length - 1)], a = rgba(stops[j][1]), b = rgba(last[1]), u = Math.max(0, Math.min(1, (k - stops[j][0]) / (last[0] - stops[j][0] || 1)));
    for (let c = 0; c < 4; c++) t[i * 4 + c] = a[c] + (b[c] - a[c]) * u;
  }
  return t;
}
