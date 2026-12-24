// Every sprite of the game, painted cell by cell. One centimetre of the lake is two cells, so what looks too wide is too wide.
// A drawn picture with the same name in PICTURES takes the place of the painted one (it is read back into cells).
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { FISH, GUESTS } from './rules';

export const PICTURES: Record<string, string> = {};
export const CM = 2;
/** The whole game has these colours and mixtures of neighbours. */
export const PAL = {
  void: '#04060d', deep: '#0a1526', water: '#12314a', shoal: '#1f5870', ice: '#8fc3cf', snow: '#e4f1ee', wood0: '#24140f', wood1: '#43261a', wood2: '#6e4026', wood3: '#9c6338', lamp: '#ffc65a', glow: '#fff1bd', red: '#c4422f', red2: '#7d2527', skin: '#e2a679', dead0: '#2c4743', dead1: '#5b8076', dead2: '#9dbfae', brass: '#b98a3c', iron: '#39414f', night: '#0c1430', text: '#f3e6c4',
};
export const rgb = (c: string): number => parseInt(c.slice(1), 16);
export const mix = (a: number, b: number, t: number): number => { const f = (s: number): number => Math.round(((a >> s) & 255) + (((b >> s) & 255) - ((a >> s) & 255)) * t); return (f(16) << 16) | (f(8) << 8) | f(0); };
const P = Object.fromEntries(Object.entries(PAL).map(([k, v]) => [k, rgb(v)])) as Record<keyof typeof PAL, number>;
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
export const grid = (x: number, y: number): number => (BAYER[((y & 3) << 2) | (x & 3)] + 0.5) / 16;

/** Cells: colour in the low 24 bits, bit 24 = there is something, bit 25 = shines by itself. */
export class Sprite {
  readonly c: Uint32Array;
  constructor(readonly w: number, readonly h: number) { this.c = new Uint32Array(w * h); }
  set(x: number, y: number, col: number, shine = false): void { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.c[y * this.w + x] = col | (shine ? 0x3000000 : 0x1000000); }
  get(x: number, y: number): number { return x >= 0 && y >= 0 && x < this.w && y < this.h ? this.c[y * this.w + x] : 0; }
  rect(x: number, y: number, w: number, h: number, col: number, shine = false): this { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.set(x + i, y + j, col, shine); return this; }
  /** An ellipse shaded from the upper left through the given colours, light first, in a dot pattern. */
  ell(cx: number, cy: number, rx: number, ry: number, cols: number[], shine = false): this {
    for (let y = Math.floor(cy - ry); y <= cy + ry; y++) for (let x = Math.floor(cx - rx); x <= cx + rx; x++) { const u = (x - cx) / rx, v = (y - cy) / ry, d = u * u + v * v; if (d > 1) continue; const t = Math.max(0, Math.min(0.999, 0.42 + u * 0.28 + v * 0.42)) * cols.length, k = Math.floor(t), f = t - k; this.set(x, y, cols[Math.min(cols.length - 1, k + (f > 0.5 + grid(x, y) * 0.5 ? 1 : 0))], shine); } return this;
  }
  line(x0: number, y0: number, x1: number, y1: number, w: number, col: number): this { const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0)) + 1; for (let i = 0; i <= n; i++) { const x = x0 + ((x1 - x0) * i) / n, y = y0 + ((y1 - y0) * i) / n; for (let a = 0; a < w; a++) for (let b = 0; b < w; b++) this.set(x + a - (w - 1) / 2, y + b - (w - 1) / 2, col); } return this; }
  /** A dark rim around everything painted so far. */
  rim(col: number): this { const s = this.c.slice(), { w, h } = this, on = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < w && y < h && s[y * w + x] > 0; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (!on(x, y) && (on(x - 1, y) || on(x + 1, y) || on(x, y - 1) || on(x, y + 1))) this.set(x, y, col); return this; }
  put(o: Sprite, x: number, y: number): this { for (let j = 0; j < o.h; j++) for (let i = 0; i < o.w; i++) { const v = o.c[j * o.w + i]; if (v) this.set(x + i, y + j, v & 0xffffff, v > 0x1ffffff); } return this; }
  /** A quarter turn, head up. */
  up(): Sprite { const o = new Sprite(this.h, this.w); for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) o.c[(this.w - 1 - x) * o.w + y] = this.c[y * this.w + x]; return o; }
  flip(): Sprite { const o = new Sprite(this.w, this.h); for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) o.c[y * this.w + this.w - 1 - x] = this.c[y * this.w + x]; return o; }
  small(k: number): Sprite { const o = new Sprite(Math.ceil(this.w * k), Math.ceil(this.h * k)); for (let y = 0; y < o.h; y++) for (let x = 0; x < o.w; x++) o.c[y * o.w + x] = this.get(Math.floor((x + 0.5) / k), Math.floor((y + 0.5) / k)); return o; }
}
const rnd = (n: number): number => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };

