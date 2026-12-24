// Every picture of the game, by name. A finished picture named in FILES is used as it is; every other one is painted here by the program.
// To put a finished picture in: save it as assets/<name>.png and add `<name>: '<name>.png'` to FILES. Nothing else changes.
// The look: a ship cut open like a toy, in large flat squares without woven shades. Warm rooms, teal water laid over them, one orange diver.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { dice, Pix } from './pix';
import type { Ship } from './rules';
import { SHIPS } from './levels';

export const FILES: Record<string, string> = {};

// ───────── The colours of this game ─────────
export const DEEP = '#0a2436', SEA = '#0f4a5c', TEAL = '#17808a', FOAM = '#a6f0dc', AIR = '#ffd68a', AMBER = '#f2a23a', ORANGE = '#ff6a2b', CREAM = '#fff3d4', BRASS = '#ffc53d', HULL = '#1c1e2a';
export const INK = '#14202e';
export const W = 1280, H = 720, U = 4;
/** A room in squares. */
export const RW = 48, RH = 40;

const edge = (c: string, w = 4): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#1d6f7c', color2: '#1d6f7c', radius: 0, edge: 6, edgeColor: '#0c3a48', gloss: 0, highlight: 0, border: edge(DEEP), text: { size: 30, color: CREAM } },
  buttons: {
    primary: { color: ORANGE, color2: ORANGE, edgeColor: '#a23414', text: { color: CREAM } },
    light: { color: AIR, color2: AIR, edgeColor: '#b9782c', text: { color: INK } },
  },
  panel: { color: CREAM, color2: CREAM, radius: 0, edge: 0, highlight: 0, border: edge(DEEP) },
  panels: {
    say: { color: CREAM, color2: CREAM, radius: 0, highlight: 0, edge: 0, border: edge(DEEP) },
    dark: { color: '#0a2436e6', color2: '#0a2436e6', radius: 0, highlight: 0, edge: 0, border: edge('#0a2436') },
    veil: { color: '#071a28f2', color2: '#071a28f2', radius: 0, highlight: 0, edge: 0 },
    shelf: { color: '#b06a34', color2: '#b06a34', radius: 0, highlight: 0, edge: 6, edgeColor: '#6e3c1e', border: edge('#4a2814') },
  },
  dialog: { title: { color: INK }, text: { color: DEEP } },
};

type Draw = (p: Pix) => void;
interface Pic { size: [number, number]; draw: Draw; up?: number }
const PICS: Record<string, Pic> = {};

// ───────── Rooms: eight kinds, each in two or three arrangements ─────────

