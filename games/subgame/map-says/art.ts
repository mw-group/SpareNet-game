// Every picture of the game, by name. A finished picture named in FILES is used as it is; every other one is painted here by the program.
// To put a finished picture in: save it as assets/<name>.png and add `<name>: '<name>.png'` to FILES. Nothing else changes.
// The look: a blueprint at night. White chalky lines on deep blue; only what has been read by somebody is filled with flat, bright colour. People are paper cut-outs with a white rim.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { box, Brush, dice, flow, mix, oval, path, poly, type Shape } from './brush';

export const FILES: Record<string, string> = {};

// ───────── The colours of this game ─────────
export const NIGHT = '#0c2342';
export const BLUE = '#1a4a7d';
export const LINE = '#f2f8f8';
export const CREAM = LINE;
export const INK = '#0f2947';
export const PALE = '#a9c8de';
export const CORAL = '#ff7f60', GOLD = '#ffc84a', MINT = '#58cf9f', VIOLET = '#c59cf4', SKY = '#74c6f5';
/** The colour of each kind of person. */
export const HUE = [CORAL, GOLD, MINT, VIOLET, SKY];

export const W = 720, H = 1280;

export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#1d5187', color2: '#184675', radius: 14, edge: 6, edgeColor: '#0a1f3a', gloss: 0, highlight: 0, border: { color: '#8db9d8', width: 3 }, text: { size: 28, color: LINE } },
  buttons: {
    primary: { color: CORAL, color2: '#f96f50', edgeColor: '#a53a26', border: { color: '#ffd8c9', width: 3 }, text: { color: '#fffaf5' } },
    gold: { color: GOLD, color2: '#fbbd38', edgeColor: '#a8741a', border: { color: '#fff0c4', width: 3 }, text: { color: INK } },
    light: { color: '#f2f8f8', color2: '#dceaf0', edgeColor: '#7fa3bd', border: { color: '#ffffff', width: 2 }, text: { color: INK } },
  },
  panel: { color: '#f2f8f8', color2: '#dfecf1', radius: 18, edge: 7, edgeColor: '#7fa3bd', highlight: 0, shadow: { color: '#04101f88', dy: 8, blur: 18 } },
  panels: {
    say: { color: '#f2f8f8', color2: '#e6f0f4', radius: 16, highlight: 0, shadow: { color: '#04101f66', dy: 4, blur: 8 } },
    card: { color: '#143d69', color2: '#123760', radius: 14, highlight: 0, border: { color: '#5f93b8', width: 2 } },
    on: { color: '#205b96', color2: '#1c528a', radius: 14, highlight: 0, border: { color: LINE, width: 4 } },
    tool: { color: '#153f6c', color2: '#123860', radius: 16, highlight: 0, border: { color: '#6d9fc2', width: 2 } },
    toolOn: { color: '#f2f8f8', color2: '#dceaf0', radius: 16, highlight: 0, border: { color: GOLD, width: 6 } },
    dim: { color: '#0a1f3acc', color2: '#0a1f3acc', radius: 16, highlight: 0 },
    veil: { color: '#071629e8', color2: '#071629e8', radius: 0, highlight: 0 },
  },
  dialog: { title: { color: INK }, text: { color: '#3f607c' } },
};

type Draw = (b: Brush) => void;
interface Pic { size: [number, number]; scale?: number; draw: Draw }
const PICS: Record<string, Pic> = {};

// ───────── What the player has bought ─────────
/** Ink of the lines, border of the maps, paper: numbers of the desk. Set by `dress`. */
export const INKS = [LINE, '#ffd98a', '#ffb3a0', '#a6ecce'];
let ink = 0, rim = 0, paper = 0;

// ───────── Paper ─────────

