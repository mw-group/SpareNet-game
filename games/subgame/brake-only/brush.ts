// A sheet of squared paper: pictures are set square by square and enlarged without any blur.
import type { PixelData } from '../../../engine/api/paint';
export type RGBA = [number, number, number, number];
export function rgba(c: string): RGBA { const h = c.slice(1), n = (i: number): number => parseInt(h.slice(i, i + 2), 16); return [n(0), n(2), n(4), h.length > 6 ? n(6) / 255 : 1]; }
export function mix(a: string, b: string, t: number): string { const p = rgba(a), q = rgba(b); return '#' + [0, 1, 2].map((i) => Math.round((p[i] as number) + ((q[i] as number) - (p[i] as number)) * t).toString(16).padStart(2, '0')).join(''); }
export function hash(x: number, y: number, seed = 0): number { let h = (x * 374761393 + y * 668265263 + seed * 144665) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
export class Brush {
  readonly w: number;
  readonly h: number;
  readonly k: number;
  private at: (string | null)[];
  private dx = 0;
  private dy = 0;
  constructor(w: number, h: number, k = 8) { this.w = w; this.h = h; this.k = k; this.at = new Array<string | null>(w * h).fill(null); }
  move(x: number, y: number): this { this.dx = x; this.dy = y; return this; }
  get(x: number, y: number): string | null { x += this.dx; y += this.dy; return x < 0 || y < 0 || x >= this.w || y >= this.h ? null : this.at[y * this.w + x]; }
  set(x: number, y: number, c: string | null): void { x = Math.round(x) + this.dx; y = Math.round(y) + this.dy; if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.at[y * this.w + x] = c; }
  rect(x: number, y: number, w: number, h: number, c: string | null): void { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.set(x + i, y + j, c); }
  frame(x: number, y: number, w: number, h: number, c: string): void { this.rect(x, y, w, 1, c); this.rect(x, y + h - 1, w, 1, c); this.rect(x, y, 1, h, c); this.rect(x + w - 1, y, 1, h, c); }
  /** A block that has light above and shade below. */
  slab(x: number, y: number, w: number, h: number, c: string, light: string, dark: string): void { this.rect(x, y, w, h, c); this.rect(x, y, w, 1, light); this.rect(x, y + h - 1, w, 1, dark); }
  disc(x: number, y: number, r: number, c: string | null, ry = r): void { for (let j = Math.ceil(-ry); j <= ry; j++) for (let i = Math.ceil(-r); i <= r; i++) if ((i / (r + 0.35)) ** 2 + (j / (ry + 0.35)) ** 2 <= 1) this.set(x + i, y + j, c); }
  line(x0: number, y0: number, x1: number, y1: number, c: string): void { const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1); for (let i = 0; i <= n; i++) this.set(x0 + ((x1 - x0) * i) / n, y0 + ((y1 - y0) * i) / n, c); }
  /** Every second square, like a chess board. */
  mesh(x: number, y: number, w: number, h: number, c: string): void { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) if ((i + j) % 2 === 0) this.set(x + i, y + j, c); }
  rows(x: number, y: number, lines: string[], ink: Record<string, string>): void { lines.forEach((l, j) => [...l].forEach((ch, i) => { if (ink[ch]) this.set(x + i, y + j, ink[ch]); })); }
  /** A dark line around everything that has been set. */
  outline(c: string): void { const old = [...this.at], { w, h } = this; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (!old[y * w + x] && ((x && old[y * w + x - 1]) || (x < w - 1 && old[y * w + x + 1]) || (y && old[(y - 1) * w + x]) || (y < h - 1 && old[(y + 1) * w + x]))) this.at[y * w + x] = c; }
  done(): PixelData { const { w, h, k } = this, W = w * k, data = new Uint8ClampedArray(W * h * k * 4); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = this.at[y * w + x]; if (!c) continue; const [r, g, b, a] = rgba(c); for (let j = 0; j < k; j++) for (let i = 0; i < k; i++) { const q = ((y * k + j) * W + x * k + i) * 4; data[q] = r; data[q + 1] = g; data[q + 2] = b; data[q + 3] = a * 255; } } return { width: W, height: h * k, data }; }
}
