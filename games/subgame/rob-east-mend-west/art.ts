// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// Everything is a printed tin toy: enamel colours, one hard streak of light, dark seams, little wheels.
import { both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, Pic, poly, rgb, ringed, type RGB, type Shape } from './brush';
import { AIDS, FLAGS, KINDS, type Aid, type Kind } from './rules';

export const C = { ink: '#1c2745', sand: '#f0c878', dune: '#e0a952', teal: '#1b8d8a', red: '#d83f2f', cream: '#fff0cf', brass: '#d0912f', leaf: '#5d9a3c', slate: '#6f83a8', night: '#16204a', rose: '#e58f7a' };
/** Files that take the place of a painted picture: name → path under assets/. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Pic) => void }

export const STYLE = {
  ink: C.ink, dim: '#101936c8', ring: '#ffd45e', digits: false, least: 25, broad: 0.98,
  buttons: {
    main: { ink: C.cream, font: 'sign', lift: 4 }, quiet: { ink: C.cream, font: 'sign', lift: 4 }, gold: { ink: C.ink, font: 'sign', lift: 4 }, round: { ink: C.cream, font: 'sign', lift: 3 }, card: { ink: C.ink, font: 'sign' }, on: { ink: C.ink, font: 'sign' },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};

// ───────── Tin ─────────
const cl = (v: number): number => Math.max(0, Math.min(1, v));
interface Tin { round?: number; line?: number; streak?: number; tint?: (x: number, y: number) => RGB; shadow?: number }
/** A piece of pressed tin: dark seam, rounded edge, a band of light across the upper part, a thin glow from below. */
export function tin(s: Pic, f: Shape, c: string, o: Tin = {}): void {
  const round = o.round ?? 7, seam = o.line ?? 1.8, base = rgb(c), b = f.box, h = b[3] - b[1], top = b[1] + h * 0.27, e = 0.6;
  if (o.shadow) s.shadow(f, o.shadow * 0.5, o.shadow, o.shadow * 0.9, 0.3, '#5a3208');
  if (seam) s.fill(grow(f, seam), C.ink);
  s.fill(f, (x, y, d) => {
    const q = 1 - cl(-d / round); let nx = 0, ny = 0;
    if (q > 0) { const gx = f.d(x + e, y) - d, gy = f.d(x, y + e) - d, l = Math.hypot(gx, gy) || 1; nx = (gx / l) * q; ny = (gy / l) * q; }
    const p = o.tint ? o.tint(x, y) : base, light = -0.45 * nx - 0.75 * ny, m = 0.98 + light * 0.34 - cl((y - b[1]) / h - 0.55) * 0.2;
    const st = (o.streak ?? 1) * cl(1 - Math.abs(y - top + (x - b[0]) * 0.06) / (h * 0.075 + 1.2)) * (q > 0.6 ? 0 : 0.55), low = q > 0.45 && ny > 0.35 ? 0.16 : 0;
    return [p[0] * m + (255 - p[0] * m) * (st + low), p[1] * m + (250 - p[1] * m) * (st + low), p[2] * m + (232 - p[2] * m) * (st + low * 0.6)];
  });
}
const flat = (s: Pic, f: Shape, c: string, a = 1, only?: Shape): void => { s.fill(f, c, a, only); };
const wheel = (s: Pic, x: number, y: number, r: number): void => { tin(s, circle(x, y, r), C.brass, { round: 3, line: 1.6 }); flat(s, circle(x, y, r * 0.38), C.ink); flat(s, circle(x - 0.6, y - 0.8, r * 0.18), C.cream); };
const eye = (s: Pic, x: number, y: number, r: number, out: boolean): void => { if (out) { s.fill(line([[x - r, y - r * 0.2], [x, y + r * 0.7], [x + r, y - r * 0.2]], 1.5), C.ink); return; } flat(s, circle(x, y, r + 1.3), C.ink); flat(s, circle(x, y, r), '#ffffff'); flat(s, circle(x - r * 0.3, y + r * 0.1, r * 0.55), C.ink); flat(s, circle(x - r * 0.5, y - r * 0.25, r * 0.2), '#ffffff'); };
const rivet = (s: Pic, x: number, y: number): void => { flat(s, circle(x, y, 1.9), C.ink, 0.6); flat(s, circle(x - 0.4, y - 0.5, 1), C.cream, 0.9); };

