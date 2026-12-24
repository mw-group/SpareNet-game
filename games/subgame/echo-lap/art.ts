// Echo Lap, every picture: a coloured atlas with height lines, flat toy cars seen from above, plates and gates in signal colours, buttons like road signs.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting. The ground of a track is painted by ground.ts.

import type { Ctx } from '../../../engine/api/core';
import { paint, type PixelData } from '../../../engine/api/paint';
import { blend, blob, box, Brush, curve, ell, move, poly, type Path, type Pt } from './brush';
import { FILES } from './files';

export const INK = '#1b2440', WHITE = '#ffffff', RED = '#e8262c', PAPER = '#fffaf0', SIGN = '#1a6fc4', SUN = '#ffc21a', GREEN = '#1f8f4e';
/** You, then the echoes in the order of their laps, the old one last. */
export const COAT = [RED, '#2f7de0', '#ffc21a', '#35b35a', '#9a4fd0', '#ff7fb0', '#29c3c9', '#7b4a2c', '#8b8b95'];
/** Colour of every pair of plate and gate. */
export const KEY = ['#ff7414', '#0fa3c7', '#c13fd6', '#27a552'];
/** Land, land a step higher, edge of the road, road. */
export const LAND: [string, string, string, string][] = [['#2f957d', '#46ad90', '#124b42', '#fff3d8'], ['#cc5b40', '#de7857', '#6f2418', '#fff0d6'], ['#7bab38', '#98c553', '#38591a', '#fff4d6'], ['#2f74ad', '#4a90c6', '#143a60', '#f7f1e2'], ['#22275a', '#30376f', '#0c0f2c', '#c9c6ea'], ['#ea9fb0', '#f4bcc8', '#9c4d68', '#fffcf8'], ['#7f9ce2', '#9db6f2', '#40549c', '#ffffff']];
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 2): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const bow = (...p: number[]): Pt[] => curve(seg(...p));
const lump = (...p: number[]): Path => blob(...seg(...p));
const flat = (...p: number[]): Path => poly(...seg(...p));
const drop = (b: Brush, p: Path, dx = 7, dy = -8, a = 0.3): void => { b.fill(move(p, dx, dy), '#0b1030', { alpha: a }); };
const star = (r: number, x = 0, y = 0): Path => { const q: Pt[] = []; for (let n = 0; n < 10; n++) { const a = Math.PI / 2 + n * Math.PI / 5, u = n % 2 ? r * 0.45 : r; q.push([x + Math.cos(a) * u, y + Math.sin(a) * u]); } return [q]; };
export const mark = (n: number, r: number, x = 0, y = 0): Path => n === 0 ? ell(x, y, r * 0.86) : n === 1 ? flat(x - r, y - r * 0.8, x + r, y - r * 0.8, x, y + r) : n === 2 ? box(x, y, r * 1.6, r * 1.6, 3) : star(r * 1.1, x, y);

// ── Cars from above, the nose up ──
COAT.forEach((c, i) => add('car-' + i, 84, 132, (b) => {
  const body = [curve(seg(-22, 52, 22, 52, 28, 20, 28, -30, 24, -52, -24, -52, -28, -30, -28, 20), true, 6)] as Path, dark = blend(c, INK, 0.35), pale = blend(c, WHITE, 0.45);
  drop(b, body, 6, -7, 0.34); for (const [x, y] of [[-27, 28], [27, 28], [-27, -30], [27, -30]]) b.fill(box(x, y, 13, 26, 5), INK);
  if (!i) b.line([...body[0], body[0][0]], 9, WHITE); b.fill(body, c); b.within(body, () => { b.fill(box(17, 0, 24, 130), dark, { alpha: 0.45 }); b.fill(box(0, 0, 13, 130), i === 8 ? '#a9a9b4' : pale, { alpha: i ? 0.35 : 0.95 }); });
  b.fill([curve(seg(-19, 22, 0, 29, 19, 22, 17, 8, 0, 12, -17, 8), true, 5)], '#22355f'); b.fill([curve(seg(-14, 21, -4, 24, -8, 12, -14, 11), true, 5)], '#9fd0ff', { alpha: 0.8 }); b.fill(box(0, -39, 32, 11, 5), '#22355f');
  for (const s of [-1, 1]) { b.fill(ell(s * 16, 47, 6, 5), '#fff3a0'); b.fill(box(s * 17, -51, 11, 5, 2), '#ff8a80'); }
  b.fill(ell(0, -12, 18), WHITE); b.line([...ell(0, -12, 18)[0], ell(0, -12, 18)[0][0]], 3, i ? c : INK); if (!i) b.fill(star(12, 0, -12), RED);
}));

