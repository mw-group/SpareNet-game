// Big Bubble, Little Bubble, every picture: bright glossy water, round toys, bubbles like boiled sweets.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting.

import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { blend, blob, box, Brush, curve, ell, glow, grad, move, poly, type Path, type Pt } from './brush';
import { FILES } from './files';

export const NAVY = '#123056', WHITE = '#f7fdff', PINK = '#ff6f91', SUN = '#ffd055', MINT = '#3fcf9b', SKY = '#58c4f2';
/** One colour for every size, one to eight. */
export const SIZE = ['#8df0ea', '#74d3ff', '#8aaeff', '#b795ff', '#ff93dc', '#ff9d86', '#ffcf5c', '#b4ea6a'];
export const radius = (size: number): number => 26 * Math.sqrt(size) + 6;
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 2): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const bow = (...p: number[]): Pt[] => curve(seg(...p));
const lump = (...p: number[]): Path => blob(...seg(...p));
const flat = (...p: number[]): Path => poly(...seg(...p));

// ── Bubbles ──
const bubble = (b: Brush, r: number, c: string, x = 0, y = 0): void => {
  const at = (p: Path): Path => move(p, x, y);
  b.fill(at(ell(0, 0, r)), glow(x, y, r, c + '38', c + '48', c + '70', c + 'f0'));
  b.within(at(ell(0, 0, r)), () => { b.fill(at(ell(r * 0.25, -r * 0.5, r * 0.8, r * 0.55)), '#ffffff', { alpha: 0.16, blur: r * 0.14 }); b.fill(at(ell(0, -r * 0.82, r * 0.7, r * 0.2)), '#ffe9f6', { alpha: 0.6, blur: r * 0.1 }); });
  const o = ell(x, y, r - 1.4)[0]; b.line([...o, o[0]], 2.6, WHITE, { alpha: 0.9 });
  b.line(bow(x - r * 0.72, y + r * 0.18, x - r * 0.58, y + r * 0.48, x - r * 0.24, y + r * 0.7), Math.max(4, r * 0.13), '#ffffff', { alpha: 0.95 }); b.fill(at(ell(r * 0.06, r * 0.74, r * 0.075)), '#ffffff');
};
for (let n = 1; n <= 8; n++) add('bub-' + n, 2 * radius(n) + 8, 2 * radius(n) + 8, (b) => bubble(b, radius(n), SIZE[n - 1]));
add('bub-ride', 236, 236, (b) => bubble(b, 114, '#ffffff'));
add('dot', 30, 30, (b) => bubble(b, 12, '#c9f6ff')); add('drop', 22, 22, (b) => b.fill(ell(0, 0, 8), WHITE));
add('spark', 44, 44, (b) => { b.fill([curve(seg(0, 20, 3, 4, 20, 0, 3, -4, 0, -20, -3, -4, -20, 0, -3, 4), true, 3)], '#fff6cf'); });

// ── Faces ──
type Mood = 0 | 1;
const eyes = (b: Brush, x: number, y: number, gap: number, r: number, mood: Mood, c = NAVY): void => { for (const s of [-1, 1]) if (mood) b.line(bow(x + s * gap - r, y - r * 0.4, x + s * gap, y + r * 0.7, x + s * gap + r, y - r * 0.4), r * 0.55, c); else { b.fill(ell(x + s * gap, y, r, r * 1.15), c); b.fill(ell(x + s * gap - r * 0.32, y + r * 0.42, r * 0.36), '#ffffff'); } };
const blush = (b: Brush, x: number, y: number, gap: number, r: number): void => { for (const s of [-1, 1]) b.fill(ell(x + s * gap, y, r, r * 0.62), PINK, { alpha: 0.45, blur: 2 }); };
const smile = (b: Brush, x: number, y: number, w: number, mood: Mood, c = NAVY): void => { if (mood) { b.fill([curve(seg(x - w, y, x, y - 1, x + w, y, x + w * 0.5, y - w * 1.1, x - w * 0.5, y - w * 1.1), true)], '#a5284f'); b.fill(ell(x, y - w * 0.85, w * 0.45, w * 0.28), PINK); } else b.line(bow(x - w * 0.7, y, x, y - w * 0.35, x + w * 0.7, y), 3, c); };
/** A round body with light from above on the left and a dark rim below. */
const toy = (b: Brush, p: Path, c: string, x: number, y: number, r: number): void => { b.fill(p, NAVY, { alpha: 0.28, blur: 5, dy: -4 }); b.fill(p, glow(x - r * 0.35, y + r * 0.5, r * 1.75, blend(c, '#ffffff', 0.42), c, blend(c, '#1b2b66', 0.32))); };
const shine = (b: Brush, x: number, y: number, r: number): void => { b.fill(ell(x, y, r, r * 0.55, 30), '#ffffff', { alpha: 0.5, blur: 2 }); };

