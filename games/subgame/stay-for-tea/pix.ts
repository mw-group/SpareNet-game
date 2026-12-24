// A painter for coarse pixels: one dot of the picture is four units of the screen. x to the right, y DOWN, from the upper left corner.
export const DOT = 4;
export type Pal = Record<string, string>;
const seen = new Map<string, [number, number, number]>();
export const rgb = (c: string): [number, number, number] => { let v = seen.get(c); if (!v) { const n = parseInt(c.slice(1, 7), 16); v = [(n >> 16) & 255, (n >> 8) & 255, n & 255]; seen.set(c, v); } return v; };
/** A coarse ordered pattern for shades between two colours. */
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
export const chance = (seed: number): (() => number) => { let a = seed | 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

export class Pic {
  readonly w: number; readonly h: number; readonly px: Uint8ClampedArray;
  /** Sizes are given in units of the screen, like everywhere else. */
  constructor(w: number, h: number) { this.w = Math.round(w / DOT); this.h = Math.round(h / DOT); this.px = new Uint8ClampedArray(this.w * this.h * 4); }
  dot(x: number, y: number, c: string, a = 1): void { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= this.w || y >= this.h) return; const i = (y * this.w + x) * 4, p = rgb(c), o = this.px; if (a >= 1 || !o[i + 3]) { o[i] = p[0]; o[i + 1] = p[1]; o[i + 2] = p[2]; o[i + 3] = Math.max(o[i + 3], 255 * a); return; } for (let k = 0; k < 3; k++) o[i + k] = o[i + k] * (1 - a) + p[k] * a; }
  has(x: number, y: number): boolean { return x >= 0 && y >= 0 && x < this.w && y < this.h && this.px[(y * this.w + x) * 4 + 3] > 0; }
  rect(x: number, y: number, w: number, h: number, c: string, a = 1): this { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.dot(x + i, y + j, c, a); return this; }
  /** A box with an edge. */
  box(x: number, y: number, w: number, h: number, c: string, edge: string): this { return this.rect(x, y, w, h, edge).rect(x + 1, y + 1, w - 2, h - 2, c); }
  disc(x: number, y: number, rx: number, ry: number, c: string, a = 1): this { for (let j = Math.floor(-ry); j <= ry; j++) for (let i = Math.floor(-rx); i <= rx; i++) if ((i / (rx + 0.3)) ** 2 + (j / (ry + 0.3)) ** 2 <= 1) this.dot(x + i, y + j, c, a); return this; }
  line(x0: number, y0: number, x1: number, y1: number, c: string, t = 1): this { const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1); for (let i = 0; i <= n; i++) this.rect(Math.round(x0 + ((x1 - x0) * i) / n), Math.round(y0 + ((y1 - y0) * i) / n), t, t, c); return this; }
  poly(pts: [number, number][], c: string): this { const ys = pts.map((p) => p[1]); for (let y = Math.max(0, Math.floor(Math.min(...ys))); y <= Math.min(this.h - 1, Math.max(...ys)); y++) { const xs: number[] = []; for (let i = 0; i < pts.length; i++) { const [ax, ay] = pts[i], [bx, by] = pts[(i + 1) % pts.length], m = y + 0.5; if (ay <= m !== by <= m) xs.push(ax + ((m - ay) / (by - ay)) * (bx - ax)); } xs.sort((a, b) => a - b); for (let i = 0; i + 1 < xs.length; i += 2) for (let x = Math.round(xs[i]); x < Math.round(xs[i + 1]); x++) this.dot(x, y, c); } return this; }
  /** Every dot whose turn it is in the pattern: `t` from 0 none to 1 all. */
  haze(x: number, y: number, w: number, h: number, c: string, t: number | ((i: number, j: number) => number), only = false): this { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const X = x + i, Y = y + j; if (only && !this.has(X, Y)) continue; if ((typeof t === 'number' ? t : t(i, j)) * 16 > BAYER[(Y & 3) * 4 + (X & 3)] + 0.5) this.dot(X, Y, c); } return this; }
  /** Colours one after another from top to bottom, with a dotted seam. */
  bands(x: number, y: number, w: number, h: number, list: string[]): this { const n = list.length - 1; for (let j = 0; j < h; j++) { const v = (j / h) * n, k = Math.min(n - 1, Math.floor(v)), f = Math.max(0, Math.min(1, (v - k - 0.25) * 2)); for (let i = 0; i < w; i++) this.dot(x + i, y + j, f * 16 > BAYER[((y + j) & 3) * 4 + ((x + i) & 3)] + 0.5 ? list[k + 1] : list[k]); } return this; }
  /** Rows of letters, each a colour of the palette; a dot or a blank stays empty. */
  grid(rows: string[], x: number, y: number, pal: Pal, flip = false): this { rows.forEach((r, j) => { for (let i = 0; i < r.length; i++) { const c = pal[r[i]]; if (c) this.dot(x + (flip ? r.length - 1 - i : i), y + j, c); } }); return this; }
  /** Puts another picture into this one, `z` times as large. */
  stamp(o: Pic, x: number, y: number, z = 1, flip = false): this { for (let j = 0; j < o.h * z; j++) for (let i = 0; i < o.w * z; i++) { const a = Math.floor(i / z), k = (Math.floor(j / z) * o.w + (flip ? o.w - 1 - a : a)) * 4; if (o.px[k + 3] < 20) continue; const X = Math.round(x) + i, Y = Math.round(y) + j; if (X < 0 || Y < 0 || X >= this.w || Y >= this.h) continue; const q = (Y * this.w + X) * 4, t = o.px[k + 3] / 255; for (let c = 0; c < 3; c++) this.px[q + c] = this.px[q + c] * (1 - t) + o.px[k + c] * t; this.px[q + 3] = Math.max(this.px[q + 3], o.px[k + 3]); } return this; }
  /** A dark line round everything that is there. */
  edge(c: string): this { const add: [number, number][] = []; for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) if (!this.has(x, y) && (this.has(x - 1, y) || this.has(x + 1, y) || this.has(x, y - 1) || this.has(x, y + 1))) add.push([x, y]); for (const [x, y] of add) this.dot(x, y, c); return this; }
  done(): { width: number; height: number; data: Uint8ClampedArray } { const W = this.w * DOT, H = this.h * DOT, d = new Uint8ClampedArray(W * H * 4), a = new Uint32Array(d.buffer), b = new Uint32Array(this.px.buffer); for (let y = 0; y < this.h; y++) { const r = y * DOT * W; for (let x = 0; x < this.w; x++) { const v = b[y * this.w + x]; for (let i = 0; i < DOT; i++) a[r + x * DOT + i] = v; } for (let j = 1; j < DOT; j++) a.copyWithin(r + j * W, r, r + W); } return { width: W, height: H, data: d }; }
}