// ───────── Fish: exactly as high as they are wide in the rules ─────────
const SHAPE = [{ long: 46, back: 0x4e8792, side: 0xa9d3d2, belly: 0xe9f4ea }, { long: 50, back: 0x7f99a2, side: 0xd3e2de, belly: 0xf6faf2 }, { long: 66, back: 0x4e5b36, side: 0x9c9a55, belly: 0xe3d9a4 }, { long: 82, back: 0x2f5648, side: 0x6f9a62, belly: 0xe8d58e }, { long: 98, back: 0x6b3a22, side: 0xc07d3a, belly: 0xf0c987 }, { long: 128, back: 0x2b2740, side: 0x5c5478, belly: 0xb8a9b6 }];
function fish(i: number, shut = 0): Sprite {
  const S = SHAPE[i], h = FISH[i].width * CM, w = S.long, s = new Sprite(w + 2, h + 2), tail = Math.round(w * 0.2), body = w - tail, half = h / 2 - (i > 1 ? h * 0.1 : 0.5), cy = 1 + h / 2 + (i > 1 ? h * 0.05 : 0);
  const at = (t: number): number => { const nose = i === 5 ? 0.62 : i === 0 ? 0.35 : 0.5; return half * Math.pow(Math.sin(Math.PI * Math.min(1, Math.pow(t, 0.72) * 0.93 + 0.035)), nose + (t < 0.4 ? 0.35 : 0)); }; // t: 0 tail root, 1 nose
  const dark = mix(S.back, P.void, 0.45);
  for (let x = 0; x < tail + 4; x++) { const f = 1 - x / (tail + 4), r = half * (0.24 + 0.72 * f * f); for (let y = -r; y <= r; y++) { if (f > 0.62 && Math.abs(y) < (f - 0.62) * half * 1.3) continue; s.set(1 + x, cy + y, (Math.floor(y + 99) % 3 === 0 ? dark : S.back)); } }
  const fin = (x0: number, x1: number, top: boolean, hgt: number): void => { for (let x = x0; x < x1; x++) { const t = (x - x0) / (x1 - x0), e = at((x - tail) / body), r = hgt * Math.sin(Math.PI * Math.pow(t, 0.7)) * (0.8 + 0.2 * (x & 1)); for (let y = 0; y < r + 2; y++) s.set(1 + x, top ? cy - e - y + 1 : cy + e + y - 1, x % 3 ? S.back : dark); } };
  if (i > 0) { fin(tail + body * 0.28, tail + body * 0.72, true, h / 2 - half + 2); fin(tail + body * 0.2, tail + body * 0.42, false, h * 0.07 + 1); }
  for (let x = 0; x < body; x++) { const r = at(x / body); for (let y = -r; y <= r; y++) {
    const v = y / Math.max(1, half), g = grid(1 + tail + x, cy + y), t = v + 0.12 * Math.sin(x * 0.2); let c = t < -0.42 + g * 0.34 ? S.back : t < 0.3 + g * 0.42 ? S.side : S.belly;
    if (i > 1 && x < body * 0.7 && c === S.side && ((x + (Math.floor(y) & 2)) & 3) === 0 && (Math.floor(y) & 1) === 0) c = mix(S.side, S.back, 0.45);
    if (i === 2 && x < body * 0.75 && v < 0.35 && rnd(Math.floor(x / 5) * 7 + Math.floor((y + 80) / 5) * 13) > 0.66) c = dark; if (i === 3 && x < body * 0.75 && v < 0.4 && Math.floor(x / 6 + Math.sin(y * 0.2)) % 2 === 0) c = c === S.belly ? S.side : S.back;
    if (i === 5 && rnd(Math.floor(x / 6) * 3 + Math.floor((y + 90) / 6) * 17) > 0.8 && v < 0.5) c = mix(c, P.void, 0.35); s.set(1 + tail + x, cy + y, c);
  } }
  const ex = 1 + tail + body * (i === 5 ? 0.88 : 0.86), ey = cy - half * (i === 5 ? 0.2 : 0.18), er = Math.max(1.6, h * (i === 5 ? 0.045 : 0.075)), gx = tail + body * 0.72; for (let y = -half * 0.62; y < half * 0.62; y++) s.set(1 + gx - Math.cos((y / half) * 1.8) * 3 + 3, cy + y, dark);
  if (shut) s.line(ex - er, ey, ex + er, ey, 1, P.void); else { s.ell(ex, ey, er + 1, er + 1, [P.glow, i > 3 ? P.lamp : P.snow]); s.ell(ex + 0.5, ey, er * 0.55, er * 0.6, [P.void]); }
  const my = cy + half * 0.22; s.line(tail + body * 0.93, my, tail + body * 1.02, my - 1, 1, dark); if (i === 0) s.line(tail + body - 3, cy, w, cy, 1, S.side);
  if (i > 0) { const px = tail + body * 0.58; for (let k = 0; k < h * 0.16; k++) s.line(px - k * 0.9, cy + half * 0.25 + k * 0.5, px - k * 0.2, cy + half * 0.25 + k, 1, k % 2 ? S.back : dark); }
  if (i === 5) for (const [dy, l] of [[0.3, 26], [0.42, 20]]) for (let k = 0; k < l; k++) s.set(tail + body * 0.95 - k * 0.5, cy + half * dy + k * 0.7 + Math.sin(k * 0.4) * 1.5, k % 4 ? S.belly : S.side);
  return s;
}

