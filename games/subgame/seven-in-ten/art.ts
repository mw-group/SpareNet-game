// Every picture of the game, by name. A finished picture named in FILES is used as it is; every other one is painted here by the program.
// To put a finished picture in: save it as assets/<name>.png and add `<name>: '<name>.png'` to FILES. Nothing else changes.
// The look: pixels at dusk. One square is four units everywhere; shades are woven from two colours. Plum shadows, orange light, straw and moss.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { dice, Pix } from './pix';

export const FILES: Record<string, string> = {};

// ───────── The colours of this game ─────────
export const NIGHT = '#1b1a35', PLUM = '#3b2a55', ROSE = '#8c4068', ORANGE = '#ea8a58', STRAW = '#f8cd78', MOSS = '#4a7a52', CREAM = '#fff3d6', RAIN = '#6fb1e0', WOOD = '#8a5236';
export const INK = '#2a1d3a';
export const W = 720, H = 1280, U = 4;

const edge = (c: string, w = 4): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: CREAM, color2: CREAM, radius: 0, edge: 8, edgeColor: '#b58a6a', gloss: 0, highlight: 0, border: edge(INK), text: { size: 30, color: INK } },
  buttons: {
    primary: { color: ORANGE, color2: ORANGE, edgeColor: '#9c4436', text: { color: INK } },
    dark: { color: '#54407a', color2: '#54407a', edgeColor: '#221a3c', text: { color: CREAM } },
    rain: { color: RAIN, color2: RAIN, edgeColor: '#33608f', text: { color: INK } },
  },
  panel: { color: CREAM, color2: CREAM, radius: 0, edge: 8, edgeColor: '#b58a6a', highlight: 0, border: edge(INK) },
  panels: {
    say: { color: CREAM, color2: CREAM, radius: 0, highlight: 0, border: edge(INK) },
    card: { color: '#4a386b', color2: '#4a386b', radius: 0, highlight: 0, border: edge(INK) },
    seen: { color: CREAM, color2: CREAM, radius: 0, highlight: 0, border: edge(ORANGE, 6) },
    base: { color: '#2c2348', color2: '#2c2348', radius: 0, highlight: 0, border: edge(INK) },
    notch: { color: '#a5673f', color2: '#a5673f', radius: 0, highlight: 0, border: edge('#5e3527') },
    veil: { color: '#141228f0', color2: '#141228f0', radius: 0, highlight: 0, edge: 0 },
    dim: { color: '#1b1a35e0', color2: '#1b1a35e0', radius: 0, highlight: 0, edge: 0 },
  },
  dialog: { title: { color: INK }, text: { color: PLUM } },
};

type Draw = (p: Pix) => void;
interface Pic { size: [number, number]; draw: Draw; up?: number }
const PICS: Record<string, Pic> = {};

// ───────── The village street ─────────

