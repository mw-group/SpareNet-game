// Pass the Face On, every picture: soft wax crayons on thick brown paper. Strokes run over the edge a little, the paper shows through.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting. Faces are laid together from parts by face.ts.

import type { Ctx } from '../../../engine/api/core';
import { paint, type PixelData } from '../../../engine/api/paint';
import { blend, blob, box, Brush, curve, ell, move, noise, poly, type Path, type Pt } from './brush';
import { FILES } from './files';

export const INK = '#4a2d22', PAPER = '#d9b88a', CREAM = '#fbe9c6', RED = '#cf4630', BLUE = '#33718f', GREEN = '#64904a', MUSTARD = '#e9ad38', ROSE = '#ec9f8c', GREY = '#8d7a6a';
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 1.6): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const bow = (...p: number[]): Pt[] => curve(seg(...p));
const lump = (...p: number[]): Path => blob(...seg(...p));
const flat = (...p: number[]): Path => poly(...seg(...p));
const both = (f: (s: number) => void): void => { f(-1); f(1); };

/** A line of crayon: two passes that do not quite meet. */
export function wax(b: Brush, pts: Pt[], width: number, color: string, closed = false, seed = 1): void { b.pen(pts, width, color, closed, seed); b.pen(pts.map(([x, y]): Pt => [x + 0.9, y - 0.7]), width * 0.72, blend(color, '#000000', 0.12), closed, seed + 5); }
/** A patch rubbed full with crayon: a thin first layer, strokes from the wrist over it, an edge drawn last. */
export function rub(b: Brush, p: Path, color: string, how: { edge?: string; width?: number; slant?: number; seed?: number; thick?: number } = {}): void {
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const l of p) for (const [x, y] of l) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  const m = Math.max(x1 - x0, y1 - y0), a = (how.slant ?? 56) * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, step = how.thick ?? Math.max(5, Math.min(11, m / 14)), seed = how.seed ?? 1;
  b.fill(p, color, { alpha: 0.86 });
  b.within(p, () => { for (let i = -m * 0.75, k = 0; i < m * 0.75; i += step, k++) { const j = (noise(k * 1.7, seed) - 0.5) * step, t = noise(k * 0.9, seed + 20); b.line([[cx - s * i - c * m + j, cy + c * i - s * m], [cx - s * i + c * m - j, cy + c * i + s * m]], step * (0.55 + t * 0.7), t > 0.5 ? blend(color, '#fff3d8', 0.26) : blend(color, '#5a2a18', 0.17), { alpha: 0.42 }); } });
  if (how.edge !== 'none') p.forEach((l, i) => wax(b, l, how.width ?? 6, how.edge ?? INK, true, seed + i * 3));
}
const scrawl = (b: Brush, amount = 0.72): void => { b.wax(amount, 2.1); };