const WALL = [['#e8a25c', '#d98a48', '#8a4a2c'], ['#f0c878', '#e0ac58', '#94602c'], ['#d8a884', '#c48c6a', '#7a4a3a'], ['#c88058', '#ae6644', '#5e2e28'], ['#d8b068', '#c0924c', '#70481e'], ['#e09464', '#c8744c', '#702e2c'], ['#c8a070', '#ac8252', '#5c3e26'], ['#f0b45c', '#dc9440', '#85481e']];
function furniture(p: Pix, kind: number, v: number): void {
  const [, b, d] = WALL[kind], y = 36;
  const port = (x: number, yy: number): void => { p.oval(x, yy, 5, 5, d).oval(x, yy, 3.4, 3.4, '#2f8f96').rect(x - 2, yy - 2, 2, 1, FOAM); };
  if (kind === 0) { // cabins
    if (v === 0) { port(10, 14); p.rect(5, y - 8, 17, 4, d).rect(5, y - 11, 17, 3, '#f4e4c0').rect(5, y - 13, 5, 3, CREAM).rect(5, y - 4, 2, 4, d).rect(20, y - 4, 2, 4, d); }
    else if (v === 1) { p.rect(6, 9, 13, 10, d).rect(7, 10, 11, 8, '#7fb8a0').poly([7, 18, 12, 12, 18, 18], '#4f8a78'); p.rect(7, y - 9, 12, 2, d).rect(8, y - 7, 2, 7, d).rect(16, y - 7, 2, 7, d).rect(11, y - 13, 4, 4, '#c8503c'); }
    else { port(12, 15); p.rect(6, y - 14, 10, 14, d).rect(7, y - 13, 8, 5, b).rect(7, y - 7, 8, 6, b).rect(10, y - 11, 2, 1, BRASS).rect(10, y - 5, 2, 1, BRASS); }
  } else if (kind === 1) { // the galley
    if (v === 0) { for (let i = 0; i < 4; i++) p.rect(6 + i * 5, 8, 1, 3, d).oval(6 + i * 5, 13, 2, 2.4, i % 2 ? '#b84c34' : '#6a6a78'); p.rect(4, 7, 20, 1, d).rect(5, y - 11, 18, 11, d).rect(6, y - 9, 7, 6, INK).rect(8, y - 7, 3, 3, AMBER).rect(15, y - 9, 6, 2, '#6a6a78'); }
    else if (v === 1) { p.rect(5, 10, 18, 2, d).rect(5, 19, 18, 2, d); for (let i = 0; i < 5; i++) p.rect(6 + i * 3.4, 6 + i % 2, 2, 4 - i % 2, i % 2 ? CREAM : '#6fa8a0').rect(6 + i * 3.4, 15, 2, 4, i % 2 ? '#c8503c' : CREAM); p.rect(7, y - 7, 13, 7, d).rect(8, y - 6, 11, 2, b); }
    else { p.rect(5, y - 10, 18, 2, d).rect(7, y - 8, 2, 8, d).rect(19, y - 8, 2, 8, d).oval(13, y - 13, 4, 3, '#6a6a78').rect(12, y - 17, 2, 2, '#6a6a78').rect(6, 10, 14, 1, d).rect(8, 11, 2, 7, '#c8503c').rect(14, 11, 2, 6, CREAM); }
  } else if (kind === 2) { // the corridor
    p.rect(2, 24, 44, 2, d); if (v === 0) { p.rect(8, 9, 10, 8, d).rect(9, 10, 8, 6, CREAM).rect(10, 12, 6, 1, d).rect(10, 14, 4, 1, d); } else if (v === 1) { p.oval(13, 14, 5, 5, '#c8503c').oval(13, 14, 2.6, 2.6, '#d8a884').rect(8, 13, 2, 2, CREAM).rect(16, 13, 2, 2, CREAM); } else { p.rect(10, 6, 1, 4, d).poly([6, 15, 8, 10, 13, 10, 15, 15], AMBER).rect(8, 15, 5, 1, CREAM); }
    p.rect(6, y - 5, 14, 5, b).rect(6, y - 5, 14, 1, d);
  } else if (kind === 3) { // boilers
    if (v === 0) { p.oval(14, 24, 10, 10, d).oval(14, 24, 8, 8, '#8a4a40').rect(9, 21, 10, 7, INK).rect(11, 23, 6, 3, ORANGE).rect(12, 5, 4, 10, d); }
    else if (v === 1) { p.rect(4, 12, 24, 3, d).rect(8, 5, 3, 24, d).rect(18, 12, 3, 20, d).oval(20, 20, 5, 5, CREAM).oval(20, 20, 4, 4, '#f4e4c0').line(20, 20, 22, 17, '#c03c2c').rect(7, 22, 5, 3, '#c8503c'); }
    else { p.rect(5, y - 12, 18, 12, d).weave(6, y - 11, 16, 10, INK, 8).rect(8, 8, 12, 3, d).rect(10, 11, 2, 9, d).rect(16, 11, 2, 9, d); }
  } else if (kind === 4) { // stores
    const crate = (x: number, yy: number, q: number): void => { p.rect(x, yy, q, q, d).rect(x + 1, yy + 1, q - 2, q - 2, b).line(x + 1, yy + 1, x + q - 2, yy + q - 2, d); };
    if (v === 0) { crate(5, y - 11, 11); crate(16, y - 8, 8); crate(7, y - 19, 8); } else if (v === 1) { p.oval(10, y - 7, 5, 7, d).oval(10, y - 7, 4, 7, '#a86a38').rect(5, y - 9, 10, 1, HULL).oval(20, y - 5, 4, 5, d).rect(16, y - 6, 8, 1, HULL); p.rect(5, 8, 18, 2, d).rect(7, 4, 4, 4, '#6fa8a0').rect(14, 3, 6, 5, '#c8503c'); } else { crate(4, y - 9, 9); p.poly([15, y, 17, y - 9, 22, y - 9, 24, y], '#e4d0a0').rect(17, y - 10, 5, 1, d); p.rect(6, 9, 16, 1, d).oval(10, 13, 3, 3, AMBER).oval(18, 13, 3, 3, AMBER); }
  } else if (kind === 5) { // the captain
    if (v === 0) { p.rect(5, 6, 18, 12, d).rect(6, 7, 16, 10, '#e8d8a8').poly([8, 15, 11, 9, 15, 12, 19, 9, 20, 15], '#7fb8a0').line(9, 14, 19, 11, '#c03c2c'); p.rect(5, y - 10, 17, 3, d).rect(6, y - 7, 3, 7, d).rect(18, y - 7, 3, 7, d).rect(9, y - 12, 6, 2, CREAM); }
    else if (v === 1) { port(11, 13); p.rect(5, y - 17, 13, 17, d); for (let i = 0; i < 3; i++) for (let k = 0; k < 5; k++) p.rect(6 + k * 2.3, y - 16 + i * 5.4, 2, 4, ['#c8503c', '#6fa8a0', CREAM, AMBER, '#8a5a8a'][(i + k) % 5]); }
    else { p.oval(12, 14, 6, 6, d).oval(12, 14, 4.6, 4.6, CREAM).rect(12, 10, 1, 5, INK).rect(12, 14, 3, 1, INK); p.rect(7, y - 8, 13, 8, '#a83c34').rect(5, y - 12, 4, 12, '#8a2c2c').rect(7, y - 5, 13, 1, '#8a2c2c'); }
  } else if (kind === 6) { // the hold
    for (const x of [3, 25]) p.poly([x, 3, x + 3, 3, x + 6, y, x + 3, y], d);
    if (v === 0) { p.rect(9, y - 9, 14, 9, d).rect(10, y - 8, 12, 7, '#8a9a5a').rect(12, y - 6, 8, 1, CREAM); } else if (v === 1) { p.oval(16, y - 6, 6, 6, HULL).oval(16, y - 6, 3, 3, b); p.rect(12, 6, 1, 8, d).rect(11, 14, 3, 2, d).rect(10, 16, 1, 3, d); } else { p.rect(8, y - 6, 15, 6, '#c8503c').rect(8, y - 12, 15, 5, '#6fa8a0').rect(14, y - 12, 3, 12, CREAM); }
  } else { // the wheelhouse
    p.rect(3, 6, 26, 12, d).rect(4, 7, 11, 10, '#2f8f96').rect(16, 7, 12, 10, '#2f8f96').rect(5, 8, 4, 1, FOAM).rect(17, 8, 4, 1, FOAM);
    if (v === 0) { p.ring(14, y - 9, 6, d, 2).line(8, y - 9, 20, y - 9, d).line(14, y - 15, 14, y - 3, d).rect(13, y - 4, 3, 4, d); } else if (v === 1) { p.rect(9, y - 12, 9, 12, d).oval(13.5, y - 12, 5, 3, BRASS).rect(13, y - 15, 1, 3, '#c03c2c'); } else { p.rect(6, y - 9, 19, 9, d).rect(8, y - 7, 4, 3, '#7fd0a8').rect(14, y - 7, 2, 2, '#c8503c').rect(18, y - 7, 2, 2, BRASS).rect(22, y - 7, 2, 2, CREAM); }
  }
}
/** The place of the ship's rooms in its picture. */
export const SHIP_X = 14, SHIP_Y = 14;
/** The whole ship cut open. Ways that are always open are gaps in the walls; doors are actors of their own. */
function shipPicture(p: Pix, s: Ship, kind: number): void {
  const w = s.cols * RW, h = s.rows * RH, [a, b, d] = WALL[kind], x0 = SHIP_X, y0 = SHIP_Y;
  // The hull: bow on the right, a little railing on deck, weed on the keel.
  p.poly([x0 - 7, y0 - 5, x0 + w + 13, y0 - 5, x0 + w + 6, y0 + h * 0.6, x0 + w + 1, y0 + h + 7, x0 + 2, y0 + h + 7, x0 - 7, y0 + h - 4], '#a83a2c').rect(x0 - 7, y0 - 5, w + 19, 3, CREAM);
  p.poly([x0 - 7, y0 + h * 0.62, x0 + w + 6, y0 + h * 0.62, x0 + w + 1, y0 + h + 7, x0 + 2, y0 + h + 7, x0 - 7, y0 + h - 4], '#7a2a2a');
  for (let x = x0 - 4; x < x0 + w + 8; x += 12) p.rect(x, y0 - 12, 2, 7, CREAM); p.rect(x0 - 6, y0 - 12, w + 15, 1, CREAM);
  const r = dice(kind * 31 + s.rows * 7 + s.cols);
  for (let i = 0; i < 9; i++) { const x = x0 + r() * w, q = 2 + r() * 5; p.rect(x, y0 + h + 7 - q, 2, q, '#3f8f5a').rect(x + 2, y0 + h + 5 - q, 1, q, '#2f7450'); }
  p.rect(x0 - 3, y0 - 3, w + 6, h + 6, HULL);
  for (let i = 0; i < s.rows * s.cols; i++) {
    const cx = x0 + (i % s.cols) * RW, cy = y0 + Math.floor(i / s.cols) * RH, seed = Math.floor(dice(i * 17 + kind * 5 + s.least)() * 3);
    p.rect(cx, cy, RW, RH, a).rect(cx, cy + 25, RW, RH - 25, b).rect(cx, cy, RW, 3, d);
    for (let k = 0; k < 6; k++) p.rect(cx + 4 + k * 8, cy + 3, 1, 33, b);
    p.at(cx, cy, () => furniture(p, kind, seed));
    // The mark for breathing: three shares of twelve.
    p.rect(cx + 2, cy + 11, 4, 1, CREAM).rect(cx + RW - 6, cy + 11, 4, 1, CREAM);
  }
  // Walls and decks, then the gaps.
  for (let c = 1; c < s.cols; c++) p.rect(x0 + c * RW - 2, y0, 4, h, HULL);
  for (let q = 1; q <= s.rows; q++) p.rect(x0, y0 + q * RH - 4, w, 4, HULL).rect(x0, y0 + q * RH - 4, w, 1, '#5a4a4a');
  for (const v of s.ways) {
    const c = v.a % s.cols, q = Math.floor(v.a / s.cols), side = v.b === v.a + 1;
    if (v.door >= 0) continue;
    if (side) p.rect(x0 + (c + 1) * RW - 2, y0 + q * RH + 3, 4, RH - 7, b).rect(x0 + (c + 1) * RW - 3, y0 + q * RH + 3, 1, RH - 7, d).rect(x0 + (c + 1) * RW + 2, y0 + q * RH + 3, 1, RH - 7, d);
    else { p.rect(x0 + c * RW + 29, y0 + (q + 1) * RH - 4, 14, 7, b).rect(x0 + c * RW + 28, y0 + (q + 1) * RH - 4, 1, 4, CREAM).rect(x0 + c * RW + 43, y0 + (q + 1) * RH - 4, 1, 4, CREAM); ladder(p, x0 + c * RW + 32, y0 + (q + 1) * RH - 4, RH); }
  }
  for (const v of s.ways) if (v.door >= 0 && v.b !== v.a + 1) ladder(p, x0 + (v.a % s.cols) * RW + 32, y0 + Math.floor(v.b / s.cols) * RH + 2, RH - 6);
}
function ladder(p: Pix, x: number, y: number, h: number): void { p.rect(x, y, 1, h, '#f4e4c0').rect(x + 7, y, 1, h, '#f4e4c0'); for (let i = 2; i < h; i += 5) p.rect(x + 1, y + i, 6, 1, '#f4e4c0'); }
SHIPS.forEach((s, i) => { PICS['ship' + i] = { size: [s.cols * RW + 34, s.rows * RH + 26], draw: (p) => shipPicture(p, s, Math.floor(i / 3)) }; });

