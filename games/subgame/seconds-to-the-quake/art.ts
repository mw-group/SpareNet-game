// Count to the Second Wave, every picture: a relief map folded from paper, terracotta and sea green, cream paper strips, a thin black pen.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting.

import type { Ctx } from '../../../engine/api/core';
import { paint, type PixelData } from '../../../engine/api/paint';
import { blend, blob, box, Brush, curve, ell, glow, grad, move, noise, poly, type Path, type Pt } from './brush';
import { FILES } from './files';
import { trace, type Paper } from './waves';

export const INK = '#2b2433', CREAM = '#f8edd3', CLAY = '#c8683f', SEA = '#2f7f7b', OCHRE = '#e3a94f', WOOD = '#5b3a2e', RED = '#cf3f2c', FAINT = '#7c7069', LAMP = '#ffd98c', GREEN = '#2e8763';
/** The circles of the stations: each a colour and a sign of its own. */
export const POST = ['#d1452f', '#2368a2', '#7d3f98', '#a8720e'];
/** Pixels of the map for a kilometre, and where it begins on the screen. */
export const K = 2.72, X0 = -672, Y0 = 368;
export const mx = (x: number): number => X0 + x * K;
export const my = (y: number): number => Y0 - y * K;
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 1.8): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const flat = (...p: number[]): Path => poly(...seg(...p));
const lit = (c: string, k = 0.25): string => blend(c, '#fff8e6', k), dim = (c: string, k = 0.3): string => blend(c, INK, k);
const both = (f: (s: number) => void): void => { f(-1); f(1); };
/** A folded piece: the outline split into triangles around a middle, each a little lighter or darker by where it faces. */
function fold(b: Brush, p: number[], x: number, y: number, c: string, deep = 0.3): void { const q = seg(...p); b.fill(poly(...q), c); q.forEach((a, i) => { const e = q[(i + 1) % q.length], u = (a[0] + e[0]) / 2 - x, v = (a[1] + e[1]) / 2 - y, l = (v - u) / (Math.hypot(u, v) * 1.42 || 1); b.fill(poly(a, e, [x, y]), l > 0 ? lit(c, l * deep) : dim(c, -l * deep)); }); }
const shade = (b: Brush, x: number, y: number, w: number, h: number): void => { b.fill(ell(x + w * 0.12, y, w / 2, h / 2), INK, { alpha: 0.4, blur: 6 }); };

// ── The office: a dark wooden desk with a lamp ──
add('desk', 1920, 1020, (b) => { b.fill(box(0, 0, 1920, 1020), grad(-600, 500, 700, -500, '#7d5340', '#54362c', '#3b2723')); for (let i = 0; i < 9; i++) { const y = 460 - i * 118; b.line(seg(-960, y, 0, y + noise(i, 1) * 10, 960, y), 4, '#2c1b1a', { alpha: 0.6 }); for (let j = 0; j < 7; j++) b.line(curve(seg(-960, y - 14 - j * 14, -300, y - 20 - j * 14 + noise(i, j) * 14, 300, y - 12 - j * 14, 960, y - 18 - j * 14)), 1.6, '#96684f', { alpha: 0.2 }); } b.fill(ell(-300, 200, 760), glow(-300, 200, 760, '#ffcf8a48', '#ffcf8a00')); }, 0.7);
add('window', 1920, 1020, (b) => { b.fill(box(0, 0, 1920, 1020), grad(0, 510, 0, -510, '#233a57', '#3f6673', '#8a7f78')); for (let i = 0; i < 60; i++) b.fill(ell(noise(i, 3) * 1900 - 950, 120 + noise(i, 5) * 380, 1.4 + noise(i, 9) * 1.6), '#fdf3d4', { alpha: 0.7 }); const hill = (y: number, h: number, c: string, n: number, sd: number): void => { const p: Pt[] = []; for (let i = 0; i <= n; i++) p.push([-980 + i * 1960 / n, y + (noise(i, sd) - 0.3) * h * (i % 2 ? 1 : 0.35)]); p.forEach((a, i) => { const e = p[i + 1]; if (!e) return; b.fill(poly(a, e, [e[0], -520], [a[0], -520]), c); const up = e[1] > a[1]; b.fill(poly(a, e, [(a[0] + e[0]) / 2 + 40, Math.min(a[1], e[1]) - 130]), up ? lit(c, 0.16) : dim(c, 0.22)); }); }; hill(60, 220, '#4d6e72', 15, 21); hill(-40, 200, '#7a5a50', 13, 22); hill(-150, 160, '#5a3b3a', 17, 23); for (let i = 0; i < 26; i++) { const x = noise(i, 31) * 1700 - 850, y = -190 - noise(i, 33) * 130; b.fill(ell(x, y, 20), glow(x, y, 20, '#ffd98c80', '#ffd98c00')); b.fill(box(x, y, 7, 8), LAMP); } b.fill(box(0, -460, 1920, 150), grad(0, -390, 0, -510, '#6d4637', '#3b2723')); }, 0.7);

