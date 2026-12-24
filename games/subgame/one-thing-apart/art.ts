// One Thing Apart, every picture: a town on a feast day as a flat printed poster. No outlines, big plain shapes, one hard shade.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting.

import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { blend, blob, box, Brush, curve, ell, move, poly, type Path, type Pt } from './brush';
import { FILES } from './files';

export const NAVY = '#1b2450', CORAL = '#e9503e', BLUE = '#2f6fd0', SUN = '#f7b92c', WHITE = '#fffdf6', AQUA = '#c9ebe8', PEACH = '#ffd3c2', TEAL = '#1f9a94', PINK = '#f58fa0';
export const COATS = [CORAL, BLUE, SUN];
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 2): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const bow = (...p: number[]): Pt[] => curve(seg(...p));
const lump = (...p: number[]): Path => blob(...seg(...p));
const flat = (...p: number[]): Path => poly(...seg(...p));
/** A plain shape whose right side lies in the shade. */
const two = (b: Brush, p: Path, c: string, edge = 0, deep = 0.22): void => { b.fill(p, c); b.within(p, () => b.fill(box(edge + 200, 0, 400, 1600), NAVY, { alpha: deep })); };
const half = (x: number, y: number, r: number): Pt[] => { const o: Pt[] = []; for (let i = 0; i <= 24; i++) { const a = i * 7.5 * Math.PI / 180; o.push([x + r * Math.cos(a), y + r * Math.sin(a)]); } return o; };