// ───────── Doors ─────────

PICS.doorShut = { size: [12, 36], draw: (p) => { p.rect(2, 0, 8, 36, '#7a4a14').rect(3, 1, 6, 34, BRASS).rect(3, 1, 2, 34, '#ffe08a').rect(3, 6, 6, 1, '#b87818').rect(3, 28, 6, 1, '#b87818').oval(6, 17, 5, 5, '#c03c2c').oval(6, 17, 2.4, 2.4, BRASS).rect(5, 12, 2, 11, '#c03c2c').rect(1, 16, 11, 2, '#c03c2c'); } };
PICS.doorOpen = { size: [12, 36], draw: (p) => { p.rect(2, 0, 2, 36, BRASS).rect(8, 0, 2, 36, BRASS).rect(2, 0, 8, 3, BRASS).rect(2, 33, 8, 3, '#b87818').rect(4, 3, 4, 30, '#ffe9b4').rect(0, 14, 3, 7, '#c03c2c').rect(9, 14, 3, 7, '#c03c2c'); } };
PICS.hatchShut = { size: [22, 12], draw: (p) => { p.rect(0, 3, 22, 7, '#7a4a14').rect(1, 4, 20, 5, BRASS).rect(1, 4, 20, 1, '#ffe08a').oval(11, 6, 5, 4.4, '#c03c2c').oval(11, 6, 2.4, 2, BRASS).rect(5, 5, 13, 2, '#c03c2c'); } };
PICS.hatchOpen = { size: [22, 12], draw: (p) => { p.rect(0, 3, 4, 7, BRASS).rect(18, 3, 4, 7, BRASS).rect(4, 3, 14, 7, '#ffe9b4').rect(0, 0, 4, 3, '#c03c2c').rect(18, 0, 4, 3, '#c03c2c'); for (let i = 0; i < 2; i++) p.rect(8, 4 + i * 4, 6, 1, '#b87818'); } };