/** Blueprint paper: brushed on unevenly, with a chalky grain. */
function blueprint(b: Brush, w: number, h: number, a: string, c: string, seed: number): void {
  b.fill(box(0, 0, w, h), { at: [w * 0.45, h * 0.4], r: Math.max(w, h) * 0.75, stops: [[0, a], [1, c]] });
  const r = dice(seed);
  for (let i = 0; i < 26; i++) { const y = r() * h, x = r() * w; b.line(flow([x - 160, y, x, y + r() * 24 - 12, x + 180, y + r() * 30 - 15]), 20 + r() * 40, r() < 0.5 ? a : c, 0.13); }
  b.grain(0.09, 1.3, seed).grain(0.07, 60, seed + 2);
}
PICS.ground = { size: [W, H], scale: 1, draw: (b) => {
  blueprint(b, W, H, '#143a66', NIGHT, 4);
  const r = dice(31);
  for (let i = 0; i < 46; i++) { const x = r() * W, y = r() * H; b.fill(oval(x, y, 1 + r() * 1.4), LINE, 0.25 + r() * 0.3); }
} };
export const CELL = 132, GRID = CELL * 5;
/** The sheet of a map: 5 by 5 cells and a rim of 20 around. */
PICS.sheet = { size: [GRID + 44, GRID + 44], scale: 1.5, draw: (b) => {
  const s = GRID + 44, o = 22;
  b.inside(box(0, 0, s, s, 10), () => {
    blueprint(b, s, s, paper ? '#6a3f86' : '#2465a4', paper ? '#46285f' : '#1a4c82', 9);
    for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) if ((i + j) % 2) b.fill(box(o + i * CELL, o + j * CELL, CELL, CELL), LINE, 0.035);
    // Contour lines, very faint: land nobody has looked at.
    const r = dice(12);
    for (let i = 0; i < 9; i++) { const y = 40 + i * 78, q: number[] = []; for (let x = -20; x <= s + 40; x += 90) q.push(x, y + (r() - 0.5) * 46); b.line(flow(q), 1.6, LINE, 0.13); }
    for (let i = 0; i <= 5; i++) {
      const p = o + i * CELL, wob = (n: number): number[] => { const q: number[] = []; for (let k = 0; k <= 10; k++) q.push(o + k * GRID / 10, p + (dice(n)() * 0 + Math.sin(k * 1.7 + n) * 1.1)); return q; };
      const q = wob(i * 3 + 1), v: number[] = []; for (let k = 0; k < q.length; k += 2) v.push(q[k + 1], q[k]);
      b.line(flow(q), 2.4, INKS[ink], 0.5, 0.9).line(flow(v), 2.4, INKS[ink], 0.5, 0.9);
    }
    RIMS[rim](b, s);
  });
} };
const RIMS: ((b: Brush, s: number) => void)[] = [
  (b, s) => { b.line(box(9, 9, s - 18, s - 18, 6), 4, INKS[ink], 0.9, 0.6); },
  (b, s) => { b.line(box(4, 4, s - 8, s - 8, 6), 2.4, INKS[ink]).line(box(17, 17, s - 34, s - 34, 2), 2.4, INKS[ink]); for (let i = 0; i < 24; i++) if (i % 2) for (const [x, y, w, h] of [[10 + i * (s - 20) / 24, 5, (s - 20) / 24, 11], [10 + i * (s - 20) / 24, s - 16, (s - 20) / 24, 11], [5, 10 + i * (s - 20) / 24, 11, (s - 20) / 24], [s - 16, 10 + i * (s - 20) / 24, 11, (s - 20) / 24]]) b.fill(box(x, y, w, h), INKS[ink]); },
  (b, s) => { for (const y of [10, s - 10]) { const q: number[] = []; for (let x = 0; x <= s; x += 14) q.push(x, y + (x / 14 % 2 ? 6 : -6)); b.line(flow(q), 3.4, SKY); const v: number[] = []; for (let k = 0; k < q.length; k += 2) v.push(q[k + 1], q[k]); b.line(flow(v), 3.4, SKY); } },
  (b, s) => { for (let i = 0; i <= 26; i++) for (const [x, y] of [[i * s / 26, 10], [i * s / 26, s - 10], [10, i * s / 26], [s - 10, i * s / 26]]) b.at(x, y, () => b.fill(poly([0, -7, 7, 0, 0, 7, -7, 0]), i % 2 ? CORAL : GOLD)); },
  (b, s) => { b.line(box(10, 10, s - 20, s - 20, 6), 2.4, MINT); for (let i = 0; i <= 22; i++) for (const [x, y, t] of [[i * s / 22, 10, 0], [i * s / 22, s - 10, 180], [10, i * s / 22, -90], [s - 10, i * s / 22, 90]]) b.at(x, y, () => b.fill(path('M0 0 C8 -3 11 -9 10 -14 C3 -13 -1 -7 0 0 Z'), MINT).fill(path('M0 0 C-8 3 -11 9 -10 14 C-3 13 1 7 0 0 Z'), MINT), t); },
];

// ───────── Marks: 1 mountain, 2 river, 3 wood, 4 tower ─────────