const SKY = [['#4a3568', '#8c4f7c', '#e08a6c', '#fbd48a'], ['#33406e', '#7a5a86', '#f0935c', '#ffd980'], ['#3a4464', '#64688a', '#9d93a4', '#d8c3ac'], ['#4c2f5c', '#a04a5c', '#ef8646', '#ffd070'], ['#2f3a66', '#6a6a9c', '#c39ab4', '#f7dcc4']];
const LAND = [['#6b9a55', '#4c7a4a', '#335a45'], ['#4f9150', '#357048', '#24533f'], ['#4d8a62', '#356c56', '#23504a'], ['#d9a03c', '#b0742f', '#7c4a30'], ['#eef0ee', '#c3cde0', '#8f9cc0']];
const LEAF = ['#f3a8b8', '#3f8a4a', '#3a7a5a', '#d8602f', '#e8eef4'];
function scene(p: Pix, season: number, h = 150): void {
  const s = SKY[season], l = LAND[season], r = dice(season + 3);
  p.sky(0, 0, 180, 92, s);
  // Long flat clouds.
  for (let i = 0; i < 6; i++) { const x = r() * 160 - 10, y = 30 + r() * 40, w = 18 + r() * 30; p.weave(x, y, w, 2, CREAM, 6).weave(x + 5, y - 1, w * 0.6, 1, CREAM, 5).weave(x + 4, y + 2, w * 0.8, 1, ROSE, 5); }
  // The mountain, and hills before it.
  p.poly([6, 92, 30, 66, 46, 50, 58, 34, 66, 30, 74, 35, 88, 52, 104, 66, 132, 92], '#5a4878').poly([66, 30, 74, 35, 88, 52, 104, 66, 132, 92, 84, 92, 78, 66, 70, 48], '#46386a');
  p.poly([58, 34, 66, 30, 74, 35, 78, 40, 72, 44, 68, 39, 63, 45, 60, 40, 54, 42], season === 4 ? '#ffffff' : '#8a78a8');
  for (let i = 0; i < 26; i++) p.weave(24 + r() * 90, 60 + r() * 26, 5, 1, '#7a689a', 8);
  p.poly([0, 82, 20, 74, 44, 78, 70, 84, 96, 78, 130, 82, 180, 74, 180, 100, 0, 100], l[2]);
  p.weave(0, 82, 180, 8, l[1], 5);
  for (let i = 0; i < 22; i++) { const x = r() * 180, y = 80 + r() * 6; p.oval(x, y, 2 + r() * 3, 3, i % 2 ? l[2] : l[1]); }
  // Fields and the street.
  p.rect(0, 92, 180, h - 92, l[1]).weave(0, 92, 180, 6, l[0], 8).rect(0, 98, 180, 14, l[0]);
  for (let i = 0; i < 90; i++) { const x = Math.floor(r() * 180), y = 97 + Math.floor(r() * 16); p.rect(x, y, 1, 2, l[1]); if (season === 3) p.dot(x, y - 1, STRAW); }
  p.rect(0, 112, 180, 26, '#c79468').weave(0, 112, 180, 3, '#e0b485', 8).weave(0, 130, 180, 8, '#9a6a52', 6);
  for (let i = 0; i < 40; i++) p.rect(r() * 180, 115 + r() * 20, 2, 1, i % 2 ? '#9a6a52' : '#e0b485');
  p.rect(0, 138, 180, h - 138, l[1]).weave(0, 138, 180, 3, l[0], 8);
  if (season === 4) p.weave(0, 112, 180, 26, '#ffffff', 5);
  // The pond in front, on the left.
  p.oval(24, 143, 24, 6, '#33517e').oval(24, 143, 21, 4, '#4f7fae'); p.rect(12, 141, 10, 1, '#a8d4ec').rect(26, 145, 12, 1, '#a8d4ec');
  // A tree by the well.
  p.rect(5, 66, 5, 48, '#5a3a3a').rect(5, 66, 2, 48, '#7a5040');
  for (const [x, y, q] of [[8, 58, 12], [0, 66, 9], [17, 65, 9], [9, 49, 8]]) { p.oval(x, y, q, q * 0.8, LEAF[season]); p.weave(x - q, y, q * 2, q * 0.8, season === 4 ? '#a9b6d2' : '#00000030', 8); }
  // The well.
  p.rect(26, 88, 2, 22, '#5a3a3a').rect(46, 88, 2, 22, '#5a3a3a').poly([22, 89, 37, 80, 52, 89], '#7c4a3a').rect(22, 88, 30, 2, '#4a2c34');
  p.rect(27, 102, 20, 12, '#8a86a0').weave(27, 102, 20, 12, '#6a6486', 7).rect(26, 101, 22, 2, '#b4b0c4');
}
/** Roofs: colour of the lit part, of the shade, and how the rows run. */
const ROOFS: [string, string, number][] = [['#5a6286', '#40466c', 0], ['#9fb4c4', '#7088a0', 1], ['#d0a45c', '#a0743f', 2], ['#8a5a44', '#643c36', 3], ['#a0b060', '#74863f', 1], ['#a4dce0', '#6cb0bc', 3], ['#e09058', '#b0603c', 1], ['#6b4038', '#4a2a30', 2], ['#e0607a', '#b03c5c', 4], ['#f4e4d0', '#d0b0a8', 0], ['#4a6a70', '#34504c', 3]];
function roofOf(p: Pix, i: number, x0: number, y0: number, x1: number, y1: number): void {
  const [a, b, k] = ROOFS[i];
  for (let y = y0; y < y1; y++) {
    const t = (y - y0) / (y1 - y0), l = Math.round(x0 + (1 - t) * 22);
    for (let x = l; x < x1; x++) {
      const row = Math.floor((y - y0) / 4), dark = k === 0 ? (y - y0) % 4 === 3 || (x + row * 3) % 6 === 0 : k === 1 ? x % 5 === 0 : k === 2 ? ((x * 7 + y * 13) % 11) < 4 : k === 3 ? (y - y0) % 4 === 3 || (x + row * 4) % 8 === 0 : Math.floor((x - l) / 6) % 2 === 0;
      p.dot(x, y, dark ? b : a);
    }
    p.dot(l, y, INK);
  }
  p.rect(x0 - 1, y1, x1 - x0 + 1, 2, INK).rect(x0, y1 - 2, x1 - x0, 1, CREAM);
}
ROOFS.forEach((_r, i) => { PICS['house' + i] = { size: [72, 92], draw: (p) => {
  // The house of the weather watcher: wall, sliding door with light, porch, eaves.
  p.rect(16, 28, 56, 48, '#d8b48c').weave(16, 28, 56, 48, '#c49a78', 4).rect(16, 28, 56, 5, '#7a5a5c').rect(16, 28, 2, 48, WOOD).rect(44, 28, 2, 48, WOOD);
  p.rect(48, 38, 22, 36, STRAW).rect(48, 38, 22, 36, STRAW); for (let x = 48; x <= 70; x += 7) p.rect(x, 38, 1, 36, WOOD); for (let y = 38; y <= 74; y += 9) p.rect(48, y, 22, 1, WOOD);
  p.weave(49, 39, 20, 34, '#fff3d6', 5);
  p.rect(22, 42, 16, 14, INK).rect(23, 43, 14, 12, STRAW).rect(29, 43, 1, 12, WOOD).rect(23, 48, 14, 1, WOOD);
  p.rect(10, 74, 62, 4, '#b87850').rect(10, 74, 62, 1, '#e0a878').rect(10, 78, 62, 2, INK).rect(14, 80, 3, 8, '#5a3a3a').rect(40, 80, 3, 8, '#5a3a3a').rect(66, 80, 3, 8, '#5a3a3a').weave(12, 80, 60, 8, INK, 9);
  roofOf(p, i, 1, 2, 72, 27);
} }; });