// ── On the road ──
KEY.forEach((c, i) => {
  add('plate-' + i, 132, 92, (b) => { drop(b, box(0, 0, 112, 72, 16), 5, -6); b.fill(box(0, 0, 112, 72, 16), blend(c, INK, 0.45)); b.fill(box(0, 4, 104, 60, 13), c); b.fill(box(0, 25, 88, 6, 3), WHITE, { alpha: 0.5 }); b.fill(mark(i, 21, 0, 1), WHITE); });
  add('down-' + i, 132, 92, (b) => { b.fill(box(0, 0, 112, 72, 16), blend(c, INK, 0.5)); b.fill(box(0, -3, 102, 58, 13), blend(c, INK, 0.22)); b.fill(mark(i, 21, 0, -3), '#fff3a0'); });
  add('bar-' + i, 150, 56, (b) => { const p = box(0, 0, 128, 28, 8); drop(b, p, 6, -9, 0.35); b.fill(p, WHITE); b.within(p, () => { for (let x = -84; x < 84; x += 38) b.fill(flat(x, -20, x + 18, -20, x + 34, 20, x + 16, 20), c); }); b.line([...p[0], p[0][0]], 4, INK); b.fill(ell(0, 0, 22), c); b.line([...ell(0, 0, 22)[0], ell(0, 0, 22)[0][0]], 4, INK); b.fill(mark(i, 12), WHITE); });
  add('post-' + i, 44, 100, (b) => { const p = box(0, 0, 22, 78, 7); drop(b, p); b.fill(p, WHITE); b.within(p, () => { for (let y = -60; y < 60; y += 30) b.fill(flat(-14, y, 14, y + 14, 14, y + 28, -14, y + 14), c); }); b.line([...p[0], p[0][0]], 4, INK); });
  add('sign-' + i, 70, 78, (b) => { b.fill(box(0, -22, 7, 30), INK); const p = ell(0, 8, 27); drop(b, p, 4, -5); b.fill(p, WHITE); b.fill(ell(0, 8, 22.5), c); b.fill(mark(i, 13, 0, 8), WHITE); });
  add('dot-' + i, 24, 24, (b) => { b.fill(ell(0, 0, 9), WHITE); b.fill(ell(0, 0, 6), c); });
});
add('bridge', 170, 420, (b) => { drop(b, box(0, 0, 128, 392, 4)); b.fill(box(0, 0, 128, 392, 4), '#7a4a24'); for (let y = -186; y < 192; y += 21) b.fill(box(0, y, 122, 17, 2), y % 2 ? '#c98a4c' : '#d79a5a'); for (const s of [-1, 1]) b.fill(box(s * 61, 0, 10, 396, 4), '#ff7414'); });
add('sails', 420, 420, (b) => { for (let i = 0; i < 4; i++) { const a = i * 90, w = (p: Path): Path => move(p, 0, 0, 1, a); drop(b, w(box(8, 108, 52, 160, 4)), 9, -11, 0.24); b.fill(w(box(0, 100, 9, 190, 3)), '#6b3a1c'); b.fill(w(box(22, 112, 44, 152, 3)), WHITE); for (let y = 52; y < 188; y += 27) b.fill(w(box(22, y, 44, 5)), '#ff7414'); b.fill(w(box(22, 112, 5, 152)), '#ff7414'); } drop(b, ell(0, 0, 26)); b.fill(ell(0, 0, 26), '#6b3a1c'); b.fill(ell(-3, 4, 17), '#c98a4c'); });
add('table', 330, 330, (b) => { drop(b, ell(0, 0, 146)); b.fill(ell(0, 0, 146), INK); b.fill(ell(0, 0, 138), '#e4dccb'); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; b.fill(ell(Math.cos(a) * 124, Math.sin(a) * 124, 6), INK); } b.fill(box(0, 0, 100, 268, 4), '#fff3d8'); b.fill(flat(0, 112, 42, 58, 17, 58, 17, -100, -17, -100, -17, 58, -42, 58), KEY[0]); });
add('crate', 104, 104, (b) => { const p = box(0, 0, 82, 82, 6); drop(b, p); b.fill(p, '#8a5426'); b.fill(box(0, 3, 74, 72, 4), '#d49448'); for (const a of [45, -45]) b.fill(move(box(0, 0, 92, 12, 3), 0, 3, 1, a), '#a9692f'); b.line(seg(-37, 39, 37, 39), 5, '#f0bd78'); });
add('pool', 170, 120, (b) => { b.fill(lump(-70, 4, -48, 40, 0, 44, 52, 40, 72, 2, 44, -40, -8, -44, -56, -34), '#5b8fc0'); b.fill(lump(-60, 6, -40, 34, 0, 37, 46, 33, 62, 2, 38, -32, -8, -35, -48, -26), '#8cc6ef'); b.line(bow(-34, 16, -14, 24, 12, 20), 6, WHITE, { alpha: 0.9 }); b.fill(ell(30, 12, 5), WHITE, { alpha: 0.9 }); });
add('wet', 150, 150, (b) => { for (const [x, y, r] of [[-30, 30, 20], [16, 40, 14], [38, 4, 22], [-8, -6, 26], [-42, -22, 13], [14, -42, 19]]) b.fill(ell(x, y, r, r * 0.8), '#7fb4dd', { alpha: 0.75 }); });
add('line', 480, 64, (b) => { for (let i = 0; i < 24; i++) for (let j = 0; j < 3; j++) if ((i + j) % 2) b.fill(box(-230 + i * 20, -20 + j * 20, 20.5, 20.5), INK); });
add('portal', 420, 130, (b) => { const p: Path = [[...bow(-190, -40, -190, 10, -160, 44, 0, 56, 160, 44, 190, 10, 190, -40), ...bow(86, -40, 78, -6, 0, 8, -78, -6, -86, -40)]]; drop(b, p, 6, -12); b.fill(p, '#5f6a86'); b.within(p, () => { for (let i = 0; i < 13; i++) b.line(seg(-200 + i * 33, 70, -150 + i * 25, -50), 3, '#3f4863'); b.fill(box(0, 48, 420, 14), '#8d98b4'); }); });
add('streak', 16, 84, (b) => b.fill(lump(-3, 36, 3, 36, 5, 0, 1, -38, -1, -38, -5, 0), WHITE, { alpha: 0.85 }));
add('puff', 60, 60, (b) => { b.fill(ell(0, 0, 24), WHITE); b.line([...ell(0, 0, 24)[0], ell(0, 0, 24)[0][0]], 4, INK); });
add('spark', 34, 34, (b) => b.fill(star(15), SUN)); add('water', 26, 26, (b) => b.fill(ell(0, 0, 10), '#8cc6ef'));
add('night', 760, 1460, (b) => { b.fill(box(0, 0, 760, 1460), '#070a24'); }, 0.25);

