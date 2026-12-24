// Every picture of the town, drawn from square pixels. One name, one function; a file of the same name in assets/img is taken instead.
// One place of the town is 24 pixels wide. Pictures are written the first time somebody asks for them.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { Face as Nine } from '../../../engine/api/skin';
import { FILES } from './files';
import { Px, luck, tone } from './pix';
import type { Item, Job, Kind, Who } from './town';

export const PAL = { ink: '#2b2138', cream: '#f8ebcd', road: '#f1dfb8', brick: '#d05a43', gold: '#efb23c', slate: '#5b7ea6', teal: '#3f9184', night: '#27305a', plum: '#8a5a94', white: '#fffaf0' };
export const CELL = 24;
const I = PAL.ink;

// ───────── Things, 11 by 11 ─────────
const THINGS: Record<Item, (p: Px) => void> = {
  B: (p) => { p.soft(0, 3, 11, 6, '#d98f3f', 2).box(2, 3, 7, 1, '#f0b765').box(2, 8, 7, 1, '#b06a2a'); for (const x of [2, 5, 8]) { p.dot(x, 6, '#fbe0a6'); p.dot(x, 5, '#fbe0a6'); p.dot(x + 1, 4, '#fbe0a6'); } },
  M: (p) => { p.box(4, 0, 3, 2, '#d05a43').box(4, 2, 3, 2, '#e9f3f5').soft(3, 4, 5, 7, '#ffffff', 1).box(6, 5, 1, 5, '#c5dbe6').box(3, 7, 5, 2, '#5b9ecb'); },
  E: (p) => { p.disc(5, 6, 3.6, '#fff6e2').box(4, 1, 3, 2, '#fff6e2').dot(4, 4, '#ffffff'); p.box(7, 6, 1, 3, '#e3cfa6').box(3, 9, 5, 1, '#e3cfa6'); },
  L: (p) => { p.box(0, 2, 11, 8, '#fdfaf0').box(0, 9, 11, 1, '#d8ccb0'); for (let i = 0; i < 5; i++) { p.dot(i, 2 + i, '#b9a98a'); p.dot(10 - i, 2 + i, '#b9a98a'); } p.box(4, 6, 3, 3, '#d05a43'); },
  P: (p) => { p.box(0, 1, 11, 9, '#c08a52').box(0, 9, 11, 1, '#8d5f34').box(0, 1, 11, 1, '#dcab74').box(4, 1, 3, 9, '#5b7ea6').box(0, 4, 11, 2, '#5b7ea6').box(4, 4, 3, 2, '#7fa3ca'); },
  T: (p) => { p.soft(0, 2, 11, 7, '#8a5a94', 1).box(1, 4, 9, 1, '#c79ad0').box(1, 6, 9, 1, '#c79ad0').box(0, 3, 2, 5, '#6a4274').box(9, 8, 2, 2, '#a878b2'); },
  F: (p) => { p.box(4, 6, 1, 5, '#3f7f4c').box(6, 6, 1, 5, '#3f7f4c').box(2, 7, 2, 1, '#5fa366').box(7, 8, 2, 1, '#5fa366'); for (const [x, y, c] of [[2, 3, '#ee6f8e'], [8, 3, '#efb23c'], [5, 1, '#fffaf0']] as const) { p.disc(x, y, 1.5, c); p.dot(x, y, c === '#efb23c' ? '#d05a43' : '#efb23c'); } },
  C: (p) => { p.soft(1, 5, 5, 5, '#38333f', 1).soft(5, 4, 5, 6, '#4a4452', 1).soft(3, 1, 5, 5, '#5a5364', 1).dot(4, 2, '#8d8699'); p.dot(6, 5, '#8d8699'); p.dot(2, 6, '#8d8699'); },
  W: (p) => { p.box(1, 4, 9, 6, '#a9784a').box(1, 9, 9, 1, '#7c5330').box(1, 6, 9, 1, '#6f7f8c').box(1, 3, 9, 2, '#6cbbe0').box(3, 3, 3, 1, '#d6f1fb'); p.dot(1, 2, '#6f7f8c'); p.dot(9, 2, '#6f7f8c'); p.box(3, 0, 5, 1, '#6f7f8c'); p.dot(2, 1, '#6f7f8c'); p.dot(8, 1, '#6f7f8c'); },
  K: (p) => { p.disc(5, 4, 3.6, '#f3c79c').box(2, 0, 7, 3, '#7a4a2c').box(1, 2, 2, 2, '#7a4a2c').soft(2, 8, 7, 3, '#efb23c', 1); p.dot(4, 5, I); p.dot(7, 5, I); p.box(5, 7, 2, 1, '#d05a43'); },
  O: (p) => { p.soft(1, 3, 9, 8, '#c8a23a', 2).box(3, 4, 2, 5, '#ecd27a').box(4, 0, 3, 3, '#8d6f22').box(4, 0, 3, 1, '#d05a43').dot(8, 6, '#8d6f22'); p.box(8, 5, 1, 4, '#9a7a28'); },
};
const thing = (i: Item): Px => { const p = new Px(13, 13), q = new Px(11, 11); THINGS[i](q); return p.lay(q, 1, 1).line(I); };