// ── The relief map ──
const LAND = [['#7fae98', '#dcb06c', '#c56d45'], ['#8fb58c', '#e2bd7f', '#b9643c'], ['#74a69c', '#d7a562', '#cf7a4e'], ['#95b38a', '#e6c48c', '#c06a48'], ['#83a7a0', '#d9ab74', '#a95a3f'], ['#7ea38d', '#dbb27d', '#c4714b']];
for (let n = 0; n < LAND.length; n++) add('land-' + n, 872, 616, (b) => {
  const W = 300 * K, H = 200 * K, top = 24, c = LAND[n], nx = 17, ny = 12; const plate = box(0, 12, W + 32, H + 32, 10); b.fill(plate, INK, { alpha: 0.6, blur: 14, dy: -34, dx: 6 });
  // The cut side of the block shows what lies below: earth, clay, rock.
  b.fill(box(0, 12 - 22, W + 32, H + 32, 10), '#4b3432'); b.fill(box(0, 12 - 14, W + 32, H + 32, 10), '#7a4b3a'); b.fill(box(0, 12 - 7, W + 32, H + 32, 10), '#a9683f'); b.fill(plate, '#3b8f8b'); void top;
  b.within(plate, () => { for (let i = 0; i < 60; i++) { const x = noise(i, 41 + n) * 880 - 440, y = (i % 2 ? 1 : -1) * (H / 2 + 14) + 12; b.fill(flat(x, y - 12, x + 46, y, x + 10, y + 14), i % 3 ? '#51a59d' : '#2c7674', { alpha: 0.6 }); } });
  const hgt = (u: number, v: number): number => { const f = (a: number, d: number): number => { const i = Math.floor(a), j = Math.floor(d), p = a - i, q = d - j, s = (t: number): number => t * t * (3 - 2 * t), g = (x: number, y: number): number => noise(x + n * 13, y + n * 7); return (g(i, j) * (1 - s(p)) + g(i + 1, j) * s(p)) * (1 - s(q)) + (g(i, j + 1) * (1 - s(p)) + g(i + 1, j + 1) * s(p)) * s(q); }; const e = Math.min(u, v, 1 - u, 1 - v) * 9; return (f(u * 4.2, v * 3) * 0.7 + f(u * 9 + 5, v * 6.5 + 3) * 0.3) * Math.min(1, 0.3 + e); };
  const P: [number, number, number][][] = []; for (let j = 0; j <= ny; j++) { P.push([]); for (let i = 0; i <= nx; i++) { const rim = i === 0 || j === 0 || i === nx || j === ny, u = i / nx, v = j / ny, x = (u - 0.5) * W + (rim ? (noise(i + n, j) - 0.5) * 8 : (noise(i + n * 3, j) - 0.5) * 30), y = (0.5 - v) * H + 12 + (rim ? (noise(j + n, i + 9) - 0.5) * 8 : (noise(i, j + 40 + n) - 0.5) * 28); P[j].push([x, y, hgt(u, v)]); } }
  const face = (A: number[], B: number[], C: number[]): void => { const h = (A[2] + B[2] + C[2]) / 3, z = 95, ux = B[0] - A[0], uy = B[1] - A[1], uz = (B[2] - A[2]) * z, vx = C[0] - A[0], vy = C[1] - A[1], vz = (C[2] - A[2]) * z; let X = uy * vz - uz * vy, Y = uz * vx - ux * vz, Z = ux * vy - uy * vx; const l = Math.hypot(X, Y, Z) * Math.sign(Z) || 1; X /= l; Y /= l; Z /= l; const sun = (-X * 0.55 + Y * 0.55 + Z * 0.63) - 0.6, base = h < 0.42 ? blend(c[0], c[1], h / 0.42) : blend(c[1], c[2], Math.min(1, (h - 0.42) / 0.3)); b.fill(poly([A[0], A[1]], [B[0], B[1]], [C[0], C[1]]), sun > 0 ? lit(base, Math.min(0.55, sun * 1.1)) : dim(base, Math.min(0.45, -sun * 0.9))); };
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = P[j][i], d = P[j][i + 1], e = P[j + 1][i], f = P[j + 1][i + 1]; if ((i + j) % 2) { face(a, d, f); face(a, f, e); } else { face(a, d, e); face(d, f, e); } }
  b.grain(0.035, 1.2);
}, 1.15);
/** A folded peak that stands up from the map. */
add('peak', 84, 78, (b) => { shade(b, 4, -28, 74, 16); b.fill(flat(-36, -28, -4, 34, 2, -30), '#d98a5e'); b.fill(flat(-4, 34, 2, -30, 36, -26), '#8f4a36'); b.fill(flat(-14, 14, -4, 34, -1, 10), CREAM); b.fill(flat(-4, 34, -1, 10, 10, 10), '#d8c6ac'); });
add('puff', 40, 40, (b) => fold(b, [-14, -4, -8, 12, 8, 14, 16, 0, 6, -13, -8, -13], 0, 2, '#efe6da', 0.25), 1.6);