// ───────── The diver, 24 x 30 ─────────

function diver(p: Pix, k: 'stand' | 'swim' | 'up' | 'walk', pail: boolean): void {
  if (k === 'swim') {
    p.rect(1, 13, 7, 3, '#c8461a').rect(1, 19, 7, 3, '#c8461a').rect(0, 12, 2, 5, HULL).rect(0, 18, 2, 5, HULL).rect(6, 11, 9, 11, ORANGE).rect(8, 8, 6, 4, '#c8a040').rect(14, 18, 6, 3, ORANGE);
    p.oval(17, 13, 6, 6, BRASS).oval(19, 13, 3.6, 3.6, '#2f8f96').rect(18, 11, 2, 1, FOAM).rect(18, 14, 1, 1, INK).rect(21, 14, 1, 1, INK);
  } else {
    const w = k === 'walk' ? 2 : 0;
    p.rect(8 - w, 23, 4, 6, '#c8461a').rect(13 + w, 23, 4, 6, '#c8461a').rect(6 - w, 28, 6, 2, HULL).rect(13 + w, 28, 6, 2, HULL).rect(7, 13, 11, 11, ORANGE).rect(7, 18, 11, 2, HULL).rect(12, 18, 2, 2, BRASS).rect(4, 14, 3, 8, ORANGE).rect(18, 14, 3, 8, ORANGE).rect(4, 21, 3, 2, CREAM).rect(18, 21, 3, 2, CREAM);
    const y = k === 'up' ? 6 : 7;
    p.oval(12, y, 7, 7, BRASS).oval(12, y + (k === 'up' ? -1 : 0), 4.6, 4.6, '#f4c49c').rect(9, y - (k === 'up' ? 3 : 1), 2, 2, INK).rect(14, y - (k === 'up' ? 3 : 1), 2, 2, INK).rect(11, y + (k === 'up' ? 1 : 2), 3, 1, '#a03c2c').rect(8, y - 4, 8, 1, '#6a3a24');
    if (k === 'up') p.rect(3, 8, 3, 8, ORANGE).rect(19, 8, 3, 8, ORANGE).rect(3, 6, 3, 2, CREAM).rect(19, 6, 3, 2, CREAM);
  }
  if (pail) p.rect(17, 19, 7, 7, '#8fb8c0').rect(17, 19, 7, 1, CREAM).rect(18, 17, 5, 2, '#d0e8e8');
}
for (const k of ['stand', 'swim', 'up', 'walk'] as const) for (const b of [0, 1]) PICS[k + (b ? 'Pail' : '')] = { size: [25, 31], draw: (p) => diver(p, k, !!b) };

// ───────── Small signs ─────────