// ───────── Signs ─────────
const ARROWS = [['....a....', '...aaa...', '..aaaaa..', '.aaaaaaa.', '...aaa...', '...aaa...', '...aaa...', '...aaa...'], ['....a....', '....aa...', '..aaaaa..', 'aaaaaaaa.', 'aaaaaaaaa', 'aaaaaaaa.', '..aaaaa..', '....aa...', '....a....']];
const arrow = (dir: number, c: string): Px => { const p = new Px(9, 9), up = ARROWS[0]; for (let y = 0; y < 8; y++) for (let x = 0; x < 9; x++) if (up[y][x] === 'a') { const [a, b] = dir === 0 ? [x, y] : dir === 2 ? [x, 8 - y] : dir === 1 ? [8 - y, x] : [y, x]; p.dot(a, b, c); } return p; };
const whom = (w: Who): Px => { const p = new Px(11, 11);
  if (w === '*') { p.disc(5, 5, 4.4, '#f3c79c').box(2, 1, 7, 2, '#6b4630').box(1, 3, 1, 2, '#6b4630').box(9, 3, 1, 2, '#6b4630'); p.dot(3, 5, I); p.dot(7, 5, I); p.box(4, 7, 3, 1, '#c0492f'); }
  else if (w === '0') { for (const s of [0, 6]) { p.box(s + 0, 4, 5, 5, '#f3c79c').box(s + 1, 1, 1, 3, '#f3c79c').box(s + 3, 0, 1, 4, '#f3c79c').box(s + 1, 9, 3, 2, '#5b7ea6'); p.dot(s + 2, 6, '#d99c70'); } }
  else if (w === '%') { p.soft(0, 4, 4, 5, '#c0aacb', 1).box(0, 9, 3, 2, '#c0aacb'); p.soft(6, 0, 5, 6, '#5d3a68', 1).box(7, 7, 3, 2, '#5d3a68'); }
  else THINGS[w](p); return p; };
const BOARD: Record<string, [string, string]> = { '*': ['#fff4d8', PAL.brick], '0': ['#d9ebf7', '#2f64a0'], '%': ['#ecdcf2', '#7a4488'], x: ['#fbdf95', '#a4571c'] };
const sign = (w: Who, dir: number, held = false): Px => { const [b, a] = BOARD[w] ?? BOARD.x, p = new Px(26, 24); p.box(12, 16, 2, 7, '#8d5f34'); p.soft(1, 1, 24, 15, held ? '#b9b4c4' : b, 1).box(2, 14, 22, 1, tone(b, -0.16)); p.lay(whom(w), 2, 3).lay(arrow(dir, a), 15, 4); if (held) { p.dot(2, 2, I); p.dot(23, 2, I); p.dot(2, 14, I); p.dot(23, 14, I); } return p.line(I); };