// ───────── The guests: only ever the part that is in the hole ─────────
const FLESH = [P.dead2, P.dead1, P.dead1, P.dead0];
function finger(): Sprite {
  const w = GUESTS[0].width * CM, s = new Sprite(w, 150); for (let y = 0; y < 150; y++) { const knuckle = Math.exp(-Math.pow((y - 46) / 7, 2)) + Math.exp(-Math.pow((y - 100) / 8, 2)), r = (w / 2 - 0.5) * Math.min(1, Math.sqrt(1 - Math.pow(Math.max(0, 1 - y / 11), 2))) * (0.86 + 0.14 * knuckle); for (let x = -r; x <= r; x++) { const v = x / r, g = grid(x + w / 2, y); let c = v + g * 0.5 < 0.02 ? P.dead2 : v + g * 0.4 < 0.75 ? P.dead1 : P.dead0; if (knuckle > 0.5 && (y % 4 === 0) && Math.abs(v) < 0.6) c = P.dead0; s.set(w / 2 - 0.5 + x, y, c); } }
  for (let y = 3; y < 19; y++) for (let x = -5; x <= 4; x++) if (Math.hypot(x / 5.4, (y - 12) / 9.5) < 1) s.set(w / 2 + x, y, y < 7 ? 0xd8cfae : (x + y) % 5 === 0 ? 0x8a8168 : 0xb7ab86); return s;
}
function palm(): Sprite {
  const w = GUESTS[1].width * CM, s = new Sprite(w, 170); s.ell(w / 2 - 0.5, 60, w / 2 - 1, 22, FLESH); for (let y = 66; y < 170; y++) { const r = 10 + 4 * Math.exp(-Math.pow((y - 70) / 14, 2)) + (y > 110 ? (y - 110) * 0.05 : 0); for (let x = -r; x <= r; x++) s.set(w / 2 + x, y, x / r + grid(x + 40, y) * 0.5 < 0 ? P.dead2 : x / r < 0.55 ? P.dead1 : P.dead0); if (y % 23 === 0) s.line(w / 2 - 6, y, w / 2 + 4, y + 2, 1, P.dead0); }
  const F = [[3.5, 40, 12], [10, 26, 3], [17, 24, 0], [24, 27, 4], [30, 42, 16]] as const; for (const [x, l, y0] of F) { for (let y = y0; y < y0 + l + 14; y++) { const r = 3.1 * Math.min(1, 0.55 + (y - y0) / 6) + (Math.abs(y - y0 - 15) < 2 ? 0.7 : 0); for (let k = -r; k <= r; k++) s.set(x + k, y, k < -0.6 ? P.dead2 : k < 1.6 ? P.dead1 : P.dead0); } s.rect(x - 1, y0 + 1, 3, 5, 0xb7ab86); } s.line(8, 52, 26, 56, 1, P.dead0); s.line(9, 62, 24, 70, 1, P.dead0); return s;
}
function face(): Sprite {
  const w = GUESTS[2].width * CM, s = new Sprite(w, 150); s.ell(w / 2 - 0.5, 40, w / 2 - 0.5, 40, [0xd7e8d2, P.dead2, P.dead2, P.dead1, P.dead0]); for (let y = 44; y < 150; y++) { const r = y < 78 ? 25 - (y - 44) * 0.36 : 12.5; for (let x = -r; x <= r; x++) s.set(w / 2 - 0.5 + x, y, x / r + grid(x + 40, y) * 0.5 < 0.1 ? P.dead2 : x / r < 0.6 ? P.dead1 : P.dead0); }
  for (const d of [-1, 1]) { s.ell(w / 2 - 0.5 + d * 10.5, 36, 7, 8.5, [P.dead0, P.void, P.void]); s.ell(w / 2 - 0.5 + d * 10.5, 38, 4.5, 6, [P.void]); s.set(w / 2 - 0.5 + d * 10.5, 38, P.glow, true); s.set(w / 2 - 0.5 + d * 10.5 + 1, 38, P.lamp, true); } s.rect(w / 2 - 2, 49, 1, 3, P.dead0); s.rect(w / 2 + 1, 49, 1, 3, P.dead0); s.line(w / 2 - 9, 62, w / 2 + 8, 62, 2, P.void); s.line(w / 2 - 11, 60, w / 2 - 9, 62, 1, P.dead0); s.line(w / 2 + 8, 62, w / 2 + 11, 60, 1, P.dead0);
  for (let i = 0; i < 9; i++) { const x = 5 + i * 5; for (let y = 0; y < 26 + (i % 3) * 20 + (i === 0 || i === 8 ? 50 : 0) - (i > 1 && i < 7 ? 18 : 0); y++) if (s.get(x, y) || i === 0 || i === 8) s.set(x + Math.sin(y * 0.16 + i) * 1.6, y, i % 2 ? P.void : 0x10201f); } return s;
}
function shoulder(): Sprite {
  const w = GUESTS[3].width * CM, s = new Sprite(w, 160), C = [0x3c5a58, 0x24403f, 0x172b2e, 0x0d1a20]; s.ell(w / 2 - 0.5, 42, w / 2 - 0.5, 42, C); for (let y = 42; y < 160; y++) for (let x = 0; x < w; x++) s.set(x, y, x < 8 + grid(x, y) * 10 ? C[0] : x < 30 + grid(x, y) * 16 ? C[1] : x < 48 + grid(x, y) * 12 ? C[2] : C[3]);
  for (let i = 0; i < 60; i++) { const x = rnd(i) * w, y = 10 + rnd(i + 90) * 140, l = 5 + rnd(i + 40) * 12; for (let k = 0; k < l; k++) if (s.get(x + Math.sin(k * 0.5), y + k)) s.set(x + Math.sin(k * 0.5) * 1.4, y + k, i % 3 ? C[3] : 0x4f716d); } for (let i = 0; i < 6; i++) s.line(20 + i * 3, 30 + i * 11, 34 + i * 2, 26 + i * 11, 1, 0x4f716d); return s;
}
/** It wears a fish on its end, sewn on. */
function mimic(): Sprite {
  const f = fish(2, 1).up(), s = new Sprite(40, 170), x0 = Math.round((40 - f.w) / 2); for (let y = 54; y < 170; y++) { const c = 20 + Math.sin(y * 0.09) * 4, r = 3.4 + (y % 17 < 3 ? 1.2 : 0); for (let x = -r; x <= r; x++) s.set(c + x, y, x < -0.5 ? P.dead2 : x < 1.6 ? P.dead1 : P.dead0); } s.put(f, x0, 0); for (let i = 0; i < 9; i++) { s.line(12 + (i % 2) * 2, 18 + i * 5, 18 + (i % 2) * 2, 20 + i * 5, 1, P.snow); } for (const d of [-1, 1]) s.line(20 + d * 2, 62, 20 + d * 9, 50, 2, P.dead1); return s;
}