const hills = 'M12 92 C24 72 32 54 42 34 C46 26 52 26 56 34 C62 46 66 54 70 62 C74 54 80 52 84 60 C92 74 98 84 104 92 Z';
const TREES: [number, number, number][] = [[34, 44, 21], [78, 40, 19], [56, 66, 23]];
function mark(b: Brush, k: number, pen: string, full: boolean): void {
  const w = 5, edge = full ? LINE : pen;
  if (k === 1) {
    if (full) { b.fill(path(hills), '#f0805e').fill(path('M49 28 C58 44 60 70 52 92 L104 92 C98 84 92 74 84 60 C80 52 74 54 70 62 C66 54 62 46 56 34 Z'), '#c9543f').fill(path('M36 47 C42 32 46 26 49 28 C53 27 58 36 62 46 C56 52 54 44 50 52 C46 46 42 54 36 47 Z'), LINE); }
    b.line(path(hills), w, edge, 1, 0.4);
    if (!full) for (let i = 0; i < 5; i++) b.line(poly([58 + i * 5, 46 + i * 9, 54 + i * 4, 64 + i * 7], false), 3, pen, 0.75);
  } else if (k === 2) {
    const q = [8, 34, 30, 24, 52, 36, 74, 50, 104, 36], body = path('M6 26 C28 14 44 22 58 32 C74 42 88 38 108 28 L108 78 C90 88 74 90 58 80 C42 70 28 66 6 76 Z');
    if (full) b.fill(body, '#3d9be0').fill(path('M6 60 C28 48 44 56 58 66 C74 76 88 72 108 62 L108 78 C90 88 74 90 58 80 C42 70 28 66 6 76 Z'), '#2a78c2');
    for (const d of full ? [6, 24] : [0, 20, 40]) b.line(flow(q.map((v, i) => (i % 2 ? v + d : v))), full ? 4 : w, edge, 1, 0.4);
    if (full) b.line(path('M6 26 C28 14 44 22 58 32 C74 42 88 38 108 28'), w, LINE).line(path('M6 76 C28 66 42 70 58 80 C74 90 90 88 108 78'), w, LINE);
  } else if (k === 3) {
    TREES.forEach(([x, y, r], i) => {
      if (full) b.fill(box(x - 3.5, y + r - 6, 7, 20, 2), '#b9753f').fill(oval(x, y, r), ['#3fb486', '#58cf9f', '#2d9a72'][i]).fill(oval(x - r * 0.3, y - r * 0.3, r * 0.42), '#a8f0cd', 0.6);
      else b.line(poly([x, y + r, x, y + r + 14], false), w, pen);
      b.line(oval(x, y, r), w - 0.6, edge, 1, 0.4);
      if (!full) b.line(flow([x - r * 0.4, y + 3, x, y + r * 0.35, x + r * 0.45, y - 1]), 2.8, pen, 0.75);
    });
  } else if (k === 4) {
    const t = 'M38 96 L43 42 L73 42 L78 96 Z', cap = 'M34 42 L58 14 L82 42 Z';
    if (full) b.fill(path(t), '#ffe6a6').fill(path('M58 42 L73 42 L78 96 L58 96 Z'), '#eab64a').fill(path(cap), '#ff7f60').fill(box(50, 74, 16, 22, 8), '#7a4a26').fill(box(51, 52, 14, 14, 3), '#7a4a26');
    b.line(path(t), w, edge, 1, 0.4).line(path(cap), w, edge, 1, 0.4);
    if (!full) b.line(box(50, 74, 16, 22, 8), 3.4, pen).line(box(51, 53, 14, 12, 2), 3.4, pen);
    b.line(poly([58, 14, 58, 4, 72, 8, 58, 12], false), 3.4, edge);
  }
}
for (let k = 1; k < 5; k++) {
  PICS['m' + k] = { size: [116, 108], draw: (b) => mark(b, k, INKS[ink], false) };
  PICS['c' + k] = { size: [116, 108], draw: (b) => { b.shade(k === 2 ? box(8, 28, 100, 50, 12) : box(20, 80, 80, 16, 8), '#04101f', 0, 5, 5, 0.45); mark(b, k, INKS[ink], true); } };
}
PICS.stain = { size: [120, 116], draw: (b) => {
  const q: number[] = [], r = dice(5); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, d = 43 + r() * 9; q.push(60 + Math.cos(a) * d, 58 + Math.sin(a) * d * 0.95); }
  b.fill(flow(q, true), '#c98a52', 0.32).line(flow(q, true), 6, '#e0a066', 0.75, 0.9).line(oval(60, 58, 33, 31), 3, '#e0a066', 0.4, 0.9);
  for (const [x, y, s] of [[108, 100, 4], [14, 16, 3], [112, 88, 2.4]]) b.fill(oval(x, y, s), '#e0a066', 0.75);
} };
HUE.forEach((c, i) => {
  // Where somebody has walked, the paper takes colour.
  PICS['wash' + i] = { size: [128, 128], scale: 1.5, draw: (b) => { const q: number[] = [], r = dice(20 + i); for (let k = 0; k < 14; k++) { const a = k / 14 * 6.283, d = 55 + r() * 8; q.push(64 + Math.cos(a) * d, 64 + Math.sin(a) * d); } b.fill(flow(q, true), mix(c, '#2465a4', 0.45), 0.85).line(flow(q, true), 3, mix(c, LINE, 0.3), 0.35, 1); } };
  PICS['dash' + i] = { size: [30, 14], draw: (b) => { b.line(poly([6, 7, 24, 7], false), 10, NIGHT, 0.55).line(poly([6, 7, 24, 7], false), 6, mix(c, '#ffffff', 0.15)); } };
  // The house somebody wants to go to.
  PICS['home' + i] = { size: [96, 100], draw: (b) => {
    const h = [path('M16 48 L48 20 L80 48 L74 48 L74 88 L22 88 L22 48 Z'), box(62, 18, 10, 22, 2)];
    for (const s of h) b.shade(s, '#04101f', 0, 4, 5, 0.5); for (const s of h) b.line(s, 9, LINE);
    b.fill(h[1], mix(c, INK, 0.35)).fill(box(22, 46, 52, 42, 2), mix(c, '#ffffff', 0.62)).fill(path('M12 50 L48 18 L84 50 Z'), c).line(poly([12, 50, 48, 18, 84, 50], false), 4, mix(c, INK, 0.25));
    b.fill(box(40, 62, 17, 26, 8), mix(c, INK, 0.55)).fill(oval(52, 76, 2), LINE);
  } };
});

// ───────── People: paper cut-outs with a white rim ─────────

