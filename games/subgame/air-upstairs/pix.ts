// A painter for pixel pictures: every shape is made of whole squares, shades are made by weaving two colours.
// Coordinates are squares of the picture: x right, y DOWN, 0, 0 in the upper left corner. `up` enlarges each square to so many pixels.
import type { PixelData } from '../../../engine/api/paint';

/** The weave: which of 16 steps a square takes part in. */
const WEAVE = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const parts = (c: string): [number, number, number, number] => { const v = (i: number): number => parseInt(c.slice(i, i + 2), 16); return [v(1), v(3), v(5), c.length > 7 ? v(7) : 255]; };

export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export class Pix {
  readonly data: Uint8ClampedArray;
  private ox = 0;
  private oy = 0;
  private flip = 0;
  constructor(readonly w: number, readonly h: number) { this.data = new Uint8ClampedArray(w * h * 4); }

  /** Everything inside `fn` is moved; with `turned` it is seen in a mirror `turned` squares wide. */
  at(x: number, y: number, fn: () => void, turned = 0): this { const o = [this.ox, this.oy, this.flip]; this.ox += x; this.oy += y; this.flip = turned; fn(); [this.ox, this.oy, this.flip] = o; return this; }
  dot(x: number, y: number, c: string): this {
    const u = Math.floor((this.flip ? this.flip - 1 - x : x) + this.ox), v = Math.floor(y + this.oy);
    if (u < 0 || v < 0 || u >= this.w || v >= this.h) return this;
    const p = parts(c), i = (v * this.w + u) * 4, k = p[3] / 255;
    if (k >= 1) { this.data[i] = p[0]; this.data[i + 1] = p[1]; this.data[i + 2] = p[2]; this.data[i + 3] = 255; return this; }
    const under = this.data[i + 3] / 255, out = k + under * (1 - k);
    for (let j = 0; j < 3; j++) this.data[i + j] = (p[j] * k + this.data[i + j] * under * (1 - k)) / (out || 1);
    this.data[i + 3] = out * 255;
    return this;
  }
  rect(x: number, y: number, w: number, h: number, c: string): this { for (let v = 0; v < h; v++) for (let u = 0; u < w; u++) this.dot(x + u, y + v, c); return this; }
  /** Only some squares of the area, `k` of 16. */
  weave(x: number, y: number, w: number, h: number, c: string, k = 8): this { for (let v = 0; v < h; v++) for (let u = 0; u < w; u++) if (WEAVE[((y + v) & 3) * 4 + ((x + u) & 3)] < k) this.dot(x + u, y + v, c); return this; }
  /** Bands of colour from top to bottom, woven into each other. */
  sky(x: number, y: number, w: number, h: number, colors: string[]): this {
    for (let v = 0; v < h; v++) { const t = v / h * (colors.length - 1), i = Math.min(colors.length - 2, Math.floor(t)), k = (t - i) * 16; for (let u = 0; u < w; u++) this.dot(x + u, y + v, WEAVE[(v & 3) * 4 + (u & 3)] < k ? colors[i + 1] : colors[i]); }
    return this;
  }
  oval(x: number, y: number, rx: number, ry: number, c: string): this { for (let v = -Math.ceil(ry); v <= ry; v++) for (let u = -Math.ceil(rx); u <= rx; u++) if ((u * u) / (rx * rx) + (v * v) / (ry * ry) <= 1) this.dot(x + u, y + v, c); return this; }
  ring(x: number, y: number, r: number, c: string, thick = 1): this { for (let v = -r - 1; v <= r + 1; v++) for (let u = -r - 1; u <= r + 1; u++) { const d = Math.hypot(u, v); if (d <= r + 0.3 && d > r - thick + 0.3) this.dot(x + u, y + v, c); } return this; }
  line(x0: number, y0: number, x1: number, y1: number, c: string): this {
    const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1);
    for (let i = 0; i <= n; i++) this.dot(Math.round(x0 + (x1 - x0) * i / n), Math.round(y0 + (y1 - y0) * i / n), c);
    return this;
  }
  poly(p: number[], c: string): this {
    const n = p.length / 2, ys = p.filter((_v, i) => i % 2), xs = p.filter((_v, i) => !(i % 2));
    for (let y = Math.floor(Math.min(...ys)); y <= Math.max(...ys); y++) for (let x = Math.floor(Math.min(...xs)); x <= Math.max(...xs); x++) {
      let odd = false;
      for (let i = 0, j = n - 1; i < n; j = i++) { const ay = p[i * 2 + 1], by = p[j * 2 + 1], ax = p[i * 2], bx = p[j * 2]; if (ay > y + 0.5 !== by > y + 0.5 && x + 0.5 < (bx - ax) * (y + 0.5 - ay) / (by - ay) + ax) odd = !odd; }
      if (odd) this.dot(x, y, c);
    }
    return this;
  }
  /** A small picture written as letters; every letter has its colour, other signs stay empty. */
  map(x: number, y: number, rows: string[], colors: Record<string, string>): this { rows.forEach((r, v) => { for (let u = 0; u < r.length; u++) { const c = colors[r[u]]; if (c) this.dot(x + u, y + v, c); } }); return this; }
  /** A line round everything that has been painted so far. */
  edge(c: string): this {
    const full = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < this.w && y < this.h && this.data[(y * this.w + x) * 4 + 3] > 200, add: number[] = [];
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) if (!full(x, y) && (full(x - 1, y) || full(x + 1, y) || full(x, y - 1) || full(x, y + 1))) add.push(x, y);
    const o = [this.ox, this.oy, this.flip]; this.ox = this.oy = this.flip = 0;
    for (let i = 0; i < add.length; i += 2) this.dot(add[i], add[i + 1], c);
    [this.ox, this.oy, this.flip] = o;
    return this;
  }
  pixels(up: number): PixelData {
    const W = this.w * up, H = this.h * up, out = new Uint8ClampedArray(W * H * 4);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const s = (Math.floor(y / up) * this.w + Math.floor(x / up)) * 4, d = (y * W + x) * 4; out[d] = this.data[s]; out[d + 1] = this.data[s + 1]; out[d + 2] = this.data[s + 2]; out[d + 3] = this.data[s + 3]; }
    return { width: W, height: H, data: out };
  }
}