// ───────── The one who sits here ─────────
type Pose = 'sit' | 'pull' | 'saw' | 'pour' | 'store' | 'fear';
function keeper(pose: Pose, step = 0): Sprite {
  const s = new Sprite(66, 76), RED = [0xe06a48, P.red, P.red2, 0x4a161d], FUR = [P.snow, 0xc9c0a8, 0x8e8069], BOOT = [P.wood3, P.wood2, P.wood0], lean = pose === 'saw' ? 6 + step * 3 : pose === 'pour' ? 8 : pose === 'pull' ? -4 : pose === 'fear' ? -5 : 0, x = 24 + lean, y = pose === 'saw' ? 6 : 0;
  // Crate, legs, coat, head in the hood, arms.
  if (pose !== 'saw') { s.rect(8, 56, 28, 20, P.wood2); for (let i = 0; i < 3; i++) s.rect(8, 56 + i * 7, 28, 1, P.wood0); s.rect(8, 56, 2, 20, P.wood3); s.rect(34, 56, 2, 20, P.wood1); }
  if (pose === 'saw') { s.ell(20, 66, 13, 7, [0x3e4a63, 0x2b3347, 0x1a2030]); s.ell(9, 71, 7, 4, BOOT); s.ell(34, 70, 6, 5, [0x3e4a63, 0x2b3347]); s.rect(29, 71, 13, 5, P.wood2); } else { s.ell(31, 58, 12, 6, [0x3e4a63, 0x2b3347, 0x1a2030]); s.rect(37, 58, 7, 13, 0x2b3347); s.rect(37, 58, 2, 13, 0x3e4a63); s.rect(36, 68, 13, 7, P.wood2); s.rect(36, 68, 13, 2, 0xc9c0a8); s.rect(36, 74, 13, 2, P.wood0); }
  s.ell(x - 1, y + 43, 15, 18, RED); s.rect(x - 14, y + 55, 26, 3, 0xc9c0a8); s.rect(x + 3, y + 32, 1, 22, P.red2); for (let i = 0; i < 3; i++) s.set(x + 5, y + 36 + i * 6, P.lamp);
  s.ell(x + 1, y + 18, 14.5, 14.5, RED); s.ell(x + 5, y + 19, 11, 11.5, FUR); s.ell(x + 7, y + 20, 8, 8.5, [0xf3c79a, P.skin, 0xc48257]); const ey = y + 19; if (pose === 'fear') { s.ell(x + 5, ey, 2, 2.4, [P.snow]); s.ell(x + 12, ey, 2, 2.4, [P.snow]); s.set(x + 6, ey, P.void); s.set(x + 13, ey, P.void); s.ell(x + 9, ey + 6, 1.5, 1.7, [P.void]); } else { s.rect(x + 4, ey - 1, 2, 3, P.void); s.rect(x + 11, ey - 1, 2, 3, P.void); s.rect(x + 7, ey + 5, 3, 1, 0x8d4a33); } s.ell(x + 3, ey + 4, 1.6, 1, [0xe58a68]); s.ell(x + 13, ey + 4, 1.4, 1, [0xe58a68]);
  const arm = (x0: number, y0: number, x1: number, y1: number): void => { s.line(x0, y0, x1, y1, 8, P.red); s.line(x0 - 1, y0 - 2, x1 - 1, y1 - 2, 2, 0xe06a48); s.line(x0, y0 + 3, x1, y1 + 3, 2, P.red2); s.ell(x1 + 3, y1, 4.6, 4.6, [0x5b6b86, 0x3e4a63, 0x1a2030]); };
  if (pose === 'saw') arm(x + 2, y + 37, 46 + step * 3, 48 + step * 5); else if (pose === 'pour') arm(x + 4, 36, 50, 30); else if (pose === 'pull') arm(x + 4, 36, 32, 20 + step * 3); else if (pose === 'fear') arm(x + 2, 38, x + 14, 32); else if (pose === 'store') arm(x + 4, 38, 48, 52); else arm(x + 4, 38, 41, 44); return s.rim(0x1a0d10);
}