// ── Heads, 440 by 460; the middle of the face is 0, 0 ──
export const FW = 440, FH = 470;
/** Half the width where the ears are, the top of the skull, the chin. */
export const HEADS: { w: number; top: number; chin: number; path: Path }[] = [
  { w: 88, top: 140, chin: -146, path: lump(0, 140, 62, 112, 88, 30, 78, -76, 36, -138, 0, -148, -36, -138, -78, -76, -88, 30, -62, 112) },
  { w: 112, top: 136, chin: -138, path: lump(0, 136, 74, 112, 112, 22, 102, -66, 54, -128, 0, -138, -54, -128, -102, -66, -112, 22, -74, 112) },
  { w: 152, top: 112, chin: -116, path: lump(0, 112, 88, 96, 150, 24, 142, -52, 80, -108, 0, -117, -80, -108, -142, -52, -150, 24, -88, 96) },
  { w: 130, top: 122, chin: -132, path: [curve(seg(-118, 116, 0, 124, 118, 116, 129, 100, 132, 0, 128, -112, 114, -128, 0, -134, -114, -128, -128, -112, -132, 0, -129, 100), true, 6)] },
  { w: 106, top: 152, chin: -140, path: lump(0, 154, 26, 122, 74, 62, 112, 6, 136, -58, 116, -118, 50, -142, 0, -144, -50, -142, -116, -118, -136, -58, -112, 6, -74, 62, -26, 122) },
  { w: 98, top: 134, chin: -136, path: lump(0, 134, 60, 116, 84, 60, 98, 10, 152, -52, 156, -100, 96, -136, 0, -142, -96, -136, -156, -100, -152, -52, -98, 10, -84, 60, -60, 116) },
];
const SKIN = '#f6dcae';
HEADS.forEach((h, i) => add('head-' + i, FW, FH, (b) => { rub(b, h.path, SKIN, { seed: i + 2, width: 7 }); b.within(h.path, () => both((s) => b.fill(ell(s * h.w * 0.62, -44, 26, 17), '#ec8f78', { alpha: 0.5, blur: 7 }))); scrawl(b, 0.5); }));
// Hair is drawn for a head that is 112 wide and 136 high; face.ts stretches it.
const HAIR: ((b: Brush) => void)[] = [
  (b) => { b.line(bow(-36, 112, -14, 122, 10, 121), 7, '#fff8e6', { alpha: 0.85 }); b.line(bow(26, 114, 34, 109), 6, '#fff8e6', { alpha: 0.8 }); },
  (b) => { for (const [x, y, a] of [[-18, 186, -8], [4, 200, 4], [26, 188, 18]]) wax(b, bow(2, 128, x * 0.5 + a * 0.2, 156, x, y), 11, '#a4552a', false, x + 30); },
  (b) => { rub(b, flat(-112, 48, -108, 92, -86, 128, -78, 170, 78, 170, 86, 128, 108, 92, 112, 48, 94, 66, 76, 98, -76, 98, -94, 66), '#4b4a52', { slant: 90, seed: 3 }); },
  (b) => { rub(b, lump(-4, 142, -8, 118, -34, 106, -82, 74, -108, 20, -124, 30, -124, 88, -92, 140, -40, 162, -4, 152), '#7a4526', { slant: 30, seed: 4 }); rub(b, lump(4, 142, 8, 118, 34, 106, 82, 74, 108, 20, 124, 30, 124, 88, 92, 140, 40, 162, 4, 152), '#7a4526', { slant: 150, seed: 5 }); },
  (b) => { const q: number[] = []; for (let i = 0; i <= 15; i++) { const a = (-18 + i * 14.4) * Math.PI / 180, r = i % 2 ? 1.0 : 1.17; q.push(Math.cos(a) * 146 * r, 66 + Math.sin(a) * 118 * r); } q.push(-104, 24, -84, 74, -40, 100, 0, 104, 40, 100, 84, 74, 104, 24); rub(b, lump(...q), '#c9572e', { slant: 40, seed: 6 }); for (const [x, y] of [[-90, 110], [-34, 146], [30, 142], [88, 108], [-116, 58], [116, 56]]) wax(b, ell(x, y, 13, 12)[0].slice(0, 20), 4, '#8c3317', false, x); },
  (b) => { rub(b, lump(0, 164, 74, 150, 122, 98, 136, 10, 146, -92, 168, -168, 116, -176, 102, -90, 100, 10, 86, 72, 44, 104, 0, 98, -44, 104, -86, 72, -100, 10, -102, -90, -116, -176, -168, -168, -146, -92, -136, 10, -122, 98, -74, 150), '#3c5563', { slant: 84, seed: 7 }); for (const s of [-1, 1]) for (const k of [0, 1]) wax(b, bow(s * (112 + k * 14), 40, s * (120 + k * 14), -60, s * (132 + k * 14), -150), 3.4, '#24363f', false, 9 + k); },
];
HAIR.forEach((f, i) => add('hair-' + i, FW, FH, (b) => { f(b); scrawl(b, 0.6); }));
// Brows, both together, 260 by 100
const BROWS: ((s: number) => Pt[])[] = [(s) => bow(s * 18, 26, s * 44, 10, s * 76, -20), (s) => bow(s * 20, -6, s * 46, 20, s * 76, -4), (s) => bow(s * 18, 4, s * 48, 5, s * 78, 4), (s) => bow(s * 17, 3, s * 48, 5, s * 80, 3), (s) => bow(s * 16, -20, s * 44, 0, s * 78, 26), (s) => bow(0, 3, s * 34, 9, s * 82, -5)];
BROWS.forEach((f, i) => add('brow-' + i, 260, 100, (b) => { both((s) => wax(b, f(s), [9, 9, 8, 21, 11, 16][i], '#4b3024', false, 3 + i + s)); scrawl(b, 0.6); }));
// Eyes, 260 by 120
const ball = (b: Brush, x: number, r: number, look = 0): void => { b.fill(ell(x, 0, r), '#fffaf0'); wax(b, ell(x, 0, r)[0], 5, INK, true, x + r); b.fill(ell(x + look, -1, r * 0.46), INK); b.fill(ell(x + look - r * 0.15, r * 0.17, r * 0.14), '#ffffff'); };
const EYES: ((b: Brush) => void)[] = [
  (b) => both((s) => b.fill(ell(s * 44, 0, 7), INK)), (b) => both((s) => { b.fill(ell(s * 44, 0, 10.5, 17), INK); b.fill(ell(s * 44 - 3, 7, 3.6), '#ffffff'); }),
  (b) => both((s) => { const p: Path = [[...ell(s * 46, 0, 24)[0].filter((q) => q[1] <= 1)]]; b.fill(p, '#fffaf0'); wax(b, p[0], 5, INK, true, 3 + s); b.fill(ell(s * 46, -7, 9, 8), INK); wax(b, bow(s * 46 - 29, 2, s * 46, 5, s * 46 + 29, 2), 8, INK, false, 4); }),
  (b) => both((s) => ball(b, s * 46, 23)), (b) => both((s) => { ball(b, s * 50, 40, -s * 4); for (const a of [50, 80, 110]) wax(b, seg(s * 50 + Math.cos(a * Math.PI / 180) * 42, Math.sin(a * Math.PI / 180) * 42, s * 50 + Math.cos(a * Math.PI / 180) * 53, Math.sin(a * Math.PI / 180) * 53), 4.5, INK, false, a); }), (b) => { ball(b, -50, 40, 3); ball(b, 46, 17); },
];
EYES.forEach((f, i) => add('eye-' + i, 260, 120, (b) => { f(b); scrawl(b, 0.3); }));
// Noses, 160 by 170; the bridge is at the top
const NOSE = '#ef9d7c', NOSES: ((b: Brush) => void)[] = [
  (b) => both((s) => b.fill(ell(s * 7, 0, 4), INK)), (b) => rub(b, ell(0, 0, 16, 14), NOSE, { width: 5, thick: 5 }), (b) => rub(b, lump(-6, 28, 6, 28, 18, -4, 14, -20, 0, -24, -14, -20, -18, -4), NOSE, { width: 5, thick: 6 }),
  (b) => rub(b, lump(-8, 56, 8, 56, 15, 4, 22, -34, 14, -50, 0, -54, -14, -50, -22, -34, -15, 4), NOSE, { width: 5.5, thick: 6 }), (b) => { rub(b, lump(-14, 48, 14, 48, 34, 10, 56, -20, 46, -48, 20, -50, 0, -58, -20, -50, -46, -48, -56, -20, -34, 10), NOSE, { width: 6, thick: 8 }); both((s) => b.fill(ell(s * 22, -38, 7, 5), '#8f4a36')); },
  (b) => { rub(b, lump(-14, 62, 8, 64, 34, 34, 52, -6, 46, -44, 20, -70, -2, -72, 8, -50, 0, -32, -22, -24, -26, 10), NOSE, { width: 6, thick: 7 }); wax(b, bow(-4, -28, 12, -22, 22, -34), 4, '#8f4a36'); },
];
NOSES.forEach((f, i) => add('nose-' + i, 160, 170, (b) => { f(b); scrawl(b, 0.45); }));
// Mouths, 220 by 110
const LIP = '#b8382c', MOUTHS: ((b: Brush) => void)[] = [
  (b) => { wax(b, bow(-50, -20, -28, 8, 0, 16, 28, 8, 50, -20), 9, LIP); wax(b, bow(-20, -28, 0, -23, 20, -28), 4.5, INK); }, (b) => wax(b, bow(-44, 0, 0, 1, 44, 0), 9, LIP), (b) => { rub(b, ell(0, 0, 17, 19), '#8f2f28', { edge: LIP, width: 8, thick: 6 }); },
  (b) => { wax(b, bow(-50, 12, -28, -8, 0, -15, 28, -8, 50, 12), 9, LIP); both((s) => wax(b, bow(s * 46, 19, s * 55, 14, s * 57, 5), 5, LIP)); },
  (b) => { const p = lump(-64, 24, 0, 20, 64, 24, 52, -18, 22, -38, 0, -41, -22, -38, -52, -18); rub(b, p, '#8f2f28', { edge: LIP, width: 7 }); b.within(p, () => { b.fill(box(0, 20, 120, 20, 2), '#fffaf0'); b.fill(ell(0, -40, 30, 17), '#ea7d6d'); }); },
  (b) => { const p = lump(-70, 26, 0, 22, 70, 26, 56, -20, 24, -40, 0, -43, -24, -40, -56, -20); rub(b, p, '#7f2a26', { edge: LIP, width: 7 }); b.within(p, () => { b.fill(box(-32, 16, 28, 28, 3), '#fffaf0'); b.fill(box(26, 17, 26, 26, 3), '#fffaf0'); b.fill(box(54, 18, 20, 20, 3), '#fffaf0'); b.fill(box(8, -36, 22, 22, 3), '#fffaf0'); }); },
];
MOUTHS.forEach((f, i) => add('mouth-' + i, 220, 110, (b) => { f(b); scrawl(b, 0.35); }));
// One ear, the right one, 150 by 190; it is fixed at its left edge, x = -50
const ear = (b: Brush, k: number, out: number): void => { const p = lump(-58, 34 * k, -36, 54 * k, -10 + out, 52 * k, 10 + out, 18 * k, 0 + out * 0.5, -22 * k, -30, -48 * k, -56, -34 * k); rub(b, p, SKIN, { width: 6, thick: 7 }); if (k > 0.5) wax(b, bow(-38, 26 * k, -16 + out * 0.6, 28 * k, -12 + out * 0.4, 2, -30, -14 * k), 4.5, '#c97f5c'); };
const EARS: ((b: Brush) => void)[] = [(b) => { wax(b, bow(-50, 24, -41, 18, -40, -4, -50, -18), 6, INK); }, (b) => ear(b, 0.52, -20), (b) => ear(b, 0.86, -6), (b) => ear(b, 1.25, 8), (b) => ear(b, 1.5, 48), (b) => { ear(b, 1.25, 8); }];
EARS.forEach((f, i) => add('ear-' + i, 170, 190, (b) => { f(b); scrawl(b, 0.5); }));
add('ear-5b', 170, 190, (b) => { rub(b, lump(-58, 34, -36, 48, -4, 44, 12, 18, 30, -16, 4, -30, -20, -12, -40, -40, -56, -34), SKIN, { width: 6, thick: 7 }); rub(b, lump(-34, 48, -4, 44, 14, 16, 32, -18, 4, -26, -16, 6), '#efc894', { width: 5, thick: 7 }); scrawl(b, 0.5); });
// Little things, all on the canvas of the head
const flower = (b: Brush, x: number, y: number, r: number, c: string): void => { for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; rub(b, ell(x + Math.cos(a) * r, y + Math.sin(a) * r, r * 0.62), c, { width: 4, thick: 6, seed: i }); } rub(b, ell(x, y, r * 0.52), MUSTARD, { width: 4, thick: 5 }); };
const THINGS: ((b: Brush) => void)[] = [
  () => undefined, (b) => { b.fill(ell(62, -58, 8), '#5a2c1c'); b.fill(ell(59, -55, 2.4), '#c79a7a'); },
  (b) => { both((s) => { b.fill(ell(s * 48, 26, 40), '#cfe6ea', { alpha: 0.35 }); wax(b, ell(s * 48, 26, 41)[0], 8, '#2f5a70', true, 4 + s); wax(b, seg(s * 90, 30, s * 122, 38), 7, '#2f5a70', false, 2); }); wax(b, bow(-9, 30, 0, 36, 9, 30), 7, '#2f5a70'); },
  (b) => { both((s) => rub(b, lump(s * 2, -40, s * 28, -36, s * 58, -52, s * 76, -40, s * 60, -68, s * 28, -66, s * 4, -56), '#6b4027', { width: 5, slant: 90 - s * 50, thick: 6 })); },
  (b) => { rub(b, lump(-118, -140, -60, -160, 0, -166, 60, -160, 118, -140, 126, -176, 70, -204, 0, -210, -70, -204, -126, -176), RED, { slant: 80 }); rub(b, flat(36, -180, 82, -176, 92, -230, 40, -230), RED, { slant: 90 }); for (const x of [-80, -30, 20]) wax(b, bow(x, -152, x + 6, -176, x + 2, -200), 7, CREAM, false, x); },
  (b) => flower(b, 84, 118, 21, '#f2e2ef'),
  // Gifts of the owners
  (b) => { rub(b, flat(-62, 128, -72, 196, -36, 164, 0, 206, 36, 164, 72, 196, 62, 128), MUSTARD, { slant: 20 }); for (const x of [-34, 0, 34]) rub(b, ell(x, 142, 8), x ? BLUE : RED, { width: 3, thick: 4 }); },
  (b) => { rub(b, lump(-10, 134, -58, 150, -96, 194, -30, 196, 2, 162), GREEN); wax(b, bow(-6, 136, -44, 166, -84, 190), 4, '#355a28'); },
  (b) => { rub(b, lump(-46, 134, -54, 172, -40, 212, -20, 192, 20, 192, 40, 212, 54, 172, 46, 134, 0, 126), '#8a7f78'); both((s) => b.fill(ell(s * 18, 168, 4.5, 6), INK)); b.fill(ell(0, 158, 5, 4), '#d9776a'); both((s) => wax(b, seg(s * 14, 154, s * 40, 158), 3, INK)); },
  (b) => { rub(b, ell(0, 176, 52, 47), '#e0563a', { slant: 70 }); wax(b, bow(-46, 164, 0, 154, 46, 164), 5, CREAM); wax(b, bow(-46, 188, 0, 198, 46, 188), 5, CREAM); wax(b, seg(0, 222, 0, 230), 6, INK); },
  (b) => { rub(b, flat(-54, 132, 54, 132, 0, 232), BLUE, { slant: 30 }); for (const [x, y] of [[-20, 152], [16, 158], [0, 190]]) b.fill(ell(x, y, 7), MUSTARD); rub(b, ell(0, 226, 12), CREAM, { width: 4, thick: 5 }); },
  (b) => { wax(b, bow(18, -80, 60, -98, 104, -100), 11, '#7a4a26'); rub(b, box(116, -96, 32, 30, 5), '#7a4a26', { width: 5, thick: 5 }); for (const [x, y, r] of [[116, -62, 7], [126, -40, 10], [116, -12, 13]]) wax(b, ell(x, y, r)[0], 4, GREY, true, y); },
  (b) => { rub(b, ell(-74, 118, 24), MUSTARD, { width: 4 }); rub(b, ell(-58, 134, 16), MUSTARD, { width: 4 }); b.fill(ell(-62, 138, 3), INK); rub(b, flat(-46, 136, -32, 130, -46, 126), RED, { width: 3, thick: 4 }); },
  (b) => { wax(b, bow(-150, 20, -122, 110, 0, 166, 122, 110, 150, 20), 14, RED); both((s) => rub(b, box(s * 142, 2, 40, 74, 16), RED, { slant: 90 })); },
  (b) => { rub(b, lump(0, -146, -50, -118, -58, -164, -46, -186, 0, -160, 46, -186, 58, -164, 50, -118), '#8c4a83', { slant: 60 }); rub(b, ell(0, -152, 14), '#c47fb8', { width: 4, thick: 5 }); },
  (b) => { for (let i = 0; i < 7; i++) { const a = (24 + i * 22) * Math.PI / 180; flower(b, Math.cos(a) * 118, 40 + Math.sin(a) * 102, 11, i % 2 ? '#f2e2ef' : ROSE); } },
  (b) => { rub(b, lump(-92, 128, -84, 176, 0, 214, 84, 176, 92, 128, 0, 134), '#7c8a4a', { slant: 60 }); rub(b, lump(-150, 118, -92, 136, 0, 140, 92, 136, 150, 118, 92, 116, 0, 122, -92, 116), '#7c8a4a', { slant: 10 }); rub(b, box(0, 142, 176, 16, 4), RED, { width: 4, thick: 5 }); },
  (b) => { rub(b, flat(40, 60, 56, 60, 88, 196, 30, 190), '#ead7b4', { width: 0.01 }); const p: Pt[] = []; for (let i = 0; i < 11; i++) { const a = Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 17 : 38; p.push([74 + Math.cos(a) * r, 148 + Math.sin(a) * r]); } rub(b, [p], MUSTARD, { width: 5, slant: 20 }); },
];
export const GIFTS = THINGS.length - 6;
THINGS.forEach((f, i) => { if (i) add('thing-' + i, FW, FH, (b) => { f(b); scrawl(b, i === 2 ? 0.3 : 0.5); }); });
/** Shoulders in somebody's colour. */
export const COATS = ['#4d7f8c', '#c98f4a', '#8a5d7c', '#5b7d4a', '#b5533c', '#e2b04a', '#46557a', '#d08a86', '#93806c', '#3f6f66', '#cbbf9a', '#e9eef2'];
COATS.forEach((c, i) => add('coat-' + i, 380, 130, (b) => { rub(b, lump(-176, -78, -168, -20, -110, 24, -40, 38, 0, 24, 40, 38, 110, 24, 168, -20, 176, -78), c, { slant: 74, seed: i }); wax(b, bow(-42, 38, -20, 6, 0, -4, 20, 6, 42, 38), 7, blend(c, INK, 0.45)); for (const y of [-26, -50]) b.fill(ell(0, y, 5), CREAM); scrawl(b, 0.6); }, 1.3));