// ───────── Twelve omens, seen and not seen: each 24 x 24 ─────────

const bird = (p: Pix, x: number, y: number, c = '#2f2c56'): void => { p.map(x, y, ['a.........a', 'aa.......aa', '.aaa...aaa.', '..aaaaaaa..', '....arba...', '....bbb....', '....a.a....', '...a...a...'], { a: c, r: '#d8503c', b: CREAM }); };
const OMEN: ((p: Pix, seen: boolean) => void)[] = [
  (p, s) => { if (s) { bird(p, 0, 9); bird(p, 12, 2); bird(p, 11, 15); } else { for (const [x, y] of [[4, 3], [13, 6], [9, 1]]) p.map(x, y, ['a...a', '.a.a.', '..a..'], { a: '#5a4f7c' }); } },
  (p, s) => { if (s) { p.weave(0, 4, 24, 18, '#e0503c', 7).oval(12, 13, 8, 8, '#e8402c').weave(4, 5, 16, 8, '#ff8a50', 8); for (const [x, y, w] of [[0, 8, 11], [12, 12, 12], [2, 17, 14]]) p.rect(x, y, w, 1, '#ffb070'); } else { p.oval(12, 13, 7, 7, '#e8dcc8'); for (const [x, y, w] of [[1, 9, 15], [6, 13, 18], [0, 17, 19]]) p.rect(x, y, w, 2, '#a89cae'); } },
  (p, s) => { for (let y = 0; y < 21; y++) { const c = s ? '#6f5a3c' : '#e4c890', d = s ? '#4a3c30' : '#b48e58'; p.rect(9, y, 5, 1, c); p.dot(9 + (y + 1) % 5, y, d); p.dot(9 + y % 5, y, d); } p.rect(7, 17, 9, 5, s ? '#5a4636' : '#c49a60').rect(7, 21, 9, 2, s ? '#3a2c2c' : '#94683c'); if (s) for (const [x, y] of [[4, 6], [17, 3], [18, 13], [3, 16]]) p.map(x, y, ['.a.', 'aaa', 'aba', '.a.'], { a: RAIN, b: CREAM }); },
  (p, s) => { p.poly([1, 23, 8, 12, 12, 7, 16, 12, 23, 23], '#5a4878').poly([12, 7, 16, 12, 23, 23, 14, 23], '#46386a'); if (s) p.oval(11, 9, 9, 3, '#f0e8f0').oval(7, 7, 4, 3, '#ffffff').oval(14, 6, 5, 3, '#ffffff').rect(3, 11, 17, 1, '#b8a8c8'); else p.poly([9, 11, 12, 7, 15, 11, 13, 12, 12, 11, 10, 13], '#a898c0'); },
  (p, s) => { p.oval(4, 19, 4, 3, '#9a6a52').rect(3, 17, 3, 2, INK); if (s) for (let i = 0; i < 4; i++) { const x = 6 + i * 5, y = 16 - i * 4; p.rect(x, y, 2, 2, INK).rect(x + 2, y - 1, 2, 2, INK).rect(x - 1, y + 2, 1, 1, INK).rect(x + 2, y + 1, 1, 1, INK).rect(x, y - 3, 3, 3, CREAM); } },
  (p, s) => { p.oval(12, 19, 11, 3, '#3a8a5a').oval(12, 14, 7, 5, '#6cbf50').rect(6, 8, 4, 4, '#6cbf50').rect(14, 8, 4, 4, '#6cbf50'); if (s) { p.rect(7, 9, 2, 2, INK).rect(15, 9, 2, 2, INK).oval(12, 17, 5, 4, '#f4f0b0').rect(9, 13, 7, 1, INK).rect(0, 6, 2, 4, CREAM).rect(22, 6, 2, 4, CREAM).rect(2, 3, 2, 2, CREAM).rect(20, 3, 2, 2, CREAM); } else p.rect(6, 10, 4, 1, INK).rect(14, 10, 4, 1, INK).rect(10, 14, 4, 1, INK); },
  (p, s) => { const star = (x: number, y: number, k: number): void => { p.rect(x - k, y, 2 * k + 1, 1, '#fff6c0').rect(x, y - k, 1, 2 * k + 1, '#fff6c0').dot(x, y, '#ffffff'); }; if (s) { star(6, 6, 3); star(17, 4, 2); star(13, 13, 4); star(3, 17, 2); star(21, 17, 2); star(10, 21, 1); star(20, 10, 1); star(1, 10, 1); } else { star(12, 9, 1); p.rect(2, 14, 20, 2, '#7a7096').rect(5, 12, 12, 2, '#8f86a8'); } },
  (p, s) => { const c = { a: '#f0f0ea', b: '#e59a4c', k: INK, r: '#e07a7a', s: '#c8bcb8' }; if (s) p.map(4, 3, ['..a.....a.......', '..aa...ba..aa...', '..aaaabba.aaa...', '..akaakba.aaa...', '..aaraaaaaaa....', '..akkkaaaaa.....', '...aaaaaa.......', '..aaaaaabb......', '..aaaaabbbb.....', '..aaaaabbbbb....', '..aaaaaaabbb..b.', '..aaaaaaaaaa..b.', '..aa.aaaaaaa.bb.', '..aa.aa.aaaabb..', '..ss.ss..sss....'], c); else p.map(2, 11, ['.....bbbbbb.....', '...bbbbbaaaaa...', '..bbbbaaaaaaaa..', '.a.aabaaaaaaaaa.', '.aaaaaaaaaaaaaa.', 'akkakkaaaaaaaabb', '.aarraaaaaabbbb.', '..sssssssssss...'], c); },
  (p, s) => { p.oval(12, 15, 9, 8, '#c8d8e0').weave(12, 8, 9, 15, '#8fa8bc', 8).rect(6, 5, 13, 3, '#8fa8bc').rect(5, 4, 15, 2, INK).rect(9, 13, 7, 6, CREAM); if (s) { for (const [x, y] of [[8, 1], [12, 0], [16, 1]]) p.rect(x - 1, y, 4, 4, '#ffffff'); p.rect(10, 14, 2, 2, '#ffffff').rect(3, 11, 2, 2, RAIN).rect(20, 14, 2, 2, RAIN); } p.rect(10, 15, 5, 1, INK).rect(11, 17, 3, 1, INK); },
  (p, s) => { p.rect(3, 0, 2, 24, '#7a5040').rect(2, 0, 4, 1, STRAW); if (s) { p.poly([5, 2, 12, 4, 18, 2, 23, 4, 23, 11, 18, 9, 12, 12, 5, 10], '#e0503c').rect(8, 5, 12, 2, CREAM); for (const y of [15, 19]) p.map(8, y, ['.aaa....aaa', 'a...a..a...', '.....aa....'], { a: CREAM }); } else { p.poly([5, 2, 10, 3, 9, 15, 5, 14], '#b84c44').rect(6, 5, 2, 8, '#e4b8a0'); } },
  (p, s) => { const c = s ? '#fff6e6' : '#a89cb4'; if (s) { for (const [x, y] of [[0, 0], [12, 0], [23, 0], [23, 12], [23, 23], [12, 23], [0, 23], [0, 12]]) p.line(12, 11, x, y, c); p.ring(12, 11, 5, c).ring(12, 11, 9, c); p.oval(15, 14, 3, 3, INK).rect(11, 11, 2, 2, INK).rect(11, 15, 2, 1, INK).rect(18, 12, 2, 1, INK).rect(18, 16, 2, 1, INK).dot(14, 13, '#e0503c').dot(16, 13, '#e0503c'); } else { p.line(0, 0, 9, 9, c).line(23, 0, 14, 7, c).line(12, 0, 12, 6, c).line(3, 3, 12, 3, c).line(6, 6, 6, 12, c).line(18, 4, 19, 11, c); } },
  (p, s) => { if (s) { p.ring(12, 12, 11, '#fff3d0').ring(12, 12, 9, '#c8a8c0'); } p.oval(12, 12, 6, 6, '#fff0b8').oval(10, 11, 2, 2, '#f0d890').rect(14, 14, 2, 2, '#f0d890'); },
];
OMEN.forEach((f, i) => {
  PICS['om' + i] = { size: [24, 24], draw: (p) => f(p, true) };
  PICS['un' + i] = { size: [24, 24], draw: (p) => f(p, false) };
});
/** Where an omen is looked for in the street: middle, in squares from the upper left corner of the scene. */
export const SPOT: [number, number][] = [[117, 33], [147, 33], [37, 99], [66, 34], [62, 128], [24, 134], [22, 36], [138, 103], [168, 103], [68, 88], [120, 82], [89, 30]];
/** A corner frame round what is watched. */
for (const [n, c] of [['mark', '#ffe27a'], ['markNo', '#c9bfe0']]) PICS[n] = { size: [30, 30], draw: (p) => { for (const [x, y, a, b] of [[0, 0, 1, 1], [29, 0, -1, 1], [0, 29, 1, -1], [29, 29, -1, -1]]) for (let i = 0; i < 8; i++) for (let k = 0; k < 2; k++) p.dot(x + a * i, y + b * k, c).dot(x + a * k, y + b * i, c); } };