// ── Beside the road: two things for every land ──
const tree = (b: Brush, c: string, r: number): void => { const p = lump(-r, 0, -r * 0.7, r * 0.7, 0, r, r * 0.7, r * 0.7, r, 0, r * 0.7, -r * 0.7, 0, -r, -r * 0.7, -r * 0.7); drop(b, p, 11, -13); b.fill(p, blend(c, INK, 0.3)); b.fill(move(p, -3, 4, 0.9), c); b.fill(move(p, -r * 0.24, r * 0.28, 0.45), blend(c, WHITE, 0.3)); };
const house = (b: Brush, c: string, w: number, h: number): void => { const p = box(0, 0, w, h, 3); drop(b, p, 13, -15); b.fill(p, blend(c, INK, 0.28)); b.fill(box(0, h / 4, w, h / 2), c); b.fill(box(0, 0, w, 5), blend(c, WHITE, 0.55)); for (let x = -w / 2 + 14; x < w / 2; x += 16) b.line(seg(x, h / 2, x, 3), 2, blend(c, INK, 0.2)); b.fill(box(w * 0.28, h * 0.26, 16, 16, 2), PAPER); };
const SIDE: [(b: Brush) => void, (b: Brush) => void, (b: Brush) => void][] = [
  [(b) => tree(b, '#1f7a4c', 38), (b) => house(b, '#e8623c', 92, 76), (b) => { const p = lump(-54, 6, -30, 24, 34, 22, 56, 0, 30, -22, -34, -20); drop(b, p, 5, -6); b.fill(p, '#9fdcef'); b.line(bow(-28, 4, 0, 10, 24, 4), 5, WHITE); }],
  [(b) => { drop(b, box(0, -8, 74, 62, 4)); b.fill(box(0, -8, 74, 62, 4), '#7c2a1d'); b.fill(box(0, -2, 66, 50, 3), '#a63d28'); drop(b, ell(14, 12, 21)); b.fill(ell(14, 12, 21), '#f6d9b8'); b.fill(ell(14, 12, 12), INK); }, (b) => house(b, '#3f8f9c', 96, 70), (b) => { for (const [x, y] of [[-24, -14], [8, -18], [-10, 10], [24, 8]]) { const p = box(x, y, 34, 18, 2); drop(b, p, 4, -5); b.fill(p, '#e88a5a'); } }],
  [(b) => { tree(b, '#3f8a2c', 40); for (const [x, y] of [[-12, 14], [14, 4], [-4, -16], [18, -16], [-22, -6]]) b.fill(ell(x, y, 7), RED); }, (b) => { tree(b, '#55a03a', 32); for (const [x, y] of [[-10, 10], [10, 0], [-6, -12]]) b.fill(ell(x, y, 6), SUN); }, (b) => { for (let i = 0; i < 4; i++) b.fill(box(0, -30 + i * 20, 96, 9, 4), i % 2 ? '#4f7f22' : '#5f9429'); }],
  [(b) => { const p = [curve(seg(0, 52, 24, 14, 22, -40, -22, -40, -24, 14), true, 6)] as Path; drop(b, p, 8, -9); b.fill(p, WHITE); b.fill(move(p, 0, 0, 0.72), '#d49448'); b.fill(box(0, -12, 24, 26, 4), RED); }, (b) => { for (const [x, y, c] of [[-24, 18, '#e8623c'], [24, 18, SUN], [-24, -20, '#35b35a'], [24, -20, '#f7f1e2']] as [number, number, string][]) { const p = box(x, y, 42, 32, 2); drop(b, p, 7, -8); b.fill(p, c); b.line(seg(x - 12, y - 14, x - 12, y + 14), 3, INK, { alpha: 0.25 }); b.line(seg(x + 8, y - 14, x + 8, y + 14), 3, INK, { alpha: 0.25 }); } }, (b) => { for (let i = 0; i < 3; i++) b.line(bow(-44, -20 + i * 20, -22, -12 + i * 20, 0, -20 + i * 20, 22, -12 + i * 20, 44, -20 + i * 20), 5, '#9fd0f2'); }],
  [(b) => { house(b, '#5a62b8', 88, 76); for (const [x, y] of [[-24, -18], [2, -18]]) b.fill(box(x, y, 14, 14, 2), '#ffe27a'); }, (b) => { b.fill(ell(0, 0, 46), '#ffe27a', { alpha: 0.18 }); b.fill(ell(0, 0, 28), '#ffe27a', { alpha: 0.35 }); b.fill(ell(0, 0, 11), '#fff6c8'); }, (b) => tree(b, '#3a4f9a', 30)],
  [(b) => { const p = flat(-46, -34, 46, -34, 0, 42); drop(b, p, 11, -11, 0.2); b.fill(p, WHITE); b.fill(flat(46, -34, 0, 42, 6, -34), '#e8d6e2'); }, (b) => { for (const [x, y, r] of [[-18, 8, 18], [16, 14, 13], [6, -18, 20]]) { const p = flat(x - r, y, x, y + r, x + r, y, x, y - r); drop(b, p, 5, -6, 0.2); b.fill(p, '#fff4f8'); b.fill(flat(x, y + r, x + r, y, x, y - r), '#f7c5d4'); } }, (b) => { for (let i = 0; i < 3; i++) b.fill(box(0, -24 + i * 24, 84 - i * 14, 8, 4), '#f9d3dc'); }],
  [(b) => { const p = lump(-60, -8, -44, 22, -12, 30, 22, 34, 54, 14, 60, -14, 24, -26, -30, -26); drop(b, p, 12, -14, 0.2); b.fill(p, '#d9e4ff'); b.fill(move(p, -3, 5, 0.92), WHITE); }, (b) => { const p = lump(-40, -6, -20, 18, 16, 20, 40, 0, 18, -18, -20, -18); drop(b, p, 9, -11, 0.2); b.fill(p, WHITE); }, (b) => { for (let i = 0; i < 3; i++) b.line(bow(-30 + i * 6, 14 - i * 16, 0, 20 - i * 16, 34 - i * 6, 12 - i * 16), 5, WHITE, { alpha: 0.6 }); }],
];
SIDE.forEach((l, i) => l.forEach((f, j) => add(`side-${i}-${j}`, 144, 136, f)));