// ── What the villagers wear: on the canvas of the head as well ──
const WEAR: Record<string, (b: Brush) => void> = {
  fisher: (b) => { rub(b, lump(-150, 84, -96, 104, -80, 160, 0, 178, 80, 160, 96, 104, 150, 84, 90, 78, 0, 88, -90, 78), MUSTARD, { slant: 20 }); wax(b, bow(-92, 108, 0, 116, 92, 108), 8, '#a8701c'); },
  baker: (b) => { rub(b, lump(-84, 104, -96, 142, -128, 176, -84, 214, -30, 204, 0, 226, 34, 204, 88, 214, 128, 176, 96, 142, 84, 104, 0, 112), '#fff6e2', { slant: 90 }); wax(b, bow(-86, 128, 0, 136, 86, 128), 6, '#cdb58e'); },
  teacher: (b) => { rub(b, ell(0, 172, 40, 36), '#6a5b54', { slant: 30 }); wax(b, seg(-54, 160, 60, 192), 7, RED); },
  postman: (b) => { rub(b, lump(-104, 100, -110, 150, -60, 172, 0, 176, 60, 172, 110, 150, 104, 100, 0, 108), BLUE, { slant: 30 }); rub(b, lump(-86, 102, 0, 110, 86, 102, 70, 84, 0, 80, -70, 84), '#23343f', { slant: 0 }); rub(b, box(0, 142, 44, 28, 5), MUSTARD, { width: 4, thick: 5 }); },
  barber: (b) => { rub(b, lump(-60, -52, -26, -40, 0, -48, 26, -40, 60, -52, 92, -34, 58, -72, 24, -66, 0, -58, -24, -66, -58, -72, -92, -34), '#5a3524', { width: 5, thick: 6 }); wax(b, seg(98, 96, 132, 34), 7, GREY); wax(b, seg(122, 96, 104, 34), 7, GREY); both((s) => wax(b, ell(115 + s * 17, 22, 12)[0], 6, RED, true, s)); },
  child: (b) => { rub(b, lump(-108, 74, -96, 146, 0, 178, 96, 146, 108, 74, 0, 104), RED, { slant: 40 }); rub(b, ell(0, 186, 20), CREAM, { width: 5, thick: 5 }); wax(b, bow(-104, 88, 0, 118, 104, 88), 10, CREAM); },
  master: (b) => { rub(b, box(0, 142, 184, 62, 8), '#46557a', { slant: 90 }); rub(b, lump(-112, 116, 0, 124, 112, 116, 86, 92, 0, 86, -86, 92), '#2c3550', { slant: 0 }); wax(b, seg(-86, 124, 86, 124), 8, MUSTARD); wax(b, seg(-84, 152, 84, 152), 5, RED); },
  florist: (b) => { flower(b, -78, 120, 19, ROSE); flower(b, -30, 146, 17, '#f2e2ef'); flower(b, 22, 148, 19, MUSTARD); flower(b, 72, 122, 17, ROSE); },
  granny: (b) => { rub(b, ell(0, 176, 46, 40), '#e9e0d6', { slant: 30 }); rub(b, lump(-116, 40, -106, 112, -50, 148, 0, 152, 50, 148, 106, 112, 116, 40, 92, 76, 40, 108, -40, 108, -92, 76), '#e9e0d6', { slant: 50 }); },
  painter: (b) => { rub(b, lump(-120, 100, -96, 146, -20, 178, 70, 172, 128, 128, 104, 96, 0, 106), '#8c4a83', { slant: 20 }); wax(b, bow(-8, 174, -2, 192, 8, 198), 9, '#5a2c54'); },
  milkman: (b) => { rub(b, lump(-100, 100, -92, 148, 0, 164, 92, 148, 100, 100, 0, 108), '#f3f0e4', { slant: 20 }); rub(b, lump(-10, 108, 92, 102, 126, 84, 70, 80, 0, 86), '#b9c8c4', { slant: 0 }); },
};
for (const [n, f] of Object.entries(WEAR)) add('wear-' + n, FW, FH, (b) => { f(b); scrawl(b, 0.5); });
add('snowman', FW, FH, (b) => { rub(b, ell(0, -20, 128, 122), '#f4f8fa', { slant: 20, width: 7 }); b.fill(ell(-46, 20, 12), INK); b.fill(ell(40, 20, 12), INK); rub(b, flat(-8, 0, 4, -30, 116, -26), '#ea7f2e', { slant: 0, width: 5 }); for (let i = 0; i < 6; i++) b.fill(ell(-50 + i * 20, -74 + Math.abs(i - 2.5) * 6, 7), INK); rub(b, box(0, 150, 140, 90, 6), '#3d4a52', { slant: 90 }); rub(b, box(0, 106, 210, 18, 6), '#3d4a52', { slant: 0 }); wax(b, seg(-68, 124, 68, 124), 12, RED); scrawl(b, 0.5); });
// The hat of the tenth owner, drawn for the same head as the hair: crown and one flap
add('cap', FW, FH, (b) => { rub(b, lump(-116, 74, -124, 128, -74, 184, 0, 198, 74, 184, 124, 128, 116, 74, 0, 100), '#5b7d4a', { slant: 50 }); wax(b, bow(-114, 92, 0, 118, 114, 92), 13, CREAM); rub(b, ell(0, 202, 20), CREAM, { width: 5, thick: 5 }); scrawl(b, 0.5); });
add('flap', 110, 200, (b) => { rub(b, lump(-30, 88, 30, 88, 36, 0, 22, -80, 0, -90, -22, -80, -36, 0), '#5b7d4a', { slant: 80 }); wax(b, bow(-22, -66, 0, -76, 22, -66), 9, CREAM); scrawl(b, 0.5); });
add('hatch', FW, FH, (b) => { b.within(box(110, 0, 220, FH), () => { for (let i = -30; i < 30; i++) wax(b, seg(-120, i * 20, 260, i * 20 + 190), 5, '#8a6a4a', false, i); }); wax(b, seg(0, 200, 0, -200), 4, '#8a6a4a'); scrawl(b, 0.7); }, 1);