// ── A musician: body, hat, instrument, pet lie on each other, all on the same sheet of 124 by 190, feet at -86 ──
const MW = 124, MH = 190, SKIN = '#ffcfa8';
const body = (b: Brush, coat: number, mood: 0 | 1 | 2): void => {
  b.fill(ell(4, -87, 40, 6), NAVY, { alpha: 0.18 });
  for (const s of [-1, 1]) { b.fill(box(s * 13, -76, 13, 24, 3), NAVY); b.fill(flat(s * 13 - 9, -88, s * 13 + 11, -88, s * 13 + 8, -80, s * 13 - 7, -80), NAVY); }
  const c = COATS[coat], p = flat(-20, 0, 20, 0, 33, -66, -33, -66);
  b.fill(p, c);
  b.within(p, () => {
    if (coat === 0) for (let i = 0; i < 4; i++) b.fill(box(0, -10 - i * 17, 90, 7), WHITE);
    if (coat === 1) for (const [x, y] of [[-15, -14], [6, -20], [-6, -34], [18, -38], [-22, -46], [0, -54], [24, -58], [-20, -64]]) b.fill(ell(x, y, 4.6), WHITE);
    b.fill(box(212, 0, 400, 400), NAVY, { alpha: 0.2 });
  });
  if (coat === 2) for (const y of [-16, -32, -48]) b.fill(ell(0, y, 4), NAVY);
  // Head: a plain disc with a nose, an ear, cheeks.
  const h = ell(0, 17, 25); two(b, h, SKIN, 9, 0.12);
  for (const s of [-1, 1]) b.fill(ell(s * 14, 9, 5.5, 4), CORAL, { alpha: 0.4 });
  if (mood === 1) for (const s of [-1, 1]) b.line(bow(s * 9 - 5, 18, s * 9, 23, s * 9 + 5, 18), 3.2, NAVY);
  else for (const s of [-1, 1]) b.fill(ell(s * 9, 20, mood === 2 ? 3.4 : 3.2, mood === 2 ? 3.4 : 4), NAVY);
  if (mood === 2) for (const s of [-1, 1]) b.line(seg(s * 4, 25, s * 15, 30), 3.6, NAVY);
  if (mood === 1) b.fill([half(0, 8, 9).map(([x, y]) => [x, 16 - y] as Pt)], NAVY); else if (mood === 2) b.line(bow(-6, 4, 0, 7, 6, 3), 3, NAVY); else b.line(bow(-6, 7, 0, 4, 6, 7), 3, NAVY);
};
(['', '-glad', '-hmm'] as const).forEach((x, m) => { for (let c = 0; c < 3; c++) add(`body-${c}${x}`, MW, MH, (b) => body(b, c, m as 0 | 1 | 2)); });
const HAT = NAVY;
add('hat-0', MW, MH, (b) => { two(b, [half(0, 34, 26)], HAT, 60); b.fill(box(0, 33, 70, 9, 4.5), HAT); b.fill(box(0, 41, 50, 8), PINK); });
add('hat-1', MW, MH, (b) => { b.fill(flat(-28, 31, 28, 31, 4, 88), HAT); for (const [x, y, r] of [[-6, 42, 5], [9, 46, 5], [2, 62, 4]]) b.fill(ell(x, y, r), PINK); b.fill(ell(4, 87, 8), WHITE); });
add('hat-2', MW, MH, (b) => { b.fill(box(0, 58, 40, 50, 2), HAT); b.fill(box(0, 33, 68, 9, 4.5), HAT); b.fill(box(0, 45, 40, 9), PINK); });
add('tool-0', MW, MH, (b) => {
  const p = box(0, -50, 56, 26, 4);
  b.fill(p, WHITE); b.within(p, () => { b.line(seg(-32, -60, -19, -40, -6, -60, 7, -40, 20, -60, 33, -40), 3.4, TEAL); b.fill(box(220, 0, 400, 400), NAVY, { alpha: 0.18 }); });
  b.fill(box(0, -37, 62, 6, 3), TEAL); b.fill(box(0, -63, 62, 6, 3), TEAL);
  for (const s of [-1, 1]) { b.line(seg(s * 34, -14, s * 10, -33), 4, NAVY); b.fill(ell(s * 34, -14, 7), SKIN); b.fill(ell(s * 9, -33, 4), NAVY); }
});
add('tool-1', MW, MH, (b) => { b.line(seg(-8, 4, 54, -10), 9, NAVY); b.line(seg(-8, 4, 54, -10), 5, WHITE); for (let i = 0; i < 4; i++) b.fill(ell(14 + i * 10, -1 - i * 2.3, 2.2), NAVY); for (const [x, y] of [[20, -9], [40, -14]]) b.fill(ell(x, y, 7), SKIN); });
add('tool-2', MW, MH, (b) => {
  for (let i = 0; i < 7; i++) { const x = -24 + i * 8; b.fill(flat(x - 4, -10 + (i % 2) * 2, x + 4, -10 + (1 - i % 2) * 2, x + 4, -34 - (1 - i % 2) * 2, x - 4, -34 - (i % 2) * 2), i % 2 ? PINK : WHITE); }
  for (const s of [-1, 1]) { b.fill(box(s * 36, -22, 16, 34, 4), NAVY); for (let i = 0; i < 2; i++) b.fill(ell(s * 36, -16 - i * 11, 2.6), SUN); b.fill(ell(s * 45, -20, 6.5), SKIN); }
});
const eye = (b: Brush, x: number, y: number, r = 2.4): void => { b.fill(ell(x, y, r), NAVY); };
add('pet-0', MW, MH, (b) => { const c = '#a5623c'; b.fill(box(43, -73, 22, 18, 7), c); for (const x of [36, 50]) b.fill(box(x, -82, 6, 12, 2), c); b.line(bow(53, -68, 60, -62, 58, -54), 5, c); b.fill(ell(36, -58, 13, 12), c); b.fill(ell(28, -62, 7, 5.5), '#f3d3ad'); b.fill(ell(23, -60, 3), NAVY); b.fill(move(ell(0, 0, 5, 10), 44, -58, 1, -12), '#6b3a22'); eye(b, 34, -55); });
add('pet-1', MW, MH, (b) => { b.fill(lump(24, -68, 34, -56, 48, -60, 60, -74, 48, -82, 32, -80), TEAL); b.fill(ell(33, -56, 11), TEAL); b.fill(flat(24, -53, 24, -61, 13, -58), SUN); b.fill(lump(38, -68, 50, -66, 58, -74, 46, -77), '#12716d'); b.fill(flat(54, -72, 62, -62, 64, -74), TEAL); eye(b, 31, -54); for (const x of [38, 45]) b.line(seg(x, -80, x, -88), 2.6, SUN); });
add('pet-2', MW, MH, (b) => { const c = '#fff3e6', d = '#c9a9b8'; b.fill(lump(30, -86, 28, -70, 40, -62, 54, -72, 54, -87), c); b.line(bow(53, -82, 63, -76, 58, -62), 5, c); b.fill(ell(37, -58, 13, 11), c); for (const s of [-1, 1]) { b.fill(flat(37 + s * 12, -56, 37 + s * 11, -40, 37 + s * 2, -48), c); b.fill(flat(37 + s * 9, -51, 37 + s * 9.5, -44, 37 + s * 5, -48), PINK); eye(b, 37 + s * 5, -57); } b.fill(flat(35, -61, 39, -61, 37, -64), CORAL); b.line(seg(47, -72, 53, -72), 2.4, d); b.line(seg(47, -77, 54, -77), 2.4, d); });
add('spare-0', 60, 60, (b) => { b.fill([half(0, -8, 20)], HAT); b.fill(box(0, -9, 54, 7, 3.5), HAT); b.fill(box(0, -2, 38, 6), PINK); });
add('spare-1', 60, 60, (b) => { b.fill(flat(-20, -14, 20, -14, 3, 24), HAT); for (const [x, y, r] of [[-5, -6, 4], [6, -3, 4]]) b.fill(ell(x, y, r), PINK); b.fill(ell(3, 23, 6), WHITE); });
add('spare-2', 60, 60, (b) => { b.fill(box(0, 4, 30, 36, 2), HAT); b.fill(box(0, -14, 52, 7, 3.5), HAT); b.fill(box(0, -5, 30, 7), PINK); });