// ── Nine guests, sitting on y = -44 ──
const GUESTS: ((b: Brush, m: Mood) => void)[] = [
  (b, m) => { for (const s of [-1, 1]) for (const [x, y, rx, ry, a] of [[40, 26, 31, 12, 24], [37, 2, 28, 10, -8]]) { const p = ell(s * x, y, rx, ry, s * a); b.fill(p, '#c8f4ff', { alpha: 0.85 }); b.line([...p[0], p[0][0]], 2, '#5fb8e0'); } for (let i = 0; i < 4; i++) toy(b, ell(0, 4 - i * 14, 9 - i, 9), '#2fb3a4', 0, 4 - i * 14, 9); toy(b, ell(0, 28, 25, 22), '#35c9b2', 0, 28, 25); for (const s of [-1, 1]) { b.fill(ell(s * 14, 34, 13, 15), '#ffffff'); } eyes(b, 0, 33, 14, 8, m); smile(b, 0, 17, 7, m); },
  (b, m) => { toy(b, lump(-54, -40, 40, -42, 58, -34, 60, -8, 54, 14, 40, 14, 34, -14, 10, -24, -40, -26), '#ffd7a1', 10, -26, 50); toy(b, ell(-12, 4, 41), '#ff8f6b', -12, 4, 41); b.line(bow(-12, 4, -4, 10, -16, 18, -28, 6, -18, -12, 4, -14, 16, 6, 6, 28, -16, 34, -36, 24), 6, '#c8483f', { alpha: 0.8 }); for (const x of [42, 56]) { b.line(seg(x, 10, x + 2, 34), 5, '#ffd7a1'); b.fill(ell(x + 2, 36, 9), '#ffffff'); if (m) b.line(bow(x - 3, 34, x + 2, 39, x + 7, 34), 3, NAVY); else b.fill(ell(x + 3, 36, 5), NAVY); } smile(b, 50, -6, 8, m); shine(b, -28, 28, 9); },
  (b, m) => { toy(b, lump(-54, 2, -40, -34, 0, -44, 42, -34, 50, -8, 30, 2, -20, -2, -44, 18), '#ffd23f', 0, -18, 50); toy(b, ell(12, 24, 34, 32), '#ffdc55', 12, 24, 34); b.fill(lump(-26, -4, 8, -8, 12, -24, -8, -32, -30, -20), '#f3b41f'); b.line(bow(8, 54, 4, 66, 14, 62), 5, '#ffd23f'); eyes(b, 14, 30, 14, 6, m); blush(b, 14, 17, 23, 7); b.fill(lump(2, 20, 14, 24, 28, 20, 14, m ? 4 : 11), '#ff8a2b'); b.line(bow(4, 18, 14, 15, 26, 18), 2, '#b54a12'); shine(b, 0, 46, 7); },
  (b, m) => { const p: Pt[] = []; for (let i = 0; i <= 26; i++) { const a = (-28 + i * 236 / 26) * Math.PI / 180, r = i % 2 ? 58 : 45; p.push([Math.cos(a) * r, -2 + Math.sin(a) * r * 0.95]); } toy(b, [p], '#8a5a44', 0, 0, 56); for (let i = 0; i < 5; i++) b.line(seg(-20 + i * 10, 24 + (i % 2) * 9, -22 + i * 11, 34 + (i % 2) * 9), 3, '#5d3728'); toy(b, lump(-36, 2, -18, 18, 0, 12, 18, 18, 36, 2, 30, -34, 0, -44, -30, -34), '#ffe2be', 0, -12, 38); eyes(b, 0, -4, 16, 6.5, m); blush(b, 0, -18, 24, 7); b.fill(ell(0, -13, 6, 5), NAVY); smile(b, 0, -21, 7, m); for (const s of [-1, 1]) b.fill(ell(s * 30, 20, 9), '#8a5a44'); },
  (b, m) => { b.line(bow(34, -34, 62, -30, 60, 2, 48, 12), 14, '#f29a4a'); toy(b, lump(-34, -42, 34, -42, 42, -14, 28, 10, -28, 10, -42, -14), '#ffa552', 0, -20, 42); for (const s of [-1, 1]) { b.fill(flat(s * 38, 22, s * 40, 58, s * 10, 44), '#f29a4a'); b.fill(flat(s * 33, 30, s * 35, 49, s * 18, 42), PINK); } toy(b, ell(0, 18, 43, 33), '#ffb060', 0, 18, 43); for (const x of [-9, 0, 9]) b.line(seg(x, 50, x * 0.7, 38), 4, '#d9732b'); b.fill(ell(0, 4, 20, 13), '#fff3e2'); eyes(b, 0, 20, 19, 6.5, m); blush(b, 0, 7, 29, 7); b.fill(flat(-5, 12, 5, 12, 0, 6), PINK); smile(b, 0, 4, 7, m); for (const s of [-1, 1]) b.fill(ell(s * 14, -38, 11, 7), '#fff3e2'); },
  (b, m) => { b.line(bow(-30, -36, -58, -40, -66, -24), 15, '#7a4e3a'); toy(b, lump(-32, -44, 32, -44, 40, -10, 30, 22, -30, 22, -40, -10), '#96624a', 0, -14, 42); b.fill(ell(0, -18, 22, 24), '#e9c9a4'); for (const s of [-1, 1]) b.fill(ell(s * 34, 48, 10), '#7a4e3a'); toy(b, ell(0, 30, 41, 32), '#a26c50', 0, 30, 41); b.fill(ell(0, 18, 25, 17), '#f3dcbd'); eyes(b, 0, 36, 18, 6.5, m); b.fill(ell(0, 25, 8, 6), NAVY); smile(b, 0, 15, 7, m); blush(b, 0, 20, 31, 7); for (const s of [-1, 1]) b.fill(ell(s * 10, -8, 9, 7), '#7a4e3a'); toy(b, ell(0, -8, 9, 8), '#ffe9f2', 0, -8, 9); },
  (b, m) => { for (const s of [-1, 1]) b.fill(ell(s * 16, -42, 14, 6), '#ff9a3c'); for (const s of [-1, 1]) toy(b, m ? ell(s * 46, 14, 9, 24, s * -50) : ell(s * 42, -10, 9, 24, s * 14), '#24406f', s * 42, -10, 20); toy(b, lump(-38, -38, 0, -44, 38, -38, 44, 4, 30, 48, 0, 58, -30, 48, -44, 4), '#2d4f86', 0, 8, 54); b.fill(lump(-28, -34, 28, -34, 32, 0, 26, 36, 12, 40, 0, 32, -12, 40, -26, 36, -32, 0), WHITE); eyes(b, 0, 24, 15, 6.5, m); blush(b, 0, 10, 24, 7); b.fill(lump(-9, 14, 0, 18, 9, 14, 0, m ? 0 : 6), '#ff9a3c'); shine(b, -18, 48, 8); },
  (b, m) => { for (const s of [-1, 1]) { const x = s * 28, c = s < 0 ? '#8d93ad' : '#a99bb4', at = (p: Path): Path => move(p, x, 0); toy(b, at(lump(-28, -44, 28, -44, 32, -16, 22, 6, -22, 6, -32, -16)), c, x, -20, 32); for (const e of [-1, 1]) { b.fill(at(ell(e * 23, 44, 10)), '#5d6280'); b.fill(at(ell(e * 23, 43, 5)), '#ffd9e4'); } toy(b, at(ell(0, 20, 33, 28)), c, x, 20, 33); b.fill(at(ell(0, 10, 19, 14)), WHITE); for (const e of [-1, 1]) b.fill(at(ell(e * 15, 21, 13, 9, e * -24)), '#3f4563'); eyes(b, x, 22, 14, 4.8, m, m ? WHITE : '#0d1a35'); b.fill(at(ell(0, 13, 5, 4)), NAVY); smile(b, x, 7, 5, m); } b.line(bow(-44, -20, -10, -30, 20, -22), 11, '#7a80a0'); b.line(bow(44, -26, 10, -36, -18, -30), 11, '#94859f'); b.fill([curve(seg(0, 44, -8, 54, -13, 47, 0, 34, 13, 47, 8, 54), true)], PINK); },
  (b, m) => { toy(b, lump(-62, 44, -50, 26, -44, 34, -32, 40, -40, 18, -30, 0, -10, 18, 20, 24, 50, 14, 62, -10, 48, -36, 10, -46, -26, -38, -46, -4, -56, 18), '#4c9be8', 10, -10, 60); b.fill(lump(-20, -30, 10, -20, 44, -22, 56, -20, 44, -36, 10, -45, -18, -38), '#d9f0ff'); eyes(b, 38, -4, 13, 6, m); blush(b, 38, -15, 21, 6); smile(b, 38, -14, 7, m); b.fill(ell(-4, -22, 12, 7, -40), '#2f77c4'); for (const s of [-1, 1]) b.line(bow(18, 26, 18 + s * 3, 42, 18 + s * 14, 46), 5, '#c9f4ff'); shine(b, 0, 12, 10); },
];
GUESTS.forEach((g, i) => { add(`guest-${i}`, 150, 140, (b) => g(b, 0)); add(`guest-${i}-glad`, 150, 140, (b) => g(b, 1)); });
/** The leaf a guest floats on, from fresh to dry. */
['#4fcf7d', '#a5d354', '#f0c742', '#d98a3c'].forEach((c, i) => add('raft-' + i, 190, 62, (b) => { const p = ell(0, 4, 86, 19); b.fill(p, blend(c, NAVY, 0.45), { dy: -9 }); b.fill(p, grad(0, 24, 0, -16, blend(c, '#ffffff', 0.35), c)); b.within(p, () => { for (const x of [-70, -36, 0, 36, 70]) b.line(seg(0, 0, x, x ? 22 : -20), 2, blend(c, NAVY, 0.25), { alpha: 0.6 }); for (const x of [-60, 60]) b.line(seg(0, 4, x, -12), 2, blend(c, NAVY, 0.25), { alpha: 0.6 }); }); if (i > 1) for (const [x, y] of [[-52, 8], [40, 0], [16, 12]]) b.fill(ell(x, y, 8, 4), '#a85a22', { alpha: 0.55 }); }));