// ───────── The visitors, all looking left ─────────
export const COAT: Record<Kind, string> = { bull: C.red, snail: C.leaf, mouse: C.slate, duck: '#f2c230', fox: '#ef7f2a' };
const TOY: Record<Kind, (s: Pic, out: boolean) => void> = {
  bull: (s, o) => {
    s.fill(line([[33, -2], [42, -12], [40, -20]], 2.4, 1.4), C.ink); wheel(s, -14, 31, 9); wheel(s, 20, 31, 9);
    const b = box(6, 8, 62, 40, 17); tin(s, b, C.red); s.fill(both(box(12, 8, 22, 60, 4), grow(b, -1)), C.cream); for (const y of [-4, 6, 16]) flat(s, circle(12, y, 3.2), C.teal);
    const horn = (x: number, d: number): void => { tin(s, line([[x, -20], [x + d * 7, -27], [x + d * 5, -37]], 4.4, 1.6), C.cream, { round: 3 }); }; horn(-32, -1); horn(-12, 1);
    tin(s, oval(-22, -4, 20, 19), C.red); tin(s, oval(-26, 7, 14, 9), C.cream, { round: 4 }); flat(s, oval(-31, 5, 1.8, 2.4), C.ink); flat(s, oval(-21, 5, 1.8, 2.4), C.ink); s.fill(ringed(both(circle(-26, 12, 5), box(-26, 16, 14, 8)), 0.9), C.brass); eye(s, -29, -9, 4.4, o); eye(s, -15, -9, 4.4, o);
  },
  mouse: (s, o) => {
    s.fill(line(curve([[28, 14], [40, 8], [36, -8], [44, -16]], 6, false), 2.2, 1.2), C.rose); wheel(s, -12, 31, 8); wheel(s, 18, 31, 8);
    tin(s, oval(8, 9, 30, 21), C.slate); flat(s, line([[4, -8], [4, 26]], 1.2), C.cream, 0.7); flat(s, line([[18, -8], [18, 26]], 1.2), C.cream, 0.7);
    tin(s, circle(-4, -20, 12), C.slate); flat(s, circle(-4, -20, 7), C.rose); tin(s, poly([[-44, 8], [-24, -14], [-4, -8], [-4, 16], [-22, 18]], 4), C.slate); flat(s, circle(-45, 8, 4), C.ink); flat(s, circle(-46, 6.5, 1.3), C.cream);
    tin(s, both(circle(-15, -12, 15), box(-15, -22, 34, 20)), '#f2c230', { round: 4 }); tin(s, box(-17, -11, 36, 5, 2.4), '#f2c230', { round: 2 }); tin(s, circle(-23, -20, 5), C.cream, { round: 2 }); eye(s, -24, 0, 4.6, o); s.fill(line([[-36, 13], [-28, 16]], 1), C.ink);
  },
  snail: (s, o) => {
    wheel(s, -20, 32, 7); wheel(s, 6, 32, 7); wheel(s, 28, 32, 7); tin(s, join([box(0, 22, 76, 13, 6), line([[-30, 20], [-34, -2]], 8, 7)], 8), C.leaf);
    tin(s, circle(9, -3, 25), C.brass); for (let i = 0; i < 26; i++) { const a = i * 0.46, r = 20 - i * 0.72; flat(s, circle(9 + Math.cos(a) * r, -3 + Math.sin(a) * r, 2.1), C.cream); } flat(s, circle(9, -3, 3), C.red);
    s.fill(line([[-38, -6], [-43, -20]], 1.8), C.ink); s.fill(line([[-30, -6], [-28, -21]], 1.8), C.ink); eye(s, -43, -23, 5, o); eye(s, -28, -24, 5, o); if (!o) { flat(s, both(circle(-43, -23, 5.6), box(-43, -28, 14, 9)), C.leaf); flat(s, both(circle(-28, -24, 5.6), box(-28, -29, 14, 9)), C.leaf); } s.fill(line([[-42, 6], [-36, 8]], 1.1), C.ink);
  },
  duck: (s, o) => {
    wheel(s, -8, 32, 8); wheel(s, 16, 32, 8); tin(s, join([oval(8, 12, 28, 18), line([[30, 6], [38, -4]], 7, 3)], 6), '#f2c230'); tin(s, oval(14, 10, 15, 9), C.cream, { round: 4 }); for (const x of [8, 15, 22]) flat(s, circle(x, 11, 1.6), C.red);
    tin(s, circle(-14, -13, 18), '#f2c230'); tin(s, join([oval(-36, -9, 11, 4.5), oval(-35, -5, 9, 3.6)], 2), '#ef7f2a', { round: 3 }); eye(s, -20, -18, 4.8, o); tin(s, poly([[-14, 6], [-26, 0], [-26, 13]], 2), C.red, { round: 3 }); tin(s, poly([[-14, 6], [-2, 0], [-2, 13]], 2), C.red, { round: 3 }); s.fill(line([[-12, -31], [-8, -38]], 1.6), C.ink);
  },
  fox: (s, o) => {
    tin(s, line(curve([[24, 12], [42, 4], [38, -18], [28, -30]], 6, false), 9, 6), '#ef7f2a'); tin(s, both(line(curve([[24, 12], [42, 4], [38, -18], [28, -30]], 6, false), 9, 6), box(32, -30, 40, 22)), C.cream, { line: 0 });
    wheel(s, -14, 32, 8); wheel(s, 16, 32, 8); tin(s, box(4, 13, 50, 28, 13), '#ef7f2a'); flat(s, line([[-2, 1], [2, 26]], 3), C.teal); flat(s, line([[6, 1], [10, 26]], 1.4), C.cream);
    for (const [x, d] of [[-34, -1], [-10, 1]]) { tin(s, poly([[x - 7, -16], [x + d * 4, -36], [x + 7, -18]], 2), '#ef7f2a', { round: 3 }); flat(s, poly([[x - 3, -19], [x + d * 3, -30], [x + 3, -20]], 0.5), C.ink); }
    tin(s, poly([[-42, -16], [-4, -16], [-12, 4], [-24, 12], [-36, 4]], 4), '#ef7f2a'); flat(s, poly([[-39, -1], [-24, -3], [-9, -1], [-14, 5], [-24, 11], [-34, 5]], 2), C.cream); flat(s, circle(-24, 10, 3.4), C.ink); eye(s, -32, -7, 4.2, o); eye(s, -16, -7, 4.2, o);
  },
};
/** People of the town: cone coats, round heads, a hat that says who they are. */
const doll = (s: Pic, coat: string, skin: string, y = 0, r = 15): void => { tin(s, poly([[-15, y - 2], [15, y - 2], [24, y + 38], [-24, y + 38]], 4), coat); tin(s, circle(0, y - 14, r), skin, { round: 9 }); eye(s, -5, y - 14, 2.6, false); eye(s, 6, y - 14, 2.6, false); flat(s, oval(-10, y - 8, 3, 2), C.rose, 0.8); flat(s, oval(11, y - 8, 3, 2), C.rose, 0.8); s.fill(line([[-3, y - 6], [0.5, y - 4.4], [4, y - 6]], 1), C.ink); };
const FACE1 = '#f3bd8c', FACE2 = '#c98a5c';
const AID: Record<Aid, (s: Pic) => void> = {
  shift: (s) => { doll(s, C.night, FACE2); tin(s, both(circle(0, -16, 17), box(0, -28, 40, 20)), C.teal); tin(s, box(0, -18, 38, 5, 2), C.teal); tin(s, box(31, 6, 15, 20, 4), '#ffd45e'); s.fill(line([[31, -4], [31, -11], [20, -2]], 1.6), C.ink); flat(s, circle(31, 7, 4), '#ffffff'); },
  paint: (s) => { doll(s, C.cream, FACE1); tin(s, oval(2, -30, 19, 8), C.red); flat(s, circle(4, -39, 3), C.ink); flat(s, circle(-7, 14, 4), C.teal); flat(s, circle(6, 24, 5), C.red); flat(s, circle(9, 8, 3), C.brass); s.fill(line([[24, 20], [38, -14]], 2), C.ink); tin(s, oval(39, -20, 5, 9), C.teal); },
  rags: (s) => { doll(s, '#8a6fa8', FACE1); tin(s, cut(circle(0, -15, 19), oval(0, -10, 12, 13)), C.rose); tin(s, poly([[18, 10], [40, 4], [38, 34], [30, 28], [22, 36]], 2), C.cream, { round: 4 }); flat(s, box(29, 14, 8, 8, 1), C.red); flat(s, box(33, 24, 7, 6, 1), C.teal); },
  soup: (s) => { doll(s, C.cream, FACE2); tin(s, join([circle(-8, -34, 9), circle(3, -38, 10), circle(12, -33, 8), box(2, -27, 26, 8, 2)], 3), '#ffffff'); tin(s, box(0, 26, 46, 24, 9), C.slate); tin(s, box(0, 15, 52, 6, 3), C.slate); s.fill(line(curve([[-8, 8], [-12, 2], [-6, -2]], 4, false), 1.6), C.cream); s.fill(line(curve([[9, 8], [5, 2], [11, -3]], 4, false), 1.6), C.cream); },
  lamp: (s) => { doll(s, C.red, FACE1); tin(s, join([circle(0, -22, 16), circle(-15, -8, 5), circle(15, -8, 5)], 3), '#5a3427'); tin(s, circle(0, -11, 13), FACE1, { line: 0, round: 8 }); eye(s, -5, -12, 2.6, false); eye(s, 6, -12, 2.6, false); s.fill(line([[18, 10], [34, -18], [34, -8]], 1.6), C.ink); tin(s, oval(34, 2, 10, 12), '#ffd45e'); flat(s, box(34, -9, 9, 4, 1), C.ink); flat(s, box(34, 13, 9, 4, 1), C.ink); },
  mason: (s) => { doll(s, C.teal, FACE2); tin(s, join([oval(0, -4, 12, 8), oval(-6, 2, 5, 9), oval(6, 2, 5, 9)], 3), '#e9e2d2', { round: 5 }); tin(s, both(circle(0, -17, 17), box(0, -29, 40, 20)), C.brass); tin(s, box(28, 18, 26, 14, 2), C.red); tin(s, box(28, 4, 26, 14, 2), '#ea6a4a'); },
};