for (let i = 0; i < 5; i++) PICS['scene' + i] = { size: [180, 150], draw: (p) => scene(p, i) };

// ───────── People: 24 x 32 ─────────

interface Look { skin?: string; hair: string; top: string; low: string; extra: (p: Pix, glad: boolean) => void }
const SKINC = '#f4c49c';
function person(p: Pix, k: Look, glad: boolean): void {
  p.rect(9, 27, 3, 4, '#5a3a3a').rect(13, 27, 3, 4, '#5a3a3a');
  p.poly([6, 27, 8, 15, 16, 15, 19, 27], k.low).rect(7, 14, 11, 8, k.top).rect(5, 15, 3, 7, k.top).rect(17, 15, 3, 7, k.top).rect(5, 21, 3, 2, SKINC).rect(17, 21, 3, 2, SKINC);
  p.rect(7, 4, 11, 10, k.skin ?? SKINC).rect(6, 7, 1, 4, k.skin ?? SKINC).rect(18, 7, 1, 4, k.skin ?? SKINC);
  p.rect(7, 2, 11, 3, k.hair).rect(6, 3, 2, 5, k.hair).rect(17, 3, 2, 5, k.hair);
  if (glad) p.rect(9, 8, 2, 1, INK).rect(14, 8, 2, 1, INK).rect(11, 11, 3, 1, '#a03c3c').rect(11, 12, 3, 1, '#a03c3c'); else p.rect(9, 7, 1, 2, INK).rect(15, 7, 1, 2, INK).rect(11, 11, 3, 1, '#a0604c');
  p.rect(8, 10, 1, 1, '#ea9a80').rect(16, 10, 1, 1, '#ea9a80');
  k.extra(p, glad);
}
const FOLK: Look[] = [
  { hair: '#d8d4e0', top: '#6a5aa0', low: '#4a3c78', extra: (p) => { p.oval(12, 1, 3, 2, '#d8d4e0').rect(8, 16, 9, 10, CREAM).weave(8, 16, 9, 10, '#d8c8b8', 4); } }, // the woman with the cloth
  { hair: '#3a2438', top: '#e8607a', low: '#c03c5c', extra: (p) => { p.rect(5, 4, 2, 11, '#3a2438').rect(18, 4, 2, 11, '#3a2438').rect(15, 1, 4, 3, '#fff0f0').dot(16, 2, STRAW).rect(7, 20, 11, 2, STRAW); } }, // the bride
  { hair: '#4a3030', top: '#4f8a5a', low: '#3a5a70', extra: (p) => { p.poly([2, 5, 12, -3, 23, 5], '#e4c070').rect(2, 5, 21, 1, '#a87c3c').line(21, 14, 21, 26, '#7a5040').rect(18, 11, 4, 2, '#c8d0d8'); } }, // the harvest
  { hair: '#2f2438', top: '#f0b040', low: '#5a6a9a', extra: (p) => { p.rect(9, 0, 7, 2, '#2f2438').rect(12, 13, 1, 5, '#8a5236').rect(20, 14, 1, 12, '#8a5236'); } }, // the cowherd
  { hair: '#5a4a50', top: '#3f6a94', low: '#2c4668', extra: (p) => { p.rect(6, 1, 13, 3, '#e8e4dc').rect(6, 3, 13, 1, '#3f6a94').rect(9, 12, 7, 2, '#5a4a50').rect(21, 6, 1, 22, '#a87c50'); } }, // the ferry
  { hair: '#20203a', top: '#e8e8f0', low: '#34345a', extra: (p) => { p.rect(8, 7, 3, 3, INK).rect(14, 7, 3, 3, INK).rect(9, 8, 1, 1, CREAM).rect(15, 8, 1, 1, CREAM).rect(11, 8, 3, 1, INK).rect(12, 15, 1, 6, '#c03c4c').rect(4, 17, 3, 6, '#a0503c'); } }, // the student
  { hair: '#7a4a34', top: '#c06a3c', low: '#4a4a5a', extra: (p) => { p.rect(6, 2, 13, 2, '#e0503c').rect(18, 3, 3, 1, '#e0503c').rect(20, 14, 2, 9, '#8a5236').rect(18, 12, 6, 3, '#9aa6b4'); } }, // the roofer
  { hair: '#8a8a94', top: '#5f7a4a', low: '#6a5038', extra: (p, g) => { p.rect(8, 11, 9, 4, '#8a8a94').rect(11, 11, 3, 1, g ? '#a03c3c' : INK).rect(8, 6, 3, 1, '#6a6a74').rect(14, 6, 3, 1, '#6a6a74').rect(8, 17, 9, 8, '#a87c50'); } }, // the carpenter
  { hair: '#f0f0f4', top: '#4a4a7a', low: '#34345e', extra: (p, g) => { p.rect(7, 2, 11, 2, SKINC).rect(8, 11, 9, 8, '#f0f0f4').rect(10, 19, 5, 3, '#f0f0f4').rect(11, 12, 3, 1, g ? '#a03c3c' : INK).rect(8, 5, 3, 1, '#f0f0f4').rect(14, 5, 3, 1, '#f0f0f4').rect(21, 5, 1, 24, '#a87c50'); } }, // the old weather watcher
];
FOLK.forEach((k, i) => { for (const g of [0, 1]) PICS[(g ? 'glad' : 'who') + i] = { size: [26, 34], draw: (p) => { p.at(1, 2, () => person(p, k, !!g)); p.edge(INK); } }; });
export const OLD = 8;

