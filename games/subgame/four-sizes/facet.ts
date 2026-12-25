// Folded paper: shapes given by their distance function, broken into triangles that each catch the morning light a little differently.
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

/** Dry grain, coarse and fine together, 0 to 1. */
const grain = (x: number, y: number): number => { const u = Math.floor(x), v = Math.floor(y); let h = (u * 374761393 + v * 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); const fine = ((h ^ (h >>> 16)) >>> 0) / 4294967296; return fine * 0.72 + noise(x * 0.22, y * 0.22) * 0.28; };

export const LINE = '#2f4a33';

// ───────── The picture ─────────


export class Pic {
  readonly w: number; readonly h: number; readonly k: number;
  readonly width: number; readonly height: number;
  readonly px: Float32Array;
  readonly mx: number; readonly my: number;
  /** `mid` is the point of the drawing that lies in the middle of the picture. */
  constructor(w: number, h: number, k = 2, mid: [number, number] = [0, 0]) { this.mx = mid[0]; this.my = mid[1]; this.w = w; this.h = h; this.k = k; this.width = Math.round(w * k); this.height = Math.round(h * k); this.px = new Float32Array(this.width * this.height * 4); }

  /** Walks over a shape in squares of eight pixels: squares outside are left out, squares deep inside are told so, which saves nearly all the measuring. */
  private blocks(s: Shape, more: number, deep: number, fn: (x: number, y: number, i: number, inside: boolean) => void, low = 1e9): void {
    const { k, width, height } = this, w = this.w - 2 * this.mx, h = this.h - 2 * this.my, b = s.box, B = 8, reach = (B * 0.71 / k) * 1.35;
    const x0 = Math.max(0, Math.floor((b[0] - more + w / 2) * k)), x1 = Math.min(width - 1, Math.ceil((b[2] + more + w / 2) * k));
    const y0 = Math.max(0, Math.floor((b[1] - more + h / 2) * k)), y1 = Math.min(height - 1, Math.ceil((Math.min(low, b[3] + more) + h / 2) * k));
    for (let v = y0; v <= y1; v += B) for (let u = x0; u <= x1; u += B) {
      const d = s.d((u + B / 2) / k - w / 2, (v + B / 2) / k - h / 2);
      if (d > reach + more) continue;
      const inside = d < -(deep + reach), ue = Math.min(x1, u + B - 1), ve = Math.min(y1, v + B - 1);
      for (let j = v; j <= ve; j++) for (let i = u; i <= ue; i++) fn((i + 0.5) / k - w / 2, (j + 0.5) / k - h / 2, (j * width + i) * 4, inside);
    }
  }
  /** Lays a colour (not multiplied) over a pixel. */
  put(i: number, r: number, g: number, b: number, a: number): void {
    if (a <= 0) return;
    const p = this.px, q = 1 - a;
    p[i] = r * a + p[i] * q; p[i + 1] = g * a + p[i + 1] * q; p[i + 2] = b * a + p[i + 2] * q; p[i + 3] = a + p[i + 3] * q;
  }
  fill(s: Shape, fill: Fill, alpha = 1, inside?: Shape): this {
    const flat = typeof fill === 'string' ? rgb(fill) : null;
    this.blocks(s, 1, 1e8, (x, y, i) => {
      const d = s.d(x, y); let a = Math.min(1, Math.max(0, 0.5 - d * this.k));
      if (a <= 0) return;
      if (inside) a *= Math.min(1, Math.max(0, 0.5 - inside.d(x, y) * this.k));
      if (flat) this.put(i, flat[0], flat[1], flat[2], a * alpha);
      else { const c = (fill as (x: number, y: number, d: number) => [number, number, number, number?])(x, y, d); this.put(i, c[0], c[1], c[2], a * alpha * (c[3] ?? 1)); }
    });
    return this;
  }
  /** Soft darkness (or light) around and under a shape. */
  shadow(s: Shape, dx: number, dy: number, blur: number, alpha: number, color = '#2a1420', only?: Shape, low = 1e9): this {
    const c = rgb(color);
    const cast: Shape = { d: (x, y) => s.d(x - dx, y - dy), box: [s.box[0] + dx, s.box[1] + dy, s.box[2] + dx, s.box[3] + dy] };
    this.blocks(cast, blur, blur, (x, y, i, inside) => {
      if (y > low) return;
      const t = inside ? 1 : Math.min(1, Math.max(0, 0.5 - cast.d(x, y) / (2 * blur)));
      let a = t * t * (3 - 2 * t) * alpha;
      if (only) a *= Math.min(1, Math.max(0, 0.5 - only.d(x, y) * this.k));
      this.put(i, c[0], c[1], c[2], a);
    });
    return this;
  }
  /** Fills a shape with triangles about `size` wide. Each has one colour: brighter toward the light at the upper left, darker near the lower right edge. `to` lets the colour run to a second one from top to bottom. */
  fold(s: Shape, color: string, size = 26, o: { vary?: number; round?: number; to?: string; seed?: number; inside?: Shape; alpha?: number } = {}): this {
    const c = rgb(color), e = rgb(o.to ?? color), b = s.box, vary = o.vary ?? 0.16, round = o.round ?? 0.24, seed = o.seed ?? 0, h = size * 0.86, alpha = o.alpha ?? 1; if (b[2] <= b[0]) return this;
    const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2, rx = (b[2] - b[0]) / 2 || 1, ry = (b[3] - b[1]) / 2 || 1, W = this.w / 2 + size * 2, H = this.h / 2 + size * 2, x0 = Math.max(b[0], this.mx - W), x1 = Math.min(b[2], this.mx + W), y0 = Math.max(b[1], this.my - H), y1 = Math.min(b[3], this.my + H);
    const at = (i: number, j: number): [number, number] => [(i + (j & 1) * 0.5 + (lattice(i + seed * 31, j) - 0.5) * 0.56) * size, (j + (lattice(i + 977 + seed * 31, j) - 0.5) * 0.56) * h];
    const { k, width, height, px } = this, hw = this.w / 2 - this.mx, hh = this.h / 2 - this.my;
    const tri = (p: [number, number], q: [number, number], r: [number, number], n: number): void => {
      const mx = (p[0] + q[0] + r[0]) / 3, my = (p[1] + q[1] + r[1]) / 3; if (s.d(mx, my) > size * 1.3) return;
      const t = Math.max(0, Math.min(1, (my - b[1]) / (b[3] - b[1] || 1))), lit = 1 + (n - 0.5) * vary * 2 - round * (((mx - cx) / rx) * 0.45 + ((my - cy) / ry) * 0.6), col = [0, 1, 2].map((i) => Math.max(0, Math.min(255, (c[i] + (e[i] - c[i]) * t) * lit + (lit > 1 ? (lit - 1) * 26 : 0))));
      const u0 = Math.max(0, Math.floor((Math.min(p[0], q[0], r[0]) + hw) * k)), u1 = Math.min(width - 1, Math.ceil((Math.max(p[0], q[0], r[0]) + hw) * k)), v0 = Math.max(0, Math.floor((Math.min(p[1], q[1], r[1]) + hh) * k)), v1 = Math.min(height - 1, Math.ceil((Math.max(p[1], q[1], r[1]) + hh) * k)), area = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); if (!area) return;
      const deep = s.d(mx, my) < -size * 1.3 && (!o.inside || o.inside.d(mx, my) < -size * 1.3);
      for (let v = v0; v <= v1; v++) for (let u = u0; u <= u1; u++) {
        const x = (u + 0.5) / k - hw, y = (v + 0.5) / k - hh, w0 = ((q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])) / area, w1 = ((r[0] - q[0]) * (y - q[1]) - (r[1] - q[1]) * (x - q[0])) / area; if (w0 < 0 || w1 < 0 || w0 + w1 > 1) continue;
        let m = deep ? 1 : Math.min(1, Math.max(0, 0.5 - s.d(x, y) * k)); if (!deep && o.inside) m *= Math.min(1, Math.max(0, 0.5 - o.inside.d(x, y) * k)); if (m > 0) { m *= alpha; const i = (v * width + u) * 4, g = 1 - m; px[i] = col[0] * m + px[i] * g; px[i + 1] = col[1] * m + px[i + 1] * g; px[i + 2] = col[2] * m + px[i + 2] * g; px[i + 3] = m + px[i + 3] * g; }
      }
    };
    for (let j = Math.floor(y0 / h) - 1; j <= Math.ceil(y1 / h); j++) for (let i = Math.floor(x0 / size) - 2; i <= Math.ceil(x1 / size) + 1; i++) { const a = at(i, j), d = at(i + 1, j), f = at(i, j + 1), g = at(i + 1, j + 1), n = lattice(i * 3 + seed, j * 5 + 11), m = lattice(i * 3 + 1 + seed, j * 5 + 13); if (j & 1) { tri(a, d, g, n); tri(a, g, f, m); } else { tri(a, d, f, n); tri(d, g, f, m); } }
    return this;
  }
  /** A shape in folds with a thin darker rim, so that it stands out from what lies behind. */
  form(s: Shape, color: string, size = 18, o: { vary?: number; round?: number; to?: string; seed?: number; inside?: Shape; rim?: number } = {}): this { const w = o.rim ?? 1.6; if (w) this.fill(grow(s, w), mix(color, '#1c3324', 0.62), 0.9, o.inside ? grow(o.inside, w) : undefined); return this.fold(s, color, size, o); }
  stroke(pts: [number, number][], w: number, color: string, w2 = w, alpha = 1): this { return this.fill(line(pts, w, w2), color, alpha); }
  /** Light: strongest in the middle, nothing at the rim. */
  glow(x0: number, y0: number, r: number, color: string, alpha = 1, power = 2): this { const c = rgb(color); return this.fill(circle(x0, y0, r), (x, y) => [c[0], c[1], c[2], alpha * Math.max(0, 1 - Math.hypot(x - x0, y - y0) / r) ** power]); }
  /** Lays another picture of the same fineness on this one, its middle at x, y. */
  stamp(o: Pic, x: number, y: number): this {
    const x0 = Math.round((x - this.mx + this.w / 2) * this.k - o.width / 2), y0 = Math.round((y - this.my + this.h / 2) * this.k - o.height / 2);
    for (let j = 0; j < o.height; j++) for (let i = 0; i < o.width; i++) {
      const u = x0 + i, v = y0 + j, f = (j * o.width + i) * 4, a = o.px[f + 3]; if (a <= 0 || u < 0 || v < 0 || u >= this.width || v >= this.height) continue;
      const t = (v * this.width + u) * 4, q = 1 - a, p = this.px; for (let c = 0; c < 4; c++) p[t + c] = o.px[f + c] + p[t + c] * q;
    }
    return this;
  }
  /** Softens everything painted so far, as far things are when one is small. */
  blur(r: number): this { const n = Math.max(1, Math.round(r * this.k)), { width: w, height: h, px } = this, t = new Float32Array(px.length); for (let pass = 0; pass < 2; pass++) { for (let y = 0; y < h; y++) for (let c = 0; c < 4; c++) { let a = 0; const at = (x: number): number => px[(y * w + Math.max(0, Math.min(w - 1, x))) * 4 + c]; for (let x = -n; x <= n; x++) a += at(x); for (let x = 0; x < w; x++) { t[(y * w + x) * 4 + c] = a / (2 * n + 1); a += at(x + n + 1) - at(x - n); } } for (let x = 0; x < w; x++) for (let c = 0; c < 4; c++) { let a = 0; const at = (y: number): number => t[(Math.max(0, Math.min(h - 1, y)) * w + x) * 4 + c]; for (let y = -n; y <= n; y++) a += at(y); for (let y = 0; y < h; y++) { px[(y * w + x) * 4 + c] = a / (2 * n + 1); a += at(y + n + 1) - at(y - n); } } } return this; }
  /** Ready for paint.write: colours not multiplied by alpha. */
  done(): { width: number; height: number; data: Uint8ClampedArray } {
    const p = this.px, out = new Uint8ClampedArray(p.length);
    for (let i = 0; i < p.length; i += 4) { const a = p[i + 3]; if (a > 0) { out[i] = p[i] / a; out[i + 1] = p[i + 1] / a; out[i + 2] = p[i + 2] / a; out[i + 3] = a * 255; } }
    return { width: this.width, height: this.height, data: out };
  }
}

/** Everything below a line; with `heights` below a line of hills given by points from left to right. */
export function below(y0: number, w: number, bottom: number, heights?: [number, number][]): Shape {
  if (!heights) return { d: (_x, y) => y0 - y, box: [-w / 2 - 20, y0 - 20, w / 2 + 20, bottom] };
  const n = Math.ceil(w) + 44, h = new Float32Array(n); let q = 0;
  for (let i = 0; i < n; i++) { const x = i - n / 2; while (q < heights.length - 2 && heights[q + 1][0] < x) q++; const [a, b] = heights[q], [c, d] = heights[q + 1]; h[i] = b + (d - b) * Math.max(0, Math.min(1, (x - a) / (c - a || 1))); }
  let top = 1e9; for (const v of h) top = Math.min(top, v);
  return { d: (x, y) => (h[Math.max(0, Math.min(n - 1, Math.round(x + n / 2)))] - y) * 0.86, box: [-w / 2 - 20, top - 4, w / 2 + 20, bottom] };
}
