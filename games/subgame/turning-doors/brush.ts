// A small paint box: shapes, washes, pencil lines and soft shadows, worked out in plain numbers and handed to
// the engine as pictures. It knows nothing of the game; art.ts says what is painted with it.
//
// A Sheet is a piece of paper with the origin in its middle, x to the right, y up, in units of the game's screen;
// `k` is how many pixels one unit gets. A Mask is where paint goes. Everything is deterministic: the same call
// gives the same picture.

import type { PixelData } from '../../../engine/api/paint';

export type Pt = [x: number, y: number];
export type RGB = [number, number, number];
export type Tone = RGB | ((x: number, y: number) => RGB | [number, number, number, number]);
export interface Mask { x: number; y: number; w: number; h: number; a: Float32Array }
export interface Wash {
  alpha?: number;
  /** Pigment that gathers along the rim, 0 to 1, and how far it reaches in units. */
  rim?: number; reach?: number;
  /** Uneven pigment, 0 to 1. */
  cloud?: number;
  /** Tooth of the paper, 0 to 1. */
  tooth?: number;
  /** Only where this mask is too. */
  within?: Mask;
  /** Adds light instead of covering. */
  light?: boolean;
}

export const rgb = (hex: string): RGB => [parseInt(hex.slice(1, 3), 16), parseInt(hex.slice(3, 5), 16), parseInt(hex.slice(5, 7), 16)];
export const mix = (a: RGB, b: RGB, k: number): RGB => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
/** A colour that runs from one to the next between heights (or places) given in rising or falling order. */
export function run(stops: [at: number, tone: string][], along: 'x' | 'y' = 'y'): Tone {
  const s = stops.map(([at, c]) => [at, rgb(c)] as [number, RGB]).sort((a, b) => a[0] - b[0]);
  return (x, y) => {
    const v = along === 'y' ? y : x;
    if (v <= s[0][0]) return s[0][1];
    for (let i = 1; i < s.length; i++) if (v <= s[i][0]) { const k = (v - s[i - 1][0]) / (s[i][0] - s[i - 1][0]); return mix(s[i - 1][1], s[i][1], k * k * (3 - 2 * k)); }
    return s[s.length - 1][1];
  };
}

// ───────── chance ─────────

export function dice(seed: number): () => number {
  let s = seed >>> 0 || 1;
  return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

const N = 256;
/** Soft unevenness that repeats after 256 pixels, from 0 to 1. */
const CLOUD = ((): Float32Array => {
  const out = new Float32Array(N * N), r = dice(77);
  for (const [cell, force] of [[64, 0.5], [32, 0.27], [16, 0.15], [8, 0.08]]) {
    const n = N / cell, grid = Array.from({ length: n * n }, () => r());
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const gx = x / cell, gy = y / cell, ix = Math.floor(gx), iy = Math.floor(gy), fx = gx - ix, fy = gy - iy, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
      const at = (i: number, j: number): number => grid[(j % n) * n + (i % n)];
      out[y * N + x] += force * ((at(ix, iy) * (1 - u) + at(ix + 1, iy) * u) * (1 - v) + (at(ix, iy + 1) * (1 - u) + at(ix + 1, iy + 1) * u) * v);
    }
  }
  return out;
})();
/** The tooth of the paper: fine, from 0 to 1. */
const TOOTH = ((): Float32Array => {
  const r = dice(5), raw = Float32Array.from({ length: N * N }, () => r()), out = new Float32Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let s = 0; for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) s += raw[((y + j) % N) * N + ((x + i) % N)]; out[y * N + x] = Math.max(0, Math.min(1, 0.5 + (s / 4 - 0.5) * 1.9)); }
  return out;
})();

// ───────── lines and outlines ─────────