PICS.bubble = { size: [8, 8], draw: (p) => { p.oval(3.5, 3.5, 3.4, 3.4, FOAM).oval(3.5, 3.5, 2.2, 2.2, '#5fc4c0').rect(2, 2, 2, 1, '#ffffff'); } };
PICS.airBubble = { size: [10, 10], draw: (p) => { p.oval(4.5, 4.5, 4.4, 4.4, '#fff3c4').oval(4.5, 4.5, 3.2, 3.2, AIR).rect(3, 2, 2, 1, '#ffffff'); } };
PICS.breath = { size: [12, 12], draw: (p) => { p.oval(5.5, 5.5, 5.4, 5.4, INK).oval(5.5, 5.5, 4.4, 4.4, '#ffe9a8').oval(5.5, 5.5, 3, 3, AMBER).rect(4, 3, 2, 1, '#ffffff'); } };
PICS.noBreath = { size: [12, 12], draw: (p) => { p.oval(5.5, 5.5, 5.4, 5.4, INK).oval(5.5, 5.5, 4.2, 4.2, '#1d5a68'); } };
PICS.exit = { size: [16, 26], draw: (p) => { p.rect(2, 8, 1, 18, CREAM).rect(13, 8, 1, 18, CREAM); for (let i = 10; i < 26; i += 4) p.rect(3, i, 10, 1, CREAM); p.poly([8, 0, 14, 7, 10, 7, 10, 11, 6, 11, 6, 7, 2, 7], '#58d68a'); } };
PICS.exitDim = { size: [16, 26], draw: (p) => { p.rect(2, 8, 1, 18, '#d8c8a8').rect(13, 8, 1, 18, '#d8c8a8'); for (let i = 10; i < 26; i += 4) p.rect(3, i, 10, 1, '#d8c8a8'); p.poly([8, 0, 14, 7, 10, 7, 10, 11, 6, 11, 6, 7, 2, 7], '#3a6a68'); } };
PICS.finger = { size: [16, 18], draw: (p) => { p.map(1, 0, ['...aa.........', '...aa.........', '...aa.........', '...aa.........', '...aaaa.......', '...aaaaaaa....', '...aaaaaaaaa..', '.aaaaaaaaaaaa.', 'aaaaaaaaaaaaa.', 'aaaaaaaaaaaaa.', '.aaaaaaaaaaaa.', '..aaaaaaaaaa..', '...aaaaaaaaa..', '....aaaaaaa...'], { a: '#ffffff' }); p.edge(INK); } };
PICS.go = { size: [12, 12], draw: (p) => { p.poly([2, 1, 10, 6, 2, 11], '#ffffff'); p.edge(INK); } };
PICS.bead = { size: [14, 14], draw: (p) => { p.oval(6.5, 6.5, 6.4, 6.4, INK); for (let i = 0; i < 5; i++) { const a = i * 1.257 - 1.57; p.oval(6.5 + Math.cos(a) * 3.2, 6.5 + Math.sin(a) * 3.2, 2, 2, '#ffd9e0'); } p.oval(6.5, 6.5, 1.8, 1.8, '#f07a8a'); } };
PICS.noBead = { size: [14, 14], draw: (p) => { p.oval(6.5, 6.5, 6.4, 6.4, '#0a243680').ring(6.5, 6.5, 5, '#3f7a86'); } };
const icon = (n: string, d: Draw): void => { PICS[n] = { size: [16, 16], draw: d }; };
const C = CREAM;
icon('menu', (p) => { for (const y of [3, 7, 11]) p.rect(2, y, 12, 2, C); });
icon('back', (p) => { for (let i = 0; i < 6; i++) p.rect(10 - i, 2 + i, 2, 1, C).rect(10 - i, 13 - i, 2, 1, C); });
icon('undo', (p) => { p.poly([1, 6, 7, 1, 7, 11], C).rect(6, 5, 6, 2, C).rect(11, 6, 2, 6, C).rect(6, 11, 6, 2, C); });
icon('again', (p) => { p.ring(8, 8, 5, C, 2).rect(10, 1, 5, 5, '#1d6f7c').poly([9, 0, 14, 4, 9, 8], C); });
icon('rope', (p) => { for (let i = 0; i < 14; i += 2) p.rect(7 + (i % 4 ? 1 : 0), i, 2, 2, C); p.ring(8, 12, 3, BRASS); });
icon('pail', (p) => { p.poly([2, 5, 14, 5, 12, 15, 4, 15], '#8fb8c0').rect(2, 5, 12, 1, C).ring(8, 5, 5, C).rect(3, 6, 10, 2, '#2f6a74'); });
icon('pailFull', (p) => { p.poly([2, 5, 14, 5, 12, 15, 4, 15], '#8fb8c0').rect(2, 5, 12, 1, C).ring(8, 5, 5, C).oval(8, 4, 5, 3, AIR).rect(3, 6, 10, 2, AIR); });
icon('eye', (p) => { p.oval(8, 8, 7, 4, C).oval(8, 8, 2.4, 2.4, INK); });
icon('forth', (p) => { for (let i = 0; i < 6; i++) p.rect(4 + i, 2 + i, 2, 1, C).rect(4 + i, 13 - i, 2, 1, C); });
icon('gaugeSign', (p) => { p.rect(5, 1, 6, 14, C).rect(6, 2, 4, 12, SEA).rect(6, 2, 4, 5, AIR).rect(12, 3, 2, 1, C).rect(12, 7, 2, 1, C).rect(12, 11, 2, 1, C); });
icon('lampSign', (p) => { p.rect(2, 5, 6, 7, BRASS).rect(8, 4, 2, 9, C).poly([10, 5, 15, 1, 15, 15, 10, 12], '#ffe9a8'); });
icon('lightsSign', (p) => { p.line(0, 3, 8, 7, C).line(8, 7, 15, 3, C); for (const [x, y, c] of [[2, 6, ORANGE], [7, 9, BRASS], [12, 7, '#58d68a']] as [number, number, string][]) p.oval(x, y, 2, 2.6, c); });
icon('tick', (p) => { for (let i = 0; i < 4; i++) p.rect(2 + i, 7 + i, 2, 2, '#58d68a'); for (let i = 0; i < 7; i++) p.rect(6 + i, 10 - i, 2, 2, '#58d68a'); });
icon('shedSign', (p) => { p.poly([0, 7, 8, 1, 16, 7], ORANGE).rect(2, 7, 12, 8, C).rect(6, 9, 4, 6, '#8a4a2c'); });

// ───────── Twenty-four things, 20 x 20 ─────────