// ── Umbrellas, 190 by 200, half open and standing on their tips ──
const UMB: [string, string, (b: Brush, p: Path) => void][] = [
  [RED, INK, (b) => { for (const x of [-52, -18, 18, 52]) wax(b, seg(x, 90, x * 1.2, -30), 5, CREAM, false, x); for (const y of [0, 32, 58]) wax(b, bow(-90, y - 8, 0, y + 6, 90, y - 8), 5, CREAM, false, y); }],
  ['#dbe9e6', '#5d8089', (b) => { for (const x of [-40, 0, 40]) wax(b, bow(x * 0.3, 80, x, 30, x * 1.3, -14), 3, '#5d8089', false, x); b.fill(ell(-34, 40, 12, 24, 30), '#ffffff', { alpha: 0.7 }); }],
  ['#b98a4e', '#6b4422', (b) => { for (let i = -5; i < 6; i++) wax(b, bow(0, 90, i * 12, 40, i * 17, -20), 3, '#6b4422', false, i); }], [MUSTARD, INK, (b) => { for (const [x, y] of [[-46, 20], [0, 48], [44, 14], [-8, 4]]) b.fill(ell(x, y, 8), '#fff3cd'); }],
  ['#f6e6dc', '#b07a72', (b) => { for (let i = -4; i < 5; i++) wax(b, ell(i * 20, -20 + Math.abs(i) * 2, 11, 9)[0], 3.5, '#cf8f86', true, i); wax(b, bow(-70, 16, 0, 28, 70, 16), 4, '#cf8f86'); }], ['#3f3b40', '#201c1e', (b) => { for (const x of [-46, 0, 46]) wax(b, bow(x * 0.2, 88, x, 30, x * 1.3, -16), 3, '#8a8086', false, x); }],
  ['#f3c53c', INK, (b) => { both((s) => b.fill(ell(s * 24, 40, 7, 9), INK)); rub(b, lump(-26, 18, 0, 26, 26, 18, 18, 2, 0, -2, -18, 2), '#e5762c', { width: 4, thick: 5 }); }], ['#5f7f9f', '#2e4358', (b) => { for (const y of [-2, 26, 54]) wax(b, bow(-86 + y * 0.6, y - 6, 0, y + 6, 86 - y * 0.6, y - 6), 4, '#2e4358', false, y); }],
  ['#7f9a68', INK, (b) => { rub(b, box(-34, 24, 36, 32, 3), ROSE, { width: 3, thick: 5 }); rub(b, box(30, 44, 30, 28, 3), MUSTARD, { width: 3, thick: 5 }); rub(b, box(48, 4, 30, 24, 3), BLUE, { width: 3, thick: 5 }); }], ['#8c5a3a', INK, (b) => { rub(b, lump(-40, 84, -34, 116, 34, 116, 40, 84), '#5b7d4a', { thick: 6 }); wax(b, bow(-84, 4, 0, 18, 84, 4), 8, CREAM); }],
  ['#c4552f', '#5a2413', (b) => { wax(b, bow(-78, 10, 0, 26, 78, 10), 11, '#f4dfb4'); for (let i = -4; i < 5; i++) wax(b, bow(0, 90, i * 14, 40, i * 20, -20), 2.6, '#5a2413', false, i); }], ['#4d7f8c', INK, (b) => { wax(b, bow(-50, 60, 0, 70, 50, 60), 8, CREAM); }], ['#c97f8c', INK, (b) => { for (const x of [-40, 40]) { b.fill(ell(x, 24, 13), CREAM); b.fill(ell(x, 24, 6), RED); } }], ['#8f77a8', INK, (b) => { const p: Pt[] = []; for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 11 : 26; p.push([Math.cos(a) * r, 34 + Math.sin(a) * r]); } rub(b, [p], MUSTARD, { width: 4, thick: 6 }); }],
];
const roof = lump(0, 92, 40, 78, 78, 36, 94, -18, 72, -8, 50, -22, 25, -9, 0, -23, -25, -9, -50, -22, -72, -8, -94, -18, -78, 36, -40, 78);
const umbrella = (b: Brush, i: number): void => { const [c, e, f] = UMB[i]; wax(b, seg(0, -14, 0, -74), 7, '#6b4422'); wax(b, bow(0, -72, 2, -92, 18, -94, 24, -80), 8, '#6b4422'); wax(b, seg(0, 90, 0, 100), 7, '#6b4422'); rub(b, roof, c, { edge: 'none', slant: 60, seed: i }); b.within(roof, () => f(b, roof)); wax(b, roof[0], 6, e, true, i); };
UMB.forEach((_, i) => add('umb-' + i, 200, 210, (b) => { if (i === 11) { b.within(flat(-100, 110, 100, 110, 100, -110, -100, -110), () => umbrella(b, i)); } else umbrella(b, i); scrawl(b, 0.5); }));

