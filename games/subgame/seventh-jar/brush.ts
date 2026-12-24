// A small painter: shapes given by their distance function, filled smoothly or shaded like clay, into plain pixels.
// Units are the game's screen units, origin in the middle of the picture, x to the right, y DOWN. `k` is pixels per unit.

export type RGB = [number, number, number];
export interface Shape { d(x: number, y: number): number; box: [number, number, number, number] }
export type Fill = string | ((x: number, y: number, d: number) => [number, number, number, number?]);

const cache = new Map<string, RGB>();
export function rgb(c: string): RGB {
  let v = cache.get(c);
  if (!v) { const n = parseInt(c.slice(1, 7), 16); v = [(n >> 16) & 255, (n >> 8) & 255, n & 255]; cache.set(c, v); }
  return v;
}
export const hex = (c: RGB): string => '#' + c.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
export const mix = (a: string, b: string, t: number): string => { const p = rgb(a), q = rgb(b); return hex([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t]); };

// ───────── Shapes ─────────

export const circle = (x: number, y: number, r: number): Shape => ({ d: (a, b) => Math.hypot(a - x, b - y) - r, box: [x - r, y - r, x + r, y + r] });
export const oval = (x: number, y: number, rx: number, ry: number): Shape => ({
  d: (a, b) => { const u = (a - x) / rx, v = (b - y) / ry, l = Math.hypot(u, v); if (l < 1e-4) return -Math.min(rx, ry); const g = Math.hypot(u / rx, v / ry); return (l * (l - 1)) / g; },
  box: [x - rx, y - ry, x + rx, y + ry],
});
export const box = (x: number, y: number, w: number, h: number, r = 0): Shape => ({
  d: (a, b) => { const u = Math.abs(a - x) - w / 2 + r, v = Math.abs(b - y) - h / 2 + r; return Math.min(Math.max(u, v), 0) + Math.hypot(Math.max(u, 0), Math.max(v, 0)) - r; },
  box: [x - w / 2, y - h / 2, x + w / 2, y + h / 2],
});
/** A line with round ends through the points; `r2` lets it run thinner or thicker toward the end. */
export function line(pts: [number, number][], r: number, r2 = r): Shape {
  const n = pts.length - 1, m = Math.max(r, r2), xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  return {
    d(x, y) {
      let best = 1e9;
      for (let i = 0; i < n; i++) {
        const ax = pts[i][0], ay = pts[i][1], bx = pts[i + 1][0] - ax, by = pts[i + 1][1] - ay, l = bx * bx + by * by || 1e-6;
        const t = Math.max(0, Math.min(1, ((x - ax) * bx + (y - ay) * by) / l)), e = Math.hypot(x - ax - bx * t, y - ay - by * t) - (r + ((r2 - r) * (i + t)) / n);
        if (e < best) best = e;
      }
      return best;
    },
    box: [Math.min(...xs) - m, Math.min(...ys) - m, Math.max(...xs) + m, Math.max(...ys) + m],
  };
}
/** A closed outline, its corners rounded by `r`. */
export function poly(pts: [number, number][], r = 0): Shape {
  const n = pts.length, xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  return {
    d(x, y) {
      let best = 1e9, inside = false;
      for (let i = 0, j = n - 1; i < n; j = i++) {
        const [ax, ay] = pts[i], [cx, cy] = pts[j], bx = cx - ax, by = cy - ay, l = bx * bx + by * by || 1e-6;
        const t = Math.max(0, Math.min(1, ((x - ax) * bx + (y - ay) * by) / l)), e = (x - ax - bx * t) ** 2 + (y - ay - by * t) ** 2;
        if (e < best) best = e;
        if (ay > y !== cy > y && x < (bx * (y - ay)) / by + ax) inside = !inside;
      }
      return (inside ? -Math.sqrt(best) : Math.sqrt(best)) - r;
    },
    box: [Math.min(...xs) - r, Math.min(...ys) - r, Math.max(...xs) + r, Math.max(...ys) + r],
  };
}
/** Points of a smooth closed curve through the given ones. */
export function curve(pts: [number, number][], steps = 6, closed = true): [number, number][] {
  const out: [number, number][] = [], n = pts.length, at = (i: number): [number, number] => (closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = at(i - 1), b = at(i), c = at(i + 1), e = at(i + 2);
    for (let s = 0; s < steps; s++) { const t = s / steps, u = t * t, w = u * t; out.push([0, 1].map((q) => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - e[q]) * u + (3 * b[q] - a[q] - 3 * c[q] + e[q]) * w)) as [number, number]); }
  }
  if (!closed) out.push(pts[n - 1]);
  return out;
}
const around = (list: Shape[], more = 0): Shape['box'] => [Math.min(...list.map((s) => s.box[0])) - more, Math.min(...list.map((s) => s.box[1])) - more, Math.max(...list.map((s) => s.box[2])) + more, Math.max(...list.map((s) => s.box[3])) + more];
/** Several shapes as one; with `soft` they melt into each other like clay pressed together. */
export const join = (list: Shape[], soft = 0): Shape => ({
  d(x, y) { let v = list[0].d(x, y); for (let i = 1; i < list.length; i++) { const e = list[i].d(x, y); if (soft > 0) { const h = Math.max(soft - Math.abs(v - e), 0) / soft; v = Math.min(v, e) - (h * h * soft) / 4; } else v = Math.min(v, e); } return v; },
  box: around(list, soft / 4),
});
export const cut = (a: Shape, b: Shape): Shape => ({ d: (x, y) => Math.max(a.d(x, y), -b.d(x, y)), box: a.box });
export const both = (a: Shape, b: Shape): Shape => ({ d: (x, y) => Math.max(a.d(x, y), b.d(x, y)), box: [Math.max(a.box[0], b.box[0]), Math.max(a.box[1], b.box[1]), Math.min(a.box[2], b.box[2]), Math.min(a.box[3], b.box[3])] });
export const grow = (a: Shape, r: number): Shape => ({ d: (x, y) => a.d(x, y) - r, box: [a.box[0] - r, a.box[1] - r, a.box[2] + r, a.box[3] + r] });
export const ringed = (a: Shape, r: number): Shape => ({ d: (x, y) => Math.abs(a.d(x, y)) - r, box: [a.box[0] - r, a.box[1] - r, a.box[2] + r, a.box[3] + r] });
export function move(s: Shape, x: number, y: number, deg = 0): Shape {
  const c = Math.cos((deg * Math.PI) / 180), n = Math.sin((deg * Math.PI) / 180), b = s.box;
  const px: number[] = [], py: number[] = [];
  for (const [a, e] of [[b[0], b[1]], [b[2], b[1]], [b[0], b[3]], [b[2], b[3]]]) { px.push(x + a * c - e * n); py.push(y + a * n + e * c); }
  return { d: (a, e) => { const u = a - x, v = e - y; return s.d(u * c + v * n, v * c - u * n); }, box: [Math.min(...px), Math.min(...py), Math.max(...px), Math.max(...py)] };
}