const R = '#c8503c', G = '#4f9a80', B = '#4a78a8', D = '#5a3420', Y = BRASS;
const THING: Draw[] = [
  (p) => { p.rect(1, 5, 6, 11, R).rect(13, 5, 6, 11, R).rect(7, 6, 6, 9, D); for (let i = 0; i < 3; i++) p.rect(7 + i * 2, 6, 1, 9, C); p.rect(2, 7, 1, 7, C).rect(4, 7, 1, 7, C).rect(15, 8, 3, 1, Y).rect(15, 11, 3, 1, Y); },
  (p) => { p.rect(2, 7, 16, 10, '#a86a38').rect(2, 7, 16, 2, D).rect(4, 11, 5, 4, C).rect(11, 11, 5, 4, C).rect(6, 3, 1, 4, G).rect(4, 2, 2, 2, G).rect(7, 1, 3, 2, G); },
  (p) => { p.oval(10, 11, 7, 6, B).oval(13, 6, 4, 4, B).rect(16, 6, 3, 2, Y).rect(13, 5, 2, 2, INK).oval(8, 11, 4, 3, '#7fb0d8').rect(8, 17, 1, 2, D).rect(12, 17, 1, 2, D).rect(3, 8, 2, 1, C); },
  (p) => { p.rect(3, 3, 6, 14, R).rect(3, 6, 6, 2, C).rect(3, 11, 6, 2, C).rect(3, 17, 1, 2, R).rect(5, 17, 1, 2, R).rect(7, 17, 1, 2, R).oval(14, 13, 4, 4, G).line(11, 10, 18, 3, D).line(9, 6, 14, 9, R); },
  (p) => { p.rect(5, 15, 11, 3, D).rect(6, 13, 9, 2, C).poly([7, 13, 8, 7, 5, 8, 4, 6, 9, 2, 12, 2, 15, 7, 14, 13], C).rect(9, 4, 1, 1, INK).rect(12, 3, 2, 6, '#d8b890'); },
  (p) => { p.poly([5, 14, 6, 6, 8, 4, 12, 4, 14, 6, 15, 14], Y).rect(3, 14, 14, 2, '#c88a20').rect(9, 2, 2, 2, D).oval(10, 17, 2, 1.6, D).rect(7, 6, 1, 7, '#ffe9a8'); },
  (p) => { p.oval(14, 5, 4, 4, '#c88a50').oval(14, 5, 2.4, 2.4, '#a86a38').line(11, 8, 3, 17, '#c88a50').line(12, 8, 4, 17, '#c88a50').line(11, 9, 3, 18, '#a86a38'); },
  (p) => { for (let i = 0; i < 3; i++) p.rect(3 + i, 4 + i * 2, 12, 12, i % 2 ? '#e4d0a0' : C); p.rect(7, 10, 8, 1, R).rect(7, 12, 6, 1, D).rect(7, 14, 7, 1, D); },
  (p) => { p.poly([10, 2, 2, 11, 18, 11], R).poly([10, 2, 7, 11, 13, 11], '#e88068').rect(10, 11, 1, 6, D).rect(10, 17, 4, 1, D).rect(13, 15, 1, 2, D).rect(10, 1, 1, 2, D); },
  (p) => { p.rect(3, 5, 14, 2, B).rect(3, 7, 2, 7, B).rect(15, 7, 2, 7, B).rect(5, 11, 10, 2, C).oval(4, 16, 2, 2, D).oval(16, 16, 2, 2, D).rect(8, 3, 4, 2, R); },
  (p) => { p.rect(2, 5, 16, 11, INK).rect(3, 6, 14, 6, C).oval(7, 9, 2, 2, INK).oval(13, 9, 2, 2, INK).rect(4, 7, 12, 1, R).rect(6, 13, 8, 2, '#5a6a78'); },
  (p) => { p.rect(2, 5, 16, 11, C).line(2, 5, 10, 11, '#b89a70').line(17, 5, 10, 11, '#b89a70').oval(10, 11, 2, 2, R).rect(14, 13, 3, 2, B); },
  (p) => { p.poly([2, 12, 12, 5, 14, 8, 4, 15], Y).poly([12, 5, 16, 2, 18, 6, 14, 8], D).rect(3, 13, 2, 2, INK).rect(9, 13, 1, 5, D).line(9, 13, 6, 18, D).line(10, 13, 13, 18, D); },
  (p) => { p.rect(2, 7, 16, 7, '#8fb8c0').rect(2, 7, 16, 2, C).rect(2, 13, 16, 1, '#4a6a74'); for (let i = 0; i < 6; i++) p.rect(4 + i * 2, 10, 1, 2, INK); },
  (p) => { p.rect(3, 4, 13, 13, G).rect(5, 6, 9, 4, C).rect(6, 7, 7, 1, INK).rect(5, 12, 9, 1, C).rect(5, 14, 6, 1, C).rect(16, 5, 1, 13, '#2f6a54'); },
  (p) => { p.rect(5, 6, 9, 12, R).rect(5, 6, 9, 2, C).rect(6, 3, 7, 3, D).rect(14, 8, 3, 1, D).rect(16, 8, 1, 6, D).rect(14, 13, 3, 1, D).rect(7, 10, 2, 6, '#e88068'); },
  (p) => { p.poly([1, 14, 3, 7, 6, 7, 7, 12, 10, 14, 10, 16, 1, 16], R).poly([10, 11, 12, 4, 15, 4, 16, 9, 19, 11, 19, 13, 10, 13], R).rect(3, 8, 3, 1, C).rect(12, 5, 3, 1, C); },
  (p) => { p.rect(2, 7, 16, 10, C).rect(7, 4, 6, 3, D).rect(8, 5, 4, 2, C).rect(8, 8, 4, 8, G).rect(6, 10, 8, 4, G).rect(2, 16, 16, 1, '#c8b890'); },
  (p) => { p.oval(9, 12, 7, 5, '#c88a50').oval(14, 6, 3.6, 3.6, '#c88a50').rect(17, 6, 3, 2, ORANGE).rect(14, 5, 1, 1, INK).rect(5, 10, 6, 1, D).rect(5, 13, 7, 1, D).rect(2, 8, 2, 3, '#c88a50'); },
  (p) => { p.poly([3, 14, 13, 3, 17, 7, 7, 18], '#e4d0a0').poly([13, 3, 15, 1, 19, 5, 17, 7], D).line(6, 14, 13, 7, B).rect(8, 9, 2, 2, G); },
  (p) => { p.rect(4, 2, 12, 2, D).rect(4, 16, 12, 2, D).poly([5, 4, 15, 4, 11, 10, 15, 16, 5, 16, 9, 10], '#c8e8e4').poly([7, 6, 13, 6, 10, 9], AMBER).poly([6, 16, 10, 12, 14, 16], AMBER); },
  (p) => { p.poly([1, 6, 19, 6, 15, 14, 5, 14], '#e4d0a0').poly([1, 6, 5, 14, 3, 13, 0, 7], D).line(1, 6, 0, 2, D).line(18, 6, 19, 2, D); for (let i = 0; i < 5; i++) p.line(3 + i * 3.4, 7, 6 + i * 2, 13, R); },
  (p) => { p.ring(10, 10, 8, B, 4).rect(9, 0, 2, 4, D).rect(9, 16, 2, 4, D).rect(0, 9, 4, 2, D).rect(16, 9, 4, 2, D); for (let i = 0; i < 8; i++) p.rect(10 + Math.cos(i * 0.785) * 6.6, 10 + Math.sin(i * 0.785) * 6.6, 1, 1, C); },
  (p) => { p.rect(1, 6, 18, 8, B).rect(1, 6, 18, 1, C).rect(1, 13, 18, 1, C).rect(3, 8, 2, 4, C).rect(6, 8, 3, 1, C).rect(6, 10, 3, 1, C).rect(11, 8, 1, 4, C).rect(14, 8, 3, 4, C).rect(15, 9, 1, 2, B).rect(2, 4, 1, 2, D).rect(17, 4, 1, 2, D); },
];
THING.forEach((f, i) => { PICS['thing' + i] = { size: [22, 22], draw: (p) => { p.at(1, 1, () => f(p)); p.edge(INK); } }; });