type Bit = [Shape, string] | [Shape, string, number];
/** All bits get the rim first, then their colours. A bit with a width is a line. */
function cut(b: Brush, bits: Bit[], rim = 4.5): void {
  for (const [s, , w] of bits) if (w) b.shade(s, '#04101f', 0, 0, 1, 0); else b.shade(s, '#04101f', 1, 6, 5, 0.35);
  for (const [s, , w] of bits) b.line(s, (w ?? 0) + rim * 2, LINE);
  for (const [s, c, w] of bits) if (w) b.line(s, w, c); else b.fill(s, c);
}
const DARK = '#1b2540';
function face(b: Brush, x: number, y: number, mood: 'calm' | 'proud' | 'shy' | 'up' | 'merry'): void {
  if (mood === 'proud' || mood === 'merry') { b.line(path(`M${x - 11} ${y} Q${x - 7} ${y - 5} ${x - 3} ${y}`), 2.6, DARK).line(path(`M${x + 3} ${y} Q${x + 7} ${y - 5} ${x + 11} ${y}`), 2.6, DARK); }
  else for (const d of [-7, 7]) b.fill(oval(x + d, y - (mood === 'up' ? 3 : 0), mood === 'shy' ? 3.4 : 2.7, mood === 'shy' ? 3.8 : 3), DARK);
  if (mood === 'shy') b.line(poly([x - 12, y - 7, x - 5, y - 10], false), 2.4, DARK).line(poly([x + 12, y - 7, x + 5, y - 10], false), 2.4, DARK).line(path(`M${x - 4} ${y + 10} Q${x} ${y + 7} ${x + 4} ${y + 10}`), 2.4, DARK);
  else if (mood === 'up') b.fill(oval(x, y + 8, 2.8, 3.2), DARK);
  else b.line(path(`M${x - 5} ${y + 7} Q${x} ${y + (mood === 'merry' ? 13 : 10)} ${x + 5} ${y + 7}`), 2.4, DARK);
  b.fill(oval(x - 13, y + 5, 3.6, 2.6), '#ff6f5e', 0.45).fill(oval(x + 13, y + 5, 3.6, 2.6), '#ff6f5e', 0.45);
}
function person(b: Brush, k: number): void {
  if (k === 0) {
    cut(b, [[poly([48, 100, 46, 122], false), '#26304e', 10], [poly([66, 100, 69, 122], false), '#26304e', 10], [path('M36 106 L40 66 C44 56 70 56 74 66 L80 106 Z'), CORAL], [flow([40, 70, 28, 84, 34, 94]), CORAL, 10], [flow([74, 70, 88, 78, 92, 66]), CORAL, 10], [oval(57, 42, 19, 20), '#f3c8a0'], [path('M35 36 C36 10 78 10 79 36 Z'), '#26304e'], [path('M33 36 L90 36 C88 42 80 43 70 42 L33 42 Z'), CORAL], [path('M44 20 C38 8 42 0 50 -2 C52 8 50 14 48 20 Z'), GOLD], [path('M70 80 L96 80 L96 104 L70 104 Z'), '#c98a4a']]);
    b.line(poly([44, 64, 84, 84], false), 5, '#8a5527').fill(path('M70 80 L83 93 L96 80 Z'), '#a86c33').fill(box(86, 56, 16, 11, 1), LINE).line(poly([86, 56, 94, 62, 102, 56], false), 1.8, CORAL);
    face(b, 58, 44, 'proud'); b.line(path('M48 54 Q53 49 58 53 Q63 49 68 54'), 4, '#7a4a26');
  } else if (k === 1) {
    cut(b, [[poly([28, 96, 27, 122], false), '#d99a3a', 8], [poly([42, 98, 42, 122], false), '#e8ad4c', 8], [poly([70, 98, 71, 122], false), '#e8ad4c', 8], [poly([82, 94, 86, 122], false), '#d99a3a', 8], [path('M18 84 C18 66 32 64 40 56 C48 42 62 42 68 56 C78 66 90 68 90 84 C90 102 76 104 54 104 C32 104 18 102 18 84 Z'), '#eeb655'], [flow([84, 84, 98, 78, 96, 56, 98, 48]), '#eeb655', 13], [path('M88 40 C94 32 108 34 114 44 C116 52 108 54 98 54 C90 54 86 48 88 40 Z'), '#eeb655'], [path('M34 66 C42 54 64 52 74 66 L78 88 L30 88 Z'), CORAL], [path('M42 62 L46 36 C48 28 62 28 64 36 L68 62 Z'), '#2f7f77'], [oval(55, 24, 13, 13.5), '#b9784a'], [path('M40 20 C38 2 72 2 70 20 C62 12 48 12 40 20 Z'), LINE]], 4);
    b.line(poly([32, 80, 77, 80], false), 4, GOLD).fill(oval(44, 72, 3), GOLD).fill(oval(55, 72, 3), GOLD).fill(oval(66, 72, 3), GOLD).fill(oval(102, 42, 2.4), DARK).line(path('M106 49 Q110 49 113 47'), 2, DARK).fill(oval(55, 10, 3), CORAL);
    b.at(11, 2, () => face(b, 55, 28, 'calm'), 0, 0.8);
  } else if (k === 2) {
    cut(b, [[path('M22 58 L42 52 L42 96 L26 96 Z'), '#b77a3d'], [oval(26, 48, 9), '#2d9a72'], [oval(38, 43, 9), '#58cf9f'], [path('M34 118 L42 64 C46 56 70 56 74 64 L84 118 Z'), '#3fae84'], [flow([74, 70, 88, 80, 96, 72]), '#3fae84', 10], [oval(58, 42, 18, 19), '#8f5a3a'], [path('M20 36 C30 32 40 28 46 16 C52 8 64 8 70 16 C76 28 86 32 98 36 C80 44 38 44 20 36 Z'), '#ffdc84']]);
    b.line(poly([58, 72, 58, 116], false), 3, '#2a8463').line(flow([44, 24, 58, 28, 73, 24]), 4, CORAL).fill(path('M96 72 C92 58 100 50 108 50 C110 62 104 70 96 72 Z'), '#a8f0cd').line(poly([96, 74, 104, 56], false), 2.2, '#2d9a72');
    face(b, 58, 47, 'merry');
  } else if (k === 3) {
    cut(b, [[poly([48, 100, 48, 122], false), DARK, 9], [poly([66, 100, 66, 122], false), DARK, 9], [path('M34 108 L40 66 C44 57 70 57 74 66 L80 108 Z'), VIOLET], [flow([41, 70, 28, 80, 24, 74]), VIOLET, 10], [flow([73, 70, 86, 82, 78, 92]), VIOLET, 10], [oval(57, 44, 18, 19), '#ffe0c8'], [path('M36 40 C34 28 42 22 50 22 C66 20 80 26 78 42 C74 34 66 34 58 33 C48 33 42 34 38 46 Z'), '#7a3b2a'], [path('M34 28 C32 12 58 6 78 14 C88 20 82 28 74 28 C60 26 46 26 34 28 Z'), DARK], [oval(84, 96, 18, 13, -14), '#f4e2c4']]);
    b.fill(oval(58, 9, 2.6), DARK); for (const [x, y, c] of [[76, 94, CORAL], [85, 90, GOLD], [93, 95, MINT], [82, 102, SKY]] as const) b.fill(oval(x, y, 3.4), c);
    b.line(poly([22, 76, 14, 54], false), 7, LINE).line(poly([22, 76, 14, 54], false), 3.4, '#b77a3d').fill(oval(13, 50, 4, 6, -14), CORAL);
    b.fill(box(46, 60, 22, 7, 3), CORAL); face(b, 57, 47, 'shy');
  } else {
    cut(b, [[path('M28 118 L40 66 C44 56 70 56 74 66 L88 118 Z'), '#3f7fd0'], [oval(57, 44, 18, 19), '#d9a57c'], [path('M37 40 C38 18 60 10 74 10 C90 8 100 18 102 32 C94 24 88 24 84 30 C82 34 80 38 78 40 Z'), SKY], [oval(103, 36, 7), GOLD], [flow([72, 74, 84, 70, 88, 60]), '#3f7fd0', 10], [poly([72, 66, 104, 48], false), '#c98a4a', 11], [poly([98, 52, 110, 45], false), GOLD, 14]]);
    b.fill(box(35, 36, 45, 8, 4), LINE); for (const [x, y, s] of [[46, 84, 5], [66, 98, 6], [48, 108, 4], [72, 80, 3.6]]) b.at(x, y, () => b.fill(poly([0, -s, s * 0.3, -s * 0.3, s, 0, s * 0.3, s * 0.3, 0, s, -s * 0.3, s * 0.3, -s, 0, -s * 0.3, -s * 0.3]), GOLD));
    face(b, 57, 51, 'up');
  }
}
for (let k = 0; k < 5; k++) PICS['who' + k] = { size: [124, 138], draw: (b) => b.at(2, 8, () => person(b, k)) };

