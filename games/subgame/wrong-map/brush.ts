// A small painter: fills and strokes with smooth edges, gradients, soft shadows and grain, straight into
// an array of pixels. Coordinates as on the screen: 0, 0 is the middle of the picture, y goes up.

export type Pt = [number, number];
export type Path = Pt[][];
/** Red, green, blue, alpha, each 0 to 1. */
export type Tone = [number, number, number, number];
export type Paint = string | ((x: number, y: number) => Tone);

const tones = new Map<string, Tone>();
export function tone(c: string): Tone {
  let t = tones.get(c);
  if (!t) {
    const v = (i: number): number => parseInt(c.slice(i, i + 2), 16) / 255;
    t = [v(1), v(3), v(5), c.length > 7 ? v(7) : 1];
    tones.set(c, t);
  }
  return t;
}
const between = (a: Tone, b: Tone, k: number): Tone => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k];
export const blend = (a: string, b: string, k: number): string => '#' + between(tone(a), tone(b), k).map((v) => Math.round(v * 255).toString(16).padStart(2, '0')).join('');
function along(list: Tone[], k: number): Tone {
  const at = Math.max(0, Math.min(0.99999, k)) * (list.length - 1), i = Math.floor(at);
  return between(list[i], list[i + 1], at - i);
}
/** Colours running along a line. */
export function grad(x0: number, y0: number, x1: number, y1: number, ...colors: string[]): Paint {
  const list = colors.map(tone), dx = x1 - x0, dy = y1 - y0, l = dx * dx + dy * dy;
  return (x, y) => along(list, ((x - x0) * dx + (y - y0) * dy) / l);
}
/** Colours running outward from a point. */
export function glow(x0: number, y0: number, r: number, ...colors: string[]): Paint {
  const list = colors.map(tone);
  return (x, y) => along(list, Math.hypot(x - x0, y - y0) / r);
}

const hash = (x: number, y: number): number => {
  let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) | 0;
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
};
/** Smooth noise, 0 to 1. */
export function noise(x: number, y: number): number {
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  const top = hash(i, j) + (hash(i + 1, j) - hash(i, j)) * a, low = hash(i, j + 1) + (hash(i + 1, j + 1) - hash(i, j + 1)) * a;
  return top + (low - top) * b;
}

// ── Shapes ──

export function ell(x: number, y: number, rx: number, ry = rx, angle = 0): Path {
  const n = Math.max(12, Math.min(72, Math.round((rx + ry) * 0.9))), c = Math.cos(angle * Math.PI / 180), s = Math.sin(angle * Math.PI / 180), out: Pt[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2, u = rx * Math.cos(a), v = ry * Math.sin(a);
    out.push([x + u * c - v * s, y + u * s + v * c]);
  }
  return [out];
}
export function box(x: number, y: number, w: number, h: number, r = 0): Path {
  const a = w / 2, b = h / 2, q = Math.min(r, a, b);
  if (q <= 0) return [[[x - a, y - b], [x + a, y - b], [x + a, y + b], [x - a, y + b]]];
  const out: Pt[] = [];
  ([[1, -1, 270], [1, 1, 0], [-1, 1, 90], [-1, -1, 180]] as const).forEach(([sx, sy, from]) => {
    for (let i = 0; i <= 8; i++) {
      const t = (from + i * 11.25) * Math.PI / 180;
      out.push([x + sx * (a - q) + q * Math.cos(t), y + sy * (b - q) + q * Math.sin(t)]);
    }
  });
  return [out];
}
export const poly = (...pts: Pt[]): Path => [pts];
/** A soft line through all points; closed for a pebble, open for a hair. */
export function curve(pts: Pt[], closed = false, steps = 10): Pt[] {
  const n = pts.length, at = (i: number): Pt => closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))], out: Pt[] = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
    for (let k = 0; k < steps; k++) {
      const t = k / steps, t2 = t * t, t3 = t2 * t;
      const f = (j: 0 | 1): number => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3);
      out.push([f(0), f(1)]);
    }
  }
  if (!closed) out.push(pts[n - 1]);
  return out;
}
export const blob = (...pts: Pt[]): Path => [curve(pts, true)];
export const move = (p: Path, dx: number, dy: number, k = 1, angle = 0): Path => {
  const c = Math.cos(angle * Math.PI / 180) * k, s = Math.sin(angle * Math.PI / 180) * k;
  return p.map((l) => l.map(([x, y]): Pt => [dx + x * c - y * s, dy + x * s + y * c]));
};