// ───────── Things ─────────
function rod(): Sprite { const s = new Sprite(62, 46); for (let i = 0; i <= 60; i++) s.set(i, 44 - i * 0.55 - Math.pow(i / 60, 3) * 8 + Math.pow(i / 60, 8) * 10, i < 14 ? P.wood3 : i % 9 < 2 ? P.lamp : P.wood2); s.rect(0, 43, 8, 2, P.wood3); s.ell(12, 41, 3, 3, [P.brass, P.iron]); return s; }
function saw(): Sprite { const s = new Sprite(16, 66); s.rect(2, 0, 11, 3, P.wood3); s.rect(2, 3, 11, 1, P.wood0); for (let y = 4; y < 66; y++) { s.rect(5, y, 6, 1, y % 9 < 2 ? 0x9fb0ba : 0x748592); s.set(4, y, P.iron); if (y % 3 !== 2) s.set(11, y, 0xc6d4d6); if (y % 3 === 0) s.set(12, y, 0xc6d4d6); } return s; }
function pail(full = 1): Sprite { const s = new Sprite(24, 24); if (full) s.ell(11.5, 7, 9, 6, [P.snow, P.snow, P.ice]); for (let y = 7; y < 23; y++) { const r = 10 - (y - 7) * 0.16; for (let x = -r; x < r; x++) s.set(12 + x, y, x < -r * 0.4 ? 0x8b9aa8 : x < r * 0.5 ? 0x5f6d7d : P.iron); } s.rect(2, 7, 20, 1, 0xaebcc4); s.rect(3, 15, 18, 1, P.iron); return s.rim(0x10131b); }
function tub(full = 0): Sprite { const s = new Sprite(40, 34); if (full) for (let i = 0; i < 4 + full * 3; i++) { const f = fish(i % 3).small(0.5).up(); s.put(f, 4 + ((i * 7) % 24), Math.max(0, 8 - full * 2 + (i % 3) * 2)); } for (let y = 10; y < 33; y++) for (let x = 2; x < 38; x++) s.set(x, y, (x - 2) % 7 === 6 ? P.wood0 : x < 10 ? P.wood3 : x < 28 ? P.wood2 : P.wood1); for (const y of [14, 27]) s.rect(2, y, 36, 2, P.iron); s.rect(2, 10, 36, 1, P.wood3); return s.rim(P.wood0); }
function lantern(lit = 1): Sprite { const s = new Sprite(26, 40); s.rect(12, 0, 2, 7, P.iron); s.rect(8, 6, 10, 2, P.brass); s.rect(5, 8, 16, 3, P.brass); s.rect(6, 11, 14, 20, lit ? P.lamp : 0x26303c, !!lit); if (lit) { s.ell(13, 21, 6, 8.5, [P.glow, P.glow, P.lamp], true); s.ell(13, 23, 2.5, 5, [0xffffff], true); } else { s.line(10, 14, 9, 26, 1, 0x4a5766); s.rect(12, 26, 2, 4, P.void); } for (const x of [5, 12, 19]) if (x !== 12) s.rect(x, 11, 2, 20, P.iron); s.rect(4, 31, 18, 3, P.brass); s.rect(7, 34, 12, 2, P.iron); return s; }
function float(): Sprite { const s = new Sprite(9, 17); s.rect(4, 0, 1, 5, P.snow); s.ell(4, 8, 4, 4, [0xff8a63, P.red]); for (let y = 9; y < 13; y++) for (let x = 0; x < 9; x++) if (Math.hypot(x - 4, y - 8) < 4.4) s.set(x, y, P.snow); s.rect(4, 13, 1, 4, P.wood3); return s; }
function hook(): Sprite { const s = new Sprite(7, 10); s.rect(3, 0, 1, 7, 0xc6d4d6); s.line(3, 7, 5, 8, 1, 0xc6d4d6); s.set(6, 6, 0xc6d4d6); s.set(6, 7, 0xc6d4d6); s.ell(1.5, 6, 1.5, 2, [P.red]); return s; }
function scissors(): Sprite { const s = new Sprite(24, 24); s.line(4, 2, 15, 15, 2, 0xc6d4d6); s.line(19, 2, 8, 15, 2, 0x8b9aa8); for (const x of [6, 17]) { s.ell(x, 18, 4.5, 4.5, [P.red]); for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) if (i * i + j * j < 6) s.c[(18 + j) * 24 + x + i] = 0; } return s; }
function shovel(): Sprite { const s = new Sprite(24, 24); s.line(20, 3, 11, 12, 2, P.wood3); s.line(18, 1, 22, 5, 2, P.wood2); s.ell(7, 16, 6, 5.5, [P.snow, P.ice]); s.line(4, 11, 12, 19, 3, 0x8b9aa8); return s; }
/** Signs of the five, as cut into the board. */
function sign(i: number): Sprite {
  const s = new Sprite(20, 20), c = P.glow; if (i === 0) { s.rect(8, 2, 5, 17, c); s.set(8, 2, 0); s.set(12, 2, 0); s.rect(9, 4, 3, 4, P.wood1); s.rect(8, 12, 4, 1, P.wood1); } else if (i === 1) { s.rect(4, 9, 11, 9, c); for (const [x, y] of [[4, 4], [7, 2], [10, 2], [13, 4]]) s.rect(x, y, 2, 8, c); s.line(16, 8, 14, 13, 2, c); } else if (i === 2) { s.ell(9.5, 9.5, 7.5, 8.5, [c]); s.rect(5, 7, 3, 4, P.wood1); s.rect(11, 7, 3, 4, P.wood1); s.rect(7, 14, 5, 1, P.wood1); } else if (i === 3) { s.ell(9.5, 18, 9.5, 11, [c]); s.rect(0, 19, 20, 1, 0); s.line(5, 13, 8, 10, 1, P.wood1); } else { for (let x = 2; x < 14; x++) { const r = 4.5 * Math.sin((Math.PI * (x - 1)) / 13); for (let y = -r; y <= r; y++) s.set(x, 10 + y, c); } s.line(14, 10, 18, 5, 2, c); s.line(14, 10, 18, 15, 2, c); s.line(5, 7, 5, 13, 1, P.wood1); s.line(8, 6, 8, 14, 1, P.wood1); } return s;
}
function item(i: number): Sprite {
  if (i === 0) { const s = new Sprite(28, 24); s.rect(0, 9, 22, 6, 0x8b9aa8); for (let x = 0; x < 22; x++) s.rect(x, 15, 1, x % 3 ? 2 : 1, 0xc6d4d6); s.rect(20, 5, 8, 13, P.wood3); s.rect(23, 9, 2, 5, P.wood0); return s.rim(0x10131b); } if (i === 1) return pail();
  if (i === 2) { const s = new Sprite(24, 24); s.rect(10, 6, 3, 18, P.wood3); s.line(11, 6, 3, 1, 3, P.wood3); s.line(11, 6, 20, 1, 3, P.wood3); s.rect(4, 20, 16, 4, P.wood2); return s.rim(0x10131b); } if (i === 3) { const s = tub().small(0.62); for (let x = 1; x < 24; x += 3) s.rect(x, 12 + (x % 2), 2, 2, 0xc6d4d6); return s; }
  const s = new Sprite(24, 24); s.ell(11, 12, 7, 7, [P.glow, P.lamp, P.brass], true); s.rect(10, 2, 2, 4, 0xc6d4d6); s.line(11, 19, 15, 22, 1, 0xc6d4d6); s.line(15, 22, 17, 18, 1, 0xc6d4d6); return s;
}
/** The dog sledge and Tang, who counts windows. */
function sledge(): Sprite {
  const s = new Sprite(120, 60); s.line(44, 52, 104, 52, 2, P.wood3); s.line(104, 52, 110, 46, 2, P.wood3); for (const x of [52, 74, 96]) s.rect(x, 44, 2, 8, P.wood2); s.rect(48, 42, 54, 3, P.wood3); s.rect(52, 28, 20, 14, P.wood2); s.rect(52, 28, 20, 2, P.wood3); s.ell(84, 36, 10, 8, [0x8a6a4a, P.wood2, P.wood1]); s.rect(83, 27, 3, 4, P.wood3);
  s.ell(40, 34, 9, 13, [0x5f8f86, 0x3a665f, 0x203b3a]); s.rect(34, 45, 5, 9, 0x2b3347); s.rect(42, 45, 5, 9, 0x2b3347); s.ell(41, 16, 9, 9, [0x5f8f86, 0x3a665f]); s.ell(39, 18, 6.5, 6.5, [0xf3c79a, P.skin]); s.rect(35, 17, 2, 2, P.void); s.rect(41, 17, 2, 2, P.void); s.rect(37, 22, 4, 1, 0x8d4a33); s.rect(32, 11, 18, 3, P.snow); s.line(34, 32, 26, 38, 5, 0x3a665f);
  for (const [x, c] of [[12, 0x8d98a5], [100, 0]] as const) if (c) { s.ell(x, 42, 11, 6, [0xd6dde0, c, 0x4c5563]); s.ell(x - 9, 34, 5.5, 5, [0xd6dde0, c]); s.line(x - 12, 30, x - 11, 27, 2, 0x4c5563); s.line(x - 6, 30, x - 5, 27, 2, 0x4c5563); s.set(x - 11, 34, P.void); s.set(x - 14, 36, P.void); for (const k of [-7, -3, 5, 8]) s.rect(x + k, 46, 2, 8, 0x4c5563); s.line(x + 10, 40, x + 14, 33, 3, c); } s.line(24, 40, 50, 46, 1, P.wood0); return s.rim(0x10131b);
}
function hut(lit = 1): Sprite { const s = new Sprite(34, 28); s.rect(5, 12, 24, 15, P.wood1); for (let y = 12; y < 27; y += 4) s.rect(5, y, 24, 1, P.wood0); for (let i = 0; i < 12; i++) s.rect(16 - i * 1.4 - 2, 1 + i, i * 2.8 + 4, 1, i > 8 ? P.ice : P.snow); s.rect(20, 15, 6, 6, lit ? P.lamp : P.void, !!lit); if (lit) s.rect(21, 16, 2, 4, P.glow, true); s.rect(8, 16, 7, 11, P.wood0); s.rect(24, 0, 4, 7, P.iron); return s; }
function radio(): Sprite { const s = new Sprite(26, 18); s.rect(1, 4, 24, 13, P.wood2); s.rect(1, 4, 24, 1, P.wood3); for (let y = 7; y < 15; y += 2) s.rect(3, y, 11, 1, P.wood0); s.rect(16, 7, 7, 3, P.lamp, true); s.ell(19, 13, 2, 2, [P.brass]); s.line(22, 4, 25, 0, 1, 0x8b9aa8); return s.rim(P.wood0); }
function hand(): Sprite { const s = new Sprite(20, 24); s.rect(7, 1, 4, 14, 0xffffff, true); s.rect(3, 10, 14, 11, 0xffffff, true); s.rect(11, 8, 3, 5, 0xffffff, true); s.rect(14, 9, 3, 5, 0xffffff, true); s.rect(1, 11, 3, 6, 0xffffff, true); return s.rim(P.void); }
function lock(): Sprite { const s = new Sprite(14, 16); s.ell(6.5, 6, 5, 6, [0x8b9aa8]); s.ell(6.5, 6, 2.6, 3.6, [P.void]); s.rect(1, 7, 12, 9, P.brass); s.rect(6, 10, 2, 3, P.void); return s; }