// ───────── The wall ─────────
/** Width of one piece, by how many there are. */
export const WIDTH: Record<number, number> = { 6: 134, 8: 124, 10: 112, 12: 102 };
/** Height of one layer on the screen, and of the top one sees. */
export const LAYER = 21, TOP = 15;
const block = (n: number, tone: string, top: string): Art => { const w = WIDTH[n]; return { w: w + 8, h: 46, draw: (s) => {
  const f = box(0, 7, w, LAYER + 4, 4), t = poly([[-w / 2 + 7, -16], [w / 2 - 7, -16], [w / 2 - 1, -4], [-w / 2 + 1, -4]], 2); flat(s, grow(join([f, t]), 1.8), C.ink);
  tin(s, t, top, { line: 0, round: 3, streak: 0 }); for (let i = 0, m = n > 8 ? 3 : 4; i < m; i++) { const x = (i - (m - 1) / 2) * (w / m); tin(s, oval(x, -11, 9, 4.6), top, { line: 1.2, round: 3 }); }
  tin(s, f, tone, { line: 0, round: 4 }); const seams: [number, number][][] = [[[-w / 2, 7], [w / 2, 7]]]; for (let i = 1; i < 4; i++) { seams.push([[(-w / 2) + (w * i) / 4, -3], [(-w / 2) + (w * i) / 4, 7]]); if (i < 4) seams.push([[(-w / 2) + (w * (i - 0.5)) / 4, 7], [(-w / 2) + (w * (i - 0.5)) / 4, 18]]); } for (const l of seams) s.fill(line(l, 0.9), C.ink, 0.35, f); rivet(s, -w / 2 + 6, 13); rivet(s, w / 2 - 6, 13);
} }; };
const WALLS: Record<string, Art> = {};
for (const n of [6, 8, 10, 12]) { const w = WIDTH[n];
  WALLS[`brick-a-${n}`] = block(n, '#e2694a', '#f49a72'); WALLS[`brick-b-${n}`] = block(n, '#c94c37', '#e2694a');
  WALLS[`foot-${n}`] = { w: w + 34, h: 56, draw: (s) => { s.shadow(box(2, 8, w + 8, 24, 12), 3, 7, 10, 0.4, '#5a3208'); tin(s, box(0, 2, w + 16, 34, 9), C.brass, { round: 5 }); tin(s, box(0, -2, w + 2, 22, 6), '#8a5a20', { round: 4, line: 1, streak: 0.2 }); } };
  WALLS[`glow-${n}`] = { w: w + 60, h: 100, k: 1, draw: (s) => { s.fill(ringed(box(0, 0, w + 26, 62, 16), 4), '#ffd45e'); s.shadow(ringed(box(0, 0, w + 26, 62, 16), 4), 0, 0, 14, 0.5, '#ffd45e'); } };
  WALLS[`fake-${n}`] = { w: w + 12, h: 62, draw: (s) => { const f = box(0, 0, w, 44, 3); tin(s, f, '#f0a583', { streak: 0.3 }); for (const y of [-7, 8]) s.fill(line([[-w / 2, y], [w / 2, y]], 1), C.ink, 0.5, f); for (let i = 0; i < 5; i++) s.fill(line([[-w / 2 + (w * (i + 0.5)) / 5, -22 + (i % 2) * 15], [-w / 2 + (w * (i + 0.5)) / 5, -7 + (i % 2) * 15]], 1), C.ink, 0.5, f); for (const x of [-w / 2 + 3, w / 2 - 3]) { tin(s, box(x, 0, 6, 52, 2), C.brass, { round: 2, line: 1.2 }); } flat(s, poly([[-10, 26], [0, 18], [10, 26]], 1), C.brass); } };
  WALLS[`rags-${n}`] = { w: w + 16, h: 60, draw: (s) => { const p: [number, number][] = [[-w / 2 - 4, -24], [w / 2 + 4, -24]]; for (let i = 0; i <= 6; i++) p.push([w / 2 + 4 - ((w + 8) * i) / 6, i % 2 ? 6 : 20 + (i % 3) * 3]); tin(s, poly(p, 2), '#8a6fa8', { round: 4, streak: 0.25 }); flat(s, box(-w / 4, -8, 20, 16, 2), C.cream); flat(s, box(w / 5, -4, 18, 18, 2), C.rose); s.fill(line([[-w / 4 - 12, -8], [-w / 4 + 12, -8]], 0.9), C.ink); s.fill(line([[w / 5, -15], [w / 5, 8]], 0.9), C.ink); } };
}

