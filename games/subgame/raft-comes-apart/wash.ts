// A small paintbox: watercolour washes with darker rims and a grain, and pencil lines with a tremble. y goes down, one unit is one pixel.
export type Sd = (x: number, y: number) => number;
type P = [number, number];

export function dice(seed: number): () => number { let a = seed * 2654435761 >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// Two fields of noise that repeat every 256 pixels: a cloudy one and the grain of the paper.
const S = 256, cloud = new Float32Array(S * S), grain = new Float32Array(S * S);
{
  const r = dice(77);
  const layer = (step: number, much: number): void => {
    const n = S / step, g = Array.from({ length: n * n }, () => r());
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const u = x / step, v = y / step, i = Math.floor(u), k = Math.floor(v), a = u - i, b = v - k, fa = a * a * (3 - 2 * a), fb = b * b * (3 - 2 * b), q = (c: number, d: number): number => g[(d % n) * n + (c % n)];
      cloud[y * S + x] += much * ((q(i, k) * (1 - fa) + q(i + 1, k) * fa) * (1 - fb) + (q(i, k + 1) * (1 - fa) + q(i + 1, k + 1) * fa) * fb);
    }
  };
  layer(64, 0.45); layer(32, 0.3); layer(16, 0.16); layer(8, 0.09);
  const raw = Float32Array.from({ length: S * S }, () => r());
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) grain[y * S + x] = (raw[y * S + x] * 2 + raw[y * S + (x + 1) % S] + raw[((y + 1) % S) * S + x]) / 4;
}
const look = (f: Float32Array, x: number, y: number): number => f[((y | 0) & 255) * S + ((x | 0) & 255)];
const rgb = (c: string): [number, number, number] => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

// Distances to shapes: negative inside.
export const oval = (cx: number, cy: number, a: number, b = a, turn = 0): Sd => { const c = Math.cos(turn), s = Math.sin(turn), m = Math.min(a, b); return (x, y) => { const u = (x - cx) * c + (y - cy) * s, v = (y - cy) * c - (x - cx) * s; return (Math.hypot(u / a, v / b) - 1) * m; }; };
export const rect = (x0: number, y0: number, w: number, h: number, r = 0): Sd => { const cx = x0 + w / 2, cy = y0 + h / 2; return (x, y) => { const u = Math.abs(x - cx) - w / 2 + r, v = Math.abs(y - cy) - h / 2 + r; return Math.hypot(Math.max(u, 0), Math.max(v, 0)) + Math.min(Math.max(u, v), 0) - r; }; };
export const rod = (x0: number, y0: number, x1: number, y1: number, r: number, r1 = r): Sd => { const dx = x1 - x0, dy = y1 - y0, l = dx * dx + dy * dy || 1; return (x, y) => { const t = Math.max(0, Math.min(1, ((x - x0) * dx + (y - y0) * dy) / l)); return Math.hypot(x - x0 - dx * t, y - y0 - dy * t) - r - (r1 - r) * t; }; };
export const poly = (...p: P[]): Sd => (x, y) => { let d = 1e9, s = 1; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const ex = p[j][0] - p[i][0], ey = p[j][1] - p[i][1], wx = x - p[i][0], wy = y - p[i][1], t = Math.max(0, Math.min(1, (wx * ex + wy * ey) / (ex * ex + ey * ey || 1))); d = Math.min(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2); if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) s = -s; } return s * Math.sqrt(d); };
export const both = (...f: Sd[]): Sd => (x, y) => { let d = 1e9; for (const g of f) { const v = g(x, y); if (v < d) d = v; } return d; };
export const cutout = (a: Sd, b: Sd): Sd => (x, y) => Math.max(a(x, y), -b(x, y));
export const only = (a: Sd, b: Sd): Sd => (x, y) => Math.max(a(x, y), b(x, y));