// ───────── Twelve passengers, seen in the boat: 22 x 26 ─────────

/** Hair, coat, skin, and what is special. */
const FOLK: [string, string, string, number][] = [['#2a2030', '#c8503c', '#f4c49c', 1], ['#f0ece0', '#2f5a8a', '#eab890', 2], ['#7a4a2c', '#4f9a80', '#f4c49c', 3], ['#c8c4d0', '#8a5a8a', '#eab890', 4], ['#1c1c28', '#f2a23a', '#c88a60', 5], ['#c86a30', '#5a7a4a', '#f8d4b4', 6], ['#4a3a34', '#f4e4c0', '#eab890', 7], ['#20283a', '#4a78a8', '#d89c70', 8], ['#e8d090', '#b84c6a', '#f8d4b4', 9], ['#8a8a94', '#5a6a78', '#c88a60', 10], ['#3a2a20', '#7fb8a0', '#a86a44', 11], ['#a0522c', '#d8b068', '#f4c49c', 12]];
FOLK.forEach(([hair, coat, skin, k], i) => { for (const g of [0, 1]) PICS[(g ? 'glad' : 'who') + i] = { size: [24, 28], draw: (p) => { p.at(1, 2, () => {
  p.poly([2, 26, 4, 16, 18, 16, 20, 26], coat).rect(6, 4, 10, 12, skin).rect(5, 2, 12, 4, hair).rect(5, 4, 2, 6, hair).rect(15, 4, 2, 6, hair);
  if (k === 1) p.rect(4, 4, 2, 13, hair).rect(16, 4, 2, 13, hair).rect(9, 17, 4, 2, CREAM);
  if (k === 2) p.rect(4, 1, 14, 3, '#1c2a3a').rect(3, 4, 16, 1, '#1c2a3a').rect(10, 1, 2, 2, BRASS).rect(6, 12, 10, 5, hair);
  if (k === 3) p.rect(8, 0, 6, 2, hair).rect(9, 17, 1, 8, CREAM).rect(13, 17, 1, 8, CREAM);
  if (k === 4) p.oval(11, 0, 3, 2, hair).rect(7, 8, 3, 3, INK).rect(12, 8, 3, 3, INK).rect(8, 9, 1, 1, C).rect(13, 9, 1, 1, C);
  if (k === 5) p.rect(3, 3, 16, 3, R).rect(17, 5, 3, 5, R);
  if (k === 6) for (let q = 0; q < 5; q++) p.rect(4 + q * 3, 1 - q % 2, 3, 3, hair);
  if (k === 7) p.rect(4, 0, 14, 4, C).rect(5, 4, 12, 1, '#d8c8a8').rect(8, 13, 6, 1, hair);
  if (k === 8) p.rect(3, 5, 2, 6, BRASS).rect(17, 5, 2, 6, BRASS).rect(5, 1, 12, 1, BRASS);
  if (k === 9) p.rect(3, 3, 3, 8, hair).rect(16, 3, 3, 8, hair).rect(3, 2, 3, 2, R).rect(16, 2, 3, 2, R);
  if (k === 10) p.rect(6, 12, 10, 4, hair).rect(7, 7, 3, 1, hair).rect(12, 7, 3, 1, hair);
  if (k === 11) p.rect(4, 0, 14, 5, G).rect(9, -1, 4, 2, G);
  if (k === 12) p.poly([1, 5, 11, -3, 21, 5], '#e4d0a0').rect(1, 5, 20, 1, '#a88a50');
  if (![4].includes(k)) { if (g) p.rect(8, 9, 2, 1, INK).rect(13, 9, 2, 1, INK); else p.rect(8, 8, 2, 2, INK).rect(13, 8, 2, 2, INK); }
  if (g) p.rect(9, 12, 4, 1, '#a03c2c').rect(10, 13, 2, 1, '#a03c2c'); else if (k !== 2 && k !== 10) p.rect(10, 12, 3, 1, '#a0604c');
}); p.edge(INK); } }; });

// ───────── The sea, title, cover ─────────

