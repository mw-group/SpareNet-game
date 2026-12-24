// The low screen: 180 by 320 square pixels that the game paints anew in every frame.
import type { Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import type { Px } from './pix';

export const COLS = 180, ROWS = 320;
/** Colours are kept as one number, the way the screen stores them. */
export const ink = (c: string): number => (255 << 24) | (parseInt(c.slice(5, 7), 16) << 16) | (parseInt(c.slice(3, 5), 16) << 8) | parseInt(c.slice(1, 3), 16);
export interface Sprite { w: number; h: number; d: Uint32Array }
export const sprite = (p: Px | { width: number; height: number; data: Uint8ClampedArray }): Sprite => { const w = 'w' in p ? p.w : p.width, h = 'h' in p ? p.h : p.height, b = 'd' in p ? p.d : p.data; return { w, h, d: new Uint32Array(b.buffer.slice(b.byteOffset, b.byteOffset + w * h * 4)) }; };
/** Mixes two colours; k is the share of the second. */
export const mix = (a: number, b: number, k: number): number => { let o = 255 << 24; for (const s of [0, 8, 16]) o |= Math.round(((a >>> s) & 255) * (1 - k) + ((b >>> s) & 255) * k) << s; return o; };

export class Canvas {
  readonly d: Uint32Array;
  constructor(readonly w = COLS, readonly h = ROWS, d?: Uint32Array) { this.d = d ?? new Uint32Array(w * h); }
  fill(c: number): this { this.d.fill(c); return this; }
  dot(x: number, y: number, c: number): void { x |= 0; y |= 0; if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.d[y * this.w + x] = c; }
  get(x: number, y: number): number { x |= 0; y |= 0; return x >= 0 && y >= 0 && x < this.w && y < this.h ? this.d[y * this.w + x] : 0; }
  tint(x: number, y: number, c: number, k: number): void { x |= 0; y |= 0; if (x >= 0 && y >= 0 && x < this.w && y < this.h) { const i = y * this.w + x; this.d[i] = mix(this.d[i], c, k); } }
  box(x: number, y: number, w: number, h: number, c: number): this { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.dot(x + i, y + j, c); return this; }
  line(x0: number, y0: number, x1: number, y1: number, c: number, thick = 1): void { const n = Math.max(1, Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)))), o = Math.floor(thick / 2); for (let i = 0; i <= n; i++) { const x = Math.round(x0 + ((x1 - x0) * i) / n), y = Math.round(y0 + ((y1 - y0) * i) / n); for (let b = 0; b < thick; b++) for (let a = 0; a < thick; a++) this.dot(x + a - o, y + b - o, c); } }
  disc(cx: number, cy: number, r: number, c: number, k = 1, flat = 1): void { for (let y = -Math.ceil(r * flat); y <= r * flat; y++) for (let x = -Math.ceil(r); x <= r; x++) if (x * x + (y * y) / (flat * flat) <= r * r + 0.5) { if (k >= 1) this.dot(cx + x, cy + y, c); else this.tint(Math.round(cx + x), Math.round(cy + y), c, k); } }
  /** Dots on a circle, one every `gap` pixels. */
  ring(cx: number, cy: number, r: number, c: number, gap: number, k = 1, turn = 0, flat = 1): void { const n = Math.round((2 * Math.PI * r) / gap); for (let i = 0; i < n; i++) { const a = turn + (i / n) * 2 * Math.PI; this.tint(Math.round(cx + Math.cos(a) * r), Math.round(cy + Math.sin(a) * r * flat), c, k); } }
  blit(s: Sprite, x: number, y: number, flip = false, k = 1): void { x = Math.round(x); y = Math.round(y); for (let j = 0; j < s.h; j++) { const v = y + j; if (v < 0 || v >= this.h) continue; for (let i = 0; i < s.w; i++) { const c = s.d[j * s.w + (flip ? s.w - 1 - i : i)]; if (c >>> 24 < 128) continue; const u = x + i; if (u >= 0 && u < this.w) { const q = v * this.w + u; this.d[q] = k >= 1 ? c : mix(this.d[q], c, k); } } } }
  /** Puts the sprite's middle on x, y. */
  mid(s: Sprite, x: number, y: number, flip = false, k = 1): void { this.blit(s, x - s.w / 2, y - s.h / 2, flip, k); }
}
/** The canvas that is on the glass. */
export class Glass extends Canvas {
  private p: Pixels;
  constructor(ctx: Ctx, layer = 0) { const p = pixels(ctx, { x: 0, y: 0, width: 720, height: 1280, cols: COLS, rows: ROWS, layer }); super(COLS, ROWS, new Uint32Array(p.data.buffer, p.data.byteOffset, COLS * ROWS)); this.p = p; }
  show(): void { this.p.paint(); }
}