// ───────── People: chin up, always sure of themselves ─────────
export interface Look { skin: string; hair: string; wear: string; hat?: string; style: number }
const LOOKS: Look[] = [
  { skin: '#f3c79c', hair: '#6b4630', wear: '#d05a43', style: 0 }, { skin: '#e8b083', hair: '#2f2a3a', wear: '#efb23c', style: 1 }, { skin: '#c98a5e', hair: '#1f1b28', wear: '#3f9184', style: 2 }, { skin: '#f6d3b0', hair: '#c9762c', wear: '#5b7ea6', style: 3 }, { skin: '#f3c79c', hair: '#d9d3de', wear: '#8a5a94', style: 0 },
  { skin: '#a56b45', hair: '#241d22', wear: '#e88a3c', style: 3 }, { skin: '#f6d3b0', hair: '#efb23c', wear: '#3f9184', style: 1 }, { skin: '#e8b083', hair: '#4a3040', wear: '#ee6f8e', style: 2 }, { skin: '#f3c79c', hair: '#6b4630', wear: '#4f8f4f', hat: '#efb23c', style: 0 }, { skin: '#c98a5e', hair: '#2f2a3a', wear: '#fffaf0', style: 1 },
  { skin: '#f6d3b0', hair: '#d9d3de', wear: '#2f64a0', hat: '#2f64a0', style: 3 }, { skin: '#e8b083', hair: '#8a3a2a', wear: '#8a5a94', style: 2 }, { skin: '#a56b45', hair: '#1f1b28', wear: '#d05a43', style: 1 }, { skin: '#f3c79c', hair: '#4a3040', wear: '#e8c98a', hat: '#d05a43', style: 0 }, { skin: '#f6d3b0', hair: '#1f1b28', wear: '#6cbbe0', style: 2 },
  { skin: '#c98a5e', hair: '#6b4630', wear: '#c0d06a', style: 3 }, { skin: '#f3c79c', hair: '#c9762c', wear: '#38333f', style: 2 }, { skin: '#e8b083', hair: '#d9d3de', wear: '#d05a43', hat: '#fffaf0', style: 1 }, { skin: '#f6d3b0', hair: '#6b4630', wear: '#efb23c', style: 2 }, { skin: '#a56b45', hair: '#241d22', wear: '#5b7ea6', hat: '#3f9184', style: 3 },
];
/** dir 0 back, 1 side (to the right), 2 front; step 0 or 1; nod lowers the head; full lifts both hands to the head. */
function person(l: Look, dir: number, step: number, full: boolean, nod: boolean, tall = false): Px {
  const p = new Px(22, 27), dark = tone(l.wear, -0.25), y = nod ? 1 : 0, shoe = '#4a3540', arm = tone(l.wear, -0.1);
  // Legs and coat.
  if (dir === 1) { p.box(step ? 7 : 9, 21, 3, 4, '#5a4a62').box(step ? 12 : 10, 21, 3, step ? 3 : 4, '#5a4a62').box(step ? 7 : 9, 24, 4, 1, shoe).box(step ? 12 : 10, step ? 23 : 24, 4, 1, shoe); } else { p.box(7, 21, 3, step ? 4 : 3, '#5a4a62').box(12, 21, 3, step ? 3 : 4, '#5a4a62').box(7, step ? 24 : 23, 3, 1, shoe).box(12, step ? 23 : 24, 3, 1, shoe); }
  p.soft(6, 15, 10, 7, l.wear, 1).box(6, 20, 10, 2, dark); if (dir === 2) { p.dot(11, 17, tone(l.wear, 0.5)); p.dot(11, 19, tone(l.wear, 0.5)); }
  // Arms: thrown high when the hands are empty.
  if (full) { p.box(3, 7, 2, 10, arm).box(17, 7, 2, 10, arm).box(3, 5, 2, 2, l.skin).box(17, 5, 2, 2, l.skin); }
  else if (dir === 1) { const f = step ? 1 : -1; p.box(10 + f * 4, 14, 3, 3, arm).box(10 + f * 6, 12, 2, 3, l.skin); }
  else { const a = step ? 0 : 4; p.box(4, 15 - (step ? 3 : 0), 2, 5, arm).box(16, 15 - (step ? 0 : 3), 2, 5, arm).box(4, 11 + a * 2 + (step ? 0 : 1), 2, 2, l.skin).box(16, step ? 20 : 11, 2, 2, l.skin); }
  // The head.
  p.soft(4, 4 + y, 14, 12, l.skin, 2); const h = l.hair;
  if (dir === 0) { p.soft(4, 3 + y, 14, 11, h, 2).box(6, 5 + y, 5, 1, tone(h, 0.25)); if (l.style === 2) p.disc(11, 3 + y, 2.2, h); if (l.style === 1) p.box(4, 12 + y, 14, 3, h); }
  else { p.soft(4, 3 + y, 14, l.style === 3 ? 4 : 5, h, 2).box(6, 4 + y, 5, 1, tone(h, 0.25)); if (l.style === 1) p.box(4, 6 + y, 2, 8, h).box(16, 6 + y, 2, 8, h); if (l.style === 2) p.disc(dir === 1 ? 5 : 11, 2 + y, 2.2, h); if (l.style === 0) p.box(4, 6 + y, 1, 3, h).box(17, 6 + y, 1, 3, h);
    // Chin up: eyes high, a small proud mouth.
    if (dir === 1) { p.box(11, 8 + y, 1, 2, I).box(15, 8 + y, 1, 2, I).box(18, 9 + y, 1, 2, tone(l.skin, -0.12)).box(13, 12 + y, 3, 1, '#a8452f').dot(10, 11 + y, '#ee9a7c'); if (l.style < 3) p.box(4, 7 + y, 3, 4, h); } else { p.box(7, 8 + y, 1, 2, I).box(14, 8 + y, 1, 2, I).box(10, 12 + y, 3, 1, '#a8452f').dot(6, 11 + y, '#ee9a7c'); p.dot(15, 11 + y, '#ee9a7c'); } }
  if (l.hat && !tall) p.box(3, 5 + y, 16, 1, tone(l.hat, -0.25)).soft(5, 1 + y, 12, 4, l.hat, 1); if (tall) p.box(3, 4 + y, 16, 2, '#1f1b28').box(6, 0, 10, 5 + y, '#38333f').box(6, 3 + y, 10, 1, PAL.gold);
  return p.line(I);
}
function goose(dir: number, step: number): Px { const p = new Px(22, 27), w = '#fffdf4', s = '#d8dbe6'; p.box(step ? 8 : 9, 22, 2, 3, '#e88a3c').box(step ? 13 : 12, 22, 2, 3, '#e88a3c'); if (dir === 1) { p.soft(3, 14, 14, 9, w, 3).box(5, 17, 8, 3, s).box(2, 14, 3, 3, w).box(13, 4, 4, 12, w).soft(12, 3, 6, 6, w, 1).box(18, 5, 4, 2, '#e88a3c'); p.dot(15, 5, I); } else { p.soft(5, 13, 12, 10, w, 3).box(5, 16, 2, 5, s).box(15, 16, 2, 5, s).box(9, 4, 4, 11, w).soft(8, 3, 6, 6, w, 1); if (dir === 2) { p.box(10, 6, 2, 3, '#e88a3c').dot(9, 5, I); p.dot(12, 5, I); } } return p.line(I); }