// ── The garage, the trinkets, small signs ──
const chip = (b: Brush, c: string): void => { drop(b, ell(0, 0, 52), 5, -6, 0.25); b.fill(ell(0, 0, 52), WHITE); b.fill(ell(0, 0, 46), c); };
const PART: ((b: Brush) => void)[] = [
  (b) => { b.fill(box(0, -6, 52, 38, 5), '#c9ced8'); for (let i = 0; i < 4; i++) b.fill(box(-18 + i * 12, 18, 8, 14, 2), '#8f97a8'); b.fill(box(30, -4, 10, 18, 3), '#8f97a8'); b.fill(ell(-10, -8, 9), INK); b.fill(ell(12, -8, 9), INK); },
  (b) => { b.fill(ell(0, 0, 33), INK); b.fill(ell(0, 0, 18), '#dfe4ec'); b.fill(ell(0, 0, 7), INK); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; b.fill(ell(Math.cos(a) * 32, Math.sin(a) * 32, 4), '#465070'); } },
  (b) => { b.fill([curve(seg(-36, -12, -34, 4, -18, 8, -8, 24, 18, 24, 28, 8, 38, 2, 38, -12), true, 5)], RED); b.fill(flat(-10, 8, -3, 18, 14, 18, 20, 8), '#bfe2ff'); for (const x of [-18, 20]) { b.fill(ell(x, -14, 9), INK); b.fill(ell(x, -14, 4), WHITE); } },
  (b) => { for (const [x, y, r] of [[-12, 8, 20], [17, -13, 15]]) { for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; b.fill(ell(x + Math.cos(a) * r, y + Math.sin(a) * r, r * 0.27), '#dfe4ec'); } b.fill(ell(x, y, r), '#dfe4ec'); b.fill(ell(x, y, r * 0.42), INK); } },
];
PART.forEach((f, i) => add('part-' + i, 124, 124, (b) => { chip(b, [KEY[0], SIGN, SUN, GREEN][i]); f(b); }));
const GEAR: ((b: Brush) => void)[] = [
  (b) => { b.line([...ell(0, 0, 29)[0], ell(0, 0, 29)[0][0]], 8, WHITE); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; b.line(seg(0, 0, Math.cos(a) * 27, Math.sin(a) * 27), 4, WHITE); } b.fill(ell(0, 0, 8), WHITE); },
  (b) => { b.fill(box(-17, 0, 28, 48, 4), WHITE); b.fill(box(17, 0, 28, 48, 4), WHITE); b.fill(box(0, 0, 11, 54, 5), INK); for (const x of [-20, 20]) for (const y of [-14, 14]) b.fill(ell(x, y, 4), INK); },
  (b) => { b.fill(move(box(0, 4, 20, 50, 5), 6, 4, 1, 35), WHITE); b.line(bow(-32, -24, -14, -18, 4, -28, 28, -22), 6, '#fff3a0'); },
  (b) => { b.fill([curve(seg(-28, -16, -20, -6, -18, 14, 0, 28, 18, 14, 20, -6, 28, -16), true, 5)], SUN); b.fill(ell(0, -21, 8), INK); },
];
GEAR.forEach((f, i) => add('gear-' + i, 124, 124, (b) => { chip(b, '#6b46b8'); f(b); }));
add('star', 72, 72, (b) => { b.fill(star(33), INK); b.fill(star(26), SUN); }); add('nostar', 72, 72, (b) => b.fill(star(28), INK, { alpha: 0.2 }));
add('ticket', 74, 54, (b) => { const p = box(0, 0, 60, 38, 6); drop(b, p, 3, -4); b.fill(p, KEY[0]); for (const s of [-1, 1]) b.fill(ell(s * 30, 0, 7), PAPER); b.fill(star(12), WHITE); });
add('hand', 100, 110, (b) => { const p = [curve(seg(-8, 46, 8, 46, 11, 12, 32, 6, 38, -18, 26, -44, -16, -44, -34, -14, -28, -4, -11, -12), true, 6)] as Path; drop(b, p, 4, -5); b.fill(p, WHITE); b.line([...p[0], p[0][0]], 5, INK); });
add('pin', 70, 92, (b) => { const p = [curve(seg(0, -40, 24, 2, 26, 24, 0, 40, -26, 24, -24, 2), true, 6)] as Path; drop(b, p, 5, -5); b.fill(p, RED); b.fill(ell(0, 17, 11), WHITE); });
add('cup', 190, 190, (b) => { const p = [curve(seg(-52, 66, 52, 66, 46, 6, 20, -22, 12, -46, 40, -58, 40, -72, -40, -72, -40, -58, -12, -46, -20, -22, -46, 6), true, 4)] as Path; drop(b, p); for (const s of [-1, 1]) b.line(bow(s * 48, 48, s * 82, 44, s * 74, 6, s * 40, -4), 12, '#e09a10'); b.fill(p, SUN); b.within(p, () => b.fill(box(38, 0, 40, 200), '#e09a10', { alpha: 0.6 })); b.fill(star(24, -4, 26), WHITE); });
const icon = (n: string, f: (b: Brush) => void): void => add(n, 60, 60, f);
icon('i-pause', (b) => { for (const s of [-1, 1]) b.fill(box(s * 10, 0, 12, 38, 3), WHITE); }); icon('i-back', (b) => b.fill(flat(-20, 0, 12, 22, 12, -22), WHITE)); icon('i-next', (b) => b.fill(flat(20, 0, -12, 22, -12, -22), WHITE)); icon('i-lock', (b) => { b.line(bow(-10, 2, -10, 18, 0, 24, 10, 18, 10, 2), 6, WHITE); b.fill(box(0, -8, 32, 26, 4), WHITE); });
// Trinkets for the tail of the car
const HANG: [string, (b: Brush) => void][] = [['#35b35a', (b) => b.fill(ell(0, 0, 20), WHITE)], ['#2f7de0', (b) => { for (let i = 0; i < 3; i++) b.line(bow(-24, -12 + i * 12, -8, -6 + i * 12, 8, -12 + i * 12, 24, -6 + i * 12), 6, WHITE); }], [KEY[0], (b) => { for (const a of [-32, 0, 32]) b.fill(move(box(0, 14, 9, 34, 4), 0, -18, 1, a), WHITE); }], [RED, (b) => b.fill(flat(6, 28, -18, -4, -2, -4, -8, -28, 18, 6, 2, 6), WHITE)], ['#9a4fd0', (b) => { b.fill(ell(-12, 0, 13), WHITE); b.fill(ell(14, 0, 13), WHITE); }], ['#7b4a2c', (b) => { b.fill(ell(0, -6, 22, 16), WHITE); b.fill(ell(16, 12, 9), WHITE); }], [KEY[2], (b) => { for (let i = 0; i < 4; i++) b.fill(box(-21 + i * 14, 0, 9, 40, 2), WHITE); }], [SUN, (b) => { for (let i = 0; i < 5; i++) { const a = Math.PI / 2 + i * Math.PI * 0.4; b.fill(ell(Math.cos(a) * 18, Math.sin(a) * 18, 8), WHITE); } }], ['#5f6a86', (b) => { b.line([...ell(0, 0, 20)[0], ell(0, 0, 20)[0][0]], 7, WHITE); b.line(seg(-14, -14, 14, 14), 7, WHITE); }], ['#e09a10', (b) => { b.fill([curve(seg(-20, -12, -13, 12, 0, 22, 13, 12, 20, -12), true, 5)], WHITE); b.fill(ell(0, -18, 6), WHITE); }], [GREEN, (b) => { for (let i = 0; i < 3; i++) b.fill(flat(-20 + i * 16, -16, -4 + i * 16, 0, -20 + i * 16, 16), WHITE); }], [INK, (b) => b.fill(star(26), SUN)]];
HANG.forEach(([c, f], i) => add('hang-' + i, 110, 136, (b) => { b.line(bow(0, 64, -5, 54, 0, 44), 5, INK); const p = ell(0, -8, 48); drop(b, p, 4, -5); b.fill(p, WHITE); b.fill(ell(0, -8, 42), c); f(shift(b, 0, -8)); }));
/** A brush whose middle lies elsewhere. */
function shift(b: Brush, dx: number, dy: number): Brush { return new Proxy(b, { get: (t, q) => { if (q === 'fill') return (p: Path, ...a: unknown[]) => (t.fill as (...z: unknown[]) => unknown).call(t, move(p, dx, dy), ...a); if (q === 'line') return (l: Pt[], ...a: unknown[]) => (t.line as (...z: unknown[]) => unknown).call(t, move([l], dx, dy)[0], ...a); const v = (t as unknown as Record<string | symbol, unknown>)[q]; return typeof v === 'function' ? v.bind(t) : v; } }); }

