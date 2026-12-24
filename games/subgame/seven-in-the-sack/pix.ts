// A small sheet of square pixels: rectangles, letters-as-pixels, one dark line around a shape, and an enlargement without blur.
import type { PixelData } from '../../../engine/api/paint';

export type RGB = [number, number, number];
const seen = new Map<string, RGB>();
export const rgb = (c: string): RGB => { let v = seen.get(c); if (!v) seen.set(c, (v = [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)) as RGB)); return v; };
/** Lighter (k > 0) or darker (k < 0). */
export const tone = (c: string, k: number): string => '#' + rgb(c).map((v) => Math.round(k > 0 ? v + (255 - v) * k : v * (1 + k)).toString(16).padStart(2, '0')).join('');
/** Always the same chance for the same place. */
export const luck = (a: number, b = 0, c = 0): number => { let h = Math.imul(a + 17, 374761393) ^ Math.imul(b + 5, 668265263) ^ Math.imul(c + 3, 2147483647); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

export class Px {
  readonly d: Uint8ClampedArray;
  constructor(readonly w: number, readonly h: number) { this.d = new Uint8ClampedArray(w * h * 4); }
  dot(x: number, y: number, c: string, a = 1): this { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= this.w || y >= this.h) return this; const i = (y * this.w + x) * 4, v = rgb(c), o = this.d[i + 3] / 255; if (a >= 1 || o === 0) { this.d.set([...v, a * 255], i); return this; } for (let q = 0; q < 3; q++) this.d[i + q] = this.d[i + q] * (1 - a) + v[q] * a; this.d[i + 3] = 255 * (o + a * (1 - o)); return this; }
  box(x: number, y: number, w: number, h: number, c: string, a = 1): this { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.dot(x + i, y + j, c, a); return this; }
  /** A box without its corner pixels. */
  soft(x: number, y: number, w: number, h: number, c: string, r = 1): this { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const a = Math.min(i, w - 1 - i), b = Math.min(j, h - 1 - j); if (a + b >= r) this.dot(x + i, y + j, c); } return this; }
  disc(x: number, y: number, r: number, c: string): this { for (let j = -Math.ceil(r); j <= r; j++) for (let i = -Math.ceil(r); i <= r; i++) if (i * i + j * j <= r * r + 0.4) this.dot(x + i, y + j, c); return this; }
  /** A round body lit from the upper left, in three tones that meet in a checkered edge. */
  ball(x: number, y: number, rx: number, ry: number, c: string): this { const a = tone(c, 0.2), b = tone(c, -0.2); for (let j = Math.floor(y - ry); j <= y + ry; j++) for (let i = Math.floor(x - rx); i <= x + rx; i++) { const u = (i - x) / (rx + 0.2), v = (j - y) / (ry + 0.2); if (u * u + v * v > 1.02) continue; const l = -(u * 0.55 + v * 0.8) + ((i + j) % 2 ? 0.09 : -0.09); this.dot(i, j, l > 0.5 ? a : l < -0.42 ? b : c); } return this; }
  /** Rows of letters; every letter stands for a colour, a point or a space for nothing. */
  art(x: number, y: number, rows: string[], ink: Record<string, string>): this { rows.forEach((r, j) => [...r].forEach((c, i) => { if (ink[c]) this.dot(x + i, y + j, ink[c]); })); return this; }
  get(x: number, y: number): number { return x < 0 || y < 0 || x >= this.w || y >= this.h ? 0 : this.d[(y * this.w + x) * 4 + 3]; }
  /** One dark line around everything drawn so far. */
  line(c: string): this { const on: [number, number][] = []; for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) if (!this.get(x, y) && (this.get(x - 1, y) || this.get(x + 1, y) || this.get(x, y - 1) || this.get(x, y + 1))) on.push([x, y]); for (const [x, y] of on) this.dot(x, y, c); return this; }
  lay(p: Px, x: number, y: number, flip = false): this { for (let j = 0; j < p.h; j++) for (let i = 0; i < p.w; i++) { const k = (j * p.w + (flip ? p.w - 1 - i : i)) * 4; if (p.d[k + 3]) { const c = '#' + [0, 1, 2].map((q) => p.d[k + q].toString(16).padStart(2, '0')).join(''); this.dot(x + i, y + j, c, p.d[k + 3] / 255); } } return this; }
  /** Enlarged k times, every pixel a clean square. */
  done(k = 6): PixelData { const W = this.w * k, H = this.h * k, out = new Uint8ClampedArray(W * H * 4), from = new Uint32Array(this.d.buffer), to = new Uint32Array(out.buffer); for (let y = 0; y < this.h; y++) { const row = y * k * W; for (let x = 0; x < this.w; x++) to.fill(from[y * this.w + x], row + x * k, row + x * k + k); for (let j = 1; j < k; j++) to.copyWithin(row + j * W, row, row + W); } return { width: W, height: H, data: out }; }
}