/** A smooth curve through the points. */
export function smooth(p: Pt[], closed = true, steps = 8): Pt[] {
  const out: Pt[] = [], n = p.length, at = (i: number): Pt => closed ? p[(i + n) % n] : p[Math.max(0, Math.min(n - 1, i))];
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2);
    for (let s = 0; s < steps; s++) {
      const t = s / steps, u = t * t, v = u * t, f = (j: 0 | 1): number => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * v);
      out.push([f(0), f(1)]);
    }
  }
  if (!closed) out.push(p[n - 1]);
  return out;
}
export function oval(x: number, y: number, rx: number, ry = rx, turn = 0, from = 0, to = 360): Pt[] {
  const out: Pt[] = [], c = Math.cos(turn * Math.PI / 180), s = Math.sin(turn * Math.PI / 180), n = 40;
  for (let i = 0; i <= n; i++) { const a = (from + (to - from) * i / n) * Math.PI / 180, u = Math.cos(a) * rx, v = Math.sin(a) * ry; out.push([x + u * c - v * s, y + u * s + v * c]); }
  return out;
}
export function box(x: number, y: number, w: number, h: number, r = 0): Pt[] {
  if (r <= 0) return [[x - w / 2, y - h / 2], [x + w / 2, y - h / 2], [x + w / 2, y + h / 2], [x - w / 2, y + h / 2]];
  const out: Pt[] = [], q = Math.min(r, w / 2, h / 2);
  for (const [cx, cy, a] of [[w / 2 - q, h / 2 - q, 0], [-w / 2 + q, h / 2 - q, 90], [-w / 2 + q, -h / 2 + q, 180], [w / 2 - q, -h / 2 + q, 270]]) for (let i = 0; i <= 8; i++) { const t = (a + i * 11.25) * Math.PI / 180; out.push([x + cx + Math.cos(t) * q, y + cy + Math.sin(t) * q]); }
  return out;
}
/** The same outline, drawn by a hand that is not a machine. */
export function shaky(p: Pt[], by: number, seed = 1, every = 26): Pt[] {
  let way = 0, all = 0;
  for (let i = 1; i < p.length; i++) all += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
  // An outline that comes back to its beginning must arrive there without a step.
  const n0 = p.length - 1, round = Math.hypot(p[0][0] - p[n0][0], p[0][1] - p[n0][1]) < all * 0.12;
  const r = (n: number, s: number): number => { const v = Math.sin((n + s * 57.3 + seed * 13.7) * 127.1) * 43758.5; return (v - Math.floor(v)) * 2 - 1; };
  return p.map(([x, y], i) => {
    if (i) way += Math.hypot(x - p[i - 1][0], y - p[i - 1][1]);
    const g = way / every, n = Math.floor(g), f = g - n, k = f * f * (3 - 2 * f), end = round ? Math.max(0, Math.min(1, (way - all * 0.75) / (all * 0.25))) : 0;
    const at = (s: number): number => (r(n, s) * (1 - k) + r(n + 1, s) * k) * (1 - end) + r(0, s) * end;
    return [x + by * at(1), y + by * at(2)];
  });
}

export class Sheet {
  readonly w: number; readonly h: number; readonly k: number; readonly width: number; readonly height: number;
  private px: Float32Array;
  constructor(width: number, height: number, k: number) {
    this.width = width; this.height = height; this.k = k;
    this.w = Math.round(width * k); this.h = Math.round(height * k);
    this.px = new Float32Array(this.w * this.h * 4);
  }

  // ───────── where paint goes ─────────

