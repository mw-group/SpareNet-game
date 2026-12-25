// A small painter in software: shapes become masks, masks are laid on a sheet as ink, watercolour or shaded paint.
// Units are the game's units with the origin in the middle of the sheet and y up, as everywhere in the game;
// `scale` says how many pixels one unit gets.
import type { PixelData } from '../../../engine/api/paint';

export type Pt = readonly [number, number];
export type Rgb = [number, number, number];
/** A colour for every point: one colour, a run from one to another, or a function of the place. */
export type Ink = string | { from: string; to: string; a: Pt; b: Pt } | { from: string; to: string; mid: Pt; r: number } | ((x: number, y: number) => [number, number, number, number]);

const hex = (s: string): [number, number, number, number] => {
  const n = parseInt(s.slice(1, 7), 16);
  return [n >> 16, (n >> 8) & 255, n & 255, s.length > 7 ? parseInt(s.slice(7, 9), 16) / 255 : 1];
};
export function mix(a: string, b: string, t: number): string {
  const p = hex(a), q = hex(b);
  return '#' + [0, 1, 2].map((i) => Math.round(p[i] + (q[i] - p[i]) * t).toString(16).padStart(2, '0')).join('');
}

/** The same numbers every time for the same seed. */
export function dice(seed: number): () => number {
  let s = (seed * 2654435761) >>> 0;
  return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const TABLE = (() => { const r = dice(77), t = new Float32Array(65536); for (let i = 0; i < t.length; i++) t[i] = r(); return t; })();
/** Soft noise between 0 and 1; `size` is the width of its spots. */
export function noise(x: number, y: number, size: number, seed = 0): number {
  x = x / size + 1000 + seed * 17.3; y = y / size + 1000 + seed * 9.1;
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  const at = (p: number, q: number): number => TABLE[(p & 255) | ((q & 255) << 8)];
  const top = at(i, j) + (at(i + 1, j) - at(i, j)) * a, low = at(i, j + 1) + (at(i + 1, j + 1) - at(i, j + 1)) * a;
  return top + (low - top) * b;
}
export const cloud = (x: number, y: number, size: number, seed = 0): number => noise(x, y, size, seed) * 0.55 + noise(x, y, size * 0.45, seed + 3) * 0.3 + noise(x, y, size * 0.2, seed + 7) * 0.15;

/** Closed outlines. */
export function oval(x: number, y: number, rx: number, ry = rx, turn = 0): Pt[] {
  const n = Math.max(16, Math.min(72, Math.round((rx + ry) * 0.9))), c = Math.cos(turn), s = Math.sin(turn);
  return Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2, u = Math.cos(a) * rx, v = Math.sin(a) * ry; return [x + u * c - v * s, y + u * s + v * c] as Pt; });
}
export function box(x: number, y: number, w: number, h: number, r = 0): Pt[] {
  const out: Pt[] = []; r = Math.min(r, w / 2, h / 2);
  if (!r) return [[x - w / 2, y - h / 2], [x + w / 2, y - h / 2], [x + w / 2, y + h / 2], [x - w / 2, y + h / 2]];
  for (let k = 0; k < 4; k++) { const cx = x + (k === 0 || k === 3 ? 1 : -1) * (w / 2 - r), cy = y + (k < 2 ? 1 : -1) * (h / 2 - r); for (let i = 0; i <= 8; i++) { const a = ((k + i / 8) * Math.PI) / 2; out.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } }
  return out;
}
/** A soft line through the points; `closed` runs back to the first. */
export function curve(p: readonly Pt[], closed = false, steps = 9): Pt[] {
  const out: Pt[] = [], n = p.length, at = (i: number): Pt => (closed ? p[(i + n) % n] : p[Math.max(0, Math.min(n - 1, i))]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2);
    for (let k = 0; k < steps; k++) { const t = k / steps, u = t * t, v = u * t; out.push([0, 1].map((j) => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * v)) as unknown as Pt); }
  }
  if (!closed) out.push(p[n - 1]);
  return out;
}
export const blob = (p: readonly Pt[]): Pt[] => curve(p, true);
export const move = (p: readonly Pt[], dx: number, dy: number, k = 1, turn = 0): Pt[] => { const c = Math.cos(turn) * k, s = Math.sin(turn) * k; return p.map(([x, y]) => [dx + x * c - y * s, dy + x * s + y * c] as Pt); };
/** An outline that a hand drew: every point a little off. */
export function shaky(p: readonly Pt[], by: number, seed = 1): Pt[] { return p.map(([x, y]) => [x + (noise(x, y, 14, seed) - 0.5) * 2 * by, y + (noise(x, y, 14, seed + 5) - 0.5) * 2 * by] as Pt); }