// ───────── The cloth of the week, and what people do ─────────

const CLOTHS = ['#f0f0e8', '#5f88c0', '#e8b84c', '#e87088', '#7fb070', '#a884c8', '#e0905c', '#70b0b8', '#c0504c', '#ffffff'];
CLOTHS.forEach((c, i) => { PICS['cloth' + i] = { size: [44, 26], draw: (p) => { const w = 14 + Math.min(i, 7) * 3; p.rect(0, 2, 44, 1, '#e8dcc8').rect(2, 3, w, 19, c).weave(2 + w - 4, 3, 4, 19, '#00000040', 8).rect(2, 21, w, 1, '#00000050'); if (i % 3 === 1) for (let x = 5; x < w; x += 5) for (let y = 6; y < 20; y += 5) p.rect(x, y, 2, 2, CREAM); if (i % 3 === 2) for (let y = 6; y < 20; y += 5) p.rect(2, y, w, 1, CREAM); p.rect(4, 0, 2, 4, ORANGE).rect(w - 1, 0, 2, 4, ORANGE); } }; });
PICS.line = { size: [44, 26], draw: (p) => { p.rect(0, 2, 44, 1, '#e8dcc8').rect(10, 1, 2, 3, ORANGE).rect(30, 1, 2, 3, ORANGE); } };
PICS.umbrella = { size: [26, 16], draw: (p) => { p.oval(13, 11, 12, 10, '#e0503c').rect(0, 11, 26, 5, '#00000000'); for (let y = 11; y < 16; y++) for (let x = 0; x < 26; x++) { const i = (y * 26 + x) * 4; p.data[i + 3] = 0; } p.rect(1, 10, 24, 1, '#a02c34').rect(12, 0, 2, 11, '#f08a6a'); p.edge(INK); } };