// ── The twelve kiln towns: a tile with a house, and what is baked there ──
export const WARE: ((b: Brush) => void)[] = [
  (b) => { fold(b, [-24, 10, 24, 10, 14, -14, -14, -14], 0, -4, '#4c8f9c'); b.fill(ell(0, 10, 24, 6), '#2c5f6b'); b.fill(ell(0, 9, 20, 4), '#8cc3c6'); b.fill(box(0, -16, 18, 5), '#356e79'); },
  (b) => { b.line(curve(seg(20, 6, 32, 4, 28, -10, 16, -10)), 5, '#8c3f2a'); fold(b, [-30, 14, -20, 4, -20, -14, 18, -14, 22, 6, 10, 14, -12, 14], 0, 0, '#b9553a'); b.fill(flat(-20, 6, -32, 16, -27, 16, -16, -4), '#a34a32'); b.fill(box(0, 16, 24, 5), '#8c3f2a'); b.fill(ell(0, 21, 5), '#8c3f2a'); },
  (b) => { for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) { const x = -19 + i * 19 + j * 0, y = 11 - j * 16; fold(b, [x - 10, y + 9, x + 10, y + 9, x + 10, y - 4, x, y - 11, x - 10, y - 4], x, y, i % 2 ? '#5a6f86' : '#46586d', 0.35); } },
  (b) => { fold(b, [-8, 22, 8, 22, 16, -4, 24, -14, -24, -14, -16, -4], 0, 2, OCHRE); b.fill(ell(0, -18, 6), dim(OCHRE, 0.45)); b.line(ell(0, 25, 5)[0], 3.4, dim(OCHRE, 0.4), {}, true); },
  (b) => { fold(b, [-20, 2, 20, 2, 13, -22, -13, -22], 0, -10, CLAY); b.fill(box(0, 4, 46, 8), lit(CLAY, 0.2)); fold(b, [-4, 8, -20, 24, -3, 20, 0, 28, 4, 20, 20, 24, 4, 8], 0, 14, '#4d9a5f'); },
  (b) => { b.fill(ell(0, -8, 28, 12), '#c7bba4'); b.fill(ell(0, -6, 28, 12), '#fffaf0'); b.line(ell(0, -6, 22, 8)[0], 2.4, '#3f7fa3', {}, true); for (const x of [-12, 2, 14]) fold(b, [x - 9, -6, x - 6, 5, x + 1, 8, x + 8, 3, x + 9, -6], x, -1, '#f0d9a6', 0.35); },
  (b) => { fold(b, [-16, -20, -18, 0, -12, 8, 12, 8, 18, 0, 16, -20], 0, -8, '#f1e6d2', 0.25); fold(b, [-16, 8, -17, 28, -7, 21, 7, 21, 17, 28, 16, 8, 0, 0], 0, 12, '#fffaf0', 0.2); both((s) => b.fill(ell(s * 7, 12, 2.4, 3.2), INK)); b.fill(flat(-2.5, 8, 2.5, 8, 0, 5), '#dd7d74'); b.fill(flat(-17, 28, -7, 21, -15, 17), OCHRE); b.line(curve(seg(16, -18, 26, -12, 24, 0)), 5, '#e6d5b8'); },
  (b) => { fold(b, [-11, 24, 11, 24, 13, -22, -13, -22], 0, 0, '#a65b45'); b.fill(ell(0, 24, 13, 5), '#5b3a2e'); b.fill(box(0, 8, 28, 6), '#7d3f2f'); b.fill(box(0, -18, 32, 7), '#7d3f2f'); },
  (b) => { fold(b, [-20, -20, -20, 4, -8, 12, 8, 12, 20, 4, 20, -20], 0, -5, '#38507a', 0.4); b.fill(box(0, 17, 14, 12), '#d8c8a6'); b.fill(box(0, -7, 24, 13), CREAM); b.line(curve(seg(-8, -8, -2, -4, 3, -10, 8, -6)), 2, INK); },
  (b) => { fold(b, [-28, 0, -10, 11, 12, 6, 26, 14, 22, 0, 26, -13, 12, -6, -10, -11], -4, 0, '#5f9f98', 0.4); b.fill(ell(-17, 2, 2.6), INK); b.line(curve(seg(-8, 7, -5, 0, -8, -7)), 2.4, '#2c6a66'); },
  (b) => { fold(b, [-10, 20, 10, 20, 26, -10, -26, -10], 0, 4, '#f0c872', 0.3); b.fill(box(0, -10, 54, 5), '#c98a3a'); b.line(seg(0, -12, 0, -24), 4, WOOD); b.fill(box(0, -24, 22, 5), WOOD); },
  (b) => { fold(b, [-15, 26, 15, 26, 28, 8, 24, -16, 13, -26, -13, -26, -24, -16, -28, 8], 0, 2, '#7c4a35', 0.4); b.fill(ell(0, 26, 17, 5), '#3a2320'); b.fill(box(0, 8, 54, 5), OCHRE); b.fill(flat(-9, 0, 9, 0, 0, -13), OCHRE); },
];
WARE.forEach((f, i) => { add('ware-' + i, 76, 72, (b) => { shade(b, 2, -24, 56, 12); f(b); }, 2.2); });
for (const on of [0, 1]) add('town-' + on, 80, 74, (b) => { shade(b, 3, -24, 70, 18); b.fill(box(0, -20, 60, 12, 2), on ? '#e9dcc0' : '#b9aa94'); b.fill(box(-9, -6, 34, 24), on ? CREAM : '#cbbda6'); b.fill(box(17, -9, 20, 18), on ? '#ddcaa6' : '#a99a86'); b.fill(flat(-30, 5, -9, 27, 12, 5), on ? '#c8593b' : '#8b6a60'); b.fill(flat(-9, 27, 12, 5, 30, -1, 14, 20), on ? '#8f3b2b' : '#5f4a48'); for (const x of [-16, -2]) { if (on) b.fill(ell(x, -7, 11), glow(x, -7, 11, '#ffd98ca0', '#ffd98c00')); b.fill(box(x, -7, 8, 10), on ? '#ffcf6b' : '#6d625e'); } }, 2);
/** A station: a hut on three legs with its sign, and the sign alone. */
export function sign(b: Brush, i: number, x: number, y: number, r: number, c: string): void { if (i === 0) b.fill(flat(x - r, y - r * 0.8, x + r, y - r * 0.8, x, y + r), c); if (i === 1) b.fill(box(x, y, r * 1.6, r * 1.6), c); if (i === 2) b.fill(ell(x, y, r * 0.92), c); if (i === 3) b.fill(flat(x - r, y, x, y + r, x + r, y, x, y - r), c); }
POST.forEach((c, i) => { add('post-' + i, 64, 80, (b) => { shade(b, 2, -30, 40, 12); for (const x of [-13, 0, 13]) b.line(seg(x * 0.6, -8, x, -32), 4, WOOD); b.fill(box(0, 8, 46, 40, 4), INK, { alpha: 0.5, blur: 3, dy: -3 }); b.fill(box(0, 8, 46, 40, 4), CREAM); b.fill(box(0, 8, 40, 34, 3), c); sign(b, i, 0, 8, 12, CREAM); }, 2); add('mark-' + i, 40, 40, (b) => sign(b, i, 0, 0, 16, c), 2); });
add('pin', 60, 92, (b) => { b.fill(ell(8, -40, 14, 5), INK, { alpha: 0.45, blur: 3 }); b.line(seg(0, -42, 0, 12), 4.5, '#5e6470'); b.line(seg(-1, -40, -1, 12), 1.6, '#e8edf2'); fold(b, [-18, 24, -10, 38, 10, 38, 18, 24, 10, 8, -10, 8], -3, 27, RED, 0.45); }, 2);
add('true', 76, 76, (b) => { const p: Pt[] = []; for (let i = 0; i < 16; i++) { const a = i * 0.3927 + 0.2, r = i % 2 ? 15 : 34; p.push([Math.cos(a) * r, Math.sin(a) * r]); } b.fill([p], INK); b.fill(move([p], 0, 0, 0.8), OCHRE); b.fill(ell(0, 0, 9), RED); }, 2);
add('shards', 76, 60, (b) => { shade(b, 0, -16, 66, 14); fold(b, [-30, -14, -20, 6, -10, -14], -20, -8, '#4c8f9c', 0.5); fold(b, [-8, -16, 2, 12, 14, -4, 8, -18], 3, -6, '#8cc3c6', 0.5); fold(b, [16, -16, 26, 2, 32, -14], 25, -10, '#356e79', 0.5); }, 2);
add('tick', 48, 48, (b) => { b.fill(ell(0, 0, 21), GREEN); b.line(seg(-10, 0, -3, -8, 11, 9), 6, CREAM); }, 2);
add('bell', 80, 84, (b) => { fold(b, [-10, 28, 10, 28, 22, -8, 32, -20, -32, -20, -22, -8], 0, 2, OCHRE, 0.45); b.fill(ell(0, -25, 8), dim(OCHRE, 0.5)); b.line(ell(0, 32, 6)[0], 4, dim(OCHRE, 0.45), {}, true); }, 2);
add('phone', 112, 92, (b) => { shade(b, 0, -36, 100, 14); fold(b, [-42, -34, -28, 14, 28, 14, 42, -34], 0, -10, '#3a3440', 0.5); b.fill(ell(0, -12, 22), CREAM); for (let i = 0; i < 9; i++) { const a = i * 0.62 - 0.4; b.fill(ell(Math.cos(a) * 14, -12 + Math.sin(a) * 14, 3.6), '#3a3440'); } b.fill(ell(0, -12, 6), OCHRE); b.line(curve(seg(-42, 20, -34, 34, 0, 38, 34, 34, 42, 20)), 15, '#2b2433'); both((s) => fold(b, [s * 54, 16, s * 52, 30, s * 34, 30, s * 32, 14], s * 43, 23, '#4c4554', 0.5)); }, 2);
add('bowl', 200, 150, (b) => { shade(b, 6, -60, 160, 26); fold(b, [-88, 32, 88, 32, 60, -34, 34, -54, -34, -54, -60, -34], 0, -14, '#4c8f9c', 0.45); b.fill(ell(0, 32, 88, 20), '#2c5f6b'); b.fill(ell(0, 30, 78, 15), '#8cc3c6'); b.line(curve(seg(-70, 2, -30, -8, 30, -8, 70, 2)), 6, CREAM); b.fill(box(0, -58, 70, 12, 3), '#356e79'); }, 1.8);
add('earth', 970, 156, (b) => { b.fill(box(0, 0, 970, 156, 3), '#8a5a45'); const l = ['#c48a5c', '#a96a48', '#8a4f3c', '#6b3f38', '#53333a']; l.forEach((c, j) => { for (let i = 0; i < 24; i++) { const x = -485 + i * 41, y = 78 - j * 31, d = noise(i, j) * 14, e = noise(i + 1, j) * 14; b.fill(flat(x, y - d * (j ? 1 : 0), x + 42, y - e * (j ? 1 : 0), x + 42, -78, x, -78), noise(i, j + 5) > 0.5 ? c : dim(c, 0.08)); } }); }, 1.1);
add('needle', 130, 60, (b) => { b.line(seg(60, 14, -30, 6, -56, -8), 6, INK); b.fill(box(52, 14, 26, 24, 4), '#6d727e'); b.fill(flat(-64, -14, -50, -4, -52, -12), RED); }, 2);
add('line-0', 44, 208, (b) => { b.line(seg(0, -92, 0, 92), 5, '#2368a2'); fold(b, [-19, 98, 19, 98, 19, 72, 0, 56, -19, 72], 0, 82, '#2f7db8', 0.35); b.line(seg(0, 90, 0, 72), 4.5, CREAM); }, 1.8);
add('line-1', 44, 208, (b) => { b.line(seg(0, -92, 0, 92), 5, RED); fold(b, [-19, 98, 19, 98, 19, 72, 0, 56, -19, 72], 0, 82, RED, 0.35); both((s) => b.line(seg(s * 5, 90, s * 5, 72), 4.5, CREAM)); }, 1.8);
add('finger', 90, 104, (b) => { const p = flat(-9, 46, 5, 46, 8, 10, 28, 6, 30, -24, 16, -46, -18, -46, -32, -16, -24, -4, -10, 2); b.fill(p, INK, { alpha: 0.5, blur: 6, dy: -4 }); b.line(p[0], 6, INK, {}, true); b.fill(p, '#f3cfa8'); b.fill(flat(8, 10, 28, 6, 30, -24, 16, -46, 6, -20), '#dda77c'); }, 1.8);
// ── Those who speak ──
const head = (b: Brush, skin: string, coat: string): void => { fold(b, [-60, -80, -44, -36, 0, -26, 44, -36, 60, -80], 0, -56, coat, 0.35); fold(b, [-30, 32, -36, 4, -22, -28, 0, -36, 22, -28, 36, 4, 30, 32, 0, 42], -4, 6, skin, 0.22); both((s) => b.fill(ell(s * 13, 4, 4.4, 5.6), INK)); };
add('p-0', 160, 164, (b) => { head(b, '#efbf92', '#3d5f73'); fold(b, [-38, 14, -36, 44, 0, 58, 36, 46, 38, 14, 28, 28, -10, 26, -26, 26], 0, 40, '#352a30', 0.4); b.line(curve(seg(-8, -15, 0, -19, 9, -14)), 4, INK); b.line(curve(seg(-42, 0, -50, 26, -20, 60, 24, 62, 50, 26, 42, 0)), 6, '#5e6470'); both((s) => b.fill(box(s * 41, 2, 15, 26, 5), '#2b2433')); b.line(curve(seg(-40, -10, -34, -28, -14, -26)), 4, '#2b2433'); b.fill(ell(-12, -25, 5), '#2b2433'); });
add('p-1', 160, 164, (b) => { fold(b, [-46, 0, -40, 44, 0, 62, 40, 44, 46, 0, 28, -30, -28, -30], 0, 20, '#d9d6d0', 0.3); head(b, '#d9a27a', '#6d4a3c'); fold(b, [-36, 18, -24, 46, 0, 52, 24, 46, 36, 18, 0, 34], 0, 40, '#e9e6e0', 0.25); b.fill(ell(0, 62, 15, 12), '#c4c0ba'); both((s) => { b.line(seg(s * 7, 13, s * 20, 10), 3.4, '#8f8a84'); b.line(seg(s * 22, -8, s * 28, -12), 2.4, '#a8714e'); }); b.line(curve(seg(-10, -17, 0, -13, 10, -17)), 3.6, INK); });
add('p-2', 160, 164, (b) => { fold(b, [-40, -26, -44, 28, -24, 54, 24, 54, 44, 28, 40, -26, 20, 10, -20, 10], 0, 30, '#3c2a2a', 0.35); head(b, '#f4cda6', '#c8683f'); b.fill(flat(-36, 24, -30, 48, 30, 48, 36, 24, 10, 26, -4, 22), '#3c2a2a'); both((s) => fold(b, [s * 38, 40, s * 56, 52, s * 58, 30], s * 50, 41, RED, 0.4)); b.fill(ell(0, -15, 5, 6), '#8c3f2a'); both((s) => b.fill(ell(s * 21, -6, 6, 4), '#e8836b', { alpha: 0.5 })); });