// ───────── Small things ─────────

/** Which way somebody looks: points up, is turned by the game. */
PICS.look = { size: [44, 34], draw: (b) => { const s = poly([6, 28, 22, 8, 38, 28], false); b.line(s, 15, NIGHT, 0.7).line(s, 9, LINE); } };
const bent = (b: Brush, d: string, tip: [number, number, number], c: string): void => { const s = path(d), t = (w: number, col: string): void => { b.line(s, w, col); b.at(tip[0], tip[1], () => b.line(poly([-9, 8, 0, -4, 9, 8], false), w, col), tip[2]); }; t(8, c); };
PICS.right = { size: [56, 56], draw: (b) => bent(b, 'M16 48 L16 26 C16 18 20 14 28 14 L42 14', [45, 14, 90], GOLD) };
PICS.left = { size: [56, 56], draw: (b) => bent(b, 'M40 48 L40 26 C40 18 36 14 28 14 L14 14', [11, 14, -90], GOLD) };
PICS.about = { size: [56, 56], draw: (b) => bent(b, 'M14 46 L14 24 C14 8 40 8 40 24 L40 38', [40, 44, 180], GOLD) };
/** A golden glove on the right hand: where right is, seen from the one who walks. */
PICS.glove = { size: [44, 48], draw: (b) => { const s: Shape[] = [box(11, 12, 20, 22, 8), box(12, 4, 6, 16, 3), box(18, 2, 6, 16, 3), box(24, 5, 6, 15, 3), box(29, 16, 10, 8, 4), box(12, 32, 18, 10, 2)]; for (const x of s) b.line(x, 7, INK); for (const x of s) b.fill(x, GOLD); b.fill(s[5], CORAL); } };
PICS.drop = { size: [36, 44], draw: (b) => { const s = path('M18 3 C24 14 32 20 32 28 C32 45 4 45 4 28 C4 20 12 14 18 3 Z'); b.fill(s, INKS[ink]).line(s, 2.4, LINE).line(path('M10 28 C10 33 13 36 17 37'), 2.6, '#7fa3bd'); } };
PICS.nodrop = { size: [36, 44], draw: (b) => { b.line(path('M18 3 C24 14 32 20 32 28 C32 45 4 45 4 28 C4 20 12 14 18 3 Z'), 2.6, LINE, 0.4); } };
const icon = (name: string, draw: Draw): void => { PICS[name] = { size: [64, 64], draw: draw }; };
icon('menu', (b) => { for (const y of [18, 32, 46]) b.line(poly([14, y, 50, y], false), 6.5, LINE, 1, 0.5); });
icon('undo', (b) => { b.line(path('M16 24 L40 24 C56 24 56 48 40 48 L24 48'), 6.5, LINE).line(poly([26, 12, 14, 24, 26, 36], false), 6.5, LINE); });
icon('again', (b) => { b.line(path('M48 22 C40 8 14 12 12 32 C12 54 44 58 51 38'), 6.5, LINE).line(poly([50, 8, 50, 24, 34, 24], false), 6.5, LINE); });
icon('knife', (b) => { b.fill(path('M8 46 L36 14 C42 10 48 14 48 20 L22 50 Z'), LINE).line(path('M8 46 L36 14 C42 10 48 14 48 20 L22 50 Z'), 3, INK).fill(path('M30 22 L48 20 L58 34 L42 42 Z'), CORAL).line(poly([8, 57, 40, 57], false), 4, '#7fa3bd'); });
icon('all', (b) => { [CORAL, GOLD, MINT].forEach((c, i) => { b.line(flow([12, 16 + i * 16, 28, 12 + i * 16, 48, 16 + i * 16]), 6, c).fill(oval(52, 16 + i * 16, 5), c); }); });
icon('draft', (b) => { b.fill(box(20, 8, 32, 42, 4), '#7fa3bd').fill(box(12, 14, 32, 42, 4), LINE).line(flow([18, 40, 26, 28, 32, 38, 38, 30]), 3.4, BLUE); });
icon('lock', (b) => { b.line(path('M22 30 L22 22 C22 8 42 8 42 22 L42 30'), 6, PALE).fill(box(15, 28, 34, 26, 6), PALE).fill(oval(32, 41, 4), INK); });
icon('eraser', (b) => { b.at(32, 32, () => { b.fill(box(-22, -11, 44, 22, 5), CORAL).fill(box(-22, -11, 16, 22, 5), LINE); }, -28); });
PICS.stamp = { size: [48, 48], draw: (b) => { b.line(oval(24, 24, 18), 4.6, CORAL, 1, 0.8).line(oval(24, 24, 12), 2, CORAL, 0.8, 0.8).line(poly([15, 24, 22, 31, 34, 17], false), 5, CORAL, 1, 0.4); } };
PICS.nostamp = { size: [48, 48], draw: (b) => { b.line(oval(24, 24, 18), 3, LINE, 0.4); } };
PICS.tea = { size: [70, 60], draw: (b) => { b.fill(oval(33, 50, 28, 6), '#7fa3bd').fill(path('M10 22 L56 22 C56 42 48 50 33 50 C18 50 10 42 10 22 Z'), LINE).line(path('M55 26 C68 24 66 40 50 40'), 5, LINE).fill(oval(33, 22, 23, 5), '#c98a52'); for (const x of [26, 40]) b.line(flow([x, 14, x + 4, 9, x - 1, 4]), 2.6, LINE, 0.8); } };
PICS.seal = { size: [150, 150], draw: (b) => { b.line(oval(75, 75, 66), 7, CORAL, 1, 0.8).line(oval(75, 75, 54), 3, CORAL, 0.9, 0.8); b.at(75, 78, () => b.line(path('M-34 18 L-12 -24 L2 2 L12 -12 L34 18 Z'), 7, CORAL, 1, 0.5)); for (let i = 0; i < 20; i++) b.at(75, 75, () => b.fill(box(-2, -64, 4, 8), CORAL, 0.8), i * 18); } };
for (let n = 0; n < 3; n++) PICS['rose' + n] = { size: [170, 170], draw: (b) => b.at(85, 85, () => {
  const point = (t: number, r: number, w: number, c: string, d: string): void => { b.at(0, 0, () => b.fill(poly([0, -r, w, -w, 0, 0]), c).fill(poly([0, -r, -w, -w, 0, 0]), d), t); };
  if (n === 1) for (let i = 0; i < 12; i++) b.at(0, 0, () => b.fill(oval(0, -48, 9, 20), i % 2 ? CORAL : GOLD), i * 30);
  if (n === 2) b.line(oval(0, 0, 56), 5, SKY).line(oval(0, 0, 46), 2, SKY);
  for (let i = 0; i < 4; i++) point(45 + i * 90, 52, 11, PALE, '#7fa3bd');
  for (let i = 0; i < 4; i++) point(i * 90, n ? 74 : 70, 15, i ? LINE : CORAL, i ? '#bcd4e2' : '#c9543f');
  b.fill(oval(0, 0, 9), GOLD).line(oval(0, 0, 9), 3, INK);
}) };
PICS.monster = { size: [190, 130], draw: (b) => {
  cut(b, [[path('M22 104 C10 66 40 40 62 60 C74 72 70 92 60 104 Z'), MINT], [path('M78 104 C82 66 112 62 122 84 C126 94 124 100 122 104 Z'), MINT], [path('M136 104 C138 84 150 78 158 88 C170 78 176 70 180 74 C182 86 172 98 166 104 Z'), MINT], [path('M18 60 C8 40 18 22 38 22 C58 22 64 42 54 58 C46 70 26 72 18 60 Z'), MINT]], 4);
  b.fill(oval(31, 42, 6.5), LINE).fill(oval(32, 43, 3), DARK).line(path('M20 56 Q34 64 48 54'), 3, DARK).fill(poly([34, 22, 42, 6, 48, 24]), CORAL).fill(poly([64, 62, 74, 52, 72, 72]), CORAL).fill(poly([96, 72, 104, 58, 112, 74]), CORAL);
  for (const y of [104, 114]) b.line(flow([4, y, 30, y - 5, 60, y + 3, 92, y - 4, 124, y + 3, 156, y - 4, 186, y]), 4, SKY);
} };