function sea(p: Pix, w: number, h: number, top: number): void {
  if (top > 0) { p.rect(0, 0, w, top, '#ffe2a8').rect(0, top * 0.55, w, top * 0.45, '#ffcf8a').oval(w * 0.8, top * 0.55, 9, 9, '#fff6dc'); for (const [x, y, q] of [[0.08, 0.3, 30], [0.42, 0.2, 40], [0.6, 0.45, 22]]) p.rect(w * x, top * y, q, 2, '#fff6dc').rect(w * x + 5, top * y - 2, q * 0.6, 2, '#fff6dc'); p.rect(0, top - 5, w, 5, '#7fb09a').poly([0, top - 5, w * 0.1, top - 13, w * 0.24, top - 5], '#6a9a84').poly([w * 0.6, top - 5, w * 0.78, top - 11, w, top - 5], '#6a9a84'); }
  const bands = ['#2f9a9c', '#1f8088', '#176a76', '#125666', '#0e4456', '#0b3448'], n = bands.length;
  for (let i = 0; i < n; i++) p.rect(0, top + (h - top) * (i / n) ** 0.9, w, h, bands[i]);
  if (top > 0) for (let x = 0; x < w; x += 9) p.rect(x, top, 5, 1, C).rect(x + 4, top + 2, 4, 1, FOAM);
  for (const [x, q] of [[0.18, 16], [0.36, 10], [0.63, 20], [0.86, 12]]) p.poly([w * x, top, w * x + q, top, w * x + q - h * 0.3, h, w * x - h * 0.3 - q * 0.6, h], '#ffffff0e');
  const r = dice(w + h);
  p.poly([0, h, 0, h - 10, w * 0.2, h - 14, w * 0.45, h - 7, w * 0.7, h - 12, w, h - 8, w, h], '#c8a468').rect(0, h - 4, w, 4, '#a8844e');
  for (let i = 0; i < 26; i++) { const x = r() * w, q = 5 + r() * 14; p.rect(x, h - 7 - q, 2, q, i % 2 ? '#3f8f5a' : '#2f7450').rect(x + 2, h - 9 - q * 0.6, 1, q * 0.6, '#57a86c'); }
  for (let i = 0; i < 7; i++) { const x = r() * w, y = top + 20 + r() * (h - top - 50), c = i % 2 ? ORANGE : FOAM; p.oval(x, y, 3.4, 2, c).poly([x - 3, y, x - 6, y - 2, x - 6, y + 2], c).rect(x + 1, y - 1, 1, 1, INK); }
}
PICS.sea = { size: [320, 180], draw: (p) => sea(p, 320, 180, 0) };
PICS.coast = { size: [320, 180], draw: (p) => sea(p, 320, 180, 62) };
function boat(p: Pix, x: number, y: number): void { p.poly([x, y, x + 64, y, x + 56, y + 10, x + 7, y + 10], '#f4f0e4').rect(x, y, 64, 2, ORANGE).rect(x + 4, y + 8, 52, 2, '#b84c34').rect(x + 40, y - 13, 1, 13, D).rect(x + 41, y - 13, 9, 5, ORANGE); }
PICS.boat = { size: [66, 26], draw: (p) => boat(p, 1, 14) };
function toyShip(p: Pix, x: number, y: number): void {
  // A little ferry with six rooms, some with warm air in the upper part.
  p.poly([x - 6, y, x + 122, y, x + 112, y + 50, x + 6, y + 50], '#a83a2c').rect(x - 6, y, 128, 3, C).rect(x + 30, y - 22, 56, 22, HULL).rect(x + 32, y - 20, 25, 18, '#f0b45c').rect(x + 59, y - 20, 25, 18, '#17808a').rect(x + 66, y - 36, 12, 14, ORANGE).rect(x + 66, y - 33, 12, 3, C);
  const lv = [0.7, 0, 1, 0.35, 0, 0.5, 0, 0];
  for (let i = 0; i < 8; i++) { const cx = x + 4 + (i % 4) * 27, cy = y + 5 + Math.floor(i / 4) * 21, h = 18; p.rect(cx - 1, cy - 1, 27, h + 3, HULL).rect(cx, cy, 25, h, '#f0b45c').rect(cx, cy + 12, 25, h - 12, '#d98a48'); if (i % 3 === 0) p.rect(cx + 3, cy + 9, 9, 9, '#8a4a2c'); if (i % 3 === 1) p.oval(cx + 7, cy + 7, 4, 4, '#8a4a2c').oval(cx + 7, cy + 7, 2.6, 2.6, '#2f8f96'); p.rect(cx, cy + h * lv[i], 25, h * (1 - lv[i]), '#17808ad8').rect(cx, cy + h * lv[i], 25, 1, FOAM); }
  p.rect(x + 30, y + 8, 2, 12, BRASS).rect(x + 84, y + 29, 2, 12, BRASS);
}
PICS.title = { size: [320, 180], draw: (p) => { sea(p, 320, 180, 52); boat(p, 214, 44); p.at(0, 0, () => toyShip(p, 176, 116)); p.at(244, 20, () => undefined); p.rect(250, 54, 1, 24, C); p.at(238, 72, () => diver(p, 'swim', false)); for (const [x, y] of [[262, 70], [267, 64], [261, 60]]) p.oval(x, y, 2, 2, FOAM); } };
PICS.cover = { size: [126, 100], up: 10, draw: (p) => {
  sea(p, 126, 100, 20); boat(p, 2, 11);
  toyShip(p, 6, 54); p.rect(22, 0, 1, 30, C);
  p.at(4, 22, () => diver(p, 'swim', false));
  for (const [x, y] of [[31, 28], [35, 23], [30, 18]]) p.oval(x, y, 2.4, 2.4, FOAM);
} };
/** The shed on the pier, boards and a window to the sea. */
PICS.shed = { size: [320, 180], draw: (p) => { p.rect(0, 0, 320, 180, '#7a4a2e'); for (let i = 0; i < 20; i++) p.rect(i * 16, 0, 1, 180, '#5e3620').rect(i * 16 + 1, 0, 1, 180, '#8c5838'); for (let i = 0; i < 40; i++) { const r = dice(i + 3); p.rect(r() * 320, r() * 180, 2, 5, '#5e3620'); } p.rect(0, 166, 320, 14, '#4a2814').rect(0, 166, 320, 1, '#a86a38'); } };
PICS.lights = { size: [320, 14], draw: (p) => { for (let x = 0; x < 320; x++) p.dot(x, 2 + Math.round(Math.sin(x / 320 * Math.PI * 5) ** 2 * 5), C); for (let i = 0; i < 20; i++) { const x = 8 + i * 16, y = 4 + Math.round(Math.sin(x / 320 * Math.PI * 5) ** 2 * 5); p.oval(x, y + 2, 2.4, 3, [ORANGE, BRASS, '#58d68a', '#ff9ab0'][i % 4]).rect(x - 1, y + 1, 1, 1, C); } } };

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
