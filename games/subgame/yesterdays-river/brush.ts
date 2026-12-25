// A small brush: shapes, gradients, soft shadows and grain painted into pixels, so that a game can draw its own
// pictures when it starts. Coordinates are in the picture's own points, origin at the top left, y downward.
import type { PixelData } from '../../../engine/api/paint';

type P = [number, number];
export type RGBA = [number, number, number, number];
/** A colour, a run of colours along a line or from a middle outwards, or a rule that gives red, green, blue (0 to 255) and alpha (0 to 1) for a point. */
export type Ink = string | { from: P; to: P; stops: [number, string][] } | { at: P; r: number; stops: [number, string][] } | ((x: number, y: number) => RGBA);

export function rgba(c: string): RGBA {
  if (c.length < 6) c = '#' + [...c.slice(1)].map((h) => h + h).join('');
  const n = (i: number): number => parseInt(c.slice(i, i + 2), 16); return [n(1), n(3), n(5), c.length > 7 ? n(7) / 255 : 1];
}
export function mix(a: string, b: string, t: number): string { const p = rgba(a), q = rgba(b); return '#' + [0, 1, 2, 3].map((i) => Math.round((p[i] + (q[i] - p[i]) * t) * (i === 3 ? 255 : 1)).toString(16).padStart(2, '0')).join(''); }
const even = (colors: string[]): [number, string][] => colors.map((c, i) => [colors.length > 1 ? i / (colors.length - 1) : 0, c]);
/** Colours from top to bottom, from left to right, along any line, and from a middle outwards. */
export const down = (y0: number, y1: number, ...c: string[]): Ink => ({ from: [0, y0], to: [0, y1], stops: even(c) });
export const across = (x0: number, x1: number, ...c: string[]): Ink => ({ from: [x0, 0], to: [x1, 0], stops: even(c) });
export const along = (x0: number, y0: number, x1: number, y1: number, ...c: string[]): Ink => ({ from: [x0, y0], to: [x1, y1], stops: even(c) });
export const ball = (x: number, y: number, r: number, ...c: string[]): Ink => ({ at: [x, y], r, stops: even(c) });