  private hold(x0: number, y0: number, x1: number, y1: number): Mask {
    const x = Math.max(0, Math.floor(x0)), y = Math.max(0, Math.floor(y0)), w = Math.max(0, Math.min(this.w, Math.ceil(x1)) - x), h = Math.max(0, Math.min(this.h, Math.ceil(y1)) - y);
    return { x: x, y: y, w: w, h: h, a: new Float32Array(w * h) };
  }
  all(): Mask { const m = this.hold(0, 0, this.w, this.h); m.a.fill(1); return m; }
  /** The inside of an outline, or of several (a hole is an outline inside another). */
  area(...outlines: Pt[][]): Mask {
    const k = this.k, ox = this.w / 2, oy = this.h / 2, lines: [number, number, number, number][] = [];
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const o of outlines) for (let i = 0; i < o.length; i++) {
      const a = o[i], b = o[(i + 1) % o.length], ax = ox + a[0] * k, ay = oy - a[1] * k, bx = ox + b[0] * k, by = oy - b[1] * k;
      x0 = Math.min(x0, ax); x1 = Math.max(x1, ax); y0 = Math.min(y0, ay); y1 = Math.max(y1, ay);
      if (ay !== by) lines.push(ay < by ? [ax, ay, bx, by] : [bx, by, ax, ay]);
    }
    const m = this.hold(x0 - 1, y0 - 1, x1 + 1, y1 + 1), SUB = 4, cuts: number[] = [];
    for (let j = 0; j < m.h; j++) for (let s = 0; s < SUB; s++) {
      const y = m.y + j + (s + 0.5) / SUB;
      cuts.length = 0;
      for (const l of lines) if (y >= l[1] && y < l[3]) cuts.push(l[0] + (l[2] - l[0]) * (y - l[1]) / (l[3] - l[1]) - m.x);
      cuts.sort((a, b) => a - b);
      for (let c = 0; c + 1 < cuts.length; c += 2) {
        const a = Math.max(0, cuts[c]), b = Math.min(m.w, cuts[c + 1]);
        if (b <= a) continue;
        const ia = Math.floor(a), ib = Math.floor(b), row = j * m.w;
        if (ia === ib) m.a[row + ia] += (b - a) / SUB;
        else { m.a[row + ia] += (ia + 1 - a) / SUB; for (let i = ia + 1; i < ib; i++) m.a[row + i] += 1 / SUB; if (ib < m.w) m.a[row + ib] += (b - ib) / SUB; }
      }
    }
    return m;
  }
  /** A line along the points; the width may change on the way (0 at the start, 1 at the end). */
  line(p: Pt[], width: number | ((t: number) => number)): Mask {
    const k = this.k, ox = this.w / 2, oy = this.h / 2, wide = typeof width === 'number' ? () => width : width, q = p.map(([x, y]) => [ox + x * k, oy - y * k] as Pt), far: number[] = [0];
    for (let i = 1; i < q.length; i++) far.push(far[i - 1] + Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]));
    const len = far[far.length - 1] || 1, r = far.map((f) => Math.max(0.2, wide(f / len) * k / 2)), big = Math.max(...r) + 1.5;
    const m = this.hold(Math.min(...q.map((v) => v[0])) - big, Math.min(...q.map((v) => v[1])) - big, Math.max(...q.map((v) => v[0])) + big, Math.max(...q.map((v) => v[1])) + big);
    for (let i = 0; i < Math.max(1, q.length - 1); i++) {
      const a = q[i], b = q[Math.min(i + 1, q.length - 1)], ra = r[i], rb = r[Math.min(i + 1, q.length - 1)], e = Math.max(ra, rb) + 1, dx = b[0] - a[0], dy = b[1] - a[1], l2 = dx * dx + dy * dy || 1;
      const xa = Math.max(m.x, Math.floor(Math.min(a[0], b[0]) - e)), xb = Math.min(m.x + m.w - 1, Math.ceil(Math.max(a[0], b[0]) + e)), ya = Math.max(m.y, Math.floor(Math.min(a[1], b[1]) - e)), yb = Math.min(m.y + m.h - 1, Math.ceil(Math.max(a[1], b[1]) + e));
      for (let y = ya; y <= yb; y++) for (let x = xa; x <= xb; x++) {
        const t = Math.max(0, Math.min(1, ((x + 0.5 - a[0]) * dx + (y + 0.5 - a[1]) * dy) / l2)), d = Math.hypot(x + 0.5 - a[0] - dx * t, y + 0.5 - a[1] - dy * t), v = ra + (rb - ra) * t + 0.5 - d;
        if (v > 0) { const o = (y - m.y) * m.w + x - m.x; if (v > m.a[o]) m.a[o] = Math.min(1, v); }
      }
    }
    return m;
  }
  /** The same place with a soft rim that reaches `by` units outward and inward. */
  soft(m: Mask, by: number): Mask {
    const r = Math.max(1, Math.round(by * this.k / 2)), g = 2 * r, out = this.hold(m.x - g, m.y - g, m.x + m.w + g, m.y + m.h + g), W = out.w, H = out.h;
    let a = out.a, b = new Float32Array(W * H); if (!m.w || !m.h || !W || !H) return out;
    for (let y = 0; y < m.h; y++) a.set(m.a.subarray(y * m.w, (y + 1) * m.w), (y + m.y - out.y) * W + m.x - out.x);
    for (let pass = 0; pass < 2; pass++) {
      for (let y = 0; y < H; y++) { let s = 0; const o = y * W; for (let x = 0; x < Math.min(r, W); x++) s += a[o + x]; for (let x = 0; x < W; x++) { if (x + r < W) s += a[o + x + r]; if (x - r - 1 >= 0) s -= a[o + x - r - 1]; b[o + x] = s / (2 * r + 1); } }
      for (let x = 0; x < W; x++) { let s = 0; for (let y = 0; y < Math.min(r, H); y++) s += b[y * W + x]; for (let y = 0; y < H; y++) { if (y + r < H) s += b[(y + r) * W + x]; if (y - r - 1 >= 0) s -= b[(y - r - 1) * W + x]; a[y * W + x] = s / (2 * r + 1); } }
    }
    return out;
  }

  /** Chalk: only the high grains of the paper take it. press 0 to 1. */
  grain(m: Mask, press: number): Mask { for (let j = 0; j < m.h; j++) for (let i = 0; i < m.w; i++) { const n = j * m.w + i; if (m.a[n] > 0) m.a[n] *= Math.max(0, Math.min(1, press * 1.35 - 0.28 + (TOOTH[((m.y + j) & 255) * N + ((m.x + i) & 255)] - 0.5) * 1.5 + (CLOUD[((m.y + j) * 2 & 255) * N + ((m.x + i) * 2 & 255)] - 0.5) * 0.5)); } return m; }

  // ───────── paint ─────────

  lay(m: Mask, tone: Tone | string, o: Wash = {}): this {
    const c = typeof tone === 'string' ? rgb(tone) : tone, plain = typeof c === 'function' ? null : c, paint = typeof c === 'function' ? c : null, alpha = o.alpha ?? 1, k = this.k;
    const rim = o.rim ?? 0, inner = rim ? this.soft(m, o.reach ?? 5) : null, w = o.within, px = this.px;
    for (let j = 0; j < m.h; j++) for (let i = 0; i < m.w; i++) {
      let a = m.a[j * m.w + i];
      if (a <= 0.002) continue;
      const X = m.x + i, Y = m.y + j;
      if (w) { const u = X - w.x, v = Y - w.y; if (u < 0 || v < 0 || u >= w.w || v >= w.h) continue; a *= w.a[v * w.w + u]; if (a <= 0.002) continue; }
      let t: ArrayLike<number> = plain ?? paint!((X + 0.5 - this.w / 2) / k, (this.h / 2 - Y - 0.5) / k), dark = 0;
      if (t.length > 3) a *= t[3];
      a = Math.min(1, a) * alpha;
      if (inner) { const v = inner.a[(Y - inner.y) * inner.w + X - inner.x]; dark += rim * Math.max(0, 1 - v) * 0.8; }
      if (o.cloud) dark += o.cloud * (CLOUD[((Y * 0.8 | 0) & 255) * N + ((X * 0.8 | 0) & 255)] - 0.5) * 0.9;
      if (o.tooth) { const g = TOOTH[(Y & 255) * N + (X & 255)]; dark += o.tooth * (g - 0.5) * 0.35; }
      const p = (Y * this.w + X) * 4, f = 1 - dark, under = o.light ? 1 : 1 - a;
      for (let n = 0; n < 3; n++) px[p + n] = px[p + n] * under + Math.max(0, Math.min(255, dark >= 0 ? t[n] * f : t[n] + (255 - t[n]) * -dark)) * a;
      px[p + 3] = px[p + 3] * (1 - a) + a;
    }
    return this;
  }
  /** An ink over what is already printed: the two colours swallow each other's light. */
  over(m: Mask, tone: string, within?: Mask): this {
    const c = rgb(tone), px = this.px;
    for (let j = 0; j < m.h; j++) for (let i = 0; i < m.w; i++) {
      let a = m.a[j * m.w + i]; const X = m.x + i, Y = m.y + j;
      if (within) { const u = X - within.x, v = Y - within.y; if (u < 0 || v < 0 || u >= within.w || v >= within.h) continue; a *= within.a[v * within.w + u]; }
      a = Math.min(1, a); if (a <= 0.002) continue;
      const g = 0.95 + 0.1 * (1 - TOOTH[(Y & 255) * N + (X & 255)]), k = Math.min(1, a * g), p = (Y * this.w + X) * 4, under = px[p + 3];
      for (let n = 0; n < 3; n++) { const old = px[p + n], both = old * c[n] / 255 + c[n] * (1 - under); px[p + n] = old * (1 - k) + both * k; }
      px[p + 3] = under + (1 - under) * k;
    }
    return this;
  }
  fill(p: Pt[] | Pt[][], tone: Tone | string, o?: Wash): this { return this.lay(typeof p[0][0] === 'number' ? this.area(p as Pt[]) : this.area(...(p as Pt[][])), tone, o); }
  /** A pencil: thin, uneven, the paper shows through. */
  pencil(p: Pt[], tone: string, width = 1.6, o: { alpha?: number; seed?: number; shake?: number; closed?: boolean } = {}): this {
    const q = shaky(o.closed ? [...p, p[0]] : p, o.shake ?? 0.7, o.seed ?? 1), s = o.seed ?? 1, m = this.line(q, (t) => width * (0.72 + 0.3 * Math.sin(t * 19 + s) + 0.12 * Math.sin(t * 53 + s * 3)));
    for (let j = 0; j < m.h; j++) for (let i = 0; i < m.w; i++) { const n = j * m.w + i; if (m.a[n] > 0) m.a[n] *= Math.max(0, Math.min(1, 0.35 + 1.05 * TOOTH[((m.y + j) & 255) * N + ((m.x + i) & 255)])); }
    return this.lay(m, tone, { alpha: o.alpha ?? 0.85 });
  }
  /** Dark under a thing. */
  shade(p: Pt[], by: number, dx: number, dy: number, alpha: number, tone = '#1c2430'): this { return this.lay(this.soft(this.area(p.map(([x, y]) => [x + dx, y + dy] as Pt)), by), tone, { alpha: alpha }); }
  /** A round light that fades. */
  glow(x: number, y: number, r: number, tone: string, alpha = 1): this {
    const c = rgb(tone), m = this.area(oval(x, y, r));
    return this.lay(m, (u, v) => { const d = Math.min(1, Math.hypot(u - x, v - y) / r), f = 1 - d; return [c[0], c[1], c[2], f * f * (3 - 2 * f)]; }, { alpha: alpha });
  }

  /** Everything outside the mask is taken away. */
  only(m: Mask): this { const px = this.px; for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) { const u = x - m.x, v = y - m.y, a = u < 0 || v < 0 || u >= m.w || v >= m.h ? 0 : Math.min(1, m.a[v * m.w + u]); if (a < 1) for (let n = 0; n < 4; n++) px[(y * this.w + x) * 4 + n] *= a; } return this; }
  pixels(): PixelData {
    const n = this.w * this.h, out = new Uint8ClampedArray(n * 4), p = this.px;
    for (let i = 0; i < n; i++) { const a = p[i * 4 + 3], q = a > 0 ? 1 / a : 0; for (let c = 0; c < 3; c++) out[i * 4 + c] = p[i * 4 + c] * q; out[i * 4 + 3] = a * 255; }
    return { width: this.w, height: this.h, data: out };
  }
}
