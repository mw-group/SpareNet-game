// A scratchboard in software: dark ink on a board, out of which lines are scratched with a needle.
// Units are the game's, the origin is the middle of the sheet, y up; `k` pixels to a unit.
import type { PixelData } from '../../../engine/api/paint';

export type Pt = readonly [number, number];
type RGB = [number, number, number];
const seen = new Map<string, RGB>();
export const rgb = (c: string): RGB => { let v = seen.get(c); if (!v) seen.set(c, (v = [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)) as RGB)); return v; };
export const tone = (c: string, k: number): string => '#' + rgb(c).map((v) => Math.round(k > 0 ? v + (255 - v) * k : v * (1 + k)).toString(16).padStart(2, '0')).join('');
export const luck = (a: number, b = 0, c = 0): number => { let h = Math.imul(a + 17, 374761393) ^ Math.imul(b + 5, 668265263) ^ Math.imul(c + 3, 2147483647); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

export const oval = (x: number, y: number, a: number, b = a, turn = 0): Pt[] => Array.from({ length: 40 }, (_, i) => { const q = (i / 40) * 6.2832, u = Math.cos(q) * a, v = Math.sin(q) * b; return [x + u * Math.cos(turn) - v * Math.sin(turn), y + u * Math.sin(turn) + v * Math.cos(turn)] as Pt; });
export function box(x: number, y: number, w: number, h: number, r = 0, turn = 0): Pt[] { r = Math.min(r, w / 2, h / 2); const o: Pt[] = []; for (const [sx, sy, a0] of [[1, 1, 0], [-1, 1, 1], [-1, -1, 2], [1, -1, 3]]) for (let i = 0; i <= (r ? 6 : 0); i++) { const a = (a0 + i / 6) * 1.5708, u = sx * (w / 2 - r) + Math.cos(a) * r, v = sy * (h / 2 - r) + Math.sin(a) * r; o.push([x + u * Math.cos(turn) - v * Math.sin(turn), y + u * Math.sin(turn) + v * Math.cos(turn)]); } return o; }
/** A round closed outline through the points. */
export function blob(p: Pt[]): Pt[] { const o: Pt[] = [], n = p.length; for (let i = 0; i < n; i++) { const [a, b, c, d] = [p[(i + n - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]]; for (let q = 0; q < 8; q++) { const t = q / 8, f = (j: 0 | 1): number => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t); o.push([f(0), f(1)]); } } return o; }
/** A strip along points, w wide, with round ends. */
export function strip(p: Pt[], w: number, w1 = w): Pt[][] { const o: Pt[][] = []; p.forEach(([x, y], i) => { const r = (w + ((w1 - w) * i) / Math.max(1, p.length - 1)) / 2; o.push(oval(x, y, r)); if (i) { const [a, b] = p[i - 1], r0 = (w + ((w1 - w) * (i - 1)) / Math.max(1, p.length - 1)) / 2, l = Math.hypot(x - a, y - b) || 1, u = -(y - b) / l, v = (x - a) / l; o.push([[a + u * r0, b + v * r0], [x + u * r, y + v * r], [x - u * r, y - v * r], [a - u * r0, b - v * r0]]); } }); return o; }
export const star = (x: number, y: number, r: number, n = 5, inner = 0.45, turn = 0): Pt[] => Array.from({ length: n * 2 }, (_, i) => { const a = turn + 1.5708 + (i * 3.14159) / n, q = i % 2 ? r * inner : r; return [x + Math.cos(a) * q, y + Math.sin(a) * q] as Pt; });
export const arc = (x: number, y: number, r: number, a: number, b: number, n = 14): Pt[] => Array.from({ length: n + 1 }, (_, i) => { const q = a + ((b - a) * i) / n; return [x + Math.cos(q) * r, y + Math.sin(q) * r] as Pt; });

export type Ink = string | ((x: number, y: number) => string);
interface Mask { x0: number; y0: number; w: number; h: number; m: Float32Array }
export class Sheet {
  readonly W: number; readonly H: number; private d: Float32Array;
  constructor(readonly w: number, readonly h: number, readonly k = 1.5) { this.W = Math.round(w * k); this.H = Math.round(h * k); this.d = new Float32Array(this.W * this.H * 4); }
  fill(c: Ink): this { for (let y = 0; y < this.H; y++) for (let x = 0; x < this.W; x++) { const [r, g, b] = rgb(typeof c === 'string' ? c : c((x + 0.5) / this.k - this.w / 2, this.h / 2 - (y + 0.5) / this.k)), n = 1 + (luck(x >> 1, y) - 0.5) * 0.035, i = (y * this.W + x) * 4; this.d[i] = r * n; this.d[i + 1] = g * n; this.d[i + 2] = b * n; this.d[i + 3] = 1; } return this; }
  private mask(shapes: Pt[][], pad: number): Mask {
    let a = 1e9, b = 1e9, c = -1e9, d = -1e9; const P = shapes.map((s) => s.map(([x, y]) => { const u = (x + this.w / 2) * this.k, v = (this.h / 2 - y) * this.k; a = Math.min(a, u); b = Math.min(b, v); c = Math.max(c, u); d = Math.max(d, v); return [u, v] as Pt; })); const x0 = Math.max(0, Math.floor(a) - pad), y0 = Math.max(0, Math.floor(b) - pad), w = Math.max(1, Math.min(this.W, Math.ceil(c) + pad) - x0), h = Math.max(1, Math.min(this.H, Math.ceil(d) + pad) - y0), m = new Float32Array(w * h), row = new Float32Array(w);
    for (const s of P) for (let y = 0; y < h; y++) { row.fill(0); let any = false; for (let q = 0; q < 4; q++) { const Y = y0 + y + (q + 0.5) / 4, xs: number[] = []; for (let i = 0; i < s.length; i++) { const [u, v] = s[i], [p, r] = s[(i + 1) % s.length]; if (v <= Y !== r <= Y) xs.push(u + ((Y - v) / (r - v)) * (p - u)); } xs.sort((e, f) => e - f); for (let i = 0; i + 1 < xs.length; i += 2) { const l = Math.max(0, xs[i] - x0), r = Math.min(w, xs[i + 1] - x0); if (r <= l) continue; any = true; for (let x = Math.floor(l); x < Math.ceil(r); x++) row[x] += (Math.min(r, x + 1) - Math.max(l, x)) / 4; } } if (any) for (let x = 0; x < w; x++) if (row[x] > m[y * w + x]) m[y * w + x] = Math.min(1, row[x]); }
    return { x0, y0, w, h, m };
  }
  private blur(m: Mask, r: number, times = 2): Float32Array { let s: Float32Array = m.m, t: Float32Array = new Float32Array(s.length); const { w, h } = m; r = Math.max(1, Math.round(r)); for (let q = 0; q < times; q++) for (const [n, o, a, b] of [[h, w, w, 1], [w, h, 1, w]] as const) { for (let j = 0; j < n; j++) { let sum = 0; const at = j * a; for (let i = -r; i <= r; i++) sum += i >= 0 && i < o ? s[at + i * b] : 0; for (let i = 0; i < o; i++) { t[at + i * b] = sum / (2 * r + 1); const e = i + r + 1, f = i - r; sum += (e < o ? s[at + e * b] : 0) - (f >= 0 ? s[at + f * b] : 0); } } [s, t] = [t, s === m.m ? new Float32Array(s.length) : s]; } return s; }
  private put(i: number, r: number, g: number, b: number, a: number): void { const d = this.d, q = 1 - a; d[i] = r * a + d[i] * q; d[i + 1] = g * a + d[i + 1] * q; d[i + 2] = b * a + d[i + 2] * q; d[i + 3] = a + d[i + 3] * q; }
  /** Lays ink over a shape, or over several outlines that count as one; `shadow` darkens the ground below it. */
  ink(shape: Pt[] | Pt[][], c: Ink, shadow = 0, alpha = 1): this {
    const shapes = (typeof shape[0][0] === 'number' ? [shape] : shape) as Pt[][], k = this.k, M = this.mask(shapes, Math.ceil(shadow * 2.4 * k) + 2), { x0, y0, w, h, m } = M;
    if (shadow > 0) { const s = this.blur(M, (shadow * k) / 2), dy = Math.round(shadow * 0.8 * k); for (let y = dy; y < h; y++) for (let x = 0; x < w; x++) { const a = s[(y - dy) * w + x]; if (a > 0.01) this.put(((y0 + y) * this.W + x0 + x) * 4, 8, 9, 22, a * 0.6); } }
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const a = m[y * w + x]; if (a < 0.004) continue; const X = x0 + x, Y = y0 + y, [r, g, b] = rgb(typeof c === 'string' ? c : c((X + 0.5) / k - this.w / 2, this.h / 2 - (Y + 0.5) / k)), n = 1 + (luck(X, Y) - 0.5) * 0.05; this.put((Y * this.W + X) * 4, Math.min(255, r * n), Math.min(255, g * n), Math.min(255, b * n), a * alpha); }
    return this;
  }
  /** Scratches parallel strokes into a shape: `turn` their direction, `gap` between them, `w` how broad, `long` until the needle is lifted. `where` 0 to 1 thins them out. */
  hatch(shape: Pt[] | Pt[][], c: string, turn: number, gap = 6, w = 1.6, o: { long?: number; alpha?: number; seed?: number; where?: (x: number, y: number) => number } = {}): this {
    const shapes = (typeof shape[0][0] === 'number' ? [shape] : shape) as Pt[][], { long = 46, alpha = 1, seed = 1, where } = o, k = this.k, { x0, y0, w: W, h, m } = this.mask(shapes, 2), [r, g, b] = rgb(c), C = Math.cos(turn), S = Math.sin(turn);
    for (let y = 0; y < h; y++) for (let x = 0; x < W; x++) { const a = m[y * W + x]; if (a < 0.05) continue; const X = (x0 + x + 0.5) / k - this.w / 2, Y = this.h / 2 - (y0 + y + 0.5) / k, along = X * C + Y * S, over = -X * S + Y * C + Math.sin(along / 23 + seed) * gap * 0.16, q = Math.round(over / gap), off = luck(q, seed), n = Math.floor(along / long + off * 7), keep = luck(q, n, seed), part = along / long + off * 7 - n; if (keep < 0.16) continue; const want = where ? where(X, Y) : 1; if (keep * 0.9 > want) continue; const half = (w / 2) * (0.55 + keep * 0.6) * Math.min(1, Math.sin(part * 3.14159) * 2.2), d = Math.abs(over - q * gap - (keep - 0.5) * gap * 0.3), f = Math.max(0, Math.min(1, (half - d) * k + 0.5)); if (f > 0.01) this.put(((y0 + y) * this.W + x0 + x) * 4, r, g, b, a * f * alpha); }
    return this;
  }
  /** A line of the needle. */
  pen(p: Pt[], w: number, c: string, alpha = 1): this { return this.ink(strip(p, w), c, 0, alpha); }
  /** The outline of a shape, a little uneven. */
  rim(p: Pt[], w: number, c: string, alpha = 1): this { const o: Pt[] = []; p.forEach((a, i) => { const b = p[(i + 1) % p.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(l / 14)); for (let q = 0; q < n; q++) o.push([a[0] + ((b[0] - a[0]) * q) / n, a[1] + ((b[1] - a[1]) * q) / n]); }); return this.pen([...o, o[0]].map(([x, y], i) => [x + (luck(i, 3) - 0.5) * 0.9, y + (luck(i, 4) - 0.5) * 0.9] as Pt), w, c, alpha); }
  done(): PixelData { const out = new Uint8ClampedArray(this.W * this.H * 4), d = this.d; for (let i = 0; i < out.length; i += 4) { const a = d[i + 3]; if (a < 0.003) continue; out[i] = d[i] / a; out[i + 1] = d[i + 1] / a; out[i + 2] = d[i + 2] / a; out[i + 3] = a * 255; } return { width: this.W, height: this.H, data: out }; }
}