// ───────── Houses ─────────
export const ROOFS: Record<string, string[]> = { r0: ['#d05a43', '#efb23c', '#5b7ea6'], r1: ['#e88a72', '#f2d06b', '#8ec1b0'], r2: ['#8a5a94', '#3f9184', '#e88a3c'], r3: ['#38456f', '#a8452f', '#c9b48a'] };
export interface Taste { roof: string; tree: string; lamp: string }
const TREE: Record<string, [string, string, string]> = { t0: ['#4f9a6a', '#77bd86', '#2f6f50'], t1: ['#ee9ab0', '#fbc7d2', '#c46a86'], t2: ['#e08a34', '#f4b45a', '#a85a1e'] };
function tree(p: Px, x: number, y: number, t: string): void { const [a, b, c] = TREE[t] ?? TREE.t0; p.box(x + 4, y + 9, 2, 4, '#7c5330'); p.disc(x + 5, y + 5, 4.4, a); p.disc(x + 4, y + 4, 2, b); p.box(x + 2, y + 8, 7, 1, c); p.dot(x + 8, y + 7, c); }
function house(p: Px, x: number, y: number, n: number, seed: number, taste: Taste): void {
  const w = 24 * n, u = luck(seed, 3), roof = (ROOFS[taste.roof] ?? ROOFS.r0)[Math.floor(luck(seed, 1) * 3)], wall = luck(seed, 7) < 0.6 ? '#fbf3e0' : '#f0d9b8';
  p.box(x + 1, y + 21, w - 2, 3, '#c9ae7e');
  if (n === 1 && u < 0.16) { p.soft(x + 1, y + 2, 22, 20, '#86b98e', 2).box(x + 2, y + 20, 20, 1, '#5f9670'); tree(p, x + 2, y + 2, taste.tree); tree(p, x + 12, y + 6, taste.tree); p.box(x + 4, y + 17, 7, 2, '#a9784a'); return; }
  if (n === 1 && u < 0.24) { p.soft(x + 1, y + 2, 22, 20, '#cfd3d8', 3).soft(x + 3, y + 4, 18, 15, '#6cbbe0', 3).box(x + 6, y + 7, 5, 1, '#d6f1fb').disc(x + 12, y + 13, 3, '#e6e9ec').disc(x + 12, y + 12, 1.5, '#b9c0c8').box(x + 12, y + 7, 1, 5, '#ffffff').box(x + 10, y + 8, 1, 3, '#ffffff').box(x + 14, y + 8, 1, 3, '#ffffff').box(x + 11, y + 6, 3, 1, '#ffffff'); return; }
  // Walls, then the roof as one looks at it from the south and a little from above.
  p.box(x + 2, y + 11, w - 4, 11, wall).box(x + 2, y + 20, w - 4, 2, tone(wall, -0.2)); const d = Math.floor(w / 2) - 3 + (luck(seed, 9) < 0.5 ? -4 : 4); p.box(x + d, y + 14, 6, 8, '#6b4630').box(x + d + 1, y + 15, 4, 7, '#8d5f34').dot(x + d + 4, y + 18, PAL.gold);
  for (let i = 4; i < w - 7; i += 7) if (Math.abs(i + 2 - (d + 3)) > 5) p.box(x + i, y + 14, 5, 5, I).box(x + i + 1, y + 15, 3, 3, '#a7d3e6').dot(x + i + 1, y + 15, '#ffffff');
  if (u < 0.45) { // a shop with a striped awning
    p.box(x + 1, y + 1, w - 2, 9, tone(roof, -0.25)).box(x + 1, y + 1, w - 2, 1, tone(roof, 0.2)).box(x + 3, y + 3, w - 6, 5, tone(roof, -0.38)); for (let i = 0; i < w - 2; i++) p.box(x + 1 + i, y + 9, 1, 4, Math.floor(i / 3) % 2 ? '#fffaf0' : roof); p.box(x + 1, y + 13, w - 2, 1, tone(roof, -0.45));
  } else if (u < 0.75) { // tiles
    for (let j = 0; j < 12; j++) { const e = j < 3 ? 3 - j : 0; p.box(x + 1 + e, y + j, w - 2 - 2 * e, 1, j % 3 === 2 ? tone(roof, -0.22) : j === 0 ? tone(roof, 0.3) : roof); if (j % 3 === 1) for (let i = (j % 2) * 2 + 3; i < w - 3; i += 4) p.dot(x + i, y + j, tone(roof, -0.22)); } p.box(x + 1, y + 12, w - 2, 1, tone(roof, -0.45));
  } else { // a gable to the front
    for (let q = 0; q < n; q++) for (let j = 0; j < 13; j++) { const e = Math.max(0, 10 - j); p.box(x + q * 24 + 1 + e, y + j, 22 - 2 * e, 1, roof); if (j > 4) p.box(x + q * 24 + 4 + e, y + j, Math.max(0, 16 - 2 * e), 1, wall); if (j === 9) p.box(x + q * 24 + 10, y + j - 1, 4, 3, '#8fb9cf'); } p.box(x + 1, y + 13, 3, 1, tone(roof, -0.45)).box(x + w - 4, y + 13, 3, 1, tone(roof, -0.45));
  }
  if (luck(seed, 5) < 0.5) p.box(x + w - 8, y - 1, 4, 5, '#a8604a').box(x + w - 9, y - 1, 6, 1, '#7a4434');
}
/** The whole town as one picture with 6 pixels of edge all round. */
export function town(ctx: Ctx, name: string, j: Pick<Job, 'w' | 'h' | 'map'>, taste: Taste, unit: number): void {
  const E = 6, p = new Px(j.w * 24 + E * 2, j.h * 24 + E * 2), hard = (x: number, y: number): string => (x < 0 || y < 0 || x >= j.w || y >= j.h ? 'o' : j.map[y][x]); p.soft(0, 0, p.w, p.h, '#2f5a58', 3).soft(1, 1, p.w - 2, p.h - 3, '#5f9c86', 3);
  for (let i = 3; i < p.w - 3; i += 5) { p.dot(i, 2, '#83bb9c'); p.dot(i + 1, p.h - 4, '#83bb9c'); } for (let i = 3; i < p.h - 3; i += 5) { p.dot(2, i, '#83bb9c'); p.dot(p.w - 3, i, '#83bb9c'); }
  p.soft(E - 2, E - 2, j.w * 24 + 4, j.h * 24 + 4, '#c9ae7e', 2).box(E, E, j.w * 24, j.h * 24, PAL.road);
  for (let y = 0; y < j.h; y++) for (let x = 0; x < j.w; x++) { const c = hard(x, y), X = E + x * 24, Y = E + y * 24;
    if (c === '.' || c === '=') { for (let q = 0; q < 5; q++) { const a = Math.floor(luck(x, y, q) * 22), b = Math.floor(luck(y, x, q + 9) * 22); p.box(X + a, Y + b, 2, 1, luck(x, q, y) < 0.5 ? '#fbeed0' : '#ddc698'); } if ((x + y) % 2) p.box(X, Y, 24, 24, '#e6d0a2', 0.3); }
    if (c === '~' || c === '=') { p.box(X, Y, 24, 24, '#4f9fc4'); if (hard(x, y - 1) !== '~' && hard(x, y - 1) !== '=') p.box(X, Y, 24, 3, '#2f7ba0'); for (let q = 0; q < 3; q++) p.box(X + Math.floor(luck(x, y, q) * 17), Y + 5 + q * 7, 6, 1, '#a5dbee'); }
    if (c === '=') { const up = hard(x, y - 1) === '.' || hard(x, y + 1) === '.' || (hard(x - 1, y) !== '.' && hard(x + 1, y) !== '.'); for (let q = 0; q < 24; q += 4) if (up) p.box(X + 2, Y + q, 20, 3, '#b98654').box(X + 2, Y + q + 2, 20, 1, '#8d5f34'); else p.box(X + q, Y + 2, 3, 20, '#b98654').box(X + q + 2, Y + 2, 1, 20, '#8d5f34'); if (up) p.box(X + 1, Y, 1, 24, I).box(X + 22, Y, 1, 24, I); else p.box(X, Y + 1, 24, 1, I).box(X, Y + 22, 24, 1, I); } }
  for (let y = 0; y < j.h; y++) for (let x = 0; x < j.w; x++) if (hard(x, y) === '#' && hard(x - 1, y) !== '#') { let n = 1; while (hard(x + n, y) === '#') n++; const q = new Px(24 * n + 4, 28); house(q, 2, 2, n, y * 31 + x, taste); p.lay(q.line(I), E + x * 24 - 2, E + y * 24 - 3); }
  paint(ctx).write(name, p.done(4), { width: p.w * unit, height: p.h * unit });
}