// ── The frog ──
const frog = (b: Brush, puff: number, air = false): void => {
  const c = '#5fd06a', d = '#2f9d55';
  for (const s of [-1, 1]) { if (air) { b.line(bow(s * 26, -30, s * 44, -52, s * 34, -66), 13, d); b.fill(ell(s * 36, -66, 14, 6), d); } else { toy(b, ell(s * 42, -36, 24, 17, s * 18), c, s * 42, -36, 24); for (const u of [-10, 0, 10]) b.fill(ell(s * 48 + u, -51, 7, 5), d); } }
  toy(b, lump(-42, -46, 42, -46, 50, -20, 38, 6, -38, 6, -50, -20), c, 0, -20, 50); b.fill(ell(0, -26, 28, 20), '#e6fbc8');
  for (const s of [-1, 1]) toy(b, ell(s * 26, 44, 20, 20), c, s * 26, 44, 20);
  toy(b, ell(0, 18, 52, 32), c, 0, 18, 52);
  if (puff) for (const s of [-1, 1]) { const r = 14 + puff * 5; toy(b, ell(s * (38 + puff * 2), 8, r, r * 0.92), blend('#8fe58a', '#fff08a', puff * 0.11), s * 40, 8, r); }
  for (const s of [-1, 1]) { b.fill(ell(s * 26, 46, 14), WHITE); if (puff > 3) b.line(bow(s * 26 - 9, 44, s * 26, 50, s * 26 + 9, 44), 4.5, NAVY); else { b.fill(ell(s * 25, puff || air ? 50 : 47, 8.5), NAVY); b.fill(ell(s * 25 - 3, puff || air ? 54 : 51, 3), '#ffffff'); } }
  if (puff) { b.fill(ell(0, 14, 9, 8), '#a5284f'); } else { b.line(bow(-24, 10, 0, 1, 24, 10), 4, '#1e6b3d'); blush(b, 0, 9, 36, 8); }
  for (const s of [-1, 1]) b.fill(ell(s * 20, -46, 12, 7), d);
};
add('frog', 150, 150, (b) => frog(b, 0)); add('frog-jump', 150, 160, (b) => frog(b, 0, true)); for (let n = 1; n <= 5; n++) add('frog-' + n, 170, 150, (b) => frog(b, n));
add('fins', 150, 60, (b) => { for (const s of [-1, 1]) { const p = flat(s * 22, 14, s * 74, 2, s * 70, -14, s * 60, -8, s * 50, -18, s * 40, -9, s * 26, -14); b.fill(p, NAVY, { alpha: 0.3, dy: -4 }); b.fill(p, grad(0, 14, 0, -16, '#ffa24d', '#f0643c')); for (const x of [40, 54]) b.line(seg(s * 26, 6, s * x, -8), 2.5, '#b93a24'); } });
add('turtle', 130, 110, (b) => { toy(b, ell(-34, -28, 16, 10), '#a9c77e', -34, -28, 16); toy(b, ell(26, -30, 16, 10), '#a9c77e', 26, -30, 16); toy(b, lump(-50, -22, 40, -22, 34, 14, -4, 34, -42, 14), '#5f8f6a', -6, 4, 46); for (const [x, y] of [[-24, 4], [2, 14], [18, -4]]) b.line([...ell(x, y, 11)[0], ell(x, y, 11)[0][0]], 3, '#3c6a4e'); toy(b, ell(44, 10, 20, 18), '#bcd691', 44, 10, 20); b.line(bow(34, 13, 40, 16, 45, 13), 3, NAVY); b.line(bow(50, 13, 54, 16, 58, 13), 3, NAVY); b.line(seg(30, 24, 42, 22), 3, '#eef6da'); b.fill(lump(40, 2, 56, 2, 52, -14, 42, -12), '#eef6da'); });