// ── Places: paper with a scene drawn on it, larger than the screen ──
const sheetOf = (b: Brush): void => { b.fill(box(0, 0, 1080, 1800), PAPER); b.grain(0.07, 60); b.grain(0.1, 3); b.grain(0.05, 1.2, 6); };
const strokes = (b: Brush, y: number, h: number, c: string, alpha: number, seed: number, slant = 12): void => { b.within(box(0, y, 1080, h), () => { for (let i = 0; i < h / 13 + 8; i++) { const v = y - h / 2 - 40 + i * 13; b.line(bow(-560, v - slant * 3 + noise(i, seed) * 14, 0, v + noise(i, seed + 3) * 16, 560, v + slant * 3 + noise(i, seed + 9) * 14), 9 + noise(i, seed + 6) * 7, c, { alpha: alpha * (0.6 + 0.4 * noise(i, seed + 12)) }); } }); };
add('bg-station', 1080, 1800, (b) => { sheetOf(b); strokes(b, 640, 520, '#7ea9b0', 0.5, 2); strokes(b, -640, 520, '#b0835a', 0.5, 5, 4); rub(b, flat(-560, 470, 0, 640, 560, 470, 560, 420, -560, 420), '#a9543a', { slant: 80, width: 8 }); for (const x of [-420, 420]) { rub(b, box(x, 20, 46, 800, 6), '#8a5a35', { slant: 90 }); } rub(b, box(0, 392, 1080, 34, 4), '#8a5a35', { slant: 0 }); for (let i = 0; i < 46; i++) { const x = noise(i, 4) * 1040 - 520, y = 400 + noise(i, 8) * 480; wax(b, seg(x, y, x - 7, y - 32), 4, '#4d7f8c', false, i); } scrawl(b, 0.32); }, 0.8);
add('bg-desk', 1080, 1800, (b) => { sheetOf(b); strokes(b, 0, 1800, '#c79a63', 0.2, 3); for (const [x, y, r] of [[-430, 700, 60], [440, -760, 80], [450, 560, 34]]) wax(b, ell(x, y, r)[0].slice(4), 7, '#b98a55', false, r); scrawl(b, 0.25); }, 0.8);
add('bg-village', 1080, 1800, (b) => { sheetOf(b); strokes(b, 700, 420, '#8fb3b2', 0.55, 2); rub(b, lump(-640, 380, -420, 560, -160, 440, 120, 600, 380, 470, 640, 560, 640, 200, -640, 200), '#88a067', { slant: 40, width: 7 }); strokes(b, -300, 1200, '#cfa56c', 0.35, 7); for (const [x, y, c] of [[-300, 470, RED], [-120, 440, MUSTARD], [90, 480, BLUE], [310, 450, ROSE]] as [number, number, string][]) { rub(b, box(x, y, 130, 120, 4), '#f1dcb2', { slant: 90 }); rub(b, flat(x - 84, y + 52, x, y + 128, x + 84, y + 52), c, { slant: 30 }); rub(b, box(x, y - 28, 32, 60, 4), '#7a4a26', { width: 4, thick: 6 }); } scrawl(b, 0.32); }, 0.8);