// ───────── Marks on the road, icons ─────────
const mat = (c: string, dir: boolean): Px => { const p = new Px(24, 24); p.soft(1, 1, 22, 22, I, 2).soft(2, 2, 20, 20, c, 2).soft(4, 4, 16, 16, tone(c, dir ? 0.35 : -0.2), 1); return p; };
const ICONS: Record<string, string[]> = {
  pause: ['............', '..aaa..aaa..', '..aaa..aaa..', '..aaa..aaa..', '..aaa..aaa..', '..aaa..aaa..', '..aaa..aaa..', '..aaa..aaa..', '..aaa..aaa..', '..aaa..aaa..'], back: ['............', '.....a......', '....aa......', '...aaaaaaaa.', '..aaaaaaaaa.', '...aaaaaaaa.', '....aa......', '.....a......'],
  fast: ['............', '.a.....a....', '.aaa...aaa..', '.aaaaa.aaaa.', '.aaaaaaaaaaa', '.aaaaa.aaaa.', '.aaa...aaa..', '.a.....a....'], play: ['............', '...a........', '...aaa......', '...aaaaa....', '...aaaaaaa..', '...aaaaaaaa.', '...aaaaaaa..', '...aaaaa....', '...aaa......', '...a........'],
  stop: ['............', '............', '..aaaaaaaa..', '..aaaaaaaa..', '..aaaaaaaa..', '..aaaaaaaa..', '..aaaaaaaa..', '..aaaaaaaa..', '..aaaaaaaa..', '..aaaaaaaa..'], bin: ['....bbbb....', '.bbbbbbbbbb.', '..aaaaaaaa..', '..abaabaab..', '..abaabaab..', '..abaabaab..', '..abaabaab..', '..abaabaab..', '..aaaaaaaa..'],
  tick: ['............', '..........g.', '.........gg.', '........gg..', '.g.....gg...', '.gg...gg....', '..gg.gg.....', '...ggg......', '....g.......'], lock: ['....bbbb....', '...bb..bb...', '...b....b...', '...b....b...', '..yyyyyyyy..', '..yyyyyyyy..', '..yyyaayyy..', '..yyyaayyy..', '..yyyyyyyy..', '..yyyyyyyy..'],
  foot: ['..aa........', '.aaaa.......', '.aaaa...bb..', '.aaaa..bbbb.', '..aa...bbbb.', '.......bbbb.', '.aaa....bb..', '.aaa........', '.......bbb..', '.......bbb..'], dial: ['....yyyy....', '..yywwwwyy..', '.ywwwwawwwy.', '.ywwwwawwwy.', 'ywwwwwawwwwy', 'ywwwwwaaawwy', 'ywwwwwwwwwwy', '.ywwwwwwwwy.', '.ywwwwwwwwy.', '..yywwwwyy..', '....yyyy....'],
  ghost: ['....pppp....', '...pppppp...', '..pppppppp..', '..papppapp..', '..papppapp..', '..pppppppp..', '..pppppppp..', '..pppppppp..', '..pp.pp.pp..', '..p..p...p..'], ring: ['.....yy.....', '....yyyy....', '...yyyyyy...', '...yyyyyy...', '...yyyyyy...', '..yyyyyyyy..', '.yyyyyyyyyy.', '.oooooooooo.', '.....aa.....', '.....aa.....'],
  num: ['...a....aaa.', '..aa...a...a', '.a.a.......a', '...a......a.', '...a.....a..', '...a....a...', '...a...a....', '.aaaaa.aaaaa'], draft: ['.wwwwwwww...', '.waaaaaaw...', '.wwwwwwwwww.', '.waaawwwwww.', '.wwwwaaaaww.', '.waaawwwwww.', '.wwwwaaaaww.', '.wwwwwwwwww.', '...waaaaaaw.', '...wwwwwwww.'],
  coin: ['....yyyy....', '..yyyyyyyy..', '..yyoooyyy..', '.yyoyyyyoyy.', '.yyoyyyyoyy.', '.yyoyyyyoyy.', '.yyoyyyyoyy.', '..yyoooyyy..', '..yyyyyyyy..', '....yyyy....'], bubble: ['............', '...aaaaaa...', '..aa....aa..', '........aa..', '......aaa...', '.....aa.....', '.....aa.....', '............', '.....aa.....', '.....aa.....'],
  sun: ['.....y......', '..y..y..y...', '...yyyyy....', '..yyyyyyy...', 'yyyyyyyyyyy.', '..yyyyyyy...', '...yyyyy....', '..y..y..y...', '.....y......'], moon: ['....www.....', '...www......', '..www.......', '..www.......', '..wwww....w.', '...wwwwwww..', '....wwwww...'], star: ['.....y......', '.....y......', '....yyy.....', '.yyyyyyyyy..', '...yyyyy....', '...yyyyy....', '..yy...yy...', '..y.....y...'],
  cam: ['............', '...aaaa.....', '.aaaaaaaaaa.', '.aawwwwaaya.', '.aawbbwaaaa.', '.aawbbwaaaa.', '.aawwwwaaaa.', '.aaaaaaaaaa.'], wsign: ['............', '............', '.....rr.....', '.....rr.....', '..rrrrrrrr..', '..rrrrrrrr..', '.....rr.....', '.....rr.....'], plus: ['............', '....aaaa....', '....aaaa....', '.aaaaaaaaaa.', '.aaaaaaaaaa.', '.aaaaaaaaaa.', '....aaaa....', '....aaaa....'],
  'w-wall': ['aaaaaaaaaaaa', 'arrrarrrarra', 'aaaaaaaaaaaa', 'arrarrrarrra', 'aaaaaaaaaaaa', 'arrrarrrarra', 'aaaaaaaaaaaa'], 'w-folk': ['..ss....ss..', '.ssss..ssss.', '.ssss..ssss.', '..ss....ss..', '.bbbb..rrrr.', 'bbbbbbrrrrrr', 'bbbbbbrrrrrr'], 'w-sign': ['wwwwwwwwwwww', 'wwwwwrrwwwww', 'wwwwwwrrwwww', 'wrrrrrrrrwww', 'wwwwwwrrwwww', 'wwwwwrrwwwww', 'wwwwwwwwwwww', '.....oo.....', '.....oo.....'], 'w-shrug': ['....ssss....', '....ssss....', 's...ssss...s', 'ss..bbbb..ss', '.bbbbbbbbbb.', '....bbbb....', '....bbbb....'], 'w-hat': ['...aaaaaa...', '...aaaaaa...', '...yyyyyy...', '.aaaaaaaaaa.'],
};
const INK: Record<string, string> = { a: I, b: PAL.slate, g: '#3f9d5a', y: PAL.gold, o: '#a8692a', w: '#fffaf0', p: '#c9d3ee', r: PAL.brick, s: '#f3c79c' };
const icon = (n: string): Px => { const p = new Px(14, 14), r = ICONS[n], h = r.length; p.art(1, 1 + Math.floor((12 - h) / 2), r, INK); return ['coin', 'dial', 'ghost', 'ring', 'lock', 'draft', 'sun', 'star', 'moon', 'cam', 'tick'].includes(n) ? p.line(I) : p; };
const lamp = (on: boolean, c = PAL.gold): Px => { const p = new Px(10, 20); p.box(4, 8, 2, 11, '#4a3f55').box(2, 18, 6, 1, '#4a3f55').soft(1, 1, 8, 7, on ? c : '#7d7f92', 1).box(3, 3, 3, 3, on ? '#fffbe0' : '#a3a6b8').box(1, 0, 8, 1, I); return p.line(I); };
const mayor = (): Px => { const p = new Px(34, 36); p.soft(3, 22, 28, 14, '#38456f', 3).box(14, 22, 6, 14, '#fffaf0').box(15, 24, 4, 6, PAL.brick); p.box(6, 24, 22, 2, PAL.gold); p.soft(7, 7, 20, 17, '#f3c79c', 3).box(11, 13, 2, 3, I).box(20, 13, 2, 3, I).box(15, 15, 4, 3, '#dd9a74'); p.soft(9, 18, 16, 4, '#e6e2ea', 1).box(15, 21, 4, 1, '#a8452f'); p.box(5, 6, 24, 2, '#1f1b28').box(9, 0, 16, 7, '#38333f').box(9, 4, 16, 1, PAL.gold); return p.line(I); };

