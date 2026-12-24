// A small sheet of squared paper: every picture of the game is put together from single coloured squares and then enlarged.
export interface Pixels { width: number; height: number; data: Uint8ClampedArray }
const rgb = (c: string): [number, number, number, number] => { const n = parseInt(c.slice(1, 7), 16); return [n >> 16, (n >> 8) & 255, n & 255, c.length > 7 ? parseInt(c.slice(7, 9), 16) : 255]; };
/** Lighter (k > 0, towards warm white) or darker (k < 0, towards plum). */
export function shade(c: string, k: number): string { const a = rgb(c), to = k > 0 ? [255, 246, 214] : [46, 26, 56], m = Math.abs(k); return '#' + [0, 1, 2].map((i) => Math.round(a[i] + (to[i] - a[i]) * m).toString(16).padStart(2, '0')).join(''); }

export class Px {
  readonly w: number; readonly h: number; readonly d: Uint8ClampedArray; private seed = 7;
  constructor(w: number, h: number) { this.w = w; this.h = h; this.d = new Uint8ClampedArray(w * h * 4); }
  sow(n: number): this { this.seed = n * 7919 + 13; return this; }
  rnd(): number { this.seed = (Math.imul(this.seed, 1664525) + 1013904223) >>> 0; return (this.seed >>> 8) / 2 ** 24; }
  dot(x: number, y: number, c: string): this {
    x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= this.w || y >= this.h) return this; const [r, g, b, a] = rgb(c), i = (y * this.w + x) * 4, k = a / 255, o = this.d[i + 3] / 255, s = k + o * (1 - k); if (!s) return this;
    this.d[i] = (r * k + this.d[i] * o * (1 - k)) / s; this.d[i + 1] = (g * k + this.d[i + 1] * o * (1 - k)) / s; this.d[i + 2] = (b * k + this.d[i + 2] * o * (1 - k)) / s; this.d[i + 3] = s * 255; return this;
  }
  box(x: number, y: number, w: number, h: number, c: string): this { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.dot(x + i, y + j, c); return this; }
  disc(x: number, y: number, rx: number, ry: number, c: string): this { for (let j = Math.floor(y - ry); j <= y + ry; j++) for (let i = Math.floor(x - rx); i <= x + rx; i++) if (((i + 0.5 - x) / rx) ** 2 + ((j + 0.5 - y) / ry) ** 2 <= 1) this.dot(i, j, c); return this; }
  line(x: number, y: number, tx: number, ty: number, c: string, thick = 1): this { const n = Math.max(Math.abs(tx - x), Math.abs(ty - y), 1); for (let i = 0; i <= n; i++) this.box(Math.round(x + ((tx - x) * i) / n), Math.round(y + ((ty - y) * i) / n), thick, thick, c); return this; }
  /** Rows of letters; a space leaves the square empty. */
  rows(x: number, y: number, key: Record<string, string>, ...rows: string[]): this { rows.forEach((r, j) => [...r].forEach((ch, i) => { if (key[ch]) this.dot(x + i, y + j, key[ch]); })); return this; }
  /** Two shades mixed square by square, without a gradient. */
  mix(x: number, y: number, w: number, h: number, c: string, part: number): this { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) if (this.rnd() < part) this.dot(x + i, y + j, c); return this; }
  put(o: Px, x: number, y: number, flip = false, zoom = 1): this { for (let j = 0; j < o.h; j++) for (let i = 0; i < o.w; i++) { const k = (j * o.w + (flip ? o.w - 1 - i : i)) * 4; if (o.d[k + 3]) this.box(x + i * zoom, y + j * zoom, zoom, zoom, '#' + [0, 1, 2, 3].map((q) => o.d[k + q].toString(16).padStart(2, '0')).join('')); } return this; }
  /** A dark line round everything that is there. */
  edge(c = '#2e1a38'): this { const on: number[] = [], solid = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < this.w && y < this.h && this.d[(y * this.w + x) * 4 + 3] > 200; for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) if (!solid(x, y) && (solid(x - 1, y) || solid(x + 1, y) || solid(x, y - 1) || solid(x, y + 1))) on.push(x, y); for (let i = 0; i < on.length; i += 2) this.dot(on[i], on[i + 1], c); return this; }
  big(k: number): Pixels { const w = this.w * k, h = this.h * k, data = new Uint8ClampedArray(w * h * 4), a = new Uint32Array(this.d.buffer), b = new Uint32Array(data.buffer); for (let y = 0; y < h; y++) { const r = Math.floor(y / k) * this.w; for (let x = 0; x < w; x++) b[y * w + x] = a[r + Math.floor(x / k)]; } return { width: w, height: h, data }; }
}