// ───────── Grain ─────────

const lattice = (x: number, y: number): number => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
/** Soft noise, 0 to 1. */
export function noise(x: number, y: number): number {
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  return (lattice(i, j) * (1 - a) + lattice(i + 1, j) * a) * (1 - b) + (lattice(i, j + 1) * (1 - a) + lattice(i + 1, j + 1) * a) * b;
}

/** The same without the grid showing: two sizes, turned against each other. */
export const soft = (x: number, y: number): number => noise(x * 0.8 + y * 0.6, y * 0.8 - x * 0.6) * 0.62 + noise(x * 1.1 - y * 1.6 + 17, y * 1.1 + x * 1.6 + 5) * 0.38;

// ───────── The picture ─────────

export interface Clay {
  /** How far the rounding reaches inward from the edge. */
  round?: number;
  /** 0 matt to 1 wet. */
  shine?: number;
  /** Fingermarks and unevenness, 1 is ordinary. */
  grain?: number;
  /** A shadow cast on what is already painted. */
  shadow?: number;
  /** Colour over the shape instead of one colour. */
  tint?: (x: number, y: number) => RGB;
}

export class Pic {
  readonly w: number; readonly h: number; readonly k: number;
  readonly width: number; readonly height: number;
  readonly px: Float32Array;
  constructor(w: number, h: number, k = 2) { this.w = w; this.h = h; this.k = k; this.width = Math.round(w * k); this.height = Math.round(h * k); this.px = new Float32Array(this.width * this.height * 4); }