/** What can be had for the desk: ink 0 to 2, borders 3 to 6, paper 7, compass 8 to 10. */
for (let i = 0; i < 11; i++) PICS['thing' + i] = { size: [150, 130], draw: (b) => {
  if (i < 3) { b.fill(path('M46 50 L104 50 L112 116 L38 116 Z'), '#0b2140').line(path('M46 50 L104 50 L112 116 L38 116 Z'), 5, LINE).fill(path('M43 78 L107 78 L111 114 L39 114 Z'), INKS[i + 1]).fill(box(56, 32, 38, 20, 4), '#8a5527').line(box(56, 32, 38, 20, 4), 4, LINE).line(flow([20, 22, 44, 12, 70, 20, 100, 10, 130, 20]), 6, INKS[i + 1]); return; }
  if (i < 7) { const old = rim; rim = i - 2; b.inside(box(20, 10, 110, 110, 6), () => { b.fill(box(20, 10, 110, 110), '#2465a4'); b.at(20, 10, () => RIMS[rim](b, 400), 0, 1); }); b.line(box(20, 10, 110, 110, 6), 3, LINE, 0.6); rim = old; return; }
  if (i === 7) { b.at(75, 65, () => { b.fill(box(-46, -42, 92, 84, 5), '#46285f').line(box(-46, -42, 92, 84, 5), 3, LINE); }, 8).at(70, 62, () => { b.fill(box(-46, -42, 92, 84, 5), '#6a3f86').line(box(-46, -42, 92, 84, 5), 3, LINE); for (const k of [-18, 6, 30]) b.line(flow([-36, k, -10, k - 6, 14, k + 4, 36, k - 3]), 2.4, LINE, 0.6); }, -5); return; }
  b.at(10, 0, () => PICS['rose' + (i - 8)].draw(b), 0, 0.77);
} };

