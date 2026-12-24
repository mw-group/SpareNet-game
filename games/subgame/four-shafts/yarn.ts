// The twenty yarns and how a cloth looks: every thread with its round back, its twist and the place where it dives under.
import { rgba } from './brush';
import { up, type Draft } from './cloth';
import type { PixelData } from '../../../engine/api/paint';

export const YARNS = ['#b03a3a', '#dd7338', '#e0a52e', '#8a5a35', '#7d8a3c', '#2f5f4c', '#6fae6a', '#6fb8c4', '#2f5f9e', '#24305c', '#8670b4', '#a8626a', '#d9a7ad', '#efe4cb', '#c9b48d', '#8d9196', '#2c2a30', '#9c4a30', '#f0b98a', '#b9bec2'];
export const NIGHT = '#27345f', MILK = '#f4ecd9';
const lum = (c: string): number => { const [r, g, b] = rgba(c); return 0.3 * r + 0.59 * g + 0.11 * b; };
/** The dark and the light of a sample: its own yarn and a quiet one beside it. */
export function pairOf(i: number): [string, string] { const y = YARNS[i % 20]; return lum(y) < 150 ? [y, MILK] : [i % 2 ? NIGHT : '#4a3440', y]; }
/** A cloth in pixels: `px` pixels to a thread, `across` threads wide and `along` rows long. `edge` cuts it to a shape, 0 outside, 1 inside. */
export function weave(d: Draft, dye: (warp: boolean, value: number) => string, across: number, along: number, px: number, edge?: (x: number, y: number) => number, fold = 0, down = px): PixelData {
  const W = across * px, H = Math.round(along * down), data = new Uint8ClampedArray(W * H * 4), n = d.t.length, m = d.p.length, warp = [...new Set(d.a)], cw: Record<number, number[]> = {}, cb: Record<number, number[]> = {}; for (const v of warp) cw[v] = rgba(dye(true, v)); for (const v of new Set(d.b)) cb[v] = rgba(dye(false, v));
  const lift = d.p.map((_, r) => d.t.map((_, c) => up(d, r, c))), dark = (c: number[]): number => (0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] < 130 ? 1 : 0);
  for (let y = 0; y < H; y++) { const R = Math.floor(y / down), r = R % m, v = (y - R * down + 0.5) / down; for (let x = 0; x < W; x++) {
    const C = Math.floor(x / px), c = C % n, u = (x - C * px + 0.5) / px, over = lift[r][c], col = over ? cw[d.a[c]] : cb[d.b[r]], a = over ? u : v, l = over ? v : u; let k = 0.72 + 0.4 * Math.sin(Math.PI * Math.min(1, Math.max(0, a)));
    const before = over ? lift[(r + m - 1) % m][c] : !lift[r][(c + n - 1) % n], after = over ? lift[(r + 1) % m][c] : !lift[r][(c + 1) % n]; if (!before && l < 0.3) k *= 0.62 + (l / 0.3) * 0.38; if (!after && l > 0.7) k *= 0.62 + ((1 - l) / 0.3) * 0.38;
    // Dark yarn has a coarse twist, light yarn a fine one, so that the two are told apart without their colours.
    if (px >= 6) { const q = (a * 1.1 + (over ? y : x) / px) * (dark(col) ? 2 : 4); k *= q - Math.floor(q) < (dark(col) ? 0.24 : 0.12) ? (dark(col) ? 1.22 : 0.93) : 1; }
    if (fold) k *= 1 + fold * Math.sin((x / W) * 9.4 + 0.6); const e = edge ? edge(x / W, y / H) : 1, i = (y * W + x) * 4; data[i] = col[0] * k; data[i + 1] = col[1] * k; data[i + 2] = col[2] * k; data[i + 3] = 255 * e;
  } }
  return { width: W, height: H, data };
}
const soft = (d: number, w = 0.008): number => Math.max(0, Math.min(1, d / w + 0.5));
const round = (x: number, y: number, a: number, b: number, c: number, d: number, r: number): number => { const X = Math.max(a + r - x, x - (c - r), 0), Y = Math.max(b + r - y, y - (d - r), 0); return r - Math.hypot(X, Y); };
/** The outlines of the six things one can make: scarf, tablecloth, book cover, cushion, curtain, wall hanging. In a square of one. */
export const CUTS: ((x: number, y: number) => number)[] = [
  (x, y) => { const l = Math.min(round(x, y, 0.24, 0.05, 0.46, 0.96, 0.02), 1), q = round(x, y, 0.52, 0.05, 0.74, 0.78, 0.02), top = Math.hypot((x - 0.49) / 0.25, (y - 0.12) / 0.09) < 1 ? 0.05 : -1, fr = (y > 0.9 && x < 0.5) || (y > 0.72 && x > 0.5) ? (Math.floor(x * 60) % 2 ? 1 : 0) : 1; return soft(Math.max(l, q, top)) * fr; },
  (x, y) => { const w = 0.34 + y * 0.12 + 0.02 * Math.sin(x * 34) * (y > 0.4 ? 1 : 0); return soft(Math.min(w - Math.abs(x - 0.5), y - 0.2, 0.86 + 0.02 * Math.sin(x * 34) - y)); },
  (x, y) => soft(round(x, y, 0.2, 0.08, 0.8, 0.92, 0.04)),
  (x, y) => { const q = 0.4 - 0.06 * (Math.cos((x - 0.5) * 6.2) + 0) * 0 - 0.05 * Math.cos((x - 0.5) * 3.6), p = 0.4 - 0.05 * Math.cos((y - 0.5) * 3.6); return soft(Math.min(q + 0.03 - Math.abs(y - 0.5), p + 0.03 - Math.abs(x - 0.5))); },
  (x, y) => { const s = x < 0.5 ? x : 1 - x; return soft(Math.min(s - 0.06, 0.42 - 0.12 * Math.exp(-(((y - 0.62) / 0.16) ** 2)) - s, y - 0.1, 0.94 + 0.012 * Math.sin(x * 60) - y)); },
  (x, y) => soft(Math.min(round(x, y, 0.22, 0.1, 0.78, 0.98, 0.01), 0.88 + 0.1 * (1 - Math.abs(((x - 0.22) / 0.14) % 1 - 0.5) * 2) - y)),
];
/** One crossing, large: the yarn on top, with its ends diving under where the neighbour takes over. */
export function crossing(color: string, over: boolean, before: boolean, after: boolean, W: number, H: number): PixelData {
  const data = new Uint8ClampedArray(W * H * 4), c = rgba(color), dark = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] < 130, lines = dark ? 2.2 : 5;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const a = ((over ? x / W : y / H) - 0.5) / 0.47, l = over ? y / H : x / W, i = (y * W + x) * 4; let k = 0.66 + 0.46 * Math.sqrt(Math.max(0, 1 - a * a)) - a * 0.07, w = 1; if (!before && l < 0.22) { const q = l / 0.22; k *= 0.55 + 0.45 * q; w = Math.min(w, Math.sqrt(1 - (1 - q) ** 2) + 0.12); } if (!after && l > 0.78) { const q = (1 - l) / 0.22; k *= 0.55 + 0.45 * q; w = Math.min(w, Math.sqrt(1 - (1 - q) ** 2) + 0.12); }
    const t = a * 0.9 + (l * (over ? H : W)) / W * lines, f = t - Math.floor(t), mark = Math.exp(-(((f - 0.5) / (dark ? 0.16 : 0.09)) ** 2)); k *= dark ? 1 + 0.3 * mark : 1 - 0.13 * mark; const e = Math.max(0, Math.min(1, (w - Math.abs(a)) * 16)), b = 34; data[i] = b * 1.1 * (1 - e) + c[0] * k * e; data[i + 1] = b * 0.9 * (1 - e) + c[1] * k * e; data[i + 2] = b * (1 - e) + c[2] * k * e; data[i + 3] = 255;
  }
  return { width: W, height: H, data };
}
