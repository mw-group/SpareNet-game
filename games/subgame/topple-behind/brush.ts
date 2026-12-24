// A small painter: draws soft-edged shapes, washes and strokes into RGBA pixels, for pictures made by program.
// Coordinates of a sheet: its middle is 0, 0, x right, y up, in the game's units; k pixels per unit.

export type RGBA = [number, number, number, number];
/** A colour, or a function that gives the colour at a place (d: distance to the shape's edge, negative inside). */
export type Ink = string | ((x: number, y: number, d: number) => RGBA);
/** A shape: distance to its edge (negative inside) and the box it lies in. */
export interface Form { d: (x: number, y: number) => number; x0: number; y0: number; x1: number; y1: number }
export type P = [number, number];

const known: Record<string, RGBA> = {};
export function rgba(c: string): RGBA {
  let v = known[c];
  if (!v) {
    const n = (i: number): number => parseInt(c.slice(i, i + 2), 16);
    v = known[c] = [n(1), n(3), n(5), c.length > 7 ? n(7) / 255 : 1];
  }
  return v;
}
export const clamp = (v: number, a = 0, b = 1): number => (v < a ? a : v > b ? b : v);
export const smooth = (t: number): number => { const k = clamp(t); return k * k * (3 - 2 * k); };
export function mix(a: string | RGBA, b: string | RGBA, t: number): RGBA {
  const p = typeof a === 'string' ? rgba(a) : a, q = typeof b === 'string' ? rgba(b) : b, k = clamp(t);
  return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, p[2] + (q[2] - p[2]) * k, p[3] + (q[3] - p[3]) * k];
}
export const lum = (c: RGBA, f: number): RGBA => [c[0] * f, c[1] * f, c[2] * f, c[3]];