// ───────── Grounds ─────────
const TONE: [string, string, string, string][] = [['#f0c878', '#e0a952', '#f8e2b0', C.leaf], ['#efb489', '#d98f62', '#f9dcc0', C.teal], ['#d9cf8f', '#bcae62', '#f1ebc4', C.leaf], ['#b9c6d6', '#8fa3bd', '#e4ebf0', C.slate]];
export const RING = { x: 190, y: 296 }, CAMP = { x: 298, y: 418 };
const palm = (s: Pic, x: number, y: number, z: number): void => { s.shadow(oval(x + 8 * z, y + 2, 16 * z, 5 * z), 0, 0, 5, 0.3, '#5a3208'); tin(s, line(curve([[x, y], [x + 3 * z, y - 18 * z], [x - 2 * z, y - 38 * z]], 5, false), 3.6 * z, 2.4 * z), C.brass, { round: 2, line: 1.4 }); for (const a of [-2.9, -2.3, -1.57, -0.8, -0.2]) tin(s, line(curve([[x - 2 * z, y - 38 * z], [x - 2 * z + Math.cos(a) * 13 * z, y - 38 * z + Math.sin(a) * 11 * z], [x - 2 * z + Math.cos(a) * 24 * z, y - 38 * z + Math.sin(a) * 9 * z + 9 * z]], 5, false), 4.2 * z, 1.2 * z), C.leaf, { round: 3, line: 1.3 }); };
const cactus = (s: Pic, x: number, y: number, z: number): void => { s.shadow(oval(x + 6 * z, y, 13 * z, 4 * z), 0, 0, 5, 0.3, '#5a3208'); tin(s, join([line([[x, y], [x, y - 32 * z]], 6 * z), line([[x, y - 12 * z], [x - 13 * z, y - 14 * z], [x - 13 * z, y - 24 * z]], 4 * z), line([[x, y - 18 * z], [x + 12 * z, y - 19 * z], [x + 12 * z, y - 30 * z]], 4 * z)], 2), C.leaf, { round: 4, line: 1.5 }); flat(s, circle(x, y - 38 * z, 3 * z), C.red); };
/** The tin tray everything stands on: printed dunes, a rim with a checked border. */
function tray(s: Pic, tone: number, town: boolean): void {
  const [a, b, c] = TONE[tone], A = rgb(a), B = rgb(b), L = rgb(c), w = s.w, h = s.h;
  s.fill(box(0, 0, w + 4, h + 4), (x, y) => { const g = noise(x * 0.012 + 3, y * 0.02 + 9), v = cl(Math.hypot(x / w, y / h) * 1.25 - 0.1), l = cl(1 - Math.abs(y + h * 0.3 + x * 0.35) / 150) * 0.22; return [0, 1, 2].map((q) => { const p = A[q] + (B[q] - A[q]) * (v * 0.75 + (g > 0.6 ? 0.16 : 0)); return p + (L[q] - p) * l; }) as RGB; });
  for (let k = 0; k < 9; k++) { const y0 = -h / 2 + 90 + k * 140; s.fill(line(Array.from({ length: 13 }, (_, i) => [-w / 2 + (i * w) / 12, y0 + Math.sin(i * 0.9 + k * 1.7) * 16] as [number, number]), 2), b, 0.5); }
  if (town) { s.fill(ringed(oval(0, 0, CAMP.x - 46, CAMP.y - 58), 26), b, 0.55); s.fill(oval(0, 0, RING.x + 20, RING.y + 20), c, 0.85); s.fill(ringed(oval(0, 0, RING.x + 20, RING.y + 20), 3), C.ink, 0.35); const f = oval(0, 0, RING.x - 40, RING.y - 40); s.fill(f, (x, y) => { const u = Math.floor((x + 999) / 34) + Math.floor((y + 999) / 34), q = rgb(u % 2 ? '#f6dca8' : '#f1cf92'); return q; }); s.fill(ringed(f, 2.4), C.teal); }
  const rim = cut(box(0, 0, w + 20, h + 20), box(0, 0, w - 26, h - 26, 34)); s.shadow(rim, 3, 5, 9, 0.35, '#5a3208'); tin(s, rim, C.teal, { round: 6, streak: 0 }); s.fill(cut(box(0, 0, w - 4, h - 4, 30), box(0, 0, w - 16, h - 16, 32)), (x, y) => (Math.floor((x + 900) / 14) + Math.floor((y + 900) / 14)) % 2 ? [...rgb(C.cream), 1] as [number, number, number, number] : [0, 0, 0, 0]);
}
export const SPOTS: [number, number][] = [[-210, 470], [-60, 500], [110, 470], [235, 400], [130, 335], [-30, 350], [-190, 330], [-240, 225], [-90, 215], [70, 230], [225, 190], [190, 80], [40, 95], [-120, 90], [-245, 20], [-150, -70], [10, -60], [180, -65], [150, -200], [-40, -215]];
const HOUSE: ((s: Pic) => void)[] = [
  (s) => { tin(s, box(0, 14, 48, 40, 5), C.cream); tin(s, both(circle(0, -4, 24), box(0, -18, 60, 30)), C.teal); flat(s, box(0, 23, 14, 22, 6), C.ink); s.fill(line([[0, -28], [0, -38]], 1.6), C.ink); flat(s, circle(0, -39, 3), C.brass); },
  (s) => { tin(s, box(0, 8, 42, 52, 5), '#f3b98a'); tin(s, box(0, -20, 50, 9, 3), C.red); flat(s, box(-9, 24, 12, 20, 5), C.ink); tin(s, poly([[2, 4], [26, 4], [30, 14], [2, 14]], 1), C.teal, { round: 3 }); },
  (s) => { tin(s, box(-8, 16, 40, 36, 5), C.rose); tin(s, box(14, 6, 24, 56, 5), C.cream); tin(s, poly([[1, -22], [14, -38], [27, -22]], 2), C.red); flat(s, box(-10, 26, 12, 17, 5), C.ink); },
];
const BARN = (s: Pic): void => { s.shadow(oval(0, 48, 62, 12), 3, 3, 9, 0.35, '#5a3208'); tin(s, box(0, 20, 104, 60, 8), C.red); tin(s, poly([[-62, -8], [-34, -44], [34, -44], [62, -8]], 4), C.teal); for (const x of [-30, -10, 10, 30]) s.fill(line([[x * 0.9, -44], [x * 1.4, -8]], 1), C.ink, 0.3); tin(s, box(0, 26, 46, 48, 4), C.cream); s.fill(line([[-21, 4], [21, 48]], 1.6), C.red); s.fill(line([[21, 4], [-21, 48]], 1.6), C.red); tin(s, circle(0, -24, 11), C.cream, { round: 4 }); EAR(s, 0, -24, 0.5); };
const EAR = (s: Pic, x: number, y: number, z: number): void => { s.fill(line([[x, y + 18 * z], [x, y - 12 * z]], 2 * z), C.brass); for (let i = 0; i < 4; i++) for (const d of [-1, 1]) flat(s, move(oval(0, 0, 3.6 * z, 7 * z), x + d * 5 * z, y + (6 - i * 7) * z, d * 28), C.brass); flat(s, oval(x, y - 20 * z, 3.6 * z, 7 * z), C.brass); };