// ───────── The country, in twelve provinces ─────────

/** Middle of a province on the screen. */
export const provinceAt = (i: number): { x: number; y: number } => ({ x: (i % 3 - 1) * 216, y: 372 - Math.floor(i / 3) * 226 });
const COAST = [44, 92, 130, 60, 250, 78, 360, 52, 480, 74, 610, 58, 684, 112, 676, 230, 694, 340, 672, 470, 698, 590, 676, 720, 690, 850, 640, 948, 520, 972, 400, 950, 280, 978, 150, 962, 50, 940, 34, 820, 50, 690, 26, 560, 46, 430, 28, 300, 48, 190];
PICS.country = { size: [W, 1040], scale: 1.25, draw: (b) => {
  const c = flow(COAST, true);
  for (const [w, a] of [[52, 0.09], [32, 0.13], [16, 0.2]]) b.line(c, w, SKY, a);
  b.shade(c, '#04101f', 0, 8, 12, 0.5);
  b.inside(c, () => { b.at(0, 0, () => blueprint(b, W, 1040, '#2465a4', '#1b5088', 21)); });
  b.line(c, 5, LINE, 1, 0.6);
  const r = dice(8);
  const seam = (p: number[]): void => { b.line(flow(p), 3, LINE, 0.55, 0.8); };
  for (const x of [252, 468]) { const q: number[] = []; for (let y = 70; y <= 970; y += 75) q.push(x + (r() - 0.5) * 26, y); seam(q); }
  for (const y of [285, 511, 737]) { const q: number[] = []; for (let x = 36; x <= 690; x += 72) q.push(x, y + (r() - 0.5) * 22); seam(q); }
} };
/** What hides in each province; it shows when its three maps are done. Drawn into 180 x 120. */
const HIDDEN: [string, string][] = [
  ['M20 62 C50 40 70 44 88 62 C104 36 134 28 164 34 C146 44 138 60 126 74 C108 92 80 92 62 78 C48 76 34 72 20 62 Z', SKY],
  ['M18 96 L150 96 C166 96 168 78 158 72 L156 50 M164 74 L170 50 M138 84 C140 40 80 28 62 62 C50 92 96 98 104 74 C108 58 86 52 80 66', GOLD],
  ['M20 60 C50 26 100 26 130 60 C100 94 50 94 20 60 Z M130 60 L166 34 L160 60 L166 88 Z', CORAL],
  ['M22 26 L96 26 L96 70 L56 70 L42 88 L42 70 L22 70 Z M108 44 L160 44 L160 88 L146 88 L146 104 L130 88 L108 88 Z', VIOLET],
  ['M52 100 C36 60 46 28 62 18 L76 30 L104 30 L118 18 C134 28 144 60 128 100 Z M72 52 L74 52 M106 52 L108 52 M84 66 L90 74 L96 66', MINT],
  ['M90 104 C88 72 88 50 92 20 M90 84 C64 84 48 70 42 50 C66 50 84 62 90 84 Z M90 62 C112 62 130 48 136 26 C112 28 94 40 90 62 Z', MINT],
  ['M90 108 L90 66 L44 22 M44 44 L44 22 L66 22 M90 66 L90 16 M76 30 L90 16 L104 30 M90 66 L136 22 M114 22 L136 22 L136 44', GOLD],
  ['M74 104 L80 48 L100 48 L106 104 Z M72 48 L108 48 L90 24 Z M20 30 L62 40 M118 40 L160 30 M20 54 L62 48 M118 48 L160 54', GOLD],
  ['M30 36 L120 36 C160 36 160 92 120 92 L50 92 M68 72 L46 92 L68 110', CORAL],
  ['M90 14 C116 14 122 40 116 60 L64 60 C58 40 64 14 90 14 Z M68 60 C60 84 40 84 28 100 M80 60 C76 88 66 98 62 110 M100 60 C104 88 114 98 118 110 M112 60 C120 84 140 84 152 100 M80 38 L82 38 M98 38 L100 38', VIOLET],
  ['M90 60 C60 50 58 18 80 18 C92 18 92 40 90 60 Z M90 60 C100 30 132 28 132 50 C132 62 110 62 90 60 Z M90 60 C120 70 122 102 100 102 C88 102 88 80 90 60 Z M90 60 C80 90 48 92 48 70 C48 58 70 58 90 60 Z', MINT],
  ['M40 104 L52 80 C60 40 100 16 144 14 C146 56 116 88 72 92 L52 80 M72 92 L40 104 M56 82 L126 32', SKY],
];
HIDDEN.forEach(([d, c], i) => { PICS['secret' + i] = { size: [190, 130], draw: (b) => b.at(4, 4, () => { const s = path(d), whole = s.filter((l) => l.closed); if (whole.length) b.fill(whole, c, 0.35); b.line(s, 12, NIGHT, 0.4).line(s, 6, c, 1, 0.4); }) }; });
PICS.spot = { size: [76, 76], draw: (b) => { b.shade(oval(38, 38, 28), '#04101f', 0, 4, 5, 0.5).fill(oval(38, 38, 29), '#f2f8f8').line(oval(38, 38, 29), 4, '#7fa3bd'); } };
PICS.spotDone = { size: [76, 76], draw: (b) => { b.shade(oval(38, 38, 28), '#04101f', 0, 4, 5, 0.5).fill(oval(38, 38, 29), GOLD).line(oval(38, 38, 29), 4, LINE); } };
PICS.spotShut = { size: [76, 76], draw: (b) => { b.fill(oval(38, 38, 27), NIGHT, 0.4).line(oval(38, 38, 27), 3, PALE, 0.6); } };

