// A small box of square paint: pictures of few, large pixels. One pixel here is four units of the game's screen.
// x to the right, y down, from the upper left corner; colours are '#rrggbb'. Knows nothing of the game.
import type { PixelData } from '../../../engine/api/paint';

export const K = 4;
export type P = [number, number];
const num = (c: string): number => parseInt(c.slice(1), 16);
export function dice(seed: number): () => number { let s = seed >>> 0 || 1; return () => { s = s + 0x6d2b79f5 >>> 0; let t = s; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export function blend(a: string, b: string, k: number): string { const x = num(a), y = num(b), f = (s: number): number => Math.round((x >> s & 255) * (1 - k) + (y >> s & 255) * k); return '#' + (f(16) << 16 | f(8) << 8 | f(0)).toString(16).padStart(6, '0'); }
/** The order in which pixels change where one colour gives way to another. */
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

export class Pix {
  readonly w: number; readonly h: number; private at: Int32Array;
  constructor(w: number, h: number) { this.w = Math.round(w); this.h = Math.round(h); this.at = new Int32Array(this.w * this.h).fill(-1); }
  dot(x: number, y: number, c: string | null): this { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.at[y * this.w + x] = c === null ? -1 : num(c); return this; }
  box(x: number, y: number, w: number, h: number, c: string | null): this { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.dot(x + i, y + j, c); return this; }
  /** Columns of one colour: the ground, a hill. */
  under(top: (x: number) => number, c: string | ((x: number, deep: number) => string)): this { for (let x = 0; x < this.w; x++) { const t = Math.round(top(x)); for (let y = t; y < this.h; y++) this.dot(x, y, typeof c === 'string' ? c : c(x, y - t)); } return this; }
  oval(x: number, y: number, rx: number, ry: number, c: string | null): this { for (let j = Math.floor(y - ry); j <= y + ry; j++) for (let i = Math.floor(x - rx); i <= x + rx; i++) if (((i - x) / (rx + 0.25)) ** 2 + ((j - y) / (ry + 0.25)) ** 2 <= 1) this.dot(i, j, c); return this; }
  line(x: number, y: number, u: number, v: number, c: string, thick = 1): this { const n = Math.max(Math.abs(u - x), Math.abs(v - y), 1); for (let i = 0; i <= n; i++) this.box(Math.round(x + (u - x) * i / n), Math.round(y + (v - y) * i / n), thick, thick, c); return this; }
  poly(p: P[], c: string): this {
    const y0 = Math.floor(Math.min(...p.map((v) => v[1]))), y1 = Math.ceil(Math.max(...p.map((v) => v[1])));
    for (let y = y0; y <= y1; y++) { const cut: number[] = [], m = y + 0.5; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; if (a[1] <= m !== b[1] <= m) cut.push(a[0] + (b[0] - a[0]) * (m - a[1]) / (b[1] - a[1])); } cut.sort((a, b) => a - b); for (let i = 0; i + 1 < cut.length; i += 2) for (let x = Math.round(cut[i]); x < Math.round(cut[i + 1]); x++) this.dot(x, y, c); }
    return this;
  }
  /** From one colour to the next, top to bottom, in the pattern of a printed screen. */
  fade(stops: [y: number, c: string][]): this { for (let y = 0; y < this.h; y++) { let i = 0; while (i < stops.length - 2 && y >= stops[i + 1][0]) i++; const [a, c] = stops[i], [b, d] = stops[i + 1], k = Math.max(0, Math.min(1, (y - a) / (b - a))) * 4, n = Math.floor(k), f = k - n, lo = blend(c, d, n / 4), hi = blend(c, d, Math.min(1, (n + 1) / 4)); for (let x = 0; x < this.w; x++) this.dot(x, y, f * 16 > BAYER[(y & 3) * 4 + (x & 3)] + 0.5 ? hi : lo); } return this; }
  /** Rows of letters, one letter a colour; a blank stays empty. */
  map(x: number, y: number, rows: string, tones: Record<string, string>): this { rows.split('/').forEach((r, j) => [...r].forEach((c, i) => { if (tones[c]) this.dot(x + i, y + j, tones[c]); })); return this; }
  /** A dark (or light) rim round everything that is painted. */
  rim(c: string): this { const was = this.at.slice(), on = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < this.w && y < this.h && was[y * this.w + x] >= 0; for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) if (!on(x, y) && (on(x - 1, y) || on(x + 1, y) || on(x, y - 1) || on(x, y + 1))) this.dot(x, y, c); return this; }
  /** Another picture laid on this one, each pixel `k` large. */
  lay(o: Pix, x: number, y: number, k = 1): this { for (let j = 0; j < o.h; j++) for (let i = 0; i < o.w; i++) { const v = o.at[j * o.w + i]; if (v >= 0) this.box(x + i * k, y + j * k, k, k, '#' + v.toString(16).padStart(6, '0')); } return this; }
  pixels(k = K): PixelData {
    const W = this.w * k, out = new Uint32Array(W * this.h * k);
    for (let y = 0; y < this.h; y++) { const row = y * k * W; for (let x = 0; x < this.w; x++) { const v = this.at[y * this.w + x]; if (v >= 0) out.fill((255 << 24 | (v & 255) << 16 | (v >> 8 & 255) << 8 | v >> 16) >>> 0, row + x * k, row + x * k + k); } for (let j = 1; j < k; j++) out.copyWithin(row + j * W, row, row + W); }
    return { width: W, height: this.h * k, data: new Uint8ClampedArray(out.buffer) };
  }
}