// ───────── Small things ─────────
const icon = (draw: (s: Pic) => void, w = 64, h = 64): Art => ({ w, h, draw });
const ICON: Record<string, Art> = {
  cart: icon((s) => { wheel(s, -13, 19, 8); wheel(s, 13, 19, 8); tin(s, poly([[-26, -6], [26, -6], [20, 11], [-20, 11]], 3), C.teal); tin(s, box(-9, -13, 18, 10, 2), '#e2694a'); tin(s, box(11, -13, 18, 10, 2), '#e2694a'); tin(s, box(1, -22, 18, 8, 2), '#f49a72'); }),
  spent: icon((s) => { wheel(s, -13, 19, 8); wheel(s, 13, 19, 8); tin(s, poly([[-26, -6], [26, -6], [20, 11], [-20, 11]], 3), '#8b97b5'); }),
  sack: icon((s) => { tin(s, join([oval(0, 9, 21, 19), box(0, -10, 16, 12, 5)], 5), '#e6cf9c', { round: 9 }); tin(s, box(0, -9, 20, 5, 2), C.red, { round: 2, line: 1.2 }); EAR(s, 0, 10, 0.62); }),
  gone: icon((s) => { s.fill(ringed(join([oval(0, 9, 20, 18), box(0, -10, 14, 12, 5)], 5), 1.6), C.ink, 0.45); }),
  moon: icon((s) => tin(s, cut(circle(0, 0, 24), circle(12, -7, 20)), '#ffd45e')),
  sun: icon((s) => { for (let i = 0; i < 8; i++) tin(s, line([[Math.cos(i * 0.785) * 20, Math.sin(i * 0.785) * 20], [Math.cos(i * 0.785) * 27, Math.sin(i * 0.785) * 27]], 2.6), '#ffd45e', { line: 1.2 }); tin(s, circle(0, 0, 17), '#ffd45e'); }),
  hold: icon((s) => { tin(s, box(0, 0, 50, 50, 14), C.teal); s.fill(line([[-13, -7], [13, -7]], 4), C.cream); s.fill(line([[-13, 8], [13, 8]], 4), C.cream); }),
  miss: icon((s) => { tin(s, poly([[0, -27], [27, 21], [-27, 21]], 4), C.red); }),
  lock: icon((s) => { s.fill(ringed(both(circle(0, -8, 12), box(0, -16, 40, 20)), 3), C.cream); tin(s, box(0, 9, 34, 27, 5), C.brass); flat(s, circle(0, 7, 4), C.ink); s.fill(line([[0, 8], [0, 15]], 2), C.ink); }),
  back: icon((s) => s.fill(line([[8, -15], [-9, 0], [8, 15]], 5), C.cream)), pause: icon((s) => { flat(s, box(-9, 0, 9, 32, 3), C.cream); flat(s, box(9, 0, 9, 32, 3), C.cream); }),
  undo: icon((s) => { s.fill(line(curve([[-14, -4], [2, -14], [17, 0], [6, 15], [-8, 15]], 7, false), 4.2), C.cream); flat(s, poly([[-24, -3], [-8, -16], [-6, 5]], 2), C.cream); }),
  hand: icon((s) => { tin(s, join([line([[0, -20], [0, 8]], 7), box(3, 14, 32, 26, 11), line([[12, -2], [12, 10]], 6), line([[-14, 6], [-8, 16]], 6)], 3), C.cream); tin(s, box(3, 32, 28, 9, 3), C.red); }, 72, 84),
  drag: icon((s) => { s.fill(line([[-22, 0], [22, 0]], 4), C.cream); s.fill(line([[-14, -9], [-24, 0], [-14, 9]], 4), C.cream); s.fill(line([[14, -9], [24, 0], [14, 9]], 4), C.cream); }),
  ear: icon((s) => { s.fill(grow(join([oval(0, -4, 13, 25)]), 1), C.ink, 0.0); EAR(s, 0, 2, 1.1); }), dim: icon((s) => { s.fill(ringed(oval(0, -2, 11, 24), 1.4), C.ink, 0.35); }),
  slip: icon((s) => { tin(s, poly([[-18, -26], [18, -26], [18, 22], [12, 27], [6, 22], [0, 27], [-6, 22], [-12, 27], [-18, 22]], 1), C.cream, { round: 3, streak: 0.2 }); for (const y of [-15, -6, 3]) s.fill(line([[-10, y], [10, y]], 1.4), C.ink, 0.6); flat(s, circle(9, 14, 5), C.red); }),
  flag: icon((s) => { s.fill(line([[-14, 26], [-14, -26]], 2.4), C.ink); tin(s, poly([[-12, -25], [22, -16], [-12, -4]], 2), C.red); }), gate: icon((s) => { tin(s, box(0, 6, 50, 38, 4), '#e2694a'); for (const x of [-19, 0, 19]) tin(s, box(x, -17, 12, 12, 2), '#e2694a', { round: 3 }); flat(s, join([circle(0, 8, 10), box(0, 18, 20, 16)]), C.ink); }),
  next: icon((s) => s.fill(line([[-8, -15], [9, 0], [-8, 15]], 5), C.cream)), map: icon((s) => { tin(s, poly([[-25, -16], [-8, -22], [8, -16], [25, -22], [25, 16], [8, 22], [-8, 16], [-25, 22]], 2), C.cream, { streak: 0.2 }); s.fill(line([[-17, 8], [-4, -4], [6, 6], [17, -8]], 1.8), C.red); flat(s, circle(17, -9, 4), C.red); }),
  code: icon((s) => { tin(s, box(0, 0, 50, 36, 6), C.cream); for (const x of [-15, 0, 15]) tin(s, box(x, 0, 11, 24, 3), C.teal, { round: 3, line: 1.2 }); }), ask: icon((s) => { s.fill(line(curve([[-10, -10], [0, -20], [11, -10], [0, 2], [0, 8]], 6, false), 4.4), C.cream); flat(s, circle(0, 19, 4.6), C.cream); }),
};
const THING: Record<string, Art> = {
  camp: { w: 116, h: 92, draw: (s) => { s.shadow(oval(0, 30, 48, 10), 2, 2, 8, 0.35, '#5a3208'); tin(s, poly([[-46, 32], [0, -34], [46, 32]], 3), C.cream); flat(s, both(poly([[-46, 32], [0, -34], [46, 32]], 3), poly([[-24, 40], [-8, -30], [-2, -30], [-6, 40]], 0)), C.red); flat(s, both(poly([[-46, 32], [0, -34], [46, 32]], 3), poly([[24, 40], [8, -30], [2, -30], [6, 40]], 0)), C.red); flat(s, poly([[-10, 32], [0, 2], [10, 32]], 1), C.ink); } },
  fire: { w: 44, h: 48, draw: (s) => { s.fill(line([[-13, 18], [13, 12]], 3.4), '#7a4a22'); s.fill(line([[13, 18], [-13, 12]], 3.4), '#5a3418'); tin(s, poly(curve([[0, -20], [10, -2], [11, 10], [0, 15], [-11, 9], [-8, -4]], 5), 0.5), '#ef7f2a', { round: 5, line: 1.4 }); flat(s, poly(curve([[0, -6], [5, 4], [0, 12], [-5, 5]], 5), 0), '#ffd45e'); } },
  warm: { w: 240, h: 240, k: 0.5, draw: (s) => s.fill(circle(0, 0, 118), (_, __, d) => { const q = cl(-d / 118); return [255, 196, 90, q * q * 0.75]; }) },
  key: { w: 30, h: 34, draw: (s) => { s.fill(line([[0, 14], [0, 2]], 2.6), C.ink); tin(s, cut(circle(-6, -6, 7), circle(-6, -6, 2.6)), C.brass, { round: 3, line: 1.2 }); tin(s, cut(circle(6, -6, 7), circle(6, -6, 2.6)), C.brass, { round: 3, line: 1.2 }); } },
  tower: { w: 62, h: 84, draw: (s) => { for (const x of [-17, 17]) s.fill(line([[x, 38], [x * 0.7, 0]], 3), C.ink); tin(s, box(0, 0, 44, 24, 4), C.teal); tin(s, poly([[-28, -11], [0, -30], [28, -11]], 2), C.red); flat(s, circle(0, 0, 6.5), '#ffd45e'); s.fill(line([[0, -30], [0, -40]], 1.4), C.ink); flat(s, poly([[0, -40], [13, -36], [0, -32]], 0.5), C.cream); } },
  'tower-big': { w: 82, h: 104, draw: (s) => { for (const x of [-25, 0, 25]) s.fill(line([[x, 48], [x * 0.8, 0]], 3.4), C.ink); tin(s, box(0, 2, 62, 30, 5), C.brass); tin(s, poly([[-39, -13], [-22, -34], [22, -34], [39, -13]], 2), C.teal); for (const x of [-15, 15]) { flat(s, circle(x, 3, 6.5), '#ffd45e'); s.fill(line([[x, -34], [x, -48]], 1.4), C.ink); flat(s, poly([[x, -48], [x + 13, -44], [x, -40]], 0.5), C.red); } } },
  barn: { w: 140, h: 140, draw: BARN }, lit: { w: 14, h: 18, draw: (s) => { flat(s, box(0, 0, 11, 15, 4), C.ink); flat(s, box(0, 0, 8, 12, 3), '#ffd45e'); } }, unlit: { w: 14, h: 18, draw: (s) => { flat(s, box(0, 0, 11, 15, 4), C.ink); flat(s, box(0, 0, 8, 12, 3), '#6f83a8'); } },
  kid: { w: 70, h: 96, draw: (s) => { doll(s, '#f2c230', FACE1, 0, 16); tin(s, join([circle(0, -24, 15), circle(-10, -30, 7), circle(10, -30, 7)], 4), '#5a3427'); tin(s, circle(0, -11, 13), FACE1, { line: 0, round: 8 }); eye(s, -5, -12, 3, false); eye(s, 6, -12, 3, false); s.fill(line(curve([[-4, -4], [1, -1], [6, -4]], 4, false), 1.3), C.ink); } },
  well: { w: 60, h: 64, draw: (s) => { tin(s, oval(0, 16, 22, 12), C.slate); flat(s, oval(0, 12, 15, 6), '#2c6fa3'); for (const x of [-19, 19]) s.fill(line([[x, 14], [x, -14]], 2.2), C.ink); tin(s, poly([[-27, -12], [0, -28], [27, -12]], 2), C.red); } },
  palm: { w: 90, h: 80, draw: (s) => palm(s, 0, 32, 1.2) }, cactus: { w: 60, h: 66, draw: (s) => cactus(s, 0, 28, 1.1) },
  stamp: { w: 124, h: 124, draw: (s) => { s.fill(ringed(circle(0, 0, 52), 4), C.red); s.fill(ringed(circle(0, 0, 43), 1.4), C.red); } }, cloth: { w: 24, h: 24, draw: (s) => flat(s, circle(0, 0, 10), C.cream) },
};
for (const k of KINDS) { THING[`dash-${k}`] = { w: 30, h: 26, draw: (s) => { const f = line([[-6, -7], [4, 0], [-6, 7]], 3.4); s.fill(grow(f, 2), C.ink); s.fill(f, COAT[k]); } }; THING[`dart-${k}`] = { w: 58, h: 58, draw: (s) => { tin(s, poly([[-20, -21], [22, 0], [-20, 21], [-11, 0]], 3), COAT[k], { line: 2.6 }); } }; }
for (let i = 0; i < 4; i++) THING['ground-' + i] = { w: 720, h: 1280, k: 1, draw: (s) => { const m = new Pic(720, 1280, 1); void m; tray(s, i, false); townRing(s, i); for (const [x, y, z, p] of [[-318, -400, 1, 1], [322, -330, 0.9, 0], [-322, 420, 0.9, 0], [318, 452, 1, 1]] as const) (p ? palm : cactus)(s, x, y, z); } };
/** The town stands a little above the middle, buttons have their place below. */
export const MIDDLE = 8;
function townRing(s: Pic, i: number): void { const [, b, c] = TONE[i], y0 = -MIDDLE; s.fill(ringed(oval(0, y0, CAMP.x - 48, CAMP.y - 58), 17), b, 0.7); s.fill(oval(0, y0, RING.x + 18, RING.y + 18), c, 0.9); s.fill(ringed(oval(0, y0, RING.x + 18, RING.y + 18), 2.4), C.ink, 0.3); const f = oval(0, y0, RING.x - 44, RING.y - 44); s.fill(f, (x, y) => rgb((Math.floor((x + 999) / 32) + Math.floor((y + 999) / 32)) % 2 ? '#f7e0b0' : '#f2d29a')); s.fill(ringed(f, 2.6), C.teal); }