/** Everything by name: person i as p-<i>-<dir><step><full><nod>, sign as s-<who><dir>. */
function make(n: string): Px {
  if (n.startsWith('p-')) { const [, i, f] = n.split('-'); return person(LOOKS[Number(i) % 20], Number(f[0]), Number(f[1]), f[2] === '1', f[3] === '1'); }
  if (n.startsWith('hat-')) { const [, i, f] = n.split('-'); return person(LOOKS[Number(i) % 20], Number(f[0]), Number(f[1]), f[2] === '1', f[3] === '1', true); }
  if (n.startsWith('goose-')) return goose(Number(n[6]), Number(n[7])); if (n.startsWith('s-')) return sign(n[2] as Who, Number(n[3])); if (n.startsWith('fix-')) return sign(n[4] as Who, Number(n[5]), true); if (n.startsWith('who-')) return whom(n[4] as Who); if (n.startsWith('arrow-')) return arrow(Number(n[6]), I); if (n.startsWith('i-')) return thing(n[2] as Item);
  if (n === 'take') return mat('#efb23c', true); if (n === 'give') return mat('#d05a43', false); if (n === 'give-ok') return mat('#3f9d5a', false); if (n === 'lamp') return lamp(false); if (n.startsWith('lamp-')) return lamp(true, { l0: '#ffd23f', l1: '#8fe0ff', l2: '#ff9ab8' }[n.slice(5)] ?? PAL.gold); if (n === 'mayor') return mayor(); if (n === 'spot') { const p = new Px(24, 24); for (let i = 0; i < 24; i++) if (i % 6 < 4) for (const [x, y] of [[i, 0], [23, i], [23 - i, 23], [0, 23 - i], [i, 1], [22, i], [23 - i, 22], [1, 23 - i]]) p.dot(x, y, '#ffffff'); return p; }
  if (n === 'glow') { const p = new Px(40, 40); for (let y = 0; y < 40; y++) for (let x = 0; x < 40; x++) { const d = Math.hypot(x - 19.5, y - 19.5) / 20, a = d < 0.35 ? 0.6 : d < 0.55 ? 0.42 : d < 0.76 ? 0.26 : d < 0.97 ? 0.13 : 0; if (a) p.dot(x, y, '#ffe27a', a); } return p; }
  if (n.startsWith('roof-')) { const p = new Px(82, 28), taste = { roof: n.slice(5), tree: 't0', lamp: 'l0' }; for (let i = 0; i < 3; i++) { let q = 1; while (Math.floor(luck(q, 1) * 3) !== i || luck(q, 3) < 0.5) q++; const h = new Px(28, 28); house(h, 2, 2, 1, q, taste); p.lay(h.line(I), i * 27, 0); } return p; }
  if (n.startsWith('tree-')) { const p = new Px(42, 18); for (let i = 0; i < 3; i++) tree(p, 2 + i * 13, 2 + (i % 2), n.slice(5)); return p.line(I); }
  if (n === 'hand') { const p = new Px(16, 18); p.box(5, 1, 3, 10, '#fff4e0').soft(3, 8, 11, 8, '#fff4e0', 1).box(8, 6, 2, 4, '#fff4e0').box(11, 7, 2, 4, '#fff4e0').box(1, 9, 3, 3, '#fff4e0').box(4, 15, 9, 2, PAL.slate); return p.line(I); }
  if (n === 'tile-house') { const p = new Px(28, 28); house(p, 2, 2, 1, 6, { roof: 'r0', tree: 't0', lamp: 'l0' }); return p.line(I); } if (n === 'tile-pond') return new Px(24, 24).soft(1, 1, 22, 22, '#4f9fc4', 2).box(5, 7, 7, 1, '#a5dbee').box(11, 14, 7, 1, '#a5dbee').line(I); if (n === 'tile-bridge') { const p = new Px(24, 24).soft(1, 1, 22, 22, '#4f9fc4', 2); for (let q = 3; q < 21; q += 4) p.box(q, 4, 3, 16, '#b98654'); return p.box(1, 4, 22, 1, I).box(1, 19, 22, 1, I).line(I); } if (n === 'tile-tree') { const p = new Px(14, 16); tree(p, 1, 1, 't1'); return p.line(I); } if (n === 'tile-roof') { const p = new Px(28, 28); house(p, 2, 2, 1, 12, { roof: 'r1', tree: 't0', lamp: 'l0' }); return p.line(I); }
  if (n === 'tile-land') return new Px(24, 24).soft(1, 1, 22, 22, PAL.road, 1).box(3, 3, 6, 7, PAL.brick).box(15, 3, 6, 7, PAL.gold).box(3, 14, 6, 7, PAL.slate).box(15, 14, 6, 7, PAL.teal).line(I);
  if (n.endsWith('-w') && ICONS[n.slice(0, -2)]) return new Px(14, 14).art(1, 2, ICONS[n.slice(0, -2)], { a: PAL.white }).line(I); if (ICONS[n]) return icon(n); throw new Error('no picture ' + n);
}
const ready = new Set<string>();
/** The picture's name; it is drawn when it is asked for the first time. */
export function pic(ctx: Ctx, n: string): string { if (!ready.has(n) && !FILES.includes(n)) { const p = make(n); paint(ctx).write(n, p.done(p.w > 20 ? 5 : 6), { width: p.w * 4, height: p.h * 4 }); ready.add(n); } return n; }
/** Size of a picture in its own pixels. */
export const sizes = (n: string): { w: number; h: number } => { if (/^(p|hat)-|^goose-/.test(n)) return { w: 22, h: 27 }; if (/^(s|fix)-/.test(n)) return { w: 26, h: 24 }; const p = make(n); return { w: p.w, h: p.h }; };
export const looks = (kind: Kind | undefined, i: number, d: number, step: number, full: boolean, nod: boolean): string => { const f = d === 3 ? 1 : d; return kind === 'goose' ? `goose-${f}${step}` : `${kind === 'hat' ? 'hat' : 'p'}-${i % 20}-${f}${step}${full ? 1 : 0}${nod ? 1 : 0}`; };