// ── Things for pearls ──
add('thing-0', 150, 150, (b) => { const p = box(0, 0, 44, 120, 20); b.fill(p, NAVY, { alpha: 0.3, blur: 6, dy: -5 }); b.fill(p, grad(-22, 0, 22, 0, '#dff8ff', '#a9e2f7', '#6cb9de')); for (let i = 0; i < 4; i++) { bubble(b, 13, SIZE[i], 0, -42 + i * 28); b.line(seg(22, -28 + i * 28, 38, -28 + i * 28), 5, PINK); } b.line(seg(-13, 44, -13, -40), 5, '#ffffff', { alpha: 0.7 }); });
add('thing-1', 150, 150, (b) => { for (const s of [-1, 1]) { const p = [curve(seg(s * 10, 46, s * 32, 48, s * 58, -30, s * 48, -44, s * 34, -36, s * 24, -50, s * 12, -40, s * 4, -46), true, 4)]; b.fill(p, NAVY, { alpha: 0.3, blur: 6, dy: -5 }); b.fill(p, grad(0, 50, 0, -50, '#ffbe5c', '#f0643c')); b.line(seg(s * 20, 30, s * 16, -30), 4, '#b93a24'); b.line(seg(s * 26, 28, s * 38, -26), 4, '#b93a24'); b.fill(ell(s * 21, 46, 15, 9), '#7d2f22'); } });
add('thing-2', 150, 150, (b) => { b.line(bow(6, -4, 0, -30, 14, -66), 9, '#2f9d55'); const p = [curve(seg(-60, 8, -40, 34, 0, 42, 44, 34, 62, 8, 42, -14, 12, -18, 4, 4, -6, -20, -40, -14), true)]; b.fill(p, '#1f7a47', { dy: -8 }); b.fill(p, grad(0, 44, 0, -20, '#9cf0a2', '#43bf6c')); for (const [x, y] of [[-46, 16], [-24, 32], [22, 32], [48, 16]]) b.line(seg(2, 8, x, y), 3, '#2f9d55'); bubble(b, 26, SIZE[2], 4, 42); });
add('thing-3', 150, 150, (b) => { toy(b, ell(0, -6, 60, 52), '#5fd06a', 0, -6, 60); b.fill(ell(0, -14, 42, 36), '#e6fbc8'); bubble(b, 30, SIZE[4], 0, -14); for (const s of [-1, 1]) toy(b, ell(s * 52, 20, 14, 10, s * 40), '#5fd06a', s * 52, 20, 14); });
add('pearl', 60, 60, (b) => { b.fill(ell(0, 0, 21), NAVY, { alpha: 0.35, blur: 4, dy: -3 }); b.fill(ell(0, 0, 21), glow(-7, 8, 34, '#ffffff', '#fdeef6', '#d8c4ea', '#a7b2de')); b.fill(ell(-7, 9, 6, 4, 30), '#ffffff'); });
add('gone', 60, 60, (b) => { b.fill(ell(0, 0, 24, 14, -20), '#b5762c', { dy: -4 }); b.fill(ell(0, 0, 24, 14, -20), '#f0c742'); b.line(seg(-20, 8, 20, -7), 3, '#b5762c'); });
add('crown', 70, 56, (b) => { const p = flat(-28, -18, 28, -18, 32, 16, 14, 2, 0, 24, -14, 2, -32, 16); b.fill(p, '#b26a10', { dy: -4 }); b.fill(p, grad(0, 24, 0, -18, '#fff0a0', SUN)); for (const [x, y] of [[-32, 18], [0, 25], [32, 18]]) b.fill(ell(x, y, 5), WHITE); });
add('hand', 90, 100, (b) => { const p: Path = [curve(seg(-6, 44, 8, 44, 10, 10, 30, 6, 34, -14, 24, -42, -14, -42, -34, -8, -26, 0, -8, -8), true, 6)]; b.fill(p, NAVY, { alpha: 0.35, blur: 5, dy: -4 }); b.fill(p, WHITE); b.line([...p[0], p[0][0]], 4, NAVY); });
const mark = (name: string, draw: (b: Brush) => void): void => add(name, 60, 60, draw);
mark('i-pause', (b) => { for (const s of [-1, 1]) b.fill(box(s * 10, 0, 12, 38, 5), WHITE); }); mark('i-back', (b) => b.fill(flat(-18, 0, 12, 20, 12, -20), WHITE)); mark('i-next', (b) => b.fill(flat(18, 0, -12, 20, -12, -20), WHITE));
mark('i-lock', (b) => { b.line(bow(-10, 2, -10, 18, 0, 24, 10, 18, 10, 2), 6, WHITE); b.fill(box(0, -8, 32, 26, 7), WHITE); b.fill(ell(0, -8, 4.5), NAVY); });