// ───────── Small things ─────────

PICS.drop = { size: [8, 8], draw: (p) => { p.map(1, 0, ['...a..', '..aa..', '.aaaa.', 'aabaaa', 'aabaaa', 'aaaaaa', '.aaaa.'], { a: RAIN, b: '#d4f0ff' }); } };
PICS.dropHalf = { size: [8, 8], draw: (p) => { p.map(1, 0, ['...k..', '..ak..', '.aakk.', 'aabkkk', 'aabkkk', 'aaakkk', '.aakk.'], { a: RAIN, b: '#d4f0ff', k: '#00000048' }); } };
PICS.noDrop = { size: [8, 8], draw: (p) => { p.map(1, 0, ['...k..', '..kk..', '.kkkk.', 'kkkkkk', 'kkkkkk', 'kkkkkk', '.kkkk.'], { k: '#00000048' }); } };
const SUN = ['..aa..', '.aaaa.', 'aabbaa', 'aabbaa', '.aaaa.', '..aa..'];
PICS.sun = { size: [8, 8], draw: (p) => { p.map(1, 1, SUN, { a: '#ffb52e', b: '#fff0b0' }); } };
PICS.sunHalf = { size: [8, 8], draw: (p) => { p.map(1, 1, ['..ak..', '.aakk.', 'aabkkk', 'aabkkk', '.aakk.', '..ak..'], { a: '#ffb52e', b: '#fff0b0', k: '#00000048' }); } };
PICS.noSun = { size: [8, 8], draw: (p) => { p.map(1, 1, SUN.map((r) => r.replace(/[ab]/g, 'k')), { k: '#00000048' }); } };
const bean = (c: string, d: string): Draw => (p) => { p.oval(5, 5, 4, 3.4, c).rect(3, 3, 3, 1, CREAM).weave(5, 5, 4, 4, d, 8); p.edge(INK); };
PICS.beanRain = { size: [11, 11], draw: bean('#5f9fd8', '#33608f') };
PICS.beanDry = { size: [11, 11], draw: bean('#f0b040', '#b06a28') };
PICS.bean = { size: [11, 11], draw: bean('#d86a4a', '#98342f') };
PICS.noBean = { size: [11, 11], draw: (p) => { p.oval(5, 5, 4, 3.4, '#00000050'); } };
PICS.bowl = { size: [24, 20], draw: (p) => { p.oval(12, 8, 11, 9, '#8c4068').rect(0, 0, 24, 7, '#00000000'); for (let y = 0; y < 7; y++) for (let x = 0; x < 24; x++) p.data[(y * 24 + x) * 4 + 3] = 0; for (const [x, y, c] of [[5, 5, '#5f9fd8'], [10, 4, '#f0b040'], [15, 5, '#5f9fd8'], [19, 6, '#f0b040'], [12, 6, '#f0b040'], [8, 6, '#5f9fd8']] as [number, number, string][]) p.oval(x, y, 2.4, 2, c); p.rect(1, 7, 22, 2, '#b85c84').rect(8, 17, 8, 2, '#5a2848'); p.edge(INK); } };
/** The two boards: the player's and the old man's. */
for (const [n, a, b] of [['board', '#f0c07c', '#b87840'], ['boardOld', '#a8b8d8', '#6478a8']]) PICS[n] = { size: [24, 26], draw: (p) => { p.rect(11, 0, 2, 5, '#5a3a3a').rect(2, 4, 20, 20, a).weave(2, 4, 20, 20, b, 3).rect(2, 22, 20, 2, b); for (let x = 5; x < 20; x += 5) p.rect(x, 6 + x % 3, 1, 14, b); p.edge(INK); } };
PICS.pole = { size: [174, 8], draw: (p) => { p.rect(1, 1, 172, 6, '#a5673f').weave(1, 4, 172, 3, '#74432c', 8).rect(1, 1, 172, 1, '#d8985c'); p.edge(INK); } };
const icon = (n: string, d: Draw, w = 14): void => { PICS[n] = { size: [w, 14], draw: d }; };
icon('menu', (p) => { for (const y of [2, 6, 10]) p.rect(2, y, 10, 2, INK); });
icon('back', (p) => { for (let i = 0; i < 6; i++) p.rect(9 - i, 1 + i, 2, 1, INK).rect(9 - i, 12 - i, 2, 1, INK); });
icon('book', (p) => { p.rect(1, 2, 6, 10, INK).rect(7, 2, 6, 10, INK).rect(2, 3, 4, 8, CREAM).rect(8, 3, 4, 8, CREAM).rect(3, 5, 2, 1, ROSE).rect(9, 5, 2, 1, ROSE).rect(9, 7, 2, 1, ROSE); });
icon('roof', (p) => { p.poly([0, 8, 7, 1, 14, 8], ROSE).rect(2, 8, 10, 5, INK).rect(6, 9, 3, 4, STRAW); });
icon('shut', (p) => { for (let i = 0; i < 9; i++) p.rect(2 + i, 2 + i, 2, 2, INK).rect(10 - i, 2 + i, 2, 2, INK); });
icon('tick', (p) => { for (let i = 0; i < 4; i++) p.rect(2 + i, 6 + i, 2, 2, MOSS); for (let i = 0; i < 6; i++) p.rect(6 + i, 9 - i, 2, 2, MOSS); });
icon('gauge', (p) => { p.rect(4, 1, 6, 12, INK).rect(5, 2, 4, 10, '#e8f4f8').rect(5, 7, 4, 5, RAIN).rect(9, 4, 2, 1, INK).rect(9, 7, 2, 1, INK).rect(9, 10, 2, 1, INK); });
icon('window', (p) => { p.rect(1, 1, 12, 12, INK).rect(2, 2, 10, 10, '#8a9ad0').poly([2, 12, 7, 5, 12, 12], '#5a4878').rect(6, 2, 1, 10, WOOD).rect(2, 6, 10, 1, WOOD); });
icon('bowls', (p) => { for (const [y, c, d] of [[1, '#8c4068', '#c87498'], [7, '#b85c84', '#e0a0b8']] as [number, string, string][]) p.rect(1, y, 12, 2, d).rect(2, y + 2, 10, 1, c).rect(3, y + 3, 8, 1, c).rect(4, y + 4, 6, 1, c).rect(1, y + 1, 12, 1, c); });
icon('bag', (p) => { p.oval(7, 9, 5, 4, '#a5673f').rect(5, 3, 4, 3, '#a5673f').rect(4, 5, 6, 1, STRAW).rect(6, 8, 2, 2, STRAW); });
icon('forth', (p) => { for (let i = 0; i < 6; i++) p.rect(3 + i, 1 + i, 2, 1, INK).rect(3 + i, 12 - i, 2, 1, INK); });
icon('note', (p) => { p.rect(2, 1, 10, 12, ROSE).rect(4, 1, 8, 12, CREAM).rect(6, 4, 4, 1, INK).rect(6, 7, 4, 1, INK).rect(6, 10, 3, 1, INK); });
PICS.finger = { size: [16, 18], draw: (p) => { p.map(1, 0, ['...aa.........', '...aa.........', '...aa.........', '...aa.........', '...aaaa.......', '...aaaaaaa....', '...aaaaaaaaa..', '.aaaaaaaaaaaa.', 'aaaaaaaaaaaaa.', 'aaaaaaaaaaaaa.', '.aaaaaaaaaaaa.', '..aaaaaaaaaa..', '...aaaaaaaaa..', '....aaaaaaa...'], { a: '#ffffff' }); p.edge(INK); } };
/** What is seen from the window over the mountain, after rain and after a dry night. */
for (const n of ['wet', 'dry']) PICS['view-' + n] = { size: [160, 60], draw: (p) => {
  p.sky(0, 0, 160, 60, n === 'wet' ? ['#8aa8c8', '#b8cce0', '#e8e8e0'] : ['#7ac0e8', '#c0e4f0', '#fff0c8']);
  if (n === 'wet') for (const [r, c] of [[52, '#e07070'], [50, '#f0b060'], [48, '#f0e080'], [46, '#80c080'], [44, '#80a0e0']] as [number, string][]) p.ring(112, 62, r, c, 2); else p.oval(30, 16, 9, 9, '#fff0a0').ring(30, 16, 12, '#fff0a0');
  p.poly([30, 60, 60, 30, 80, 12, 88, 12, 104, 30, 134, 60], '#6a6aa8').poly([88, 12, 104, 30, 134, 60, 96, 60], '#54548c').poly([74, 18, 80, 12, 88, 12, 94, 19, 88, 22, 84, 18, 80, 23], '#e8e8f8');
  p.weave(0, 50, 160, 4, '#6aa070', 8).rect(0, 54, 160, 6, n === 'wet' ? '#4a8a68' : '#78b060');
  for (let x = 6; x < 160; x += 22) p.poly([x, 54, x + 6, 49, x + 12, 54], '#5a4058').rect(x + 1, 54, 10, 4, '#e0c8a0');
} };