// ── Small signs: which thing differs between two neighbours ──
const sign = (n: string, draw: (b: Brush) => void): void => add(n, 56, 56, (b) => { b.fill(ell(0, -2, 25), NAVY, { alpha: 0.25 }); b.fill(ell(0, 0, 25), WHITE); draw(b); });
sign('link-0', (b) => { b.fill([half(0, -4, 12)], NAVY); b.fill(box(0, -5, 34, 5, 2.5), NAVY); });
sign('link-1', (b) => { b.fill(flat(-7, 13, 7, 13, 13, -13, -13, -13), CORAL); b.fill(box(0, 2, 22, 4), WHITE); b.fill(box(0, -7, 25, 4), WHITE); });
sign('link-2', (b) => { b.fill(ell(-5, -7, 6.5, 5), TEAL); b.line(seg(0.5, -6, 0.5, 14), 3.4, TEAL); b.fill(flat(-1, 15, 12, 9, 12, 2, -1, 8), TEAL); });
sign('link-3', (b) => { b.fill(lump(-8, -8, -5, 1, 5, 1, 8, -8, 0, -11), '#a5623c'); for (const [x, y] of [[-11, 2], [-4, 8], [4, 8], [11, 2]]) b.fill(ell(x, y, 3.6, 4.4), '#a5623c'); });
add('flag-first', 60, 100, (b) => { b.fill(box(-20, 0, 5, 94, 2.5), NAVY); b.fill(flat(-18, 46, 28, 32, -18, 14), CORAL); b.fill(ell(-20, 47, 5), SUN); });
add('flag-last', 60, 100, (b) => { b.fill(box(20, 0, 5, 94, 2.5), NAVY); b.fill(flat(18, 46, -28, 46, -18, 30, -28, 14, 18, 14), TEAL); b.fill(ell(20, 47, 5), SUN); });
add('ring', 90, 60, (b) => { const p: Pt[] = []; for (let i = 0; i <= 30; i++) { const a = (i * 10.4 + 20) * Math.PI / 180; p.push([30 * Math.cos(a), 17 * Math.sin(a)]); } b.line(p, 7, WHITE); b.fill(flat(18, 14, 40, 10, 32, -8), WHITE); });
add('halo', 124, 40, (b) => { b.fill(ell(0, 0, 58, 17), SUN); b.fill(ell(0, 0, 44, 11), WHITE, { alpha: 0.75 }); });
add('halo-pick', 124, 40, (b) => { b.fill(ell(0, 0, 60, 18), NAVY); b.fill(ell(0, 0, 50, 13), SUN); });
add('gap', 60, 60, (b) => { for (let i = 0; i < 8; i++) { const a = i * 45 * Math.PI / 180; b.line(seg(12 * Math.cos(a), 12 * Math.sin(a), 25 * Math.cos(a), 25 * Math.sin(a)), 5, SUN); } });
add('string', 16, 8, (b) => { b.fill(box(0, 0, 16, 6), WHITE); });
add('string-dark', 16, 8, (b) => { b.fill(box(0, 0, 16, 6), '#8fa0d8'); });
add('note', 40, 56, (b) => { b.fill(move(ell(0, 0, 10, 7.5), -6, -17, 1, 20), NAVY); b.fill(box(3, 3, 4.5, 42, 2), NAVY); b.fill(flat(1, 24, 18, 12, 18, 0, 1, 12), NAVY); });
add('note-2', 40, 56, (b) => { b.fill(move(ell(0, 0, 10, 7.5), -6, -17, 1, 20), CORAL); b.fill(box(3, 3, 4.5, 42, 2), CORAL); });
add('coin', 48, 48, (b) => { two(b, ell(0, 0, 21), SUN, 6, 0.14); b.fill(ell(0, 0, 14), '#ffd76a'); b.fill(box(0, 0, 5, 14, 2.5), '#d98f12'); });
add('i-pause', 56, 56, (b) => { for (const s of [-9, 9]) b.fill(box(s, 0, 9, 30, 3), WHITE); });
add('i-back', 56, 56, (b) => { b.fill(flat(-18, 0, 10, 20, 10, -20), WHITE); });
add('i-next', 56, 56, (b) => { b.fill(flat(18, 0, -10, 20, -10, -20), WHITE); });
add('i-point', 56, 56, (b) => { b.fill(flat(-17, 13, 17, 13, 0, -17), NAVY); b.fill(flat(-10, 9, 10, 9, 0, -9), SUN); });
add('i-undo', 56, 56, (b) => { b.line(bow(-8, -16, 12, -15, 18, 1, 8, 13, -12, 12), 7, WHITE); b.fill(flat(-26, 12, -8, 25, -8, -1), WHITE); });
add('i-net', 56, 56, (b) => { const p = seg(-18, 12, 4, 20, 19, 2, 6, -18, -16, -12); for (const [i, j] of [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [0, 2], [1, 4]]) b.line([p[i], p[j]], 3, WHITE, { alpha: 0.8 }); for (const [x, y] of p) b.fill(ell(x, y, 6), SUN); });
add('i-book', 56, 56, (b) => { b.fill(flat(-24, 18, -2, 13, -2, -19, -24, -14), WHITE); b.fill(flat(24, 18, 2, 13, 2, -19, 24, -14), WHITE); });
add('lock', 56, 64, (b) => { b.line(bow(-12, 2, -12, 18, 0, 25, 12, 18, 12, 2), 6, WHITE); b.fill(box(0, -10, 42, 34, 5), WHITE); b.fill(ell(0, -8, 5), NAVY); });
add('tick', 48, 48, (b) => { b.fill(ell(0, 0, 21), TEAL); b.line(seg(-10, 0, -3, -9, 11, 9), 6, WHITE); });
add('star', 48, 48, (b) => { const p: Pt[] = []; for (let i = 0; i < 10; i++) { const a = (90 + i * 36) * Math.PI / 180, r = i % 2 ? 9 : 21; p.push([r * Math.cos(a), r * Math.sin(a)]); } b.fill([p], SUN); });
add('hand', 72, 72, (b) => { b.fill(lump(-6, 28, 0, 32, 7, 26, 7, 5, 20, 3, 25, -7, 18, -28, -7, -30, -20, -12, -24, 2, -14, 0, -6, -4), NAVY); b.fill(move(lump(-6, 28, 0, 32, 7, 26, 7, 5, 20, 3, 25, -7, 18, -28, -7, -30, -20, -12, -24, 2, -14, 0, -6, -4), 0, 0.5, 0.82), WHITE); });
[CORAL, SUN, BLUE, WHITE, PINK].forEach((c, i) => add('confetti-' + i, 24, 24, (b) => { b.fill(move(box(0, 0, 18, 11), 0, 0, 1, 20 + i * 31), c); }));