// ───────── Plates ─────────
const PLATE: Record<string, [face: string, light: string, dark: string]> = { main: [PAL.brick, '#ee8a6c', '#9a3a2c'], side: ['#fff4d8', '#ffffff', '#d3b982'], paper: ['#fbf0d6', '#ffffff', '#d3b982'], slot: ['#f0dcae', '#fbeecb', '#c9ac74'], lit: ['#ffd76a', '#fff0b4', '#d09a2c'], grey: ['#b9b3c2', '#d3cfda', '#8f889c'], dark: ['#38406e', '#535d92', '#232a50'], green: ['#4f9d74', '#7cc49a', '#2f6f50'], night: ['#27305a', '#3c477c', '#1a2044'] };
export const nine = (kind: string): Nine | undefined => (FILES.includes('plate-' + kind) ? { image: 'plate-' + kind, inset: 48, scale: 0.5 } : undefined);
export function plate(ctx: Ctx, kind: string, w: number, h: number): string {
  const name = `plate-${kind}-${w}x${h}`; if (ready.has(name)) return name; const W = Math.max(6, Math.round(w / 4)), H = Math.max(6, Math.round(h / 4)), p = new Px(W, H);
  if (kind === 'focus') { p.soft(0, 0, W, H, I, 2).soft(1, 1, W - 2, H - 2, '#ffd23f', 1); for (let y = 3; y < H - 3; y++) for (let x = 3; x < W - 3; x++) p.d[(y * W + x) * 4 + 3] = 0; for (let i = 3; i < W - 3; i++) { p.dot(i, 3, I); p.dot(i, H - 4, I); } for (let i = 3; i < H - 3; i++) { p.dot(3, i, I); p.dot(W - 4, i, I); } for (let y = 4; y < H - 4; y++) for (let x = 4; x < W - 4; x++) p.d[(y * W + x) * 4 + 3] = 0; }
  else if (kind === 'board') { p.soft(0, 0, W, H, I, 1).soft(1, 1, W - 2, H - 2, '#a9784a', 1).box(2, 1, W - 4, 1, '#d0a06c').box(3, 3, W - 6, H - 6, '#24453f').box(4, 4, W - 8, H - 8, '#2f5a50'); for (let i = 0; i < (W * H) / 90; i++) p.box(5 + Math.floor(luck(i, W) * (W - 14)), 5 + Math.floor(luck(H, i) * (H - 10)), 4, 1, '#3a6a5e'); }
  else if (kind === 'wood') { p.soft(0, 0, W, H, I, 2).soft(1, 1, W - 2, H - 2, '#c08a52', 2); for (let y = 1; y < H - 1; y++) { if (y % 9 === 0) p.box(2, y, W - 4, 1, '#8d5f34'); for (let i = 0; i < W / 14; i++) if (luck(y, i) < 0.25) p.box(3 + Math.floor(luck(i, y, 3) * (W - 14)), y, 6, 1, luck(i, y, 5) < 0.5 ? '#d3a069' : '#a97443'); } p.box(3, 1, W - 6, 1, '#e3b580').box(3, H - 2, W - 6, 1, '#7c5330'); }
  else { const [f, l, d] = PLATE[kind] ?? PLATE.side; p.soft(0, 0, W, H, I, 2).soft(1, 1, W - 2, H - 2, f, 1).box(2, 1, W - 4, 1, l).box(1, 2, 1, H - 5, l).box(2, H - 3, W - 4, 2, d); }
  paint(ctx).write(name, p.done(4), { width: w, height: h }); ready.add(name); return name;
}
export const IMAGES: Record<string, string> = Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`]));
export const NAMES = [...ITEMS_().map((i) => 'i-' + i), ...Object.keys(ICONS), 'take', 'give', 'give-ok', 'lamp', 'lamp-l0', 'lamp-l1', 'lamp-l2', 'mayor', 'spot', 'hand', 'tile-house', 'tile-pond', 'tile-bridge', 'tile-tree', 'tile-roof', 'tile-land'];
function ITEMS_(): Item[] { return Object.keys(THINGS) as Item[]; }
/** For the contact sheet and the cover: pictures by name, `town-cover` is a street of thirteen by seven. */
export async function prepare(ctx: Ctx, names: string[]): Promise<void> { for (const n of names) if (n === 'town-cover') town(ctx, n, { w: 13, h: 7, map: ['##.###.##.###', '.............', '##.#######.##', '##.#######.##', '.............', '##.##.###.###', '##.##.###.###'] }, { roof: 'r0', tree: 't0', lamp: 'l0' }, 4); else pic(ctx, n); }