// ── Small signs and things of the station ──
const icon = (n: string, f: (b: Brush) => void, s = 80): void => add(n, s, s, (b) => { f(b); scrawl(b, 0.3); }, 2);
icon('i-pause', (b) => both((s) => wax(b, seg(s * 11, 18, s * 11, -18), 12, CREAM))); icon('i-back', (b) => wax(b, seg(12, 22, -14, 0, 12, -22), 11, CREAM)); icon('i-next', (b) => wax(b, seg(-12, 22, 14, 0, -12, -22), 11, CREAM));
icon('i-lock', (b) => { wax(b, bow(-13, 2, -13, 20, 0, 28, 13, 20, 13, 2), 7, GREY); rub(b, box(0, -11, 42, 32, 6), GREY, { width: 5, thick: 6 }); }); icon('more', (b) => { wax(b, seg(-18, 0, 18, 0), 9, RED); wax(b, seg(0, 18, 0, -18), 9, RED); }, 56); icon('less', (b) => wax(b, seg(-18, 0, 18, 0), 9, BLUE), 56); icon('blind', (b) => { wax(b, bow(-22, 0, 0, 14, 22, 0, 0, -14, -22, 0), 5, GREY); wax(b, seg(-20, -18, 20, 18), 7, GREY); }, 56);
icon('i-book', (b) => { rub(b, box(0, 0, 48, 54, 5), GREEN, { width: 5 }); wax(b, seg(-14, 25, -14, -25), 4, INK); wax(b, seg(-2, 10, 16, 10), 4, CREAM); wax(b, seg(-2, -4, 12, -4), 4, CREAM); }); icon('i-tea', (b) => { rub(b, lump(-22, 6, 22, 6, 16, -24, -16, -24), CREAM, { width: 5, thick: 6 }); wax(b, bow(22, 2, 34, -4, 20, -14), 5, INK); for (const x of [-9, 7]) wax(b, bow(x, 14, x + 5, 22, x - 2, 32), 4, CREAM); }); icon('coin', (b) => { rub(b, ell(0, 0, 25), MUSTARD, { width: 5, thick: 6 }); wax(b, bow(-12, -4, 0, 9, 12, -4, -12, -4), 4, '#8a5a14'); wax(b, seg(0, -4, 0, -13), 4, '#8a5a14'); }, 64);
icon('i-frame', (b) => { rub(b, box(0, 0, 54, 60, 4), '#8a5a35', { width: 5 }); rub(b, box(0, 0, 32, 38, 3), CREAM, { width: 4, thick: 6 }); }); icon('tick', (b) => wax(b, seg(-18, 0, -5, -14, 20, 18), 10, GREEN), 64); icon('heart', (b) => rub(b, lump(0, -26, 26, 2, 24, 18, 12, 24, 0, 14, -12, 24, -24, 18, -26, 2), RED, { width: 5, thick: 6 }), 72); icon('spark', (b) => { for (let i = 0; i < 4; i++) { const a = i * Math.PI / 4; wax(b, seg(Math.cos(a) * -13, Math.sin(a) * -13, Math.cos(a) * 13, Math.sin(a) * 13), 4, MUSTARD, false, i); } }, 40);
add('ring', 200, 200, (b) => { const p = ell(0, 0, 74, 62)[0]; wax(b, [...p.slice(6), ...p.slice(0, 12)].map(([x, y], i): Pt => [x * (1 + i * 0.0016), y * (1 + i * 0.0022)]), 8, RED); scrawl(b, 0.5); }); add('pointer', 110, 130, (b) => { rub(b, lump(-14, 44, 0, 58, 13, 44, 14, 8, 34, 8, 46, -8, 40, -44, 14, -56, -18, -50, -44, -18, -36, -4, -14, -10), '#fff3d8', { width: 6 }); scrawl(b, 0.3); });
add('arrow', 90, 60, (b) => { wax(b, bow(-34, -4, 0, 6, 32, 0), 7, INK); wax(b, seg(16, 18, 34, 0, 14, -16), 7, INK); scrawl(b, 0.4); });
add('bench', 360, 170, (b) => { rub(b, box(0, 20, 330, 26, 5), '#a86a3a', { slant: 0 }); rub(b, box(0, 62, 330, 22, 5), '#a86a3a', { slant: 0 }); both((s) => { rub(b, box(s * 130, -28, 20, 84, 3), '#6b4422', { slant: 90 }); }); scrawl(b); }, 1.2); add('rack', 170, 200, (b) => { rub(b, box(0, -30, 130, 120, 6), '#6a7f8c', { slant: 90 }); both((s) => wax(b, bow(s * 30, 30, s * 30, 74, s * 44, 90, s * 54, 76), 9, s < 0 ? RED : MUSTARD)); scrawl(b); }, 1.2); add('stove', 180, 230, (b) => { rub(b, box(0, 74, 30, 90, 4), '#4a4448', { slant: 90 }); rub(b, box(0, -20, 140, 130, 14), '#5a5258', { slant: 80 }); rub(b, box(0, -20, 76, 60, 8), '#e5762c', { slant: 60, width: 5 }); wax(b, bow(-18, -40, -10, -14, 0, -30, 12, -8, 20, -40), 6, MUSTARD); both((s) => wax(b, seg(s * 50, -86, s * 58, -106), 10, '#4a4448')); scrawl(b); }, 1.2); add('box', 220, 170, (b) => { rub(b, box(0, -36, 196, 70, 6), '#a86a3a', { slant: 0 }); for (let i = 0; i < 5; i++) { wax(b, seg(-76 + i * 38, 0, -76 + i * 38, 26), 5, GREEN); flower(b, -76 + i * 38, 40, 12, i % 2 ? ROSE : '#f2e2ef'); } scrawl(b); }, 1.2);
/** Stamps instead of names: sixteen, so that nobody has to type. */
const STAMP: ((b: Brush) => void)[] = [
  (b) => { b.fill(lump(-30, 0, 0, 18, 24, 2, 36, 16, 34, -16, 24, -4, 0, -18), CREAM); b.fill(ell(-16, 4, 3.4), RED); }, (b) => { b.fill([[...ell(0, 0, 28)[0].filter((q) => q[0] < 8), ...ell(15, 4, 22)[0].filter((q) => q[0] < 8).reverse()]], CREAM); }, (b) => { for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; b.line(seg(Math.cos(a) * 21, Math.sin(a) * 21, Math.cos(a) * 32, Math.sin(a) * 32), 5, CREAM); } b.fill(ell(0, 0, 15), CREAM); }, (b) => { for (const [x, y] of [[-12, 8], [12, 8], [0, 22], [-7, -8], [7, -8]]) b.fill(ell(x, y, 11), CREAM); b.line(seg(0, -8, 0, -30), 5, CREAM); },
  (b) => { b.fill(lump(-22, 14, -20, 32, -8, 22, 8, 22, 20, 32, 22, 14, 22, -12, 0, -24, -22, -12), CREAM); both((s) => b.fill(ell(s * 9, 2, 3.4), RED)); }, (b) => { b.fill(ell(0, -8, 24, 19), CREAM); b.line(seg(0, 10, 4, 30), 5, CREAM); }, (b) => { b.fill(flat(-28, -6, 28, -6, 18, -22, -18, -22), CREAM); b.fill(flat(0, 0, 0, 30, 24, 0), CREAM); }, (b) => { for (let i = 0; i < 3; i++) { const a = i * Math.PI / 3; b.line(seg(Math.cos(a) * -28, Math.sin(a) * -28, Math.cos(a) * 28, Math.sin(a) * 28), 5, CREAM); } },
  (b) => { b.fill(lump(0, 30, 30, -10, 10, -14, 14, -26, -14, -26, -10, -14, -30, -10), CREAM); }, (b) => { b.fill(lump(0, 28, 20, 0, 12, -22, -12, -22, -20, 0), CREAM); }, (b) => { b.fill(ell(0, -4, 26, 20), CREAM); for (const x of [-12, 0, 12]) b.line(seg(x, 12, x, -20), 3, RED); b.fill(ell(26, 2, 8), CREAM); }, (b) => { b.line(bow(-10, -18, -10, 24, 20, 30, 20, -10), 5, CREAM); b.fill(ell(-17, -20, 10, 8), CREAM); b.fill(ell(13, -12, 10, 8), CREAM); },
  (b) => { b.fill(lump(-28, -10, -20, 12, 0, 20, 20, 12, 28, -10), CREAM); b.fill(box(0, -18, 24, 16, 5), CREAM); }, (b) => { const p: Pt[] = []; for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 13 : 31; p.push([Math.cos(a) * r, Math.sin(a) * r]); } b.fill([p], CREAM); }, (b) => { b.fill(box(0, -10, 40, 28, 3), CREAM); b.fill(flat(-28, 4, 0, 30, 28, 4), CREAM); }, (b) => { b.fill(ell(-6, 0, 22), CREAM); b.fill(ell(16, 14, 13), CREAM); b.fill(flat(26, 16, 38, 11, 26, 8), CREAM); },
];
const SEAL = [RED, BLUE, '#b87414', GREEN, '#8a5d7c', '#a83a4a', '#2f6a6a', '#5a6a9a', '#7a5a2a', '#4a7a5a', '#6a7a2a', '#9a4a7a', '#b05a2a', '#46557a', '#8a4a3a', '#3a7a8a'];
export const STAMPS = STAMP.length;
STAMP.forEach((f, i) => add('stamp-' + i, 100, 100, (b) => { rub(b, ell(0, 0, 44), SEAL[i], { edge: blend(SEAL[i], INK, 0.4), width: 5 }); f(b); scrawl(b, 0.6); }));