// ── The keepers of the seven streets ──
const face = (b: Brush, y: number, r = 34, c = SKIN): void => { two(b, ell(0, y, r), c, 12, 0.12); for (const s of [-1, 1]) { b.fill(ell(s * 12, y + 4, 3.8, 4.8), NAVY); b.fill(ell(s * 21, y - 9, 7, 5), CORAL, { alpha: 0.4 }); } b.line(bow(-9, y - 13, 0, y - 18, 9, y - 13), 3.6, NAVY); };
const chest = (b: Brush, c: string, w = 62): void => two(b, flat(-w * 0.55, -34, w * 0.55, -34, w, -90, -w, -90), c, 14);
const KEEPER: ((b: Brush) => void)[] = [
  (b) => { chest(b, PINK); face(b, 0); for (const [x, y, r] of [[-20, 42, 17], [0, 52, 20], [21, 42, 17]]) b.fill(ell(x, y, r), '#dcecf2'); b.fill(box(0, 32, 58, 16, 4), '#dcecf2'); b.fill(box(0, 27, 60, 5), CORAL); b.fill(move(box(0, 0, 90, 17, 8), 34, -70, 1, 18), '#d98f3e'); },
  (b) => { for (const s of [-1, 1]) { b.fill(flat(s * 34 - 18, -40, s * 34 + 18, -40, s * 34 + 30, -90, s * 34 - 30, -90), s < 0 ? CORAL : BLUE); b.fill(ell(s * 34, -14, 28), SKIN); b.fill([half(s * 34, -10, 29)], '#7a3e2a'); for (const q of [-1, 1]) { b.fill(ell(s * 34 + q * 9, -19, 3.2, 4), NAVY); b.fill(ell(s * 34 + q * 27, 2, 9), '#7a3e2a'); } b.line(bow(s * 34 - 7, -29, s * 34, -33, s * 34 + 7, -29), 3.2, NAVY); } b.fill(flat(-14, -62, 14, -62, 10, -90, -10, -90), TEAL); },
  (b) => { chest(b, TEAL); face(b, -6); b.fill([half(0, 34, 78)], CORAL); for (const x of [-52, 0, 52]) b.fill(flat(x - 13, 34, x + 13, 34, x * 0.15 + 3, 112, x * 0.15 - 3, 112), WHITE); b.fill(box(58, -20, 5, 108, 2), NAVY); b.fill(flat(-30, 10, 30, 10, 24, 24, -24, 24), '#7a3e2a'); },
  (b) => { chest(b, NAVY); face(b, 0); b.fill(lump(-24, -8, 0, -16, 24, -8, 18, -40, 0, -50, -18, -40), '#c9c4d2'); b.line(bow(-9, -14, 0, -19, 9, -14), 3.4, NAVY); b.fill([half(0, 14, 34)], CORAL); b.fill(ell(0, 50, 7), WHITE); b.fill(move(flat(-16, -14, 16, -14, 10, 16, -10, 16), 46, -58), SUN); b.fill(ell(46, -74, 5), NAVY); },
  (b) => { chest(b, SUN); face(b, 0); b.fill(flat(-30, 18, 30, 18, 22, 50, -22, 50), '#6d8a3c'); b.fill(box(0, 18, 96, 10, 5), '#6d8a3c'); b.line(seg(30, -86, 70, 80), 5, NAVY); b.line(seg(70, 80, 78, 10), 2, WHITE); b.fill(lump(66, 6, 78, 14, 92, 2, 78, -8), BLUE); },
  (b) => { chest(b, BLUE); face(b, 0, 34); b.fill(lump(-30, -8, 0, -18, 30, -8, 26, -46, 0, -66, -26, -46), WHITE); b.line(bow(-8, -15, 0, -20, 8, -15), 3.4, NAVY); b.fill(box(0, 30, 62, 20, 3), NAVY); b.fill(box(8, 19, 74, 7, 3), NAVY); b.fill(ell(0, 32, 7), SUN); },
  (b) => { chest(b, CORAL, 70); face(b, 0, 36); b.fill(box(0, 60, 54, 60, 2), NAVY); b.fill(box(0, 29, 92, 11, 5), NAVY); b.fill(box(0, 42, 54, 10), SUN); b.line(bow(-26, -10, -12, -8, 0, -12, 12, -8, 26, -10), 8, '#7a3e2a'); b.line(bow(-44, -44, 0, -72, 44, -44), 7, SUN); b.fill(ell(0, -72, 12), SUN); b.fill(ell(0, -72, 6), WHITE); },
];
KEEPER.forEach((draw, i) => add('keeper-' + i, 190, 230, (b) => draw(b)));