// ───────── Noise ─────────
export function hash(x: number, y: number, s = 0): number {
  let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(s | 0, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
/** Soft noise between 0 and 1, one hill per unit. */
export function noise(x: number, y: number, s = 0): number {
  const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
  const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = hash(xi, yi, s), b = hash(xi + 1, yi, s), c = hash(xi, yi + 1, s), d = hash(xi + 1, yi + 1, s);
  return a + (b - a) * u + (c - a + (a - b - c + d) * u) * v;
}
export const fbm = (x: number, y: number, s = 0): number => noise(x, y, s) * 0.55 + noise(x * 2.1, y * 2.1, s + 1) * 0.28 + noise(x * 4.3, y * 4.3, s + 2) * 0.17;

// ───────── Shapes ─────────
export const circle = (x: number, y: number, r: number): Form => ({ d: (a, b) => Math.hypot(a - x, b - y) - r, x0: x - r, y0: y - r, x1: x + r, y1: y + r });
export function oval(x: number, y: number, rx: number, ry: number, angle = 0): Form {
  const c = Math.cos(angle * Math.PI / 180), s = Math.sin(angle * Math.PI / 180), m = Math.max(rx, ry);
  return {
    d: (a, b) => {
      const p = (a - x) * c + (b - y) * s, q = (b - y) * c - (a - x) * s;
      const k = Math.hypot(p / rx, q / ry), g = Math.hypot(p / (rx * rx), q / (ry * ry));
      return g < 1e-6 ? -Math.min(rx, ry) : k * (k - 1) / g;
    }, x0: x - m, y0: y - m, x1: x + m, y1: y + m,
  };
}
export function box(x: number, y: number, w: number, h: number, r = 0, angle = 0): Form {
  const c = Math.cos(angle * Math.PI / 180), s = Math.sin(angle * Math.PI / 180);
  const ex = angle ? (Math.abs(w * c) + Math.abs(h * s)) / 2 : w / 2, ey = angle ? (Math.abs(w * s) + Math.abs(h * c)) / 2 : h / 2;
  return {
    d: (a, b) => {
      const p = Math.abs((a - x) * c + (b - y) * s) - w / 2 + r, q = Math.abs((b - y) * c - (a - x) * s) - h / 2 + r;
      return Math.hypot(Math.max(p, 0), Math.max(q, 0)) + Math.min(Math.max(p, q), 0) - r;
    }, x0: x - ex, y0: y - ey, x1: x + ex, y1: y + ey,
  };
}
const bounds = (p: P[], m: number): { x0: number; y0: number; x1: number; y1: number } => {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const [x, y] of p) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
  return { x0: x0 - m, y0: y0 - m, x1: x1 + m, y1: y1 + m };
};
/** A shape with straight sides. `r` rounds the corners outwards. */
export function poly(p: P[], r = 0): Form {
  const n = p.length;
  return {
    d: (x, y) => {
      let d = 1e18, inside = false;
      for (let i = 0, j = n - 1; i < n; j = i++) {
        const ax = p[i][0], ay = p[i][1], ex = p[j][0] - ax, ey = p[j][1] - ay, wx = x - ax, wy = y - ay;
        const t = clamp((wx * ex + wy * ey) / (ex * ex + ey * ey || 1)), bx = wx - ex * t, by = wy - ey * t;
        d = Math.min(d, bx * bx + by * by);
        if ((ay > y) !== (p[j][1] > y) && x < ex * (y - ay) / (p[j][1] - ay) + ax) inside = !inside;
      }
      return (inside ? -Math.sqrt(d) : Math.sqrt(d)) - r;
    }, ...bounds(p, r),
  };
}
const spline = (p: P[], closed: boolean, steps: number): P[] => {
  const n = p.length, o: P[] = [], at = (i: number): P => (closed ? p[(i + n) % n] : p[clamp(i, 0, n - 1)]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2);
    for (let s = 0; s < steps; s++) {
      const t = s / steps, u = t * t, v = u * t;
      const f = (k: 0 | 1): number => 0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * v);
      o.push([f(0), f(1)]);
    }
  }
  if (!closed) o.push(p[n - 1]);
  return o;
};
/** A closed shape through the points, all corners soft. */
export const blob = (p: P[], steps = 6): Form => poly(spline(p, true, steps));
/** A stroke through the points; `w` is its width, or the width at each point. */
export function line(p: P[], w: number | number[], steps = 6): Form {
  const q = p.length > 2 ? spline(p, false, steps) : p, n = q.length;
  const wide = (i: number): number => {
    if (typeof w === 'number') return w / 2;
    const t = i / (n - 1) * (w.length - 1), k = Math.min(w.length - 2, Math.floor(t));
    return (w[k] + (w[k + 1] - w[k]) * (t - k)) / 2;
  };
  const r = q.map((_, i) => wide(i));
  return {
    d: (x, y) => {
      let d = 1e9;
      for (let i = 0; i < n - 1; i++) {
        const ax = q[i][0], ay = q[i][1], ex = q[i + 1][0] - ax, ey = q[i + 1][1] - ay;
        const t = clamp(((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1));
        d = Math.min(d, Math.hypot(x - ax - ex * t, y - ay - ey * t) - r[i] - (r[i + 1] - r[i]) * t);
      }
      return d;
    }, ...bounds(q, Math.max(...r)),
  };
}
export const join = (...f: Form[]): Form => ({
  d: (x, y) => { let d = 1e9; for (const a of f) d = Math.min(d, a.d(x, y)); return d; },
  x0: Math.min(...f.map((a) => a.x0)), y0: Math.min(...f.map((a) => a.y0)), x1: Math.max(...f.map((a) => a.x1)), y1: Math.max(...f.map((a) => a.y1)),
});
export const minus = (a: Form, b: Form): Form => ({ ...a, d: (x, y) => Math.max(a.d(x, y), -b.d(x, y)) });
export const both = (a: Form, b: Form): Form => ({ ...a, d: (x, y) => Math.max(a.d(x, y), b.d(x, y)) });
export const grow = (a: Form, r: number): Form => ({ d: (x, y) => a.d(x, y) - r, x0: a.x0 - r, y0: a.y0 - r, x1: a.x1 + r, y1: a.y1 + r });
export const move = (a: Form, dx: number, dy: number): Form => ({ d: (x, y) => a.d(x - dx, y - dy), x0: a.x0 + dx, y0: a.y0 + dy, x1: a.x1 + dx, y1: a.y1 + dy });
/** The same shape with a hand-drawn, slightly uneven edge. */
export const rough = (a: Form, by: number, size = 14, seed = 0): Form => ({
  d: (x, y) => a.d(x, y) + (noise(x / size, y / size, seed) - 0.5) * 2 * by, x0: a.x0 - by, y0: a.y0 - by, x1: a.x1 + by, y1: a.y1 + by,
});
export const all = (w: number, h: number): Form => ({ d: () => -999, x0: -w / 2, y0: -h / 2, x1: w / 2, y1: h / 2 });

// ───────── Colours over a surface ─────────
/** From the colour at height y1 (top) to the colour at height y0 (bottom). */
export const fade = (top: string, bottom: string, y1: number, y0: number): Ink => (_, y) => mix(top, bottom, (y1 - y) / (y1 - y0));
export const glow = (x: number, y: number, r: number, inner: string, outer: string): Ink => (a, b) => mix(inner, outer, Math.hypot(a - x, b - y) / r);
/** Watercolour: clouds in the colour and a darker rim where the paint dried. */
export function wash(c: string, o: { edge?: number; rim?: number; blotch?: number; size?: number; to?: string; seed?: number; y1?: number; y0?: number } = {}): Ink {
  const { edge = 0.22, rim = 5, blotch = 0.16, size = 40, to, seed = 0, y1 = 0, y0 = 0 } = o, base = rgba(c);
  return (x, y, d) => {
    const n = fbm(x / size, y / size, seed) - 0.5;
    const col = to ? mix(base, to, y1 === y0 ? 0.5 + n * 2.4 : (y1 - y) / (y1 - y0) + n * 0.5) : base;
    return lum(col, 1 + n * 2 * blotch - (d > -rim ? edge * smooth(1 + d / rim) : 0));
  };
}

export interface PutOptions {
  /** Width of the soft edge in units; 0 is a clean edge. */
  soft?: number;
  alpha?: number;
  /** over: on top. atop: only where something is painted already. under: only where nothing is yet. erase: takes away. add: light. */
  mode?: 'over' | 'atop' | 'under' | 'erase' | 'add' | 'multiply';
  /** Paint only inside this other shape. */
  within?: Form;
}

export class Sheet {
  readonly cols: number; readonly rows: number;
  readonly data: Uint8ClampedArray | Uint8Array;
  private ox = 0; private oy = 0; private zoom = 1; private cos = 1; private sin = 0; private flip = 1;
  private kept: number[][] = [];
  constructor(readonly w: number, readonly h: number, readonly k = 2, data?: Uint8Array) {
    this.cols = Math.round(w * k); this.rows = Math.round(h * k);
    this.data = data ?? new Uint8ClampedArray(this.cols * this.rows * 4);
  }
  clear(): void { this.data.fill(0); }
  /** Everything drawn until `pop` is moved, turned (degrees) and scaled; `flip` -1 mirrors it. */
  push(x: number, y: number, zoom = 1, angle = 0, flip = 1): this {
    this.kept.push([this.ox, this.oy, this.zoom, this.cos, this.sin, this.flip]);
    const [px, py] = this.out(x, y), a = Math.atan2(this.sin, this.cos) + angle * this.flip * Math.PI / 180;
    this.ox = px; this.oy = py; this.zoom *= zoom; this.cos = Math.cos(a); this.sin = Math.sin(a); this.flip *= flip;
    return this;
  }
  pop(): this { [this.ox, this.oy, this.zoom, this.cos, this.sin, this.flip] = this.kept.pop()!; return this; }
  private out(x: number, y: number): P {
    const a = x * this.zoom * this.flip, b = y * this.zoom;
    return [this.ox + a * this.cos - b * this.sin, this.oy + a * this.sin + b * this.cos];
  }
  put(f: Form, ink: Ink, o: PutOptions = {}): this {
    const { soft = 0, alpha = 1, mode = 'over', within } = o;
    const { k, cols, rows, data, zoom, ox, oy, cos, sin, flip } = this;
    const m = soft + 1 / k / zoom;
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const [a, b] of [[f.x0 - m, f.y0 - m], [f.x1 + m, f.y0 - m], [f.x0 - m, f.y1 + m], [f.x1 + m, f.y1 + m]]) {
      const [p, q] = this.out(a, b);
      x0 = Math.min(x0, p); x1 = Math.max(x1, p); y0 = Math.min(y0, q); y1 = Math.max(y1, q);
    }
    const c0 = Math.max(0, Math.floor((x0 + this.w / 2) * k)), c1 = Math.min(cols - 1, Math.ceil((x1 + this.w / 2) * k));
    const r0 = Math.max(0, Math.floor((this.h / 2 - y1) * k)), r1 = Math.min(rows - 1, Math.ceil((this.h / 2 - y0) * k));
    const flat = typeof ink === 'string' ? rgba(ink) : null, scale = k * zoom;
    for (let r = r0; r <= r1; r++) {
      const wy = this.h / 2 - (r + 0.5) / k - oy;
      for (let c = c0; c <= c1; c++) {
        const wx = (c + 0.5) / k - this.w / 2 - ox;
        const x = (wx * cos + wy * sin) / zoom * flip, y = (wy * cos - wx * sin) / zoom;
        const d = f.d(x, y);
        let a = soft > 0 ? smooth(0.5 - d / (2 * soft)) : clamp(0.5 - d * scale);
        if (a <= 0) continue;
        if (within) { a *= clamp(0.5 - within.d(x, y) * scale); if (a <= 0) continue; }
        const q = flat ?? (ink as (x: number, y: number, d: number) => RGBA)(x, y, d), i = (r * cols + c) * 4, was = data[i + 3] / 255;
        a *= alpha * q[3];
        if (mode === 'erase') { data[i + 3] = was * (1 - a) * 255; continue; }
        if (mode === 'atop' || mode === 'add' || mode === 'multiply') {
          if (was <= 0) continue;
          for (let j = 0; j < 3; j++) {
            const v = data[i + j], t = mode === 'add' ? Math.min(255, v + q[j]) : mode === 'multiply' ? v * q[j] / 255 : clamp(q[j], 0, 255);
            data[i + j] = v + (t - v) * a;
          }
          continue;
        }
        const n = a + was * (1 - a);
        if (n <= 0) continue;
        for (let j = 0; j < 3; j++) {
          const v = clamp(q[j], 0, 255);
          data[i + j] = mode === 'under' ? (data[i + j] * was + v * a * (1 - was)) / n : (v * a + data[i + j] * was * (1 - a)) / n;
        }
        data[i + 3] = n * 255;
      }
    }
    return this;
  }
  /** A shape with an outline of width `w` in the colour `edge`, and the fill inside. */
  inked(f: Form, fill: Ink, edge: string, w: number): this { return this.put(grow(f, w / 2), edge).put(grow(f, -w / 2), fill); }
  /** The paper's grain: every painted pixel a little lighter or darker. */
  grain(by = 0.06, size = 1.3, seed = 7): this {
    const { data, cols, rows, k } = this;
    for (let r = 0, i = 0; r < rows; r++) for (let c = 0; c < cols; c++, i += 4) {
      if (!data[i + 3]) continue;
      const f = 1 + (noise(c / k / size, r / k / size, seed) + hash(c, r, seed) * 0.5 - 0.75) * 2 * by;
      for (let j = 0; j < 3; j++) data[i + j] = Math.min(255, data[i + j] * f);
    }
    return this;
  }
}