export interface How { alpha?: number; /** Soft edge in pixels of the screen. */ blur?: number; dx?: number; dy?: number }

export class Brush {
  readonly width: number;
  readonly height: number;
  readonly scale: number;
  readonly w: number;
  readonly h: number;
  /** Colours already multiplied by alpha. */
  private ink: Float32Array;
  private sum: Float32Array;
  private clip: Float32Array | null = null;
  private x0 = 0; private y0 = 0; private x1 = 0; private y1 = 0;

  constructor(width: number, height: number, scale = 2) {
    this.width = width; this.height = height; this.scale = scale;
    this.w = Math.ceil(width * scale); this.h = Math.ceil(height * scale);
    this.ink = new Float32Array(this.w * this.h * 4);
    this.sum = new Float32Array((this.w + 2) * this.h);
  }

  /** How much of every pixel the shape covers. */
  private cover(path: Path, dx: number, dy: number, pad: number): Float32Array {
    const { w, h, scale, sum } = this, row = w + 2, cx = this.width / 2 + dx, cy = this.height / 2 - dy;
    let lo = Infinity, hi = -Infinity, le = Infinity, ri = -Infinity;
    for (const line of path) for (const p of line) {
      const x = (p[0] + cx) * scale, y = (cy - p[1]) * scale;
      if (y < lo) lo = y; if (y > hi) hi = y; if (x < le) le = x; if (x > ri) ri = x;
    }
    this.y0 = Math.max(0, Math.floor(lo) - pad); this.y1 = Math.min(h, Math.ceil(hi) + pad);
    this.x0 = Math.max(0, Math.floor(le) - pad); this.x1 = Math.min(w, Math.ceil(ri) + pad + 1);
    for (let y = this.y0; y < this.y1; y++) sum.fill(0, y * row, y * row + row);
    const cut = (v: number): number => v < 0 ? 0 : v > w ? w : v;
    for (const line of path) for (let i = 0, n = line.length; i < n; i++) {
      const p = line[i], q = line[i + 1 === n ? 0 : i + 1];
      let ax = (p[0] + cx) * scale, ay = (cy - p[1]) * scale, bx = (q[0] + cx) * scale, by = (cy - q[1]) * scale;
      if (ay === by) continue;
      const dir = ay < by ? 1 : -1;
      if (dir < 0) { let t = ax; ax = bx; bx = t; t = ay; ay = by; by = t; }
      const slope = (bx - ax) / (by - ay);
      let x = ay < 0 ? ax - ay * slope : ax;
      for (let y = Math.max(0, Math.floor(ay)), end = Math.min(h, Math.ceil(by)); y < end; y++) {
        const high = Math.min(y + 1, by) - Math.max(y, ay), next = x + slope * high, d = high * dir, at = y * row;
        const a = cut(Math.min(x, next)), b = cut(Math.max(x, next)), ia = Math.floor(a), ib = Math.ceil(b);
        if (ib <= ia + 1) {
          const m = d * (0.5 * (a + b) - ia);
          sum[at + ia] += d - m; sum[at + ia + 1] += m;
        } else {
          const s = 1 / (b - a), fa = a - ia, a0 = 0.5 * s * (1 - fa) * (1 - fa), fb = b - ib + 1, am = 0.5 * s * fb * fb;
          sum[at + ia] += d * a0;
          if (ib === ia + 2) sum[at + ia + 1] += d * (1 - a0 - am);
          else {
            const a1 = s * (1.5 - fa);
            sum[at + ia + 1] += d * (a1 - a0);
            for (let k = ia + 2; k < ib - 1; k++) sum[at + k] += d * s;
            const a2 = a1 + (ib - ia - 3) * s;
            sum[at + ib - 1] += d * (1 - a2 - am);
          }
          sum[at + ib] += d * am;
        }
        x = next;
      }
    }
    for (let y = this.y0; y < this.y1; y++) {
      let acc = 0;
      for (let k = y * row, end = k + row; k < end; k++) { acc += sum[k]; const c = acc < 0 ? -acc : acc; sum[k] = c > 1 ? 1 : c; }
    }
    return sum;
  }