// ── Fourteen waters: sky above, sky below, water above, water below, sand, and what grows there ──
export const WATER: [string, string, string, string, string, string][] = [
  ['#8ee3ff', '#e8fbd8', '#5fe0c8', '#127a86', '#f4dc9a', '#1fa36a'], ['#a8ecff', '#fff3c9', '#6fdc9f', '#0f6e62', '#d9cf8c', '#2c9b52'], ['#79d6ff', '#d9f9ff', '#46cfe6', '#0d5d93', '#f1dfa4', '#13906f'],
  ['#27414f', '#5e8f97', '#3f9a96', '#0c3b45', '#8d9a86', '#4f6b70'], ['#ffd9b8', '#fff4de', '#7fd9f2', '#2370b0', '#eadcc4', '#b9a88e'], ['#9fe4ff', '#ffffff', '#63d0d8', '#1c6d84', '#d8c199', '#8b6a4a'],
  ['#5f7ec2', '#ffc7a6', '#4aa9c8', '#123f6e', '#bfae8a', '#6d4a3c'], ['#3a2f6b', '#ff9e7a', '#4c84c4', '#1b2f6a', '#b99f8d', '#a44f5a'], ['#8fd9ff', '#f5ffff', '#5bd6ee', '#0f6fa6', '#c9d2c4', '#4d6f7d'],
  ['#bfe9ff', '#f4fbff', '#a5e6fb', '#3b86c6', '#e6f4fb', '#d6f4ff'], ['#6fd3ff', '#fff0d8', '#3ecbe8', '#1668ad', '#ffe2b0', '#ff7f8f'], ['#2f3f8f', '#8c7fd0', '#3a62c0', '#0a1440', '#4a4a86', '#7d6bd8'],
  ['#7cc4ff', '#ffe6ef', '#4fa8ec', '#123b8a', '#6f8fc4', '#2f5fae'], ['#0f1748', '#4b49a0', '#3a5bc0', '#0b1548', '#8c8fcb', '#fff0b8'],
];
/** The thing of each water, standing on 0, 0, about 100 wide and 160 high. */
const GROWS: ((b: Brush, x: number, y: number, k: number, c: string) => void)[] = [
  (b, x, y, k, c) => { for (const [u, h, s] of [[-26, 190, -8], [0, 240, 4], [24, 170, 12]]) { b.line(bow(x + u * k, y, x + (u + s) * k, y + h * 0.5 * k, x + (u + s * 2) * k, y + h * k), 7 * k, c); b.fill(ell(x + (u + s * 2) * k, y + h * k, 9 * k, 30 * k), '#8a5a34'); } for (const s of [-1, 1]) b.fill([curve(seg(x, y, x + s * 26 * k, y + 90 * k, x + s * 62 * k, y + 150 * k, x + s * 34 * k, y + 60 * k), true)], c); },
  (b, x, y, k, c) => { b.line(bow(x, y, x + 16 * k, y + 70 * k, x - 6 * k, y + 150 * k), 8 * k, c); b.fill(ell(x - 6 * k, y + 156 * k, 70 * k, 22 * k), blend(c, NAVY, 0.25)); b.fill(ell(x - 6 * k, y + 162 * k, 70 * k, 21 * k), blend(c, '#ffffff', 0.18)); for (const a of [-50, -25, 0, 25, 50]) b.fill(ell(x - 6 * k + a * 0.6 * k, y + (200 - Math.abs(a) * 0.3) * k, 11 * k, 28 * k, -a), a % 50 ? '#ff9fbe' : '#ffc4d6'); },
  (b, x, y, k, c) => { for (const [u, h, d] of [[-34, 210, 1], [0, 290, -1], [32, 180, 1]]) b.line(bow(x + u * k, y, x + (u + 18 * d) * k, y + h * 0.3 * k, x + (u - 14 * d) * k, y + h * 0.65 * k, x + (u + 12 * d) * k, y + h * k), (q) => (22 - 16 * q) * k, u ? c : blend(c, '#b8f36a', 0.3)); },
  (b, x, y, k, c) => { b.line(seg(x - 34 * k, y + 60 * k, x, y + 130 * k, x + 34 * k, y + 60 * k), 6 * k, '#b8c4bf'); b.line(seg(x, y + 130 * k, x + 4 * k, y + 260 * k), 6 * k, '#d8b981'); b.fill(flat(x - 46 * k, y + 66 * k, x + 46 * k, y + 66 * k, x + 36 * k, y, x - 36 * k, y), blend(c, '#a9743c', 0.8)); for (const v of [16, 48]) b.line(seg(x - 42 * k, y + v * k, x + 42 * k, y + v * k), 7 * k, '#5b6b70'); },
  (b, x, y, k, c) => { b.fill(flat(x - 14 * k, y, x + 14 * k, y, x + 9 * k, y + 120 * k, x - 9 * k, y + 120 * k), c); for (const [v, w] of [[50, 74], [116, 48]]) { b.fill(ell(x, y + v * k, w * k, 15 * k), blend(c, NAVY, 0.25)); b.fill(ell(x, y + (v + 7) * k, w * k, 14 * k), blend(c, '#ffffff', 0.4)); } for (const s of [-1, 1]) b.line(bow(x, y + 170 * k, x + s * 34 * k, y + 178 * k, x + s * 46 * k, y + 124 * k), 6 * k, '#ffffff', { alpha: 0.7 }); for (const [u, v] of [[-60, 6], [48, 4], [74, 8]]) b.fill(ell(x + u * k, y + v * k, 13 * k, 7 * k), SUN); },
  (b, x, y, k, c) => { b.line(bow(x - 90 * k, y + 14 * k, x - 20 * k, y + 40 * k, x + 80 * k, y + 110 * k), (q) => (34 - 20 * q) * k, c); b.line(bow(x, y + 50 * k, x + 4 * k, y + 100 * k, x - 24 * k, y + 140 * k), (q) => (18 - 12 * q) * k, c); b.fill(ell(x - 24 * k, y + 142 * k, 20 * k, 10 * k, 30), '#7fd06a'); for (const [u, r, q] of [[-60, 28, '#b8c6c4'], [-10, 22, '#dfe4d8'], [40, 30, '#93a9ac']] as [number, number, string][]) b.fill(ell(x + u * k, y + r * 0.5 * k, r * k, r * 0.7 * k), q); },
  (b, x, y, k, c) => { b.line(seg(x + 14 * k, y + 60 * k, x + 36 * k, y + 280 * k), 13 * k, blend(c, '#d8a068', 0.3)); b.fill(flat(x + 34 * k, y + 250 * k, x - 50 * k, y + 170 * k, x + 24 * k, y + 130 * k), '#e8dcc6', { alpha: 0.8 }); b.fill([curve(seg(x - 100 * k, y + 96 * k, x - 20 * k, y + 70 * k, x + 100 * k, y + 104 * k, x + 70 * k, y + 6 * k, x - 60 * k, y - 4 * k), true, 6)], c); for (const u of [-50, 0, 48]) { b.fill(ell(x + u * k, y + 44 * k, 13 * k), '#3d2620'); b.fill(ell(x + u * k, y + 44 * k, 9 * k), SUN); } b.line(bow(x - 92 * k, y + 72 * k, x, y + 62 * k, x + 88 * k, y + 78 * k), 6 * k, '#d8a068'); },
  (b, x, y, k, c) => { b.fill(box(x, y + 40 * k, 104 * k, 76 * k, 6 * k), '#b98350'); for (const v of [16, 40, 64]) b.line(seg(x - 50 * k, y + v * k, x + 50 * k, y + v * k), 5 * k, '#7f5230'); for (const u of [-20, 22]) { b.fill(ell(x + u * k, y + 92 * k, 26 * k, 11 * k), '#d3e6f2'); b.fill(flat(x + (u + 20) * k, y + 92 * k, x + (u + 40) * k, y + 106 * k, x + (u + 40) * k, y + 78 * k), '#d3e6f2'); } b.line(seg(x - 60 * k, y, x - 60 * k, y + 220 * k), 8 * k, '#5a3d4a'); b.fill(ell(x - 60 * k, y + 196 * k, 50 * k), glow(x - 60 * k, y + 196 * k, 50 * k, '#ffd88a99', '#ffd88a00')); b.fill(ell(x - 60 * k, y + 196 * k, 26 * k, 32 * k), c); b.fill(ell(x - 60 * k, y + 196 * k, 12 * k, 30 * k), '#ffb36b'); },
  (b, x, y, k, c) => { b.fill(lump(x - 80 * k, y - 10 * k, x - 66 * k, y + 80 * k, x - 10 * k, y + 130 * k, x + 50 * k, y + 84 * k, x + 86 * k, y - 10 * k), c); b.fill(lump(x - 60 * k, y + 60 * k, x - 14 * k, y + 116 * k, x + 24 * k, y + 88 * k, x - 20 * k, y + 70 * k), '#8fc37a'); b.fill(lump(x + 10 * k, y - 10 * k, x + 30 * k, y + 50 * k, x + 80 * k, y + 56 * k, x + 110 * k, y - 10 * k), blend(c, '#ffffff', 0.2)); },
  (b, x, y, k, c) => { for (const [u, h, w, a] of [[-40, 130, 30, -10], [4, 210, 38, 4], [48, 110, 28, 14]]) { const p = flat(x + (u - w) * k, y - 6 * k, x + (u + w) * k, y - 6 * k, x + (u + w * 0.6 + a) * k, y + h * 0.7 * k, x + (u + a) * k, y + h * k, x + (u - w * 0.7 + a) * k, y + h * 0.62 * k); b.fill(p, grad(x + (u - w) * k, 0, x + (u + w) * k, 0, '#ffffff', c, '#7fc4ea')); b.line(seg(x + (u + a) * k, y + h * k, x + u * k, y), 3 * k, '#ffffff', { alpha: 0.8 }); } },
  (b, x, y, k, c) => { const arm = (u: number, v: number, a: number, l: number, w: number, d: number, q: string): void => { const X = u + Math.cos(a) * l, Y = v + Math.sin(a) * l; b.line(seg(u, v, X, Y), w, q); b.fill(ell(X, Y, w * 0.62), q); if (d) { arm(X, Y, a + 0.55, l * 0.72, w * 0.8, d - 1, q); arm(X, Y, a - 0.5, l * 0.76, w * 0.8, d - 1, q); } }; arm(x - 20 * k, y, 1.7, 66 * k, 22 * k, 3, c); arm(x + 54 * k, y, 1.4, 34 * k, 17 * k, 2, '#ffb35c'); b.fill(lump(x - 100 * k, y - 8 * k, x - 88 * k, y + 46 * k, x - 56 * k, y + 40 * k, x - 44 * k, y - 8 * k), '#b795ff'); },
  (b, x, y, k, c) => { const v = y + 170 * k; b.fill(ell(x, v, 90 * k), glow(x, v, 90 * k, '#c9b8ff88', '#c9b8ff00')); for (const u of [-34, -12, 12, 34]) b.line(bow(x + u * k, v, x + (u + 10) * k, v - 50 * k, x + (u - 10) * k, v - 90 * k, x + u * k, v - 130 * k), 6 * k, '#c9b8ff', { alpha: 0.75 }); b.fill([curve(seg(x - 52 * k, v - 6 * k, x - 40 * k, v + 40 * k, x, v + 58 * k, x + 40 * k, v + 40 * k, x + 52 * k, v - 6 * k, x + 20 * k, v + 6 * k, x - 20 * k, v + 6 * k), true)], grad(0, v + 58 * k, 0, v - 6 * k, '#efe6ff', c)); },
  (b, x, y, k, c) => { b.fill([curve(seg(x - 14 * k, y, x - 10 * k, y + 90 * k, x - 80 * k, y + 180 * k, x - 30 * k, y + 176 * k, x + 2 * k, y + 140 * k, x + 34 * k, y + 176 * k, x + 84 * k, y + 180 * k, x + 14 * k, y + 90 * k, x + 24 * k, y), true, 6)], c); b.line(bow(x + 6 * k, y + 10 * k, x + 2 * k, y + 90 * k, x + 50 * k, y + 164 * k), 5 * k, blend(c, '#ffffff', 0.35)); },
  (b, x, y, k) => { const p: Pt[] = []; for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 24 : 54; p.push([x + Math.cos(a) * r * k, y + (46 + Math.sin(a) * r) * k]); } b.fill([curve(p, true, 5)], '#ffb0a0'); for (let i = 0; i < 5; i++) { const a = Math.PI / 2 + i * Math.PI * 0.4; b.fill(ell(x + Math.cos(a) * 26 * k, y + (46 + Math.sin(a) * 26) * k, 4 * k), '#ff7f6f'); } b.line(bow(x + 90 * k, y, x + 100 * k, y + 60 * k, x + 84 * k, y + 120 * k), 12 * k, '#7f8de0'); },
];
/** Where the water begins and where the frog blows, in the design of 720 by 1400. */
export const TOP = 330, LOW = -430;
const cloud = (b: Brush, x: number, y: number, k: number, a: number): void => { for (const [u, v, r] of [[-40, 0, 26], [-10, 12, 36], [28, 4, 30], [56, -4, 18]]) b.fill(ell(x + u * k, y + v * k, r * k, r * 0.8 * k), '#ffffff', { alpha: a, blur: 3 }); };
const water = (b: Brush, n: number): void => {
  const [s0, s1, w0, w1, sand, c] = WATER[n], night = [3, 7, 11, 13].includes(n);
  b.fill(box(0, 520, 760, 420), grad(0, 710, 0, TOP, s0, s1));
  if (n === 13) { b.fill(ell(0, 560, 300), glow(0, 560, 300, '#fff3c866', '#fff3c800')); b.fill(ell(0, 560, 120), glow(-30, 590, 190, '#fffdf0', '#f7e6b0')); for (const [x, y, r] of [[-40, 580, 18], [36, 520, 24], [30, 606, 12]]) b.fill(ell(x, y, r), '#ead392'); }
  if (night) { for (let i = 0; i < 34; i++) b.fill(ell(Math.abs(Math.sin(i * 12.9898) * 43758.5) % 720 - 360, 372 + Math.abs(Math.sin(i * 78.233) * 9631.7) % 320, 1.4 + i % 3), WHITE, { alpha: 0.75 }); } else { cloud(b, -210, 560, 1.3, 0.8); cloud(b, 220, 470, 1, 0.65); cloud(b, 120, 640, 0.8, 0.5); }
  if (n === 6) b.fill(ell(210, 350, 70), glow(210, 350, 70, '#fff3c0', '#ffb27a'));
  // Far shore
  if (![3, 13].includes(n)) b.fill([[...curve(seg(-380, 372, -260, 420, -120, 384, 40, 408, 180, 380, 300, 426, 380, 390)), [380, 300], [-380, 300]]], blend(n === 9 ? '#ffffff' : c, s1, 0.55));
  if (n === 3) for (const s of [-1, 1]) for (let i = 0; i < 22; i++) for (const u of [0, 1]) b.fill(box(s * (352 - u * 62 + (i % 2) * 24), 690 - i * 64, 58, 58, 10), blend(['#5b6d70', '#4d5f64', '#6b7c7c'][(i + u) % 3], '#0c3b45', Math.min(0.75, i * 0.035)));
  b.fill(box(0, (TOP - 720) / 2, 760, TOP + 720), n === 3 ? grad(0, TOP, 0, -700, w0 + 'd8', w1 + 'f0') : grad(0, TOP, 0, -700, w0, blend(w0, w1, 0.55), w1));
  // Light from above
  for (const [x, w, l, a] of [[-250, 70, 900, 0.16], [-60, 110, 1000, 0.13], [170, 60, 860, 0.17], [300, 90, 960, 0.1]]) b.fill(flat(x, TOP, x + w, TOP, x + w * 2 - 170, TOP - l, x - 230, TOP - l), grad(0, TOP, 0, TOP - l, '#ffffffff', '#ffffff00'), { alpha: night ? a * 0.6 : a, blur: 9 });
  if (n === 8) for (let i = 0; i < 9; i++) { const x = -350 + i * 88 + (i % 3) * 9; if (Math.abs(Math.abs(x) - 0) > 250) b.line(bow(x, 720, x + 6, 400, x - 4, 40), 30 - i % 3 * 8, '#ffffff', { alpha: 0.5, blur: 6 }); }
  if (n === 1) for (const [x, y, r] of [[-330, 330, 130], [340, 330, 120]]) { b.fill(ell(x, y, r, 26), blend(c, NAVY, 0.3)); b.fill(ell(x, y + 8, r, 24), blend(c, '#ffffff', 0.2)); }
  if (n === 11) for (const s of [-1, 1]) { b.fill([curve(seg(s * 400, 300, s * 330, 180, s * 352, -40, s * 300, -260, s * 330, -520, s * 400, -720), true, 8)], '#141f5a'); }
  // What grows there, pale far away, clear in front
  const far = blend(c, w1, 0.62); b.fill([[...curve(seg(-380, -470, -200, -430, 0, -476, 210, -436, 380, -470)), [380, -720], [-380, -720]]], blend(w1, sand, 0.28));
  if (n !== 13 && n !== 3) for (const [x, k] of [[-150, 0.55], [130, 0.6]]) { b.fill(ell(x, -470, 1), far); GROWS[n](new Proxy(b, { get: (t, p) => p === 'fill' ? (path: Path, _q: unknown, how: object) => t.fill(path, far, { ...how, alpha: 0.5 }) : p === 'line' ? (l: Pt[], w: number, _q: unknown, how: object) => t.line(l, w, far, { ...how, alpha: 0.5 }) : (t as unknown as Record<string | symbol, unknown>)[p] }), x, -466, k, far); }
  if (n === 12) { b.fill([curve(seg(-420, -720, -380, -520, -180, -470, 80, -486, 300, -560, 420, -720), true, 12)], grad(0, -470, 0, -720, '#5f8fd8', '#28509a')); for (let i = 0; i < 7; i++) b.fill(ell(-250 + i * 74, -540 - (i * 37) % 40, 8, 5), '#a9c8f2', { alpha: 0.5 }); }
  else { const floor = [[...curve(seg(-380, -590, -220, -604, -40, -590, 160, -606, 380, -584)), [380, -720], [-380, -720]]] as Path; b.fill(floor, grad(0, -590, 0, -710, blend(sand, '#ffffff', 0.25), blend(sand, w1, 0.35))); b.within(floor, () => { for (let i = 0; i < 40; i++) b.fill(ell((i * 137) % 740 - 370, -604 - (i * 53) % 100, 3 + i % 4, 2), blend(sand, w1, 0.4), { alpha: 0.5 }); }); }
  GROWS[n](b, -318, -606, 0.86, c); GROWS[n](b, 322, -612, 0.72, c);
  if (n === 13) for (let i = 0; i < 9; i++) b.fill(ell((i % 2 ? 8 : -8), TOP - 16 - i * 24, 100 - i * 9, 5), '#fff3c8', { alpha: 0.5 - i * 0.04 });
  b.line(curve(seg(-380, TOP, -300, TOP + 5, -220, TOP - 3, -120, TOP + 5, -20, TOP - 2, 90, TOP + 5, 190, TOP - 3, 290, TOP + 5, 380, TOP)), 9, '#ffffff', { alpha: 0.85 });
};
for (let n = 0; n < 14; n++) add('bg-' + n, 740, 1420, (b) => water(b, n), 1);
/** A water seen in a round glass, for the map. */
for (let n = 0; n < 14; n++) add('spot-' + n, 190, 190, (b) => { const p = ell(0, 0, 84), [s0, s1, w0, w1, sand, c] = WATER[n]; b.fill(ell(0, 0, 88), NAVY, { alpha: 0.35, blur: 6, dy: -5 }); b.fill(p, grad(0, 84, 0, 34, s0, s1)); b.within(p, () => { b.fill(box(0, -34, 180, 136), grad(0, 34, 0, -84, w0, w1)); if (n === 13) b.fill(ell(0, 52, 22), '#fff3c8'); b.fill(ell(0, -92, 120, 38), sand); GROWS[n](b, n === 5 || n === 10 ? 4 : 0, -62, n === 6 || n === 2 ? 0.42 : 0.55, c); b.line(seg(-90, 34, 90, 34), 4, '#ffffff', { alpha: 0.8 }); }); const o = ell(0, 0, 84)[0]; b.line([...o, o[0]], 7, WHITE); b.line(bow(-66, 18, -52, 44, -26, 62), 9, '#ffffff', { alpha: 0.8 }); });
add('spot-shut', 190, 190, (b) => { bubble(b, 78, '#bfe6f5'); b.line(bow(-14, 4, -14, 26, 0, 36, 14, 26, 14, 4), 8, WHITE); b.fill(box(0, -12, 46, 38, 9), WHITE); b.fill(ell(0, -10, 6), '#4a7fa8'); });
add('bg-map', 740, 1420, (b) => { b.fill(box(0, 0, 760, 1440), grad(0, 700, 0, -700, '#8fe6ff', '#3fbfe4', '#2178b8', '#123f82')); for (const [x, w, l] of [[-260, 90, 1300], [-20, 130, 1400], [220, 80, 1240]]) b.fill(flat(x, 720, x + w, 720, x + w * 2 - 200, 720 - l, x - 260, 720 - l), grad(0, 720, 0, 720 - l, '#ffffffff', '#ffffff00'), { alpha: 0.15, blur: 10 }); for (let i = 0; i < 26; i++) bubble(b, 5 + (i * 7) % 16, '#ffffff', (i * 223) % 720 - 360, (i * 331) % 1380 - 690); }, 1);