THING['chart'] = { w: 720, h: 1280, k: 1, draw: (s) => {
  tray(s, 0, false); const pts = curve(SPOTS, 8, false); for (const [r, c, a] of [[11, '#8a6a3a', 1], [8, C.cream, 1]] as const) for (let i = 1; i < pts.length; i++) s.fill(line([pts[i - 1], pts[i]], r), c, a); for (let i = 0; i < pts.length; i += 3) flat(s, circle(pts[i][0], pts[i][1], 2.4), C.red);
  tin(s, oval(-130, -270, 92, 30), '#4ba3b8', { round: 8, streak: 0.5 }); for (const [x, y, z, p] of [[-290, 540, 1.1, 1], [285, 520, 1, 0], [-300, 130, 1, 0], [300, 290, 1.1, 1], [-60, 160, 0.8, 0], [300, -20, 1, 1], [-300, -160, 1.1, 1], [-215, -262, 1, 1], [270, -270, 1, 0], [80, -290, 1, 1], [80, 160, 0.7, 1]] as const) (p ? palm : cactus)(s, x, y, z);
} };
THING['pole'] = { w: 60, h: 84, draw: (s) => { s.fill(line([[-20, 38], [-20, 14]], 2.4), C.ink, 0.35); } };
THING['town'] = { w: 76, h: 72, draw: (s) => { s.shadow(oval(0, 24, 32, 8), 2, 2, 6, 0.35, '#5a3208'); tin(s, both(circle(0, -8, 15), box(0, -18, 40, 22)), C.teal); tin(s, box(0, 0, 26, 18, 2), C.cream); tin(s, box(0, 14, 62, 20, 3), '#e2694a'); for (const x of [-25, -8, 8, 25]) tin(s, box(x, 2, 10, 8, 1.5), '#e2694a', { round: 2, line: 1.3 }); flat(s, join([circle(0, 14, 6), box(0, 19, 12, 10)]), C.ink); } };
THING['town-shut'] = { w: 76, h: 72, draw: (s) => { tin(s, box(0, 14, 62, 20, 3), '#a9977a', { streak: 0.3 }); for (const x of [-25, -8, 8, 25]) tin(s, box(x, 2, 10, 8, 1.5), '#a9977a', { round: 2, line: 1.3, streak: 0 }); } };
HOUSE.forEach((d, i) => { THING['house-' + i] = { w: 74, h: 88, draw: (s) => { s.shadow(oval(0, 36, 28, 7), 2, 2, 6, 0.35, '#5a3208'); d(s); } }; });
const FC = [C.red, C.teal, '#f2c230', C.leaf, '#ef7f2a', '#8a6fa8'];
for (let i = 0; i < FLAGS; i++) THING['flag-' + i] = { w: 60, h: 84, draw: (s) => { const c = FC[i % 6], d = FC[(i * 5 + 2) % 6]; s.fill(line([[-20, 38], [-20, -38]], 2.4), C.ink); flat(s, circle(-20, -38, 4), C.brass); const f = i % 3 === 0 ? poly([[-18, -34], [25, -20], [-18, -5]], 1) : i % 3 === 1 ? box(3, -20, 42, 30, 2) : poly([[-18, -35], [25, -35], [14, -20], [25, -5], [-18, -5]], 1); tin(s, f, c, { streak: 0.5 }); if (i % 4 === 0) s.fill(circle(-6, -20, 5), C.cream, 1, f); else if (i % 4 === 1) s.fill(line([[-20, -20], [26, -20]], 3.4), d, 1, f); else if (i % 4 === 2) s.fill(line([[-18, -36], [22, -4]], 3), C.cream, 1, f); else { s.fill(circle(-8, -20, 7), d, 1, f); s.fill(circle(-8, -20, 3), C.cream, 1, f); } } };