  private soften(m: Float32Array, r: number): void {
    const row = this.w + 2, { x0, x1, y0, y1 } = this, line = new Float32Array(Math.max(this.w, this.h) + 2), size = 2 * r + 1;
    for (let pass = 0; pass < 3; pass++) {
      for (let y = y0; y < y1; y++) {
        let s = 0;
        for (let x = x0; x < x1; x++) line[x] = m[y * row + x];
        for (let x = x0 - r; x < x1; x++) { if (x + r < x1) s += line[x + r]; if (x - r - 1 >= x0) s -= line[x - r - 1]; if (x >= x0) m[y * row + x] = s / size; }
      }
      for (let x = x0; x < x1; x++) {
        let s = 0;
        for (let y = y0; y < y1; y++) line[y] = m[y * row + x];
        for (let y = y0 - r; y < y1; y++) { if (y + r < y1) s += line[y + r]; if (y - r - 1 >= y0) s -= line[y - r - 1]; if (y >= y0) m[y * row + x] = s / size; }
      }
    }
  }

  fill(path: Path, paint: Paint, how: How = {}): this {
    const r = how.blur ? Math.max(1, Math.round(how.blur * this.scale / 2)) : 0;
    const m = this.cover(path, how.dx ?? 0, how.dy ?? 0, r * 3);
    if (r) this.soften(m, r);
    const { w, ink, clip, scale } = this, row = w + 2, flat = typeof paint === 'string' ? tone(paint) : null, all = how.alpha ?? 1;
    for (let y = this.y0; y < this.y1; y++) for (let x = this.x0; x < this.x1; x++) {
      let c = m[y * row + x] * all;
      if (c <= 0.002) continue;
      const at = y * w + x;
      if (clip) { c *= clip[at]; if (c <= 0.002) continue; }
      const t = flat ?? (paint as (x: number, y: number) => Tone)((x + 0.5) / scale - this.width / 2, this.height / 2 - (y + 0.5) / scale), a = c * t[3], k = at * 4, rest = 1 - a;
      ink[k] = ink[k] * rest + t[0] * a; ink[k + 1] = ink[k + 1] * rest + t[1] * a; ink[k + 2] = ink[k + 2] * rest + t[2] * a; ink[k + 3] = ink[k + 3] * rest + a;
    }
    return this;
  }