const KINDS: Record<string, string> = { red: RED, green: GREEN, lamp: '#e0830c', dark: SIGN, plain: '#6b46b8', off: '#8f97a8' };
const made = new Set<string>();
export class Art {
  readonly tool;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string {
    if (FILES.includes(name) || made.has(name)) return name;
    const b = new Brush(w, h, k); draw(b); this.tool.write(name, b.pixels(), { width: w, height: h }); made.add(name); return name;
  }
  /** A picture that is painted anew every time. */
  fresh(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string { made.delete(name); return this.make(name, w, h, k, draw); }
  raw(name: string, p: PixelData, w: number, h: number): string { if (!made.has(name)) { this.tool.write(name, p, { width: w, height: h }); made.add(name); } return name; }
  has(name: string): boolean { return made.has(name) || FILES.includes(name); }
  forget(name: string): void { if (made.delete(name)) this.tool.drop(name); }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  /** A sheet of the atlas: folded paper, a little darker along the folds. */
  sheet(w: number, h: number, color = PAPER): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 24, h + 30, w * h > 160000 ? 1.3 : 2, (b) => { const p = box(0, 0, w, h, 16); b.fill(move(p, 0, -8), INK, { alpha: 0.35 }); b.fill(p, color); if (h > 260) b.within(p, () => { b.fill(box(-w / 4, 0, 3, h), INK, { alpha: 0.07 }); b.fill(box(w / 4, 0, 3, h), INK, { alpha: 0.07 }); b.fill(box(w / 8 * 3, 0, w / 4, h), INK, { alpha: 0.025 }); b.fill(box(-w / 8, 0, w / 4, h), INK, { alpha: 0.025 }); }); }); }
  /** A road sign: flat colour, white line inside the edge. */
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 20, h + 26, 2, (b) => { const c = KINDS[kind], r = Math.min(22, h / 3), p = box(0, 3, w, h - 4, r); b.fill(move(p, 0, -8), blend(c, INK, 0.5)); b.fill(p, c); const q = box(0, 3, w - 14, h - 18, r - 6); b.line([...q[0], q[0][0]], 4, WHITE); }); }
}