export const ART: Record<string, Art> = { ...WALLS, ...THING };
for (const [k, a] of Object.entries(ICON)) ART['i-' + k] = a;
for (const k of KINDS) { ART[k] = { w: 104, h: 88, draw: (s) => TOY[k](s, false) }; ART[k + '-sit'] = { w: 104, h: 88, draw: (s) => TOY[k](s, true) }; }
for (const a of AIDS) ART['aid-' + a.id] = { w: 100, h: 100, draw: AID[a.id] };
/** Puts one picture into another. */
function stick(s: Pic, name: string, x: number, y: number, z: number, flip = false): void { const a = ART[name], t = new Pic(a.w, a.h, s.k * z); a.draw(t); const X = Math.round((x + s.w / 2) * s.k - t.width / 2), Y = Math.round((y + s.h / 2) * s.k - t.height / 2); for (let j = 0; j < t.height; j++) for (let i = 0; i < t.width; i++) { const u = X + (flip ? t.width - 1 - i : i), v = Y + j; if (u < 0 || v < 0 || u >= s.width || v >= s.height) continue; const p = (j * t.width + i) * 4, al = t.px[p + 3]; if (al > 0) s.put((v * s.width + u) * 4, t.px[p] / al, t.px[p + 1] / al, t.px[p + 2] / al, al); } }
/** Pictures made of others: the front page and the cover. */
ART['front'] = { w: 720, h: 1280, k: 1, draw: (s) => {
  tray(s, 0, false); s.fill(oval(0, 200, 330, 250), '#f8e2b0', 0.8); s.fill(ringed(oval(0, 200, 330, 250), 3), C.ink, 0.25);
  stick(s, 'house-0', -120, -10, 1.6); stick(s, 'house-2', 130, -20, 1.6); stick(s, 'barn', 5, -10, 1.5); stick(s, 'house-1', -235, 40, 1.5); stick(s, 'house-0', 240, 40, 1.5); palm(s, -300, 20, 1.5); palm(s, 310, 30, 1.4);
} };
ART['cover'] = { w: 1024, h: 1024, k: 1, draw: (s) => {
  tray(s, 0, false); s.fill(oval(40, 60, 420, 330), '#f8e2b0', 0.8); stick(s, 'house-0', -190, -250, 2.6); stick(s, 'barn', 40, -240, 2.6); stick(s, 'house-2', 300, -240, 2.6); palm(s, -400, -120, 2.4); palm(s, 430, -140, 2.3);
  for (let i = 0; i < 2; i++) stick(s, i % 2 ? 'brick-b-6' : 'brick-a-6', -250, 70 - i * 56, 2.7); for (let i = 0; i < 5; i++) stick(s, i % 2 ? 'brick-b-6' : 'brick-a-6', 170, 70 - i * 56, 2.7); stick(s, 'aid-mason', 170, -300, 2.4); stick(s, 'bull', 250, 300, 3.4); stick(s, 'mouse', -80, 360, 2.8, true); stick(s, 'duck', -330, 330, 2.2, true);
} };