/** Even noise that is the same in every run. */
export function hash(x: number, y: number, seed = 0): number { let h = (x * 374761393 + y * 668265263 + seed * 144665) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
export function noise(x: number, y: number, seed = 0): number {
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  const top = hash(i, j, seed) * (1 - a) + hash(i + 1, j, seed) * a, low = hash(i, j + 1, seed) * (1 - a) + hash(i + 1, j + 1, seed) * a;
  return top * (1 - b) + low * b;
}
/** Several noises over each other, 0 to 1. */
export function cloud(x: number, y: number, seed = 0, steps = 4): number { let s = 0, w = 0.5, all = 0; for (let k = 0; k < steps; k++) { s += w * noise(x, y, seed + k * 7); all += w; w /= 2; x *= 2.03; y *= 2.03; } return s / all; }

export class Path {
  readonly parts: P[][] = [];
  readonly shut: boolean[] = [];
  private get now(): P[] { return this.parts[this.parts.length - 1]; }
  move(x: number, y: number): this { this.parts.push([[x, y]]); this.shut.push(false); return this; }
  line(...xy: number[]): this { for (let i = 0; i < xy.length; i += 2) this.now.push([xy[i], xy[i + 1]]); return this; }
  curve(ax: number, ay: number, bx: number, by: number, x: number, y: number): this {
    const [sx, sy] = this.now[this.now.length - 1], n = Math.min(40, 6 + Math.ceil((Math.hypot(ax - sx, ay - sy) + Math.hypot(bx - ax, by - ay) + Math.hypot(x - bx, y - by)) / 6));
    for (let i = 1; i <= n; i++) { const t = i / n, u = 1 - t; this.now.push([u * u * u * sx + 3 * u * u * t * ax + 3 * u * t * t * bx + t * t * t * x, u * u * u * sy + 3 * u * u * t * ay + 3 * u * t * t * by + t * t * t * y]); }
    return this;
  }
  bend(cx: number, cy: number, x: number, y: number): this { const [sx, sy] = this.now[this.now.length - 1]; return this.curve(sx + ((cx - sx) * 2) / 3, sy + ((cy - sy) * 2) / 3, x + ((cx - x) * 2) / 3, y + ((cy - y) * 2) / 3, x, y); }
  /** Part of an ellipse; angles in degrees, clockwise from the right as seen. */
  arc(cx: number, cy: number, rx: number, ry: number, a0: number, a1: number, join = false): this {
    const n = Math.max(8, Math.min(72, Math.ceil((Math.abs(a1 - a0) / 360) * (18 + Math.max(rx, ry) * 1.2))));
    for (let i = 0; i <= n; i++) { const a = ((a0 + ((a1 - a0) * i) / n) * Math.PI) / 180, x = cx + Math.cos(a) * rx, y = cy + Math.sin(a) * ry; if (!i && !join) this.move(x, y); else this.now.push([x, y]); }
    return this;
  }
  close(): this { this.shut[this.shut.length - 1] = true; return this; }
}
export const path = (): Path => new Path();
export const line = (...xy: number[]): Path => path().move(xy[0], xy[1]).line(...xy.slice(2));
export const poly = (...xy: number[]): Path => line(...xy).close();
export const disc = (x: number, y: number, rx: number, ry = rx, turn = 0): Path => {
  const p = path().arc(x, y, rx, ry, 0, 360).close(), c = Math.cos((turn * Math.PI) / 180), s = Math.sin((turn * Math.PI) / 180);
  if (turn) for (const q of p.parts[0]) { const a = q[0] - x, b = q[1] - y; q[0] = x + a * c - b * s; q[1] = y + a * s + b * c; }
  return p;
};
export const box = (x: number, y: number, w: number, h: number, r = 0): Path => {
  r = Math.min(r, w / 2, h / 2);
  return r <= 0 ? poly(x, y, x + w, y, x + w, y + h, x, y + h) : path().arc(x + w - r, y + r, r, r, -90, 0).arc(x + w - r, y + h - r, r, r, 0, 90, true).arc(x + r, y + h - r, r, r, 90, 180, true).arc(x + r, y + r, r, r, 180, 270, true).close();
};
/** A soft line through all points; `shut` makes a closed form of it. */
export function flow(xy: number[], shut = false): Path {
  const q: P[] = []; for (let i = 0; i < xy.length; i += 2) q.push([xy[i], xy[i + 1]]);
  const n = q.length, at = (i: number): P => (shut ? q[(i + n) % n] : q[Math.max(0, Math.min(n - 1, i))]), p = path().move(q[0][0], q[0][1]);
  for (let i = 0; i < (shut ? n : n - 1); i++) { const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2); p.curve(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1]); }
  return shut ? p.close() : p;
}
export const blob = (...xy: number[]): Path => flow(xy, true);

interface Mask { x: number; y: number; w: number; h: number; a: Float32Array }
type Width = number | ((t: number) => number);

