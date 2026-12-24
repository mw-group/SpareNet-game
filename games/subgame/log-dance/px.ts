// A small painter for coarse pixel pictures: whole cells, no soft edges. It knows nothing of the game or the engine.
// Units: cells, 0,0 in the upper left corner, x to the right, y DOWN.

const memo = new Map<string, number>();
const colour = (c: string): number => { let v = memo.get(c); if (v === undefined) { v = (parseInt(c.slice(1, 7), 16) << 8) | 255; memo.set(c, (v = v >>> 0)); } return v; };
/** Order of the dots in a 4 by 4 raster. */
const RASTER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

export class Px {
  readonly w: number; readonly h: number; readonly d: Uint32Array;
  constructor(w: number, h: number) { this.w = w; this.h = h; this.d = new Uint32Array(w * h); }
  set(x: number, y: number, c: string): void { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.d[y * this.w + x] = colour(c); }
  has(x: number, y: number): boolean { return x >= 0 && y >= 0 && x < this.w && y < this.h && this.d[y * this.w + x] !== 0; }
  rect(x: number, y: number, w: number, h: number, c: string): this { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.set(x + i, y + j, c); return this; }
  oval(cx: number, cy: number, rx: number, ry: number, c: string): this { for (let y = Math.floor(cy - ry); y <= cy + ry; y++) for (let x = Math.floor(cx - rx); x <= cx + rx; x++) if (((x - cx) / (rx + 0.3)) ** 2 + ((y - cy) / (ry + 0.3)) ** 2 <= 1) this.set(x, y, c); return this; }
  /** A line as thick as `t` cells. */
  line(x0: number, y0: number, x1: number, y1: number, c: string, t = 1): this { const n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) * 1.5)); for (let i = 0; i <= n; i++) { const x = x0 + ((x1 - x0) * i) / n, y = y0 + ((y1 - y0) * i) / n; if (t < 2) this.set(x, y, c); else for (let b = 0; b < t; b++) for (let a = 0; a < t; a++) if (t < 4 || !((a === 0 || a === t - 1) && (b === 0 || b === t - 1))) this.set(x - t / 2 + 0.5 + a, y - t / 2 + 0.5 + b, c); } return this; }
  /** A filled shape through the points. */
  poly(p: readonly (readonly [number, number])[], c: string): this { const y0 = Math.floor(Math.min(...p.map((q) => q[1]))), y1 = Math.ceil(Math.max(...p.map((q) => q[1]))); for (let y = y0; y <= y1; y++) { const xs: number[] = []; for (let i = 0; i < p.length; i++) { const [ax, ay] = p[i], [bx, by] = p[(i + 1) % p.length], m = y + 0.5; if ((ay <= m) !== (by <= m)) xs.push(ax + ((m - ay) * (bx - ax)) / (by - ay)); } xs.sort((a, b) => a - b); for (let i = 0; i + 1 < xs.length; i += 2) for (let x = Math.round(xs[i]); x < Math.round(xs[i + 1]); x++) this.set(x, y, c); } return this; }
  /** Every second, third … cell of an area; `amount` 0 to 1. */
  dots(x: number, y: number, w: number, h: number, c: string, amount: number | ((x: number, y: number) => number), on = false): this { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) { const a = typeof amount === 'number' ? amount : amount(i, j); if (RASTER[(j & 3) * 4 + (i & 3)] < a * 16 && (!on || this.has(i, j))) this.set(i, j, c); } return this; }
  /** Every cell of colour `a` becomes `b`. */
  swap(a: string, b: string): this { const p = colour(a), q = colour(b); for (let i = 0; i < this.d.length; i++) if (this.d[i] === p) this.d[i] = q; return this; }
  /** A rim of one cell around everything that is there. */
  rim(c: string): this { const s = this.d.slice(), at = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < this.w && y < this.h && s[y * this.w + x] !== 0; for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) if (!at(x, y) && (at(x - 1, y) || at(x + 1, y) || at(x, y - 1) || at(x, y + 1))) this.set(x, y, c); return this; }
  put(o: Px, x: number, y: number, flip = false): this { for (let j = 0; j < o.h; j++) for (let i = 0; i < o.w; i++) { const v = o.d[j * o.w + (flip ? o.w - 1 - i : i)], a = x + i, b = y + j; if (v && a >= 0 && b >= 0 && a < this.w && b < this.h) this.d[b * this.w + a] = v; } return this; }
  /** Real pixels: every cell `k` by `k`, cut to `w` by `h` when given. */
  bytes(k: number, w = this.w * k, h = this.h * k): { width: number; height: number; data: Uint8ClampedArray } { const o = new Uint8ClampedArray(w * h * 4); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const v = this.d[Math.floor(y / k) * this.w + Math.floor(x / k)], i = (y * w + x) * 4; o[i] = v >>> 24; o[i + 1] = (v >>> 16) & 255; o[i + 2] = (v >>> 8) & 255; o[i + 3] = v & 255; } return { width: w, height: h, data: o }; }
}