// ───────── Title and cover ─────────

function scene(b: Brush, w: number, h: number, cx: number, ground: number, s: number): void {
  b.fill(box(0, 0, w, h), { from: [0, 0], to: [0, h], stops: [[0, '#0b2140'], [0.55, '#1c5290'], [1, '#1a4a7d']] });
  const r = dice(14);
  for (let i = 0; i < 70; i++) { const x = r() * w, y = r() * ground * 0.7, k = 1.2 + r() * 2.4; if (i % 6) b.fill(oval(x, y, k * 0.7), LINE, 0.7); else b.line(poly([x - k * 2.6, y, x + k * 2.6, y], false), 1.6, LINE).line(poly([x, y - k * 2.6, x, y + k * 2.6], false), 1.6, LINE); }
  // The land that is only drawn, and behind him the land that has grown.
  for (const [x, k, up] of [[cx + 230 * s, 2.0, 0], [cx + 90 * s, 1.5, -40]]) b.at(x - 58 * k * s, ground - 92 * k * s + up * s, () => mark(b, 1, LINE, false), 0, k * s);
  b.at(cx - 372 * s, ground - 400 * s, () => mark(b, 1, LINE, true), 0, 4.3 * s);
  b.fill(path(`M0 ${ground - 8} C${w * 0.3} ${ground - 34} ${w * 0.6} ${ground + 16} ${w} ${ground - 12} L${w} ${h} L0 ${h} Z`), '#2f9c76').line(path(`M0 ${ground - 8} C${w * 0.3} ${ground - 34} ${w * 0.6} ${ground + 16} ${w} ${ground - 12}`), 5, LINE);
  b.at(cx - 330 * s, ground - 128 * s, () => mark(b, 3, LINE, true), 0, 1.5 * s);
  b.at(cx + 196 * s, ground - 100 * s, () => mark(b, 3, LINE, false), 0, 1.25 * s);
  // The courier believes the map.
  b.at(cx - 146 * s, ground - 372 * s, () => person(b, 0), 0, 3.35 * s);
  b.at(cx + 40 * s, ground - 118 * s, () => {
    const m = path('M-150 -62 L-76 -80 L0 -62 L76 -80 L150 -62 L150 62 L76 44 L0 62 L-76 44 L-150 62 Z');
    b.shade(m, '#04101f', 4, 12, 14, 0.5).line(m, 14, LINE).fill(m, '#2465a4').fill(path('M-76 -80 L0 -62 L0 62 L-76 44 Z M76 -80 L150 -62 L150 62 L76 44 Z'), '#184878', 0.6);
    for (const y of [-34, 2, 36]) b.line(poly([-146, y, -76, y - 17, 0, y, 76, y - 17, 146, y], false), 2.2, LINE, 0.4);
    b.at(-124, -58, () => mark(b, 1, LINE, false), 0, 0.95).at(14, -26, () => mark(b, 2, LINE, false), 0, 0.62).at(82, -62, () => mark(b, 4, LINE, false), 0, 0.6);
    b.line(flow([-40, 40, -10, 10, 40, 34, 100, 18]), 4, CORAL);
    for (const x of [-154, 154]) b.line(oval(x, 6, 18, 21), 9, LINE).fill(oval(x, 6, 18, 21), '#f3c8a0');
  }, -4, s);
}
PICS.title = { size: [W, H], scale: 1.25, draw: (b) => { scene(b, W, H, 350, 900, 1); b.fill(box(0, 880, W, 400), { from: [0, 880], to: [0, H], stops: [[0, '#0b214000'], [0.3, '#0b2140cc'], [1, '#0b2140']] }); b.grain(0.05, 1.4, 6); } };
PICS.cover = { size: [630, 500], draw: (b) => { scene(b, 630, 500, 322, 452, 1.02); b.grain(0.05, 1.4, 6); } };

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
export const drawn = (name: string): Brush => { const p = PICS[name], b = new Brush(p.size[0], p.size[1], p.scale ?? 2); p.draw(b); return b; };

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
/** Which ink, border and paper lie on the desk; what depends on them is painted anew. */
export function dress(ctx: Ctx, i: number, r: number, p: number): void {
  if (i === ink && r === rim && p === paper) return;
  ink = i; rim = r; paper = p;
  for (const n of ['sheet', 'drop', 'm1', 'm2', 'm3', 'm4']) forget(ctx, n);
}