// ───────── Buttons and sheets ─────────
const FACE: Record<string, [string, number]> = { main: [C.red, 22], quiet: [C.teal, 22], gold: ['#f2b632', 22], round: [C.teal, 20], card: [C.cream, 16], on: ['#ffe08a', 16], off: ['#cfc6b4', 16], tag: [C.ink, 16], say: [C.cream, 18], sheet: [C.cream, 28], done: ['#f7d56a', 16], hit: [C.red, 14], gatewall: ['#e2694a', 10] };
export function plate(kind: string, w: number, h: number): Art {
  const [c, r0] = FACE[kind] ?? FACE.card, r = Math.min(r0, h / 2 - 3), big = w * h > 160000;
  return { w: w + 16, h: h + 20, k: big ? 1 : 1.8, draw: (s) => {
    const f = box(0, -2, w - 6, h - 6, r); if (kind === 'tag') { s.fill(f, C.ink, 0.92); s.fill(ringed(grow(f, -4), 0.8), C.brass, 0.8); return; }
    if (kind === 'hit') { s.fill(f, C.ink); s.fill(grow(f, -2.4), C.red); return; }
    if (kind === 'gatewall') { tin(s, f, c, { round: 8, streak: 0.3 }); for (let y = -h / 2 + 34, k = 0; y < h / 2 - 6; y += 30, k++) { s.fill(line([[-w / 2 + 8, y], [w / 2 - 8, y]], 1.2), C.ink, 0.4); for (let x = -w / 2 + 40 + (k % 2) * 36; x < w / 2 - 10; x += 72) s.fill(line([[x, y - 28], [x, y]], 1.2), C.ink, 0.4); } tin(s, join([circle(0, 20, 58), box(0, h / 4 + 10, 116, h / 2 - 32)]), C.brass, { round: 6 }); flat(s, join([circle(0, 22, 46), box(0, h / 4 + 12, 92, h / 2 - 36)]), C.ink); return; }
    if (kind === 'sheet') { s.shadow(f, 3, 8, 8, 0.4, '#101936'); tin(s, f, C.teal, { round: 8, streak: 0 }); tin(s, grow(f, -13), C.cream, { round: 4, line: 1.4, streak: 0 }); for (const x of [-1, 1]) for (const y of [-1, 1]) { const u = x * (w / 2 - 34), v = y * (h / 2 - 34) - 2; flat(s, circle(u, v, 6), C.ink); flat(s, circle(u, v, 4.4), C.brass); s.fill(line([[u - 2.6, v - 2.6], [u + 2.6, v + 2.6]], 0.9), C.ink); } return; }
    const press = kind === 'main' || kind === 'quiet' || kind === 'gold' || kind === 'round'; if (press) { flat(s, grow(move(f, 0, 6), 2), C.ink); flat(s, move(f, 0, 5), mix(c, '#101936', 0.45)); } else s.shadow(f, 2, 5, 5, 0.3, '#101936');
    tin(s, f, c, { round: press ? 9 : 5, streak: press ? 0.9 : 0.25 }); if (press && w > 150) for (const x of [-1, 1]) rivet(s, x * (w / 2 - 17), -2);
  } };
}