/** Where something is, 0 to 1 for each pixel, inside a window of the sheet. */
export interface Mask { x: number; y: number; w: number; h: number; a: Float32Array }

export class Brush {
  readonly W: number; readonly H: number;
  /** Red, green, blue multiplied by alpha, and alpha. */
  private d: Float32Array;
  constructor(readonly w: number, readonly h: number, readonly scale = 2) {
    this.W = Math.round(w * scale); this.H = Math.round(h * scale); this.d = new Float32Array(this.W * this.H * 4);
  }
  private px(x: number): number { return (x + this.w / 2) * this.scale; }
  private py(y: number): number { return (this.h / 2 - y) * this.scale; }
  private window(x0: number, y0: number, x1: number, y1: number): Mask {
    const x = Math.max(0, Math.floor(x0)), y = Math.max(0, Math.floor(y0)), w = Math.max(0, Math.min(this.W, Math.ceil(x1)) - x), h = Math.max(0, Math.min(this.H, Math.ceil(y1)) - y);
    return { x, y, w, h, a: new Float32Array(w * h) };
  }
  /** The whole sheet. */
  all(): Mask { const m = this.window(0, 0, this.W, this.H); m.a.fill(1); return m; }
  /** The inside of one or more outlines; an outline inside another cuts a hole. */
  shape(...outlines: (readonly Pt[])[]): Mask {
    const ps = outlines.map((o) => o.map(([x, y]) => [this.px(x), this.py(y)] as Pt)), flat = ps.flat();
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const [x, y] of flat) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const m = this.window(x0 - 1, y0 - 1, x1 + 1, y1 + 1), S = 5;
    if (!m.w || !m.h) return m;
    const edges: [number, number, number, number][] = [];
    for (const p of ps) for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; if (a[1] !== b[1]) edges.push(a[1] < b[1] ? [a[1], b[1], a[0], (b[0] - a[0]) / (b[1] - a[1])] : [b[1], a[1], b[0], (a[0] - b[0]) / (a[1] - b[1])]); }
    edges.sort((a, b) => a[0] - b[0]);
    const live: typeof edges = []; let next = 0;
    for (let r = 0; r < m.h * S; r++) {
      const y = m.y + (r + 0.5) / S, row = ((r / S) | 0) * m.w;
      while (next < edges.length && edges[next][0] <= y) live.push(edges[next++]);
      for (let i = live.length - 1; i >= 0; i--) if (live[i][1] <= y) live.splice(i, 1);
      const cut = live.map((e) => e[2] + (y - e[0]) * e[3] - m.x).sort((a, b) => a - b);
      for (let i = 0; i + 1 < cut.length; i += 2) {
        const a = Math.max(0, cut[i]), b = Math.min(m.w, cut[i + 1]);
        if (b <= a) continue;
        const i0 = a | 0, i1 = Math.min(m.w - 1, b | 0);
        if (i0 === i1) m.a[row + i0] += (b - a) / S;
        else { m.a[row + i0] += (i0 + 1 - a) / S; for (let k = i0 + 1; k < i1; k++) m.a[row + k] += 1 / S; m.a[row + i1] += (b - i1) / S; }
      }
    }
    for (let i = 0; i < m.a.length; i++) if (m.a[i] > 1) m.a[i] = 1;
    return m;
  }
  /** A stroke along the points; `width` may change from 0 (start) to 1 (end). */
  line(p: readonly Pt[], width: number | ((t: number) => number)): Mask {
    const f = typeof width === 'number' ? (): number => width : width, q = p.map(([x, y]) => [this.px(x), this.py(y)] as Pt), n = Math.max(1, q.length - 1);
    let most = 0, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    const rs = q.map((_, i) => { const r = (f(i / n) * this.scale) / 2; most = Math.max(most, r); return r; });
    for (const [x, y] of q) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const m = this.window(x0 - most - 1, y0 - most - 1, x1 + most + 1, y1 + most + 1);
    for (let i = 0; i < Math.max(1, q.length - 1); i++) {
      const a = q[i], b = q[Math.min(q.length - 1, i + 1)], ra = rs[i], rb = rs[Math.min(q.length - 1, i + 1)], big = Math.max(ra, rb) + 1, dx = b[0] - a[0], dy = b[1] - a[1], len = dx * dx + dy * dy || 1e-9;
      const u0 = Math.max(m.x, Math.floor(Math.min(a[0], b[0]) - big)), u1 = Math.min(m.x + m.w, Math.ceil(Math.max(a[0], b[0]) + big)), v0 = Math.max(m.y, Math.floor(Math.min(a[1], b[1]) - big)), v1 = Math.min(m.y + m.h, Math.ceil(Math.max(a[1], b[1]) + big));
      for (let y = v0; y < v1; y++) for (let x = u0; x < u1; x++) {
        const ex = x + 0.5 - a[0], ey = y + 0.5 - a[1], t = Math.max(0, Math.min(1, (ex * dx + ey * dy) / len)), d = Math.hypot(ex - dx * t, ey - dy * t), c = Math.min(1, ra + (rb - ra) * t + 0.5 - d), k = (y - m.y) * m.w + x - m.x;
        if (c > m.a[k]) m.a[k] = c;
      }
    }
    return m;
  }
  /** a without b. */
  cut(a: Mask, b: Mask): Mask { return this.both(a, b, (p, q) => p * (1 - q)); }
  /** Only where both are. */
  meet(a: Mask, b: Mask): Mask { return this.both(a, b, (p, q) => p * q); }
  private both(a: Mask, b: Mask, f: (p: number, q: number) => number): Mask {
    const out = { ...a, a: new Float32Array(a.a.length) };
    for (let y = 0; y < a.h; y++) for (let x = 0; x < a.w; x++) { const u = x + a.x - b.x, v = y + a.y - b.y, k = y * a.w + x; out.a[k] = f(a.a[k], u >= 0 && v >= 0 && u < b.w && v < b.h ? b.a[v * b.w + u] : 0); }
    return out;
  }
  /** The mask gone soft, moved by (dx, dy): a shadow, a glow. */
  soft(m: Mask, r: number, dx = 0, dy = 0): Mask {
    const p = Math.max(1, Math.round(r * this.scale * 0.6)), pad = p * 3, ox = Math.round(dx * this.scale), oy = Math.round(-dy * this.scale), out = this.window(m.x - pad + ox, m.y - pad + oy, m.x + m.w + pad + ox, m.y + m.h + pad + oy), { w, h } = out;
    for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) { const u = x + m.x + ox - out.x, v = y + m.y + oy - out.y; if (u >= 0 && v >= 0 && u < w && v < h) out.a[v * w + u] = m.a[y * m.w + x]; }
    let a: Float32Array = out.a, b: Float32Array = new Float32Array(a.length);
    const run = (n: number, k: number, step: number, line: number): void => {
      for (let j = 0; j < k; j++) { let s = 0; const at = j * line; for (let i = -p; i < n; i++) { if (i + p < n) s += a[at + (i + p) * step]; if (i - p - 1 >= 0) s -= a[at + (i - p - 1) * step]; if (i >= 0) b[at + i * step] = s / (2 * p + 1); } }
      [a, b] = [b, a];
    };
    for (let k = 0; k < 3; k++) { run(w, h, 1, w); run(h, w, w, 1); }
    out.a = a;
    return out;
  }
  private ink(c: Ink): (x: number, y: number) => [number, number, number, number] {
    if (typeof c === 'function') return c;
    if (typeof c === 'string') { const v = hex(c); return () => v; }
    const p = hex(c.from), q = hex(c.to), o: [number, number, number, number] = [0, 0, 0, 0], g = (t: number): typeof o => { t = t < 0 ? 0 : t > 1 ? 1 : t; for (let i = 0; i < 4; i++) o[i] = p[i] + (q[i] - p[i]) * t; return o; };
    if ('mid' in c) return (x, y) => g(Math.hypot(x - c.mid[0], y - c.mid[1]) / c.r);
    const dx = c.b[0] - c.a[0], dy = c.b[1] - c.a[1], l = dx * dx + dy * dy;
    return (x, y) => g(((x - c.a[0]) * dx + (y - c.a[1]) * dy) / l);
  }
  /** Lays colour where the mask is. `grain` eats small spots out of it (pencil on paper), `multiply` darkens what is there. */
  lay(m: Mask, color: Ink, alpha = 1, o: { grain?: number; multiply?: boolean; within?: boolean } = {}): this {
    const f = this.ink(color), { d, W, scale } = this;
    for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) {
      const c = m.a[y * m.w + x];
      if (c <= 0.002) continue;
      const X = x + m.x, Y = y + m.y, k = (Y * W + X) * 4, p = f((X + 0.5) / scale - this.w / 2, this.h / 2 - (Y + 0.5) / scale);
      let a = c * p[3] * alpha;
      if (o.grain) a *= 1 - o.grain * TABLE[((X * 7 + Y * 131) ^ (Y * 57)) & 65535];
      if (o.within) a *= d[k + 3];
      if (o.multiply && d[k + 3] > 0) { const z = d[k + 3]; for (let i = 0; i < 3; i++) d[k + i] *= 1 - a + (a * p[i]) / 255; d[k + 3] = z; continue; }
      for (let i = 0; i < 3; i++) d[k + i] = p[i] * a + d[k + i] * (1 - a);
      d[k + 3] = a + d[k + 3] * (1 - a);
    }
    return this;
  }
  /** Takes away what is there. */
  erase(m: Mask, alpha = 1): this { for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) { const k = ((y + m.y) * this.W + x + m.x) * 4, c = 1 - m.a[y * m.w + x] * alpha; for (let i = 0; i < 4; i++) this.d[k + i] *= c; } return this; }
  /** Watercolour: darker at the rim, uneven inside. */
  wash(m: Mask, color: Ink, alpha = 0.8, o: { rim?: number; spots?: number; seed?: number; multiply?: boolean } = {}): this {
    const inner = this.soft(m, o.rim ?? 5), s = o.seed ?? 1, spots = o.spots ?? 0.35, out = { ...m, a: new Float32Array(m.a.length) }, k = 1 / this.scale;
    for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) {
      const c = m.a[y * m.w + x];
      if (!c) continue;
      const i = inner.a[(y + m.y - inner.y) * inner.w + x + m.x - inner.x] || 0;
      out.a[y * m.w + x] = c * Math.min(1, (0.62 + (1 - i) * 0.75) * (1 - spots + spots * 1.6 * cloud((x + m.x) * k, (y + m.y) * k, 46, s)));
    }
    return this.lay(out, color, alpha, { multiply: o.multiply });
  }
  /** A pencil line: changing pressure, paper showing through. */
  pencil(p: readonly Pt[], width: number, color: string, alpha = 0.9, seed = 1): this {
    const q = shaky(p, width * 0.35, seed);
    return this.lay(this.line(q, (t) => width * (0.6 + 0.55 * noise(t * 90, seed * 13, 9))), color, alpha, { grain: 0.55 });
  }
  /** Another sheet of the same grain pasted here, its middle at (x, y); `face` -1 mirrors it. */
  stick(o: Brush, x: number, y: number, face = 1, k = this.scale / o.scale): this {
    const w = Math.round(o.W * k), h = Math.round(o.H * k), x0 = Math.round(this.px(x) - w / 2), y0 = Math.round(this.py(y) - h / 2), { d, W, H } = this;
    for (let v = 0; v < h; v++) for (let u = 0; u < w; u++) { const X = x0 + u, Y = y0 + v; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; const q = (Math.min(o.H - 1, Math.floor(v / k)) * o.W + Math.min(o.W - 1, Math.floor((face < 0 ? w - 1 - u : u) / k))) * 4, a = o.d[q + 3]; if (a <= 0) continue; const p = (Y * W + X) * 4; for (let i = 0; i < 4; i++) d[p + i] = o.d[q + i] + d[p + i] * (1 - a); }
    return this;
  }
  /** Runs over all pixels: (x, y, [r, g, b, a]) and changes them in place, colours not multiplied by alpha. */
  each(f: (x: number, y: number, c: number[]) => void): this {
    const c = [0, 0, 0, 0], { d, W, H, scale } = this;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const k = (y * W + x) * 4, a = d[k + 3]; for (let i = 0; i < 3; i++) c[i] = a ? d[k + i] / a : 0; c[3] = a; f(x / scale - this.w / 2, this.h / 2 - y / scale, c); for (let i = 0; i < 3; i++) d[k + i] = c[i] * c[3]; d[k + 3] = c[3]; }
    return this;
  }
  /** The finished picture. `solid` closes the paper under a wash, so that nothing shines through; soft shadows stay soft. */
  done(solid = false): PixelData {
    const { d, W, H } = this, data = new Uint8ClampedArray(W * H * 4);
    for (let k = 0; k < d.length; k += 4) {
      const a = d[k + 3];
      if (a > 0) { const s = solid ? Math.max(0, Math.min(1, (a - 0.4) / 0.22)) : 0; data[k] = d[k] / a; data[k + 1] = d[k + 1] / a; data[k + 2] = d[k + 2] / a; data[k + 3] = (a + (1 - a) * s * s * (3 - 2 * s)) * 255; continue; }
      // An empty pixel takes the colour of its neighbour, or a dark seam appears when the picture is scaled.
      const x = (k >> 2) % W, y = (k >> 2) / W | 0;
      for (const n of [x > 0 ? k - 4 : -1, x < W - 1 ? k + 4 : -1, y > 0 ? k - 4 * W : -1, y < H - 1 ? k + 4 * W : -1]) if (n >= 0 && d[n + 3] > 0) { data[k] = d[n] / d[n + 3]; data[k + 1] = d[n + 1] / d[n + 3]; data[k + 2] = d[n + 2] / d[n + 3]; break; }
    }
    return { width: this.W, height: this.H, data };
  }
}