// ── Buttons, tools, signs ──
add('t-pen', 88, 88, (b) => { b.line(seg(26, 30, -18, -18), 12, '#2368a2'); b.line(seg(20, 30, -20, -12), 3, '#7fb2da'); b.fill(flat(-24, -12, -12, -24, -34, -34), OCHRE); b.fill(flat(-31, -26, -26, -31, -34, -34), INK); });
add('t-compass', 88, 88, (b) => { b.line(seg(0, 26, -20, -32), 7, '#6d727e'); b.line(seg(0, 26, 20, -32), 7, '#8d93a0'); b.line(curve(seg(-26, -22, 0, -36, 26, -22)), 4, RED); fold(b, [-9, 36, 9, 36, 9, 18, -9, 18], 0, 27, OCHRE, 0.4); });
add('t-phone', 88, 88, (b) => { for (let i = 0; i < 9; i++) { const x = (i % 3 - 1) * 25, y = (1 - (i / 3 | 0)) * 25; fold(b, [x - 10, y + 10, x + 10, y + 10, x + 10, y - 10, x - 10, y - 10], x, y, i === 4 ? RED : CREAM, 0.35); } });
add('t-ear', 88, 88, (b) => { const p = curve(seg(-20, -4, -20, 26, 6, 36, 24, 18, 18, -4, 4, -14, 2, -32, -12, -34, -16, -20), true); b.fill([p], '#efbf92'); b.line(curve(seg(-10, 6, -6, 22, 8, 22, 10, 8, -2, 0)), 5, '#b9784f'); });
add('cloth', 66, 62, (b) => { b.line(seg(-30, 24, 30, 24), 3, WOOD); fold(b, [-20, 24, 20, 24, 24, 8, 14, 6, 14, -24, -14, -24, -14, 6, -24, 8], 0, 2, '#f4f0e6', 0.3); }, 2);
add('wetcloth', 66, 62, (b) => { b.line(seg(-30, 24, 30, 24), 3, WOOD); fold(b, [-20, 24, 20, 24, 24, 4, 14, 2, 12, -28, -12, -28, -14, 2, -24, 4], 0, 0, '#7d97aa', 0.35); for (const x of [-10, 4, 14]) b.fill(ell(x, -28, 2.6, 4), '#4f86ab'); }, 2);
add('cloud', 240, 170, (b) => { b.fill(ell(8, -46, 90, 26), INK, { alpha: 0.35, blur: 12 }); fold(b, [-100, -8, -70, 32, -34, 34, -12, 62, 34, 56, 52, 26, 92, 20, 100, -14, 60, -34, -60, -34], 0, 8, '#66738a', 0.45); }, 1.4);
add('flash', 60, 90, (b) => { b.fill(flat(6, 42, -20, -4, -2, -4, -10, -42, 22, 8, 4, 8), INK, { dx: 2, dy: -2 }); b.fill(flat(6, 42, -20, -4, -2, -4, -10, -42, 22, 8, 4, 8), '#ffe27a'); }, 2);
add('coin', 48, 48, (b) => { fold(b, [-9, 21, 9, 21, 21, 9, 21, -9, 9, -21, -9, -21, -21, -9, -21, 9], 0, 0, OCHRE, 0.4); b.fill(ell(0, 0, 12), dim(OCHRE, 0.25)); b.fill(ell(0, 1, 9, 7), CREAM); }, 2);
add('bit', 20, 20, (b) => b.fill(flat(-8, -5, 2, 8, 8, -6), '#ffffff'), 2);
const icon = (n: string, f: (b: Brush) => void): void => add('i-' + n, 48, 48, f, 2);
icon('pause', (b) => both((s) => b.fill(box(s * 9, 0, 10, 32), CREAM))); icon('back', (b) => b.fill(flat(-16, 0, 12, 18, 12, -18), CREAM)); icon('depth', (b) => { b.line(seg(0, 18, 0, -8), 7, CREAM); b.fill(flat(-14, -4, 14, -4, 0, -20), CREAM); b.line(seg(-20, 19, 20, 19), 5, CREAM); }); icon('no', (b) => both((s) => b.line(seg(-13, -13 * s, 13, 13 * s), 7, CREAM))); icon('up', (b) => b.fill(flat(-16, -10, 16, -10, 0, 16), CREAM)); icon('play', (b) => b.fill(flat(16, 0, -12, 18, -12, -18), CREAM));

