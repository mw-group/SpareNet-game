// A small clay painter: shapes given by their distance function, pressed out of coloured clay with the fingermarks left in, into plain pixels.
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
  /** One fingermark in each square of this size: fine ridges that run round. */
  auto?: number;
  /** How deep the fingers went, 1 is ordinary. */
  press?: number;
  /** The upper edge runs in waves: height, waves per unit, where they begin. */
  wave?: [number, number, number];
  /** Nothing below this line is painted: it is covered later. */
  only?: number;
  /** Colour over the shape instead of one colour. */
  tint?: (x: number, y: number) => RGB;
}

let table: Float32Array | null = null;
/** Unevenness of the clay, measured once: two slopes and a fine grain for each unit of a tile that repeats after 512. */
function grains(): Float32Array {
  if (table) return table;
  const n = 512, t = new Float32Array(n * n * 3), wrap = (x: number, y: number, m: number, seed: number): number => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v), at = (p: number, q: number): number => lattice((p % m) + seed, (q % m) + seed * 3); return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b; };
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = (y * n + x) * 3, u = x / n, v = y / n; t[o] = (wrap(u * 41, v * 41, 41, 7) * 0.62 + wrap(u * 83, v * 83, 83, 19) * 0.38 - 0.5) * 0.24; t[o + 1] = (wrap(u * 41, v * 41, 41, 31) * 0.62 + wrap(u * 83, v * 83, 83, 47) * 0.38 - 0.5) * 0.24; t[o + 2] = (lattice(x + 3, y + 9) - 0.5) * 0.026; }
  table = t;
  return t;
}

export class Pic {
  readonly w: number; readonly h: number; readonly k: number;
  readonly width: number; readonly height: number;
  readonly px: Float32Array;
  constructor(w: number, h: number, k = 2) { this.w = w; this.h = h; this.k = k; this.width = Math.round(w * k); this.height = Math.round(h * k); this.px = new Float32Array(this.width * this.height * 4); }

  /** Walks over a shape in squares of eight pixels: squares outside are left out, squares deep inside are told so, which saves nearly all the measuring. */
  private blocks(s: Shape, more: number, deep: number, fn: (x: number, y: number, i: number, inside: boolean) => void, low = 1e9): void {
    const { k, w, h, width, height } = this, b = s.box, B = 8, reach = (B * 0.71 / k) * 1.35;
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
  /** A piece of clay: rounded at its edge, light from the upper left. */
  clay(whole: Shape, color: string, o: Clay = {}): this {
    const s: Shape = o.wave ? { d: (x, y) => whole.d(x, y + Math.sin(x * o.wave![1] + o.wave![2]) * o.wave![0]), box: [whole.box[0], whole.box[1] - o.wave[0], whole.box[2], whole.box[3] + o.wave[0]] } : whole, auto = o.auto ?? 0, press = (o.press ?? 1) * 0.3;
    const round = o.round ?? 10, shine = o.shine ?? 0.25, grain = o.grain ?? 1, base = rgb(color), e = 0.6;
    if (o.shadow) this.shadow(s, o.shadow * 0.35, o.shadow * 0.7, o.shadow, 0.42, '#2a1420', undefined, o.only);
    const table = grain ? grains() : null;
    this.blocks(s, 1, round, (x, y, i, inside) => {
      if (o.only !== undefined && y > o.only) return;
      let nx = 0, ny = 0, nz = 1, q = 0, a = 1;
      if (!inside) {
        const d = s.d(x, y); a = Math.min(1, Math.max(0, 0.5 - d * this.k));
        if (a <= 0) return;
        q = 1 - Math.min(1, Math.max(0, -d / round));
        if (q > 0) { const gx = s.d(x + e, y) - d, gy = s.d(x, y + e) - d, l = Math.hypot(gx, gy) || 1; nx = (gx / l) * q; ny = (gy / l) * q; nz = Math.sqrt(Math.max(0.02, 1 - q * q)); }
      }
      let fine = 0;
      if (table) { const g = ((((y + 4096) & 511) << 9) | ((x + 4096) & 511)) * 3; nx += table[g] * grain; ny += table[g + 1] * grain; fine = table[g + 2] * grain; }
      if (auto) {
        // The ridges of a thumb: rings around a point, longer than wide, fading at the rim of the mark.
        const ci = Math.floor(x / auto), cj = Math.floor(y / auto), q1 = lattice(ci + 91, cj + 17), q2 = lattice(ci + 5, cj + 63), turn = q1 * 3.1, px = x - (ci + 0.5) * auto, py = y - (cj + 0.5) * auto;
        const u = px * Math.cos(turn) + py * Math.sin(turn), v = (py * Math.cos(turn) - px * Math.sin(turn)) * 0.66, r = Math.hypot(u, v), size = Math.min(24, auto * 0.36) * (0.8 + q2 * 0.4), fade = Math.max(0, 1 - r / size);
        if (fade > 0) { const m = Math.min(1, fade * 1.8) * press, ridge = Math.cos(r * 1.45 + noise(u * 0.12 + ci, v * 0.12) * 4) * m * 0.62, hollow = m * 0.5 * (r / size); nx += (u / (r + 2)) * (ridge - hollow); ny += (v / (r + 2)) * (ridge - hollow); }
      }
      const l = Math.hypot(nx, ny, nz), light = (-0.42 * nx - 0.62 * ny + 0.66 * nz) / l;
      const c = o.tint ? o.tint(x, y) : base, spec = Math.pow(Math.max(0, light), 26) * shine * 120 * (0.3 + q);
      const m = 0.52 + 0.66 * Math.max(0, light) + fine, dark = 1 - m;
      // Shade runs toward a warm purple instead of grey.
      this.put(i, c[0] * m + spec + Math.max(0, dark) * 26, c[1] * m + spec * 0.96 + Math.max(0, dark) * 6, c[2] * m + spec * 0.88 + Math.max(0, dark) * 24, a);
    });
    return this;
  }
  /** Lays another picture of the same fineness on this one, its middle at x, y. */
  stamp(o: Pic, x: number, y: number): this {
    const x0 = Math.round((x + this.w / 2) * this.k - o.width / 2), y0 = Math.round((y + this.h / 2) * this.k - o.height / 2);
    for (let j = 0; j < o.height; j++) for (let i = 0; i < o.width; i++) {
      const u = x0 + i, v = y0 + j, f = (j * o.width + i) * 4, a = o.px[f + 3]; if (a <= 0 || u < 0 || v < 0 || u >= this.width || v >= this.height) continue;
      const t = (v * this.width + u) * 4, q = 1 - a, p = this.px; for (let c = 0; c < 4; c++) p[t + c] = o.px[f + c] + p[t + c] * q;
    }
    return this;
  }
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