  private each(b: Shape['box'], more: number, fn: (x: number, y: number, i: number) => void): void {
    const { k, w, h, width, height } = this;
    const x0 = Math.max(0, Math.floor((b[0] - more + w / 2) * k)), x1 = Math.min(width - 1, Math.ceil((b[2] + more + w / 2) * k));
    const y0 = Math.max(0, Math.floor((b[1] - more + h / 2) * k)), y1 = Math.min(height - 1, Math.ceil((b[3] + more + h / 2) * k));
    for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) fn((i + 0.5) / k - w / 2, (j + 0.5) / k - h / 2, (j * width + i) * 4);
  }
  /** Lays a colour (not multiplied) over a pixel. */
  put(i: number, r: number, g: number, b: number, a: number): void {
    if (a <= 0) return;
    const p = this.px, q = 1 - a;
    p[i] = r * a + p[i] * q; p[i + 1] = g * a + p[i + 1] * q; p[i + 2] = b * a + p[i + 2] * q; p[i + 3] = a + p[i + 3] * q;
  }
  fill(s: Shape, fill: Fill, alpha = 1, inside?: Shape): this {
    const flat = typeof fill === 'string' ? rgb(fill) : null;
    this.each(s.box, 1, (x, y, i) => {
      const d = s.d(x, y); let a = Math.min(1, Math.max(0, 0.5 - d * this.k));
      if (a <= 0) return;
      if (inside) a *= Math.min(1, Math.max(0, 0.5 - inside.d(x, y) * this.k));
      if (flat) this.put(i, flat[0], flat[1], flat[2], a * alpha);
      else { const c = (fill as (x: number, y: number, d: number) => [number, number, number, number?])(x, y, d); this.put(i, c[0], c[1], c[2], a * alpha * (c[3] ?? 1)); }
    });
    return this;
  }
  /** Soft darkness (or light) around and under a shape. */
  shadow(s: Shape, dx: number, dy: number, blur: number, alpha: number, color = '#2a1420', only?: Shape): this {
    const c = rgb(color);
    this.each([s.box[0] + dx, s.box[1] + dy, s.box[2] + dx, s.box[3] + dy], blur, (x, y, i) => {
      const t = Math.min(1, Math.max(0, 0.5 - s.d(x - dx, y - dy) / (2 * blur)));
      let a = t * t * (3 - 2 * t) * alpha;
      if (only) a *= Math.min(1, Math.max(0, 0.5 - only.d(x, y) * this.k));
      this.put(i, c[0], c[1], c[2], a);
    });
    return this;
  }
  /** A piece of clay: rounded at its edge, light from the upper left. */
  clay(s: Shape, color: string, o: Clay = {}): this {
    const round = o.round ?? 10, shine = o.shine ?? 0.25, grain = o.grain ?? 1, base = rgb(color), e = 0.6;
    if (o.shadow) this.shadow(s, o.shadow * 0.35, o.shadow * 0.7, o.shadow, 0.42);
    this.each(s.box, 1, (x, y, i) => {
      const d = s.d(x, y), a = Math.min(1, Math.max(0, 0.5 - d * this.k));
      if (a <= 0) return;
      const t = Math.min(1, Math.max(0, -d / round)), q = 1 - t;
      let nx = 0, ny = 0, nz = 1;
      if (q > 0) { const gx = s.d(x + e, y) - d, gy = s.d(x, y + e) - d, l = Math.hypot(gx, gy) || 1; nx = (gx / l) * q; ny = (gy / l) * q; nz = Math.sqrt(Math.max(0.02, 1 - q * q)); }
      if (grain) { nx += (soft(x * 0.09 + 7, y * 0.09) - 0.5) * 0.24 * grain; ny += (soft(x * 0.09, y * 0.09 + 31) - 0.5) * 0.24 * grain; }
      const l = Math.hypot(nx, ny, nz), light = (-0.42 * nx - 0.62 * ny + 0.66 * nz) / l;
      const c = o.tint ? o.tint(x, y) : base, spec = Math.pow(Math.max(0, light), 26) * shine * 120 * (0.3 + q);
      const m = 0.52 + 0.66 * Math.max(0, light) + (grain ? (noise(x * 0.9, y * 0.9) - 0.5) * 0.035 * grain : 0), dark = 1 - m;
      // Shade runs toward a warm purple instead of grey.
      this.put(i, c[0] * m + spec + Math.max(0, dark) * 26, c[1] * m + spec * 0.96 + Math.max(0, dark) * 6, c[2] * m + spec * 0.88 + Math.max(0, dark) * 24, a);
    });
    return this;
  }
  /** Watercolour: thinner in the middle, pigment gathered at the edge, never quite even. `under` 0..1 is how much of what lies below shines through. */
  wash(s: Shape, color: string, o: { edge?: number; vary?: number; wob?: number; under?: number; light?: number; alpha?: number; inside?: Shape; to?: string } = {}): this {
    const c = rgb(color), e = o.edge ?? 0.3, vary = o.vary ?? 1, wob = o.wob ?? 1.6, light = o.light ?? 0.16, to = o.to ? rgb(o.to) : null, y0 = s.box[1], span = Math.max(1, s.box[3] - s.box[1]), alpha = (o.alpha ?? 1) * (1 - (o.under ?? 0));
    this.each(s.box, 3, (x, y, i) => {
      const d = s.d(x, y) + (wob ? (soft(x * 0.11, y * 0.11) - 0.5) * wob * 2 + (soft(x * 0.031 + 9, y * 0.031) - 0.5) * wob * 1.6 : 0);
      let a = Math.min(1, Math.max(0, 0.5 - d * this.k)); if (a <= 0) return;
      if (o.inside) a *= Math.min(1, Math.max(0, 0.5 - o.inside.d(x, y) * this.k));
      const pool = Math.exp(-(d * d) / 5) * e + Math.exp(d / 9) * e * 0.35, bloom = (soft(x * 0.028 + 40, y * 0.028) - 0.5) * 0.34 * vary + (soft(x * 0.012, y * 0.012 + 70) - 0.5) * 0.22 * vary, grit = (noise(x * 1.4, y * 1.4) - 0.5) * 0.07 * vary;
      const t = light * 0.6 - pool - bloom - grit, q = to ? Math.min(1, Math.max(0, (y - y0) / span)) : 0;
      const ch = (n: number): number => { const v = to ? c[n] + (to[n] - c[n]) * q : c[n]; return t > 0 ? v + (252 - n * 6 - v) * Math.min(1, t) : v * (1 + t * (0.72 + n * 0.12)); };
      this.put(i, ch(0), ch(1), ch(2), a * alpha);
    });
    return this;
  }
  /** A pen line along points: pressed harder here, lighter there. */
  ink(pts: [number, number][], r = 1.3, color = '#4a3428', alpha = 0.85): this {
    const s = line(pts, r), c = rgb(color);
    this.each(s.box, 2, (x, y, i) => { const p = (soft(x * 0.05 + 3, y * 0.05) - 0.5) * r * 1.5, d = s.d(x + (noise(x * 0.12, y * 0.12) - 0.5) * 1.4, y + (noise(x * 0.12 + 50, y * 0.12) - 0.5) * 1.4) + p * 0.6, a = Math.min(1, Math.max(0, 0.5 - d * this.k)); this.put(i, c[0], c[1], c[2], a * alpha * (0.72 + 0.4 * noise(x * 0.5, y * 0.5))); });
    return this;
  }
  /** The outline of a shape in pen. */
  round(s: Shape, r = 1.2, color = '#4a3428', alpha = 0.8): this { const e = ringed(s, r), c = rgb(color); this.each(e.box, 2, (x, y, i) => { const d = Math.abs(s.d(x, y) + (soft(x * 0.05, y * 0.05) - 0.5) * 2.6) - r * (0.55 + 0.9 * soft(x * 0.04 + 20, y * 0.04)), a = Math.min(1, Math.max(0, 0.5 - d * this.k)); this.put(i, c[0], c[1], c[2], a * alpha); }); return this; }
  /** Ready for paint.write: colours not multiplied by alpha. */
  done(): { width: number; height: number; data: Uint8ClampedArray } {
    const p = this.px, out = new Uint8ClampedArray(p.length);
    for (let i = 0; i < p.length; i += 4) { const a = p[i + 3]; if (a > 0) { out[i] = p[i] / a; out[i + 1] = p[i + 1] / a; out[i + 2] = p[i + 2] / a; out[i + 3] = a * 255; } }
    return { width: this.width, height: this.height, data: out };
  }
}