// ───────── Title and cover ─────────

function front(p: Pix, w: number, h: number, ground: number, x: number): void {
  p.sky(0, 0, w, ground, ['#2f2a5a', '#6a3f74', '#d8705c', '#ffd088']);
  const r = dice(9);
  for (let i = 0; i < 40; i++) p.dot(r() * w, r() * ground * 0.45, i % 3 ? '#c8b8e0' : '#ffffff');
  for (let i = 0; i < 9; i++) { const u = r() * w - 10, y = ground * (0.35 + r() * 0.4), q = 20 + r() * 40; p.weave(u, y, q, 3, '#ffb880', 7).weave(u + 6, y - 1, q * 0.5, 1, '#ffd8a0', 7).weave(u + 4, y + 3, q * 0.8, 1, ROSE, 7); }
  p.poly([-10, ground, x - 44, ground - 44, x - 14, ground - 66, x + 4, ground - 68, x + 26, ground - 46, x + 96, ground], '#4a3a6e').poly([x + 4, ground - 68, x + 26, ground - 46, x + 96, ground, x + 30, ground, x + 12, ground - 40], '#382c5a');
  p.oval(x - 6, ground - 66, 20, 5, '#f0d8d8').oval(x - 16, ground - 70, 9, 5, '#fff0e8').oval(x + 4, ground - 71, 11, 5, '#fff0e8');
  p.rect(0, ground, w, h - ground, '#5a4a4c').weave(0, ground, w, 5, '#e0a060', 7);
  for (let i = 0; i < 12; i++) { const u = r() * w, q = 5 + r() * 5; p.poly([u - q, ground + 2, u, ground - q * 0.7, u + q, ground + 2], '#2f2446').rect(u - q * 0.7, ground + 2, q * 1.4, 5, '#46345a').rect(u - 1, ground + 3, 2, 2, '#ffd070'); }
}
PICS.title = { size: [180, 320], draw: (p) => {
  front(p, 180, 320, 190, 112);
  p.rect(0, 200, 180, 120, '#2a2040').weave(0, 200, 180, 6, '#5a4a4c', 8);
  // The one who watches, small, with the lamp of the porch.
  p.rect(0, 196, 180, 3, '#7a5040');
  // The board on its pole, large, and the old man's successor below it looking up.
  p.rect(0, 84, 180, 6, '#a5673f').weave(0, 87, 180, 3, '#74432c', 8).rect(0, 84, 180, 1, '#e8a868').rect(0, 90, 180, 1, INK);
  for (const [n, x, y] of [[0, 92, 96], [0, 146, 104]]) p.at(x, y, () => OMEN[n](p, true));
} };
PICS.cover = { size: [126, 100], up: 10, draw: (p) => {
  front(p, 126, 100, 84, 62);
  p.rect(0, 20, 126, 5, '#a5673f').weave(0, 22, 126, 3, '#74432c', 8).rect(0, 20, 126, 1, '#e8a868').rect(0, 25, 126, 1, INK);
  p.at(38, 22, () => { p.rect(8, 0, 2, 7, INK).rect(40, 0, 2, 7, INK).rect(-1, 6, 52, 42, INK).rect(0, 7, 50, 40, '#f0c07c').weave(0, 7, 50, 40, '#b87840', 3).rect(0, 44, 50, 3, '#b87840'); seven(p, 14, 12); });
  p.at(6, 38, () => OMEN[0](p, true)).at(98, 30, () => OMEN[0](p, true));
  p.at(4, 66, () => person(p, FOLK[0], false)).at(100, 66, () => person(p, FOLK[3], true));
} };
/** Seven drops and three suns: the board of the title and of the cover. */
export function seven(p: Pix, x: number, y: number): void { for (let i = 0; i < 10; i++) { const u = x - 10 + (i % 5) * 9, v = y + 2 + Math.floor(i / 5) * 14; if (i < 7) p.map(u, v, ['...a..', '..aa..', '.aaaa.', 'aabaaa', 'aabaaa', 'aaaaaa', '.aaaa.'], { a: '#2f6fb0', b: '#a8d8f8' }); else p.map(u, v + 1, SUN, { a: '#e0503c', b: '#fff0b0' }); } }
PICS.big = { size: [64, 56], draw: (p) => { p.rect(12, 0, 2, 8, '#5a3a3a').rect(50, 0, 2, 8, '#5a3a3a').rect(2, 7, 60, 46, '#f0c07c').weave(2, 7, 60, 46, '#b87840', 3).rect(2, 50, 60, 3, '#b87840'); seven(p, 19, 14); p.edge(INK); } };

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, [v.size[0] * (k === 'cover' ? 5 : U), v.size[1] * (k === 'cover' ? 5 : U)]]));
export const drawn = (name: string): { w: number; h: number; data: Uint8ClampedArray; pixels: () => { width: number; height: number; data: Uint8ClampedArray } } => {
  const q = PICS[name], p = new Pix(q.size[0], q.size[1]);
  q.draw(p);
  const o = p.pixels(q.up ?? U);
  return { w: o.width, h: o.height, data: o.data, pixels: () => o };
};

const ready = new Set<string>();
/** Makes sure a picture can be shown, and gives its size. */
export function picture(ctx: Ctx, name: string): [number, number] {
  const size = SIZES[name];
  if (!size) throw new Error('no picture named ' + name);
  if (!FILES[name] && !ready.has(name)) { paint(ctx).write(name, drawn(name).pixels(), { width: size[0], height: size[1] }); ready.add(name); }
  return size;
}
/** Gives the memory of a large picture back. */
export function forget(ctx: Ctx, name: string): void { if (ready.delete(name)) paint(ctx).drop(name); }