export class Brush {
  /** Width and height in pixels, and the painting itself: red, green, blue already multiplied by alpha. */
  readonly pw: number;
  readonly ph: number;
  readonly px: Float32Array;
  readonly w: number;
  readonly h: number;
  /** Pixels to a point. */
  readonly k: number;
  private m = [1, 0, 0, 1, 0, 0];
  private hold: Mask | null = null;
  constructor(w: number, h: number, k = 2) { this.w = w; this.h = h; this.k = k; this.pw = Math.ceil(w * k); this.ph = Math.ceil(h * k); this.px = new Float32Array(this.pw * this.ph * 4); }
  private get size(): number { const m = this.m; return Math.sqrt(Math.abs(m[0] * m[3] - m[1] * m[2])) * this.k; }
  /** Paints with the origin moved to x, y, larger and turned by some degrees. */
  at(x: number, y: number, scale: number | P, turn: number, fn: () => void): this {
    const m = this.m, [sx, sy] = typeof scale === 'number' ? [scale, scale] : scale, c = Math.cos((turn * Math.PI) / 180), s = Math.sin((turn * Math.PI) / 180);
    const n = [c * sx, s * sx, -s * sy, c * sy, x, y];
    this.m = [m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1], m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3], m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5]];
    fn(); this.m = m; return this;
  }
  /** Whatever `fn` paints stays inside the shape. */
  inside(p: Path, fn: () => void): this {
    const old = this.hold, now = this.cover(this.points(p));
    if (old) for (let y = 0; y < now.h; y++) for (let x = 0; x < now.w; x++) { const X = x + now.x - old.x, Y = y + now.y - old.y; now.a[y * now.w + x] *= X >= 0 && Y >= 0 && X < old.w && Y < old.h ? old.a[Y * old.w + X] : 0; }
    this.hold = now; fn(); this.hold = old; return this;
  }
  private points(p: Path): P[][] { const m = this.m, k = this.k; return p.parts.map((q) => q.map(([x, y]) => [(m[0] * x + m[2] * y + m[4]) * k, (m[1] * x + m[3] * y + m[5]) * k] as P)); }
  /** How much of every pixel the forms cover; overlapping forms count once. */
  private cover(parts: P[][], room = 0): Mask {
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const q of parts) for (const [x, y] of q) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    x0 = Math.max(0, Math.floor(x0)) - room; y0 = Math.max(0, Math.floor(y0)) - room; x1 = Math.min(this.pw, Math.ceil(x1)) + room; y1 = Math.min(this.ph, Math.ceil(y1)) + room;
    const w = Math.max(0, x1 - x0), h = Math.max(0, y1 - y0), a = new Float32Array(w * h), SUB = 4, rows: [number, number][][] = Array.from({ length: h * SUB }, () => []);
    for (const q of parts) for (let i = 0; i < q.length; i++) {
      let [ax, ay] = q[i], [bx, by] = q[(i + 1) % q.length], dir = 1;
      if (ay === by) continue;
      if (ay > by) { [ax, ay, bx, by] = [bx, by, ax, ay]; dir = -1; }
      const from = Math.max(0, Math.ceil((ay - y0) * SUB - 0.5)), to = Math.min(h * SUB - 1, Math.ceil((by - y0) * SUB - 0.5) - 1), step = (bx - ax) / (by - ay);
      for (let r = from; r <= to; r++) rows[r].push([ax + (y0 + (r + 0.5) / SUB - ay) * step - x0, dir]);
    }
    rows.forEach((row, r) => {
      if (row.length < 2) return;
      row.sort((p, q) => p[0] - q[0]);
      const o = Math.floor(r / SUB) * w; let wind = 0, start = 0;
      for (const [x, d] of row) {
        if (!wind) start = x;
        wind += d;
        if (wind) continue;
        const s = Math.max(0, start), e = Math.min(w, x);
        if (e <= s) continue;
        const i = Math.floor(s), j = Math.min(w - 1, Math.floor(e));
        if (i === j) a[o + i] += (e - s) / SUB;
        else { a[o + i] += (i + 1 - s) / SUB; for (let c = i + 1; c < j; c++) a[o + c] += 1 / SUB; a[o + j] += (e - j) / SUB; }
      }
    });
    return { x: x0, y: y0, w, h, a };
  }
  private lay(c: Mask, ink: Ink, alpha = 1): void {
    const m = this.m, det = m[0] * m[3] - m[1] * m[2], { px, pw, ph, k, hold } = this;
    let rule: ((x: number, y: number) => RGBA) | null = null, flat: RGBA = [0, 0, 0, 0];
    if (typeof ink === 'string') flat = rgba(ink);
    else if (typeof ink === 'function') rule = ink;
    else {
      const table: RGBA[] = [], st = ink.stops.map(([t, s]) => [t, rgba(s)] as const);
      for (let i = 0; i <= 255; i++) { const t = i / 255; let j = 0; while (j < st.length - 2 && t > st[j + 1][0]) j++; const [ta, ca] = st[j], [tb, cb] = st[Math.min(j + 1, st.length - 1)], u = Math.max(0, Math.min(1, tb > ta ? (t - ta) / (tb - ta) : 0)); table.push([0, 1, 2, 3].map((q) => ca[q] + (cb[q] - ca[q]) * u) as RGBA); }
      const pick = (t: number): RGBA => table[t <= 0 ? 0 : t >= 1 ? 255 : Math.round(t * 255)];
      if ('r' in ink) { const [cx, cy] = ink.at, r = ink.r; rule = (x, y) => pick(Math.hypot(x - cx, y - cy) / r); }
      else { const [ax, ay] = ink.from, dx = ink.to[0] - ax, dy = ink.to[1] - ay, l = dx * dx + dy * dy; rule = (x, y) => pick(((x - ax) * dx + (y - ay) * dy) / l); }
    }
    for (let y = Math.max(0, c.y); y < Math.min(ph, c.y + c.h); y++) for (let x = Math.max(0, c.x); x < Math.min(pw, c.x + c.w); x++) {
      let v = c.a[(y - c.y) * c.w + x - c.x] * alpha;
      if (v < 0.002) continue;
      if (hold) { const X = x - hold.x, Y = y - hold.y; if (X < 0 || Y < 0 || X >= hold.w || Y >= hold.h) continue; v *= hold.a[Y * hold.w + X]; }
      if (rule) { const X = (x + 0.5) / k - m[4], Y = (y + 0.5) / k - m[5]; flat = rule((m[3] * X - m[2] * Y) / det, (m[0] * Y - m[1] * X) / det); }
      v = Math.min(1, v) * flat[3];
      const i = (y * pw + x) * 4, u = 1 - v;
      px[i] = px[i] * u + flat[0] * v; px[i + 1] = px[i + 1] * u + flat[1] * v; px[i + 2] = px[i + 2] * u + flat[2] * v; px[i + 3] = px[i + 3] * u + v;
    }
  }
  private blur(c: Mask, r: number): void {
    const { w, h, a } = c, t = new Float32Array(Math.max(w, h));
    const run = (o: number, n: number, step: number): void => { let s = 0; for (let i = -r; i < n; i++) { if (i + r < n) s += a[o + (i + r) * step]; if (i - r - 1 >= 0) s -= a[o + (i - r - 1) * step]; if (i >= 0) t[i] = s / (2 * r + 1); } for (let i = 0; i < n; i++) a[o + i * step] = t[i]; };
    for (let pass = 0; pass < 3; pass++) { for (let y = 0; y < h; y++) run(y * w, w, 1); for (let x = 0; x < w; x++) run(x, h, w); }
  }
  fill(p: Path, ink: Ink, alpha = 1): this { this.lay(this.cover(this.points(p)), ink, alpha); return this; }
  /** The whole picture in one ink. */
  flood(ink: Ink): this { return this.fill(box(0, 0, this.w, this.h), ink); }
  /** A round line. `width` may change along the way: it is then asked with 0 at the start to 1 at the end. */
  stroke(p: Path, width: Width, ink: Ink, alpha = 1): this { this.lay(this.cover(this.ribbon(p, width)), ink, alpha); return this; }
  private ribbon(p: Path, width: Width): P[][] {
    const size = this.size, out: P[][] = [];
    this.points(p).forEach((q, n) => {
      const pts = p.shut[n] ? [...q, q[0]] : q, wide = (i: number): number => ((typeof width === 'number' ? width : width(i / (pts.length - 1))) * size) / 2;
      pts.forEach(([x, y], i) => {
        const r = wide(i), k = Math.max(8, Math.min(28, Math.ceil(r * 1.6 + 6)));
        if (r <= 0) return;
        out.push(Array.from({ length: k }, (_, j) => [x + Math.cos((j / k) * 2 * Math.PI) * r, y + Math.sin((j / k) * 2 * Math.PI) * r] as P));
        if (i + 1 >= pts.length) return;
        const [X, Y] = pts[i + 1], s = wide(i + 1), l = Math.hypot(X - x, Y - y);
        if (l < 1e-6) return;
        const nx = -(Y - y) / l, ny = (X - x) / l;
        out.push([[x - nx * r, y - ny * r], [X - nx * s, Y - ny * s], [X + nx * s, Y + ny * s], [x + nx * r, y + ny * r]]);
      });
    });
    return out;
  }
  /** A soft shadow (or glow) of the shape, `by` points soft, moved by dx, dy. With `width` it is that of a line. */
  shade(p: Path, color: string, by: number, dx = 0, dy = 0, width?: Width): this {
    const size = this.size, r = Math.max(1, Math.round((by * size) / 2.4)), c = this.cover(width ? this.ribbon(p, width) : this.points(p), r * 3 + 1);
    this.blur(c, r); c.x += Math.round(dx * size); c.y += Math.round(dy * size);
    this.lay(c, color); return this;
  }
  /** Shade or light along the inner rim: what lies inside the shape but outside the same shape moved by dx, dy. */
  rim(p: Path, color: string, by: number, dx: number, dy: number): this {
    const size = this.size, r = Math.max(1, Math.round((by * size) / 2.4)), room = r * 3 + 1 + Math.ceil(Math.max(Math.abs(dx), Math.abs(dy)) * size), c = this.cover(this.points(p), room), own = c.a.slice();
    this.blur(c, r);
    const ox = Math.round(dx * size), oy = Math.round(dy * size), a = new Float32Array(own.length);
    for (let y = 0; y < c.h; y++) for (let x = 0; x < c.w; x++) { const X = x - ox, Y = y - oy, s = X >= 0 && Y >= 0 && X < c.w && Y < c.h ? c.a[Y * c.w + X] : 0; a[y * c.w + x] = own[y * c.w + x] * (1 - s); }
    this.lay({ ...c, a }, color); return this;
  }
  /** Lightens and darkens everything painted so far by a noise, for paper, stone, plaster. `size` is how large its spots are. */
  grain(amount: number, size = 1, seed = 1, stretch = 1): this {
    const { px, pw, ph, k } = this;
    for (let y = 0; y < ph; y++) for (let x = 0; x < pw; x++) { const i = (y * pw + x) * 4; if (!px[i + 3]) continue; const f = 1 + (cloud(x / k / size / stretch, y / k / size, seed, 3) - 0.5) * 2 * amount; px[i] *= f; px[i + 1] *= f; px[i + 2] *= f; }
    return this;
  }
  /** Lays another painting on this one, its upper left corner at x, y. Both must have the same k. */
  put(b: Brush, x: number, y: number, alpha = 1): this {
    const ox = Math.round(x * this.k), oy = Math.round(y * this.k), { px, pw, ph } = this;
    for (let j = Math.max(0, -oy); j < Math.min(b.ph, ph - oy); j++) for (let i = Math.max(0, -ox); i < Math.min(b.pw, pw - ox); i++) { const s = (j * b.pw + i) * 4, d = ((j + oy) * pw + i + ox) * 4, v = b.px[s + 3] * alpha; if (v) for (let q = 0; q < 4; q++) px[d + q] = px[d + q] * (1 - v) + b.px[s + q] * alpha; }
    return this;
  }
  /** The finished picture. A grain finer than one step of colour keeps wide gradients from showing bands. */
  done(): PixelData {
    const { px, pw, ph } = this, data = new Uint8ClampedArray(px.length);
    for (let i = 0, n = 0; i < px.length; i += 4, n++) { const a = px[i + 3]; if (a <= 0) continue; const d = hash(n % pw, (n / pw) | 0, 5) - 0.5; data[i] = px[i] / a + d; data[i + 1] = px[i + 1] / a + d; data[i + 2] = px[i + 2] / a + d; data[i + 3] = a * 255; }
    // Empty points beside painted ones carry their colour, or a picture that is shown smaller gets a dark hem.
    const w4 = pw * 4, lend = (i: number, j: number): void => { if (!data[i + 3] && !(data[i] | data[i + 1] | data[i + 2])) { data[i] = data[j]; data[i + 1] = data[j + 1]; data[i + 2] = data[j + 2]; } };
    for (let i = data.length - w4 - 4; i >= 0; i -= 4) lend(i, i + w4); for (let i = w4; i < data.length; i += 4) lend(i, i - w4);
    return { width: pw, height: ph, data };
  }
}