// ── The town: a row of houses above, the street, the square below ──
/** Houses stand back in the haze, so that hats stay clear before them. */
const far = (c: string): string => blend(c, '#a9e2df', 0.4);
const HOUSE = [[CORAL, WHITE, SUN], [BLUE, PINK, WHITE], [TEAL, SUN, CORAL], [PINK, NAVY, WHITE], [TEAL, WHITE, BLUE], [SUN, NAVY, CORAL], [CORAL, BLUE, SUN]];
const houses = (b: Brush, n: number, w: number, base: number, tall: number): void => {
  let x = -w / 2, i = n;
  while (x < w / 2) {
    const c = HOUSE[n][i % 3], wide = 96 + (i * 53 + n * 29) % 74, high = tall * (0.52 + ((i * 37 + n * 17) % 40) / 100), dark = far(c === WHITE ? PINK : c === NAVY ? BLUE : '#3a4a86'), m = x + wide / 2;
    b.fill(box(m, base + high / 2, wide, high), far(c)); b.fill(box(m + wide / 4, base + high / 2, wide / 2, high), NAVY, { alpha: 0.1 });
    const kind = (i * 7 + n) % 4, top = base + high;
    if (kind === 0) b.fill(flat(x - 4, top, x + wide + 4, top, m, top + 34), dark); else if (kind === 1) b.fill([half(m, top, wide / 2)], dark); else if (kind === 2) for (let k = 0; k < 3; k++) b.fill(box(x + wide * (k + 0.5) / 3, top + 7, wide / 6, 15), far(c)); else b.fill(flat(x, top, x + wide, top, x + wide - 14, top + 22, x + 14, top + 22), dark);
    const cols = wide > 130 ? 3 : 2;
    for (let r = 0; r * 38 + 40 < high; r++) for (let k = 0; k < cols; k++) b.fill(box(x + wide * (k + 0.5) / cols, base + high - 24 - r * 38, 18, 24, r % 2 ? 0 : 9), dark, { alpha: 0.85 });
    x += wide; i++;
  }
  // Bunting from house to house.
  for (let k = 0; k * 46 < w; k++) { const u = -w / 2 + k * 46 + 23, y = base + tall * 0.42 - 16 * Math.sin((k % 8) / 8 * Math.PI); b.fill(flat(u - 13, y, u + 13, y, u, y - 24), [WHITE, SUN, CORAL, NAVY][(k + n) % 4]); }
};
for (let n = 0; n < 7; n++) add('street-' + n, 1440, 190, (b) => houses(b, n, 1440, -95, 150), 1.3);
add('bg-play', 1440, 800, (b) => {
  b.fill(box(0, 0, 1440, 800), '#8fd9d6'); b.fill(box(0, 95, 1440, 280), AQUA);
  for (let i = 0; i < 16; i++) b.fill(box(-720 + 45 + i * 92, 102, 46, 7), WHITE, { alpha: 0.75 });
  b.fill(box(0, -225, 1440, 370), PEACH); b.fill(box(0, -42, 1440, 10), WHITE);
  // Paving: wide rings round the fountain place.
  b.within(box(0, -225, 1440, 356), () => { for (let r = 7; r > 0; r--) b.fill(ell(0, -225, r * 118, r * 43), r % 2 ? '#ffc6b2' : PEACH); });
}, 1);
add('bg-town', 1440, 800, (b) => {
  b.fill(box(0, 0, 1440, 800), '#ffcf5c'); 
  for (let i = 0; i < 18; i++) { const a = i * 20 * Math.PI / 180, c = 14 * Math.PI / 180; b.fill(flat(0, -120, 1200 * Math.cos(a), -120 + 1200 * Math.sin(a), 1200 * Math.cos(a + c * 0.72), -120 + 1200 * Math.sin(a + c * 0.72)), '#ffdb80'); }
}, 1);
add('bg-title', 1440, 800, (b) => {
  b.fill(box(0, 0, 1440, 800), '#19a29b');
  for (let i = 0; i < 20; i++) { const a = i * 18 * Math.PI / 180; b.fill(flat(0, -160, 1300 * Math.cos(a), -160 + 1300 * Math.sin(a), 1300 * Math.cos(a + 0.157), -160 + 1300 * Math.sin(a + 0.157)), '#2bb3ab'); }
  b.fill(box(0, -330, 1440, 150), PEACH); b.fill(box(0, -257, 1440, 9), WHITE);
}, 1);
add('bg-night', 1440, 800, (b) => {
  b.fill(box(0, 0, 1440, 800), '#2a2f6b'); for (let i = 0; i < 60; i++) b.fill(ell((i * 397) % 1440 - 720, 390 - (i * 211) % 420, 2.4 + (i % 3)), WHITE, { alpha: 0.8 });
  b.fill(ell(440, 250, 66), SUN); b.fill(ell(412, 264, 58), '#2a2f6b');
  b.fill(box(0, -290, 1440, 260), '#5a4b9c'); b.fill(box(0, -160, 1440, 8), PINK);
}, 1);

// ── Sheets and buttons of the poster ──
export const KINDS: Record<string, string> = { red: CORAL, blue: BLUE, sun: '#e39a10', teal: '#16857f', dark: NAVY };
const made = new Set<string>();
export class Art {
  private tool;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string {
    if (FILES.includes(name) || made.has(name)) return name;
    const b = new Brush(w, h, k);
    draw(b);
    this.tool.write(name, b.pixels(), { width: w, height: h });
    made.add(name);
    return name;
  }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  sheet(w: number, h: number, color = WHITE): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 24, h + 30, w * h > 160000 ? 1.4 : 2, (b) => { const r = Math.min(26, h / 2.4); b.fill(box(7, -9, w, h, r), NAVY, { alpha: 0.3 }); b.fill(box(0, 0, w, h, r), color); }); }
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 8, h + 16, 2, (b) => { const c = KINDS[kind], r = Math.min(20, h / 3); b.fill(box(0, -6, w, h - 6, r), blend(c, '#0a0f2a', 0.5)); b.fill(box(0, 3, w, h - 8, r), c); }); }
}