const KINDS: Record<string, string> = { red: RED, blue: BLUE, green: GREEN, brown: '#8a5a35', mustard: '#c4841c', off: '#a08f7c' };
export class Art {
  private tool: { write(name: string, p: PixelData, size?: { width: number; height: number }): string };
  private made = new Set<string>();
  constructor(ctx: Ctx) { this.tool = paint(ctx) as unknown as Art['tool']; for (const f of FILES) this.made.add(f); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string { if (!this.made.has(name)) { const b = new Brush(w, h, k); draw(b); this.tool.write(name, b.pixels(), { width: w, height: h }); this.made.add(name); } return name; }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  /** A sheet of paper cut by hand. */
  sheet(w: number, h: number, color = CREAM): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 40, h + 44, w * h > 160000 ? 1 : 1.5, (b) => { const n = (x: number, y: number): Pt => [x + (noise(x / 30, y / 30 + w) - 0.5) * 9, y + (noise(x / 30 + 9, y / 30 + h) - 0.5) * 9], e: Pt[] = [], X = w / 2, Y = h / 2, m = Math.max(2, Math.round(w / 34)), l = Math.max(2, Math.round(h / 34)); for (let i = 0; i < m; i++) e.push(n(-X + w * i / m, Y)); for (let i = 0; i < l; i++) e.push(n(X, Y - h * i / l)); for (let i = 0; i < m; i++) e.push(n(X - w * i / m, -Y)); for (let i = 0; i < l; i++) e.push(n(-X, -Y + h * i / l)); const p: Path = [e]; b.fill(p, '#3a1f10', { dx: 3, dy: -6, blur: 9, alpha: 0.4 }); b.fill(p, color); b.within(p, () => { b.grain(0.05, 50); b.grain(0.05, 2); }); if (h > 90) b.pen(e.map(([x, y]): Pt => [x * (1 - 16 / w), y * (1 - 16 / h)]), 2.4, blend(color, '#8a5a35', 0.55), true, 3); }); }
  /** A button: a patch of crayon with a thick edge. */
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 30, h + 34, 1.5, (b) => { const c = KINDS[kind], p = box(0, 3, w - 8, h - 8, Math.min(26, h * 0.32)); b.fill(p, '#3a1f10', { dx: 2, dy: -6, blur: 6, alpha: 0.45 }); rub(b, p, c, { edge: blend(c, INK, 0.55), width: 6, slant: 24, thick: 10 }); }); }
}