  /** The path of a stroke whose width may change on the way. */
  static band(pts: Pt[], width: number | ((k: number) => number), closed = false): Path {
    const out: Path = [], n = pts.length, at = typeof width === 'number' ? (): number => width / 2 : (k: number): number => width(k) / 2;
    const rad = (i: number): number => Math.max(0.05, at(n > 1 ? i / (closed ? n : n - 1) : 0));
    for (let i = 0; i < (closed ? n : n - 1); i++) {
      const a = pts[i], b = pts[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (l < 0.001) continue;
      const nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l, p = rad(i), q = rad(closed && i === n - 1 ? 0 : i + 1);
      out.push([[a[0] + nx * p, a[1] + ny * p], [a[0] - nx * p, a[1] - ny * p], [b[0] - nx * q, b[1] - ny * q], [b[0] + nx * q, b[1] + ny * q]]);
    }
    for (let i = 0; i < n; i++) {
      const r = rad(i), c: Pt[] = [], m = r < 1.5 ? 8 : r < 6 ? 14 : 24;
      for (let k = 0; k < m; k++) { const t = (k / m) * Math.PI * 2; c.push([pts[i][0] + r * Math.cos(t), pts[i][1] + r * Math.sin(t)]); }
      out.push(c);
    }
    return out;
  }

  line(pts: Pt[], width: number | ((k: number) => number), paint: Paint, how: How = {}, closed = false): this { return this.fill(Brush.band(pts, width, closed), paint, how); }

  /** A line drawn by hand: it swells, thins and wanders a little. */
  pen(pts: Pt[], width: number, paint: Paint, closed = false, seed = 1): this {
    const fine: Pt[] = [];
    const n = pts.length;
    for (let i = 0; i < (closed ? n : n - 1); i++) {
      const a = pts[i], b = pts[(i + 1) % n], m = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 5));
      for (let k = 0; k < m; k++) fine.push([a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m]);
    }
    if (!closed) fine.push(pts[n - 1]);
    const off = width * 0.32, last = fine.length - 1;
    const path = fine.map(([x, y]): Pt => [x + (noise(x / 19 + seed, y / 19) - 0.5) * 2 * off, y + (noise(x / 19, y / 19 + seed + 9) - 0.5) * 2 * off]);
    return this.line(path, (k) => {
      const swell = 0.72 + 0.56 * noise(k * last / 9 + seed * 3.7, seed);
      return width * (closed ? swell : swell * Math.min(1, 0.35 + Math.min(k, 1 - k) * last / 4));
    }, paint, {}, closed);
  }

  /** Fills a shape and draws its edge by hand. */
  shape(path: Path, paint: Paint, edge: string, width = 3, seed = 1): this {
    this.fill(path, paint);
    path.forEach((l, i) => this.pen(l, width, edge, true, seed + i));
    return this;
  }

  /** Whatever `draw` paints stays inside the shape. */
  within(path: Path, draw: () => void): this {
    const { w, h } = this, m = this.cover(path, 0, 0, 0), mask = new Float32Array(w * h), before = this.clip;
    for (let y = this.y0; y < this.y1; y++) for (let x = this.x0; x < this.x1; x++) mask[y * w + x] = m[y * (w + 2) + x] * (before ? before[y * w + x] : 1);
    this.clip = mask;
    draw();
    this.clip = before;
    return this;
  }

  /** Grain of paper or plaster: makes what is painted lighter and darker by `amount`. `size` is that of the spots. */
  grain(amount: number, size: number, stretch = 1): this {
    const { w, h, ink, clip } = this, k = 1 / (size * this.scale);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = y * w + x, a = ink[i * 4 + 3];
      if (a < 0.01) continue;
      const v = (0.65 * noise(x * k / stretch, y * k) + 0.35 * noise(x * k * 2.3 / stretch + 40, y * k * 2.3) - 0.5) * 2 * amount * (clip ? clip[i] : 1);
      for (let c = 0; c < 3; c++) { const p = ink[i * 4 + c]; ink[i * 4 + c] = v > 0 ? p + (a - p) * v : p * (1 + v); }
    }
    return this;
  }

  /** Wax that skips the hollows of the paper: little gaps where nothing sticks. */
  wax(amount: number, size: number): this {
    const { w, h, ink, clip } = this, k = 1 / (size * this.scale);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = y * w + x; if (ink[i * 4 + 3] < 0.01) continue;
      const v = 0.55 * noise(x * k + 7, y * k) + 0.45 * noise(x * k * 2.1, y * k * 2.1 + 31), u = Math.max(0, Math.min(1, (v - 0.56) / 0.16)), f = 1 - amount * u * u * (3 - 2 * u) * (clip ? clip[i] : 1);
      for (let c = 0; c < 4; c++) ink[i * 4 + c] *= f;
    }
    return this;
  }

  pixels(): { width: number; height: number; data: Uint8ClampedArray } {
    const data = new Uint8ClampedArray(this.w * this.h * 4), ink = this.ink;
    for (let i = 0; i < data.length; i += 4) {
      const a = ink[i + 3];
      if (a <= 0) continue;
      data[i] = ink[i] / a * 255; data[i + 1] = ink[i + 1] / a * 255; data[i + 2] = ink[i + 2] / a * 255; data[i + 3] = a * 255;
    }
    return { width: this.w, height: this.h, data: data };
  }
}