// ───────── Whole pictures behind everything (180 cells wide) ─────────
export const TOP = 150, THICK = 26, UNDER = TOP + THICK, SW = 180, SH = 320, MID = 90;
function room(): Sprite {
  const s = new Sprite(SW, SH); for (let y = 0; y < TOP; y++) for (let x = 0; x < SW; x++) { const b = Math.floor(x / 18), g = rnd(b * 3.1), n = rnd(b * 9 + Math.floor(y / 3 + Math.sin(x * 0.5) * 0.8) * 31); s.set(x, y, x % 18 === 0 ? P.wood0 : mix(mix(P.wood1, P.wood2, 0.35 + g * 0.35), n > 0.8 ? P.wood0 : P.wood2, n > 0.8 ? 0.4 : 0.1)); }
  for (const [x, y] of [[26, 60], [62, 108], [118, 40], [154, 96], [100, 88]]) { s.ell(x, y, 3, 2, [P.wood0]); s.ell(x, y, 1.4, 0.8, [P.wood2]); } s.rect(0, 0, SW, 7, P.wood0); s.rect(0, 7, SW, 2, P.wood3); for (const x of [0, 176]) s.rect(x, 0, 4, TOP, P.wood0);
  // Window: night, snow, two other huts.
  s.rect(118, 34, 48, 40, P.wood3); s.rect(121, 37, 42, 34, P.night); for (let i = 0; i < 16; i++) s.set(122 + rnd(i) * 40, 38 + rnd(i + 30) * 20, 0xaebcd8, true); for (let x = 121; x < 163; x++) s.rect(x, 61 + Math.sin(x * 0.14) * 1.6, 1, 10 - Math.sin(x * 0.14) * 1.6, x % 3 ? 0x51708f : 0x5f80a0); for (const [x, y] of [[128, 58], [151, 60]]) { s.rect(x, y, 7, 5, P.wood0); s.line(x, y, x + 3, y - 3, 1, P.snow); s.line(x + 3, y - 3, x + 7, y, 1, P.snow); s.rect(x + 3, y + 1, 2, 2, P.lamp, true); } s.rect(141, 37, 2, 34, P.wood3); s.rect(121, 53, 42, 2, P.wood3); s.rect(116, 73, 52, 3, P.wood2); s.rect(118, 71, 48, 2, P.snow);
  s.rect(126, 104, 50, 3, P.wood3); s.rect(126, 107, 50, 1, P.wood0); s.put(radio(), 146, 86); s.rect(131, 95, 5, 9, 0x6f8f87); s.rect(132, 92, 3, 3, P.wood3); s.rect(138, 98, 6, 6, P.red2);
  // Ice floor and the slab cut open.
  for (let y = TOP - 4; y < UNDER; y++) for (let x = 0; x < SW; x++) { const d = y - TOP + 4 + Math.sin(x * 0.21) * 1.2 + Math.sin(x * 0.07) * 1.6; if (y < TOP && d < 1.5) continue; const t = Math.max(0, Math.min(1, d / THICK)); s.set(x, y, d < 4 ? P.snow : grid(x, y) > t ? P.ice : t > 0.8 && grid(x, y) < t - 0.45 ? P.water : P.shoal); } for (let i = 0; i < 26; i++) { const x = rnd(i + 5) * SW, y = TOP + 6 + rnd(i + 60) * 14; s.line(x, y, x + 3 + rnd(i) * 8, y + (rnd(i + 9) - 0.5) * 5, 1, i % 2 ? P.snow : P.shoal); }
  for (let y = UNDER; y < SH; y++) for (let x = 0; x < SW; x++) { const t = (y - UNDER) / (SH - UNDER), g = grid(x, y); s.set(x, y, t * 2.6 < g ? P.shoal : (t - 0.28) * 1.9 < g ? P.water : (t - 0.7) * 2.6 < g ? P.deep : P.void); } for (let i = 0; i < 70; i++) s.set(rnd(i + 300) * SW, UNDER + 6 + rnd(i + 400) * 140, 0x5d92a0); return s;
}
function outside(): Sprite {
  const s = new Sprite(SW, SH); for (let y = 0; y < 128; y++) for (let x = 0; x < SW; x++) s.set(x, y, y / 128 + 0.15 < grid(x, y) ? P.void : y / 128 - 0.55 < grid(x, y) * 0.7 ? P.night : 0x1b2a4e, true); for (let i = 0; i < 90; i++) s.set(rnd(i + 7) * SW, rnd(i + 77) * 100, i % 5 ? 0x7f8fb5 : P.glow, true); for (let x = 0; x < SW; x++) { const r = 100 - 10 * Math.sin(x * 0.03 + 1) - 5 * Math.sin(x * 0.09); s.rect(x, r, 1, 128 - r, x % 2 ? 0x18294a : 0x152442, true); }
  for (let y = 122; y < 142; y++) for (let x = 0; x < SW; x++) if (y > 125 + Math.sin(x * 0.06) * 2) s.set(x, y, y < 131 ? (grid(x, y) > 0.35 ? 0x8fb0cc : 0x6d8fb0) : grid(x, y) * 14 > y - 131 ? 0x4d7595 : P.shoal, true); for (let y = 142; y < SH; y++) for (let x = 0; x < SW; x++) { const t = (y - 142) / 178, g = grid(x, y); s.set(x, y, t * 5 < g ? P.shoal : (t - 0.12) * 3 < g ? P.water : (t - 0.45) * 2.6 < g ? P.deep : P.void, true); } return s;
}
export const MAKE: Record<string, () => Sprite> = { room, outside, 'keeper.sit': () => keeper('sit'), 'keeper.pull0': () => keeper('pull'), 'keeper.pull1': () => keeper('pull', 1), 'keeper.saw0': () => keeper('saw'), 'keeper.saw1': () => keeper('saw', 1), 'keeper.pour': () => keeper('pour'), 'keeper.store': () => keeper('store'), 'keeper.fear': () => keeper('fear'), 'guest.0': finger, 'guest.1': palm, 'guest.2': face, 'guest.3': shoulder, 'guest.4': mimic, rod, saw, pail: () => pail(), pail0: () => pail(0), tub0: () => tub(), tub1: () => tub(1), tub2: () => tub(2), lantern1: () => lantern(), lantern0: () => lantern(0), float, hook, scissors, shovel, sledge, hut: () => hut(), hut0: () => hut(0), hand, lock };
FISH.forEach((_, i) => { MAKE['fish.' + i] = () => fish(i); }); for (let i = 0; i < 5; i++) { MAKE['sign.' + i] = () => sign(i); MAKE['item.' + i] = () => item(i); }

const made = new Map<string, Sprite>();
/** The sprite of that name; `turn` 'up' for a fish on its way through the hole, 'left' for one swimming left. */
export function pic(ctx: Ctx, name: string, turn: '' | 'up' | 'left' = '', small = 1): Sprite {
  const id = `${name}|${turn}|${small}`, have = made.get(id); if (have) return have; let s: Sprite;
  if (small !== 1) s = pic(ctx, name, turn).small(small); else if (turn) { const o = pic(ctx, name); s = turn === 'up' ? o.up() : o.flip(); }
  else { s = MAKE[name](); if (PICTURES[name]) { const q = paint(ctx).read(name, s.w, s.h), o = new Sprite(s.w, s.h); for (let i = 0; i < o.c.length; i++) if (q.data[i * 4 + 3] > 127) o.c[i] = (q.data[i * 4] << 16) | (q.data[i * 4 + 1] << 8) | q.data[i * 4 + 2] | (s.c[i] & 0x2000000) | 0x1000000; s = o; } }
  made.set(id, s); return s;
}