const KINDS: Record<string, [string, string, string]> = { red: ['#ff9fb2', '#ff5f86', '#b52a58'], green: ['#8ff0bb', '#2fc48d', '#12795f'], lamp: ['#ffe58a', '#ffb93a', '#bd6d14'], dark: ['#7fb6e6', '#3f7fc4', '#1f4a86'], plain: ['#d0b6ff', '#9a7bea', '#5a3fae'], off: ['#b4cbd8', '#8fa9ba', '#647f93'] };
const made = new Set<string>();
export class Art {
  private tool;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string {
    if (FILES.includes(name) || made.has(name)) return name;
    const b = new Brush(w, h, k); draw(b);
    this.tool.write(name, b.pixels(), { width: w, height: h }); made.add(name);
    return name;
  }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  /** A plate of milk glass with a bright rim. */
  sheet(w: number, h: number, color = WHITE): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 24, h + 28, w * h > 160000 ? 1.3 : 2, (b) => { const r = Math.min(44, h / 2), p = box(0, 0, w, h, r); b.fill(p, '#0c2450', { alpha: 0.35, blur: 7, dy: -6 }); b.fill(p, color); b.within(p, () => { b.fill(box(0, h / 2 - 6, w, 12), '#ffffff', { alpha: 0.35, blur: 4 }); }); }); }
  /** A button like a boiled sweet. */
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 16, h + 24, 2, (b) => { const [a, c, d] = KINDS[kind], r = Math.min(46, h / 2), p = box(0, 4, w, h - 6, r); b.fill(p, '#0c2450', { alpha: 0.35, blur: 6, dy: -9 }); b.fill(p, d, { dy: -7 }); b.fill(p, grad(0, h / 2, 0, -h / 2, a, c)); b.within(p, () => { b.fill(box(0, h * 0.27, w - r * 0.7, h * 0.24, h * 0.12), '#ffffff', { alpha: 0.42 }); }); }); }
}