const TINT: Record<string, string> = { red: '#c4492e', blue: '#2f6f8f', sea: '#2f7f7b', wood: '#6b4638', off: '#857c76', gold: '#c98a2c' };
/** Folded card: four faces that meet in a flat middle. */
const card = (b: Brush, w: number, h: number, c: string, d: number): void => { const x = w / 2, y = h / 2; b.fill(box(0, 0, w, h, 4), INK, { alpha: 0.5, blur: 7, dy: -7, dx: 3 }); b.fill(flat(-x, y, x, y, x - d, y - d, -x + d, y - d), lit(c, 0.34)); b.fill(flat(-x, y, -x + d, y - d, -x + d, -y + d, -x, -y), lit(c, 0.16)); b.fill(flat(x, y, x - d, y - d, x - d, -y + d, x, -y), dim(c, 0.16)); b.fill(flat(-x, -y, -x + d, -y + d, x - d, -y + d, x, -y), dim(c, 0.32)); b.fill(box(0, 0, w - d * 2, h - d * 2), c); };
export class Art {
  private tool: { write(name: string, p: PixelData, size?: { width: number; height: number }): string }; private made = new Set<string>();
  constructor(ctx: Ctx) { this.tool = paint(ctx) as unknown as Art['tool']; for (const f of FILES) this.made.add(f); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string { if (!this.made.has(name)) { const b = new Brush(w, h, k); draw(b); this.tool.write(name, b.pixels(), { width: w, height: h }); this.made.add(name); } return name; }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  sheet(w: number, h: number, color = CREAM): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 24, h + 30, w * h > 260000 ? 1 : 1.5, (b) => card(b, w, h, color, 6)); }
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 24, h + 30, 1.5, (b) => card(b, w, h, TINT[kind], 10)); }
  /** A strip of paper with what the pen drew on it: `cell` pixels a second. */
  strip(name: string, w: number, h: number, cell: number, p: Paper, from = 0, thunder = false): string { return this.make(name, w, h, 1.2, (b) => { b.fill(box(0, 0, w, h, 3), grad(0, h / 2, 0, -h / 2, '#fbf1da', '#f0e0bd')); for (let i = 0; i * cell <= w; i++) b.line(seg(-w / 2 + i * cell, -h / 2, -w / 2 + i * cell, h / 2), 2, i % 5 ? '#c9a98a' : '#b0805c', { alpha: 0.75 }); for (const y of [-0.3, 0, 0.3]) b.line(seg(-w / 2, y * h, w / 2, y * h), 1.2, '#c9a98a', { alpha: 0.5 }); const f = trace(thunder ? { ...p, first: 1e9 } : p), q: Pt[] = []; for (let x = 0; x <= w; x += 1.6) q.push([x - w / 2, f(from + x / cell) * h * 0.44]); b.line(q, 2.8, INK); if (thunder) { const x = p.first * cell - w / 2; b.fill(flat(x + 4, h * 0.46, x - 14, h * 0.2, x - 2, h * 0.2, x - 8, 2, x + 14, h * 0.26, x + 3, h * 0.26), '#e39a1c'); } }); }
}
void blob;