export interface Wet { a?: number; rim?: number; rough?: number; pale?: number; soft?: number; fade?: (x: number, y: number) => number; to?: string; mix?: (x: number, y: number) => number }
export class Wash {
  readonly data: Uint8ClampedArray;
  private ox: number; private oy: number;
  constructor(readonly w: number, readonly h: number, seed = 1) { this.data = new Uint8ClampedArray(w * h * 4); this.ox = (seed * 71) & 255; this.oy = (seed * 113) & 255; }
  /** A wash of colour: uneven, paler in clouds, darker where the water stood at the rim. */
  fill(sd: Sd, box: [number, number, number, number], color: string, o: Wet = {}): this {
    const [r, g, b] = rgb(color), to = o.to ? rgb(o.to) : null, { a = 0.92, rim = 0.3, rough = 2.4, pale = 0.3, soft = 1 } = o, { data, w, ox, oy } = this;
    const x0 = Math.max(0, Math.floor(box[0])), y0 = Math.max(0, Math.floor(box[1])), x1 = Math.min(w, Math.ceil(box[2])), y1 = Math.min(this.h, Math.ceil(box[3]));
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
      const c = look(cloud, x + ox, y + oy), n = look(grain, x + ox, y + oy), d = sd(x + 0.5, y + 0.5) + (c - 0.5) * rough * 2.6 + (n - 0.5) * Math.min(1.4, rough * 0.6);
      if (d > soft) continue;
      let k = d < -soft ? 1 : (soft - d) / (2 * soft); k *= a * (1 - pale * 0.35 * n); if (o.fade) k *= o.fade(x, y); if (k <= 0.004) continue;
      const edge = rim * Math.exp(-d * d / 7), light = pale * (c - 0.25) * 0.75, m = to ? (o.mix ? o.mix(x, y) : c) : 0, i = (y * w + x) * 4, was = data[i + 3] / 255, out = k + was * (1 - k);
      const v = (q: number, e: number): number => { let z = to ? q + (e - q) * m : q; z += (255 - z) * Math.max(0, light); return z * (1 - edge); };
      const cr = v(r, to ? to[0] : 0), cg = v(g, to ? to[1] : 0), cb = v(b, to ? to[2] : 0), old = was * (1 - k);
      data[i] = (cr * k + data[i] * old) / out; data[i + 1] = (cg * k + data[i + 1] * old) / out; data[i + 2] = (cb * k + data[i + 2] * old) / out; data[i + 3] = out * 255;
    }
    return this;
  }
  circ(cx: number, cy: number, rx: number, ry: number, color: string, o: Wet & { turn?: number } = {}): this { const m = Math.max(rx, ry) + 8 + (o.rough ?? 2.4) * 1.5; return this.fill(oval(cx, cy, rx, ry, o.turn ?? 0), [cx - m, cy - m, cx + m, cy + m], color, o); }
  bar(x: number, y: number, w: number, h: number, color: string, o: Wet & { r?: number } = {}): this { return this.fill(rect(x, y, w, h, o.r ?? 4), [x - 8, y - 8, x + w + 8, y + h + 8], color, o); }
  area(p: P[], color: string, o: Wet = {}): this { const xs = p.map((q) => q[0]), ys = p.map((q) => q[1]); return this.fill(poly(...p), [Math.min(...xs) - 8, Math.min(...ys) - 8, Math.max(...xs) + 8, Math.max(...ys) + 8], color, o); }
  /** A pencil or brush line through points; it presses harder in the middle and is broken by the grain. */
  line(p: P[], color = '#4a4450', width = 2, a = 0.85, dry = 0.55): this {
    const [r, g, b] = rgb(color), { data, w, h, ox, oy } = this;
    for (let s = 0; s + 1 < p.length; s++) {
      const [x0, y0] = p[s], [x1, y1] = p[s + 1], m = width + 3, f = rod(x0, y0, x1, y1, width / 2);
      for (let y = Math.max(0, Math.floor(Math.min(y0, y1) - m)); y < Math.min(h, Math.max(y0, y1) + m); y++) for (let x = Math.max(0, Math.floor(Math.min(x0, x1) - m)); x < Math.min(w, Math.max(x0, x1) + m); x++) {
        const n = look(grain, x * 1.7 + oy, y * 1.7 + ox), d = f(x + 0.5 + (look(cloud, x * 3 + ox, y * 3) - 0.5) * 2.4, y + 0.5 + (look(cloud, y * 3 + oy, x * 3) - 0.5) * 2.4);
        if (d > 0.8) continue;
        const k = Math.min(1, (0.8 - d) / 1.4) * a * (1 - dry * Math.max(0, n * 1.8 - 0.55)), i = (y * w + x) * 4, was = data[i + 3] / 255, out = Math.max(k + was * (1 - k), 0.001), old = was * (1 - k);
        data[i] = (r * k + data[i] * old) / out; data[i + 1] = (g * k + data[i + 1] * old) / out; data[i + 2] = (b * k + data[i + 2] * old) / out; data[i + 3] = out * 255;
      }
    }
    return this;
  }
  loop(cx: number, cy: number, rx: number, ry: number, color = '#4a4450', width = 2, a = 0.85, from = 0, to = 6.4): this { const p: P[] = []; for (let i = 0; i <= 26; i++) { const t = from + (to - from) * i / 26; p.push([cx + Math.cos(t) * rx * (1 + 0.02 * Math.sin(i)), cy + Math.sin(t) * ry]); } return this.line(p, color, width, a); }
  /** Paper: off-white, with its own tooth. */
  paper(color = '#fbf6ea', deep = 0.05): this { const [r, g, b] = rgb(color), { data } = this; for (let i = 0, y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++, i += 4) { const k = 1 - deep * (look(grain, x, y) * 0.9 + look(cloud, x, y) * 0.6); data[i] = r * k; data[i + 1] = g * k; data[i + 2] = b * k; data[i + 3] = 255; } return this; }
  pixels(): { width: number; height: number; data: Uint8ClampedArray } { return { width: this.w, height: this.h, data: this.data }; }
}
