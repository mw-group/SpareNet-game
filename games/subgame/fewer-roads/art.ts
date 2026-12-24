// Every picture of the game, by name. A finished picture named in FILES is used as it is; every other one is painted here by the program.
// To put a finished picture in: save it as assets/<name>.png and add `<name>: '<name>.png'` to FILES. Nothing else changes.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { box, Brush, dice, flow, mix, oval, path, poly } from './brush';

export const FILES: Record<string, string> = {};

// ───────── The colours of this game: an old folded map on a green desk ─────────
export const INK = '#3b3346';
export const PAPER = '#f5e8cb';
export const CREAM = '#fffaf0';
export const GREEN = '#6fae5c';
export const AMBER = '#f0a13a';
export const BRICK = '#c9503a';
export const DESK = '#2f5d5a';
export const FADED = '#857a72';
/** One colour for each group of cars. */
export const TRIP = ['#2f6fb5', '#8b4a9c', '#f7d65a'];
export const TRIP_DARK = ['#1d4a80', '#5d2d6b', '#b18a1c'];

export const W = 720, H = 1280;

export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#fffaf0', color2: '#f1e2bf', radius: 18, edge: 7, edgeColor: '#b99a63', gloss: 0, highlight: 0.8, border: { color: INK, width: 3 }, shadow: { color: '#00000040', dy: 5, blur: 7 }, text: { size: 28, color: INK } },
  buttons: {
    primary: { color: '#d9603f', color2: '#bb432d', edgeColor: '#7d2719', text: { color: '#fffaf0' } },
    road: { color: '#4b8f6d', color2: '#37745a', edgeColor: '#1f4a3a', border: { color: '#fffaf0', width: 4 }, text: { color: '#fffaf0' } },
    lit: { color: '#ffe08a', color2: '#f5c451', edgeColor: '#a87a1c' },
  },
  panel: { color: '#fff8e6', color2: '#f3e3bf', radius: 20, border: { color: INK, width: 3 }, edge: 6, edgeColor: '#c3a66c', shadow: { color: '#00000055', dy: 7, blur: 14 } },
  panels: {
    note: { color: '#fffdf4', color2: '#fbf1d8', radius: 14, border: { color: INK, width: 3 }, shadow: { color: '#00000038', dy: 4, blur: 7 } },
    strip: { color: '#244a48', color2: '#1d3d3b', radius: 22, border: { color: '#16302f', width: 3 } },
    pill: { color: '#fffaf0', radius: 13, border: { color: INK, width: 2 } },
    news: { color: '#f7f1e2', color2: '#ebe1c8', radius: 4, shadow: { color: '#00000070', dy: 12, blur: 22 } },
    veil: { color: '#16302fcc', color2: '#16302fcc', radius: 0 },
  },
  dialog: { title: { color: BRICK }, text: { color: FADED } },
};

type Draw = (b: Brush) => void;
interface Pic { size: [number, number]; scale?: number; draw: Draw }

// ───────── Houses ─────────

/** A house with a round roof, seen a little from above. */
function hut(b: Brush, wall: string, roof: string, x: number, y: number, w: number, h: number, round = 0.7): void {
  b.shade(oval(x + w / 2 + 5, y + h + 1, w * 0.56, 9), '#3b334680', 0, 0, 6);
  b.ink(box(x, y + h * 0.32, w, h * 0.68, 7), { from: [x, y], to: [x + w, y + h], stops: [[0, mix(wall, '#ffffff', 0.25)], [1, mix(wall, INK, 0.12)]] }, INK, 3);
  const r = h * 0.55 * round, top = path(`M${x - 8} ${y + h * 0.42} C${x - 4} ${y + h * 0.42 - r * 1.6} ${x + w + 4} ${y + h * 0.42 - r * 1.6} ${x + w + 8} ${y + h * 0.42} Z`);
  b.ink(top, { from: [x, y], to: [x + w * 0.6, y + h * 0.5], stops: [[0, mix(roof, '#ffffff', 0.28)], [1, roof]] }, INK, 3);
  b.inside(top, () => { for (let i = 1; i < 4; i++) b.line(flow([x - 6, y + h * 0.42 - i * r * 0.33, x + w / 2, y + h * 0.36 - i * r * 0.36, x + w + 6, y + h * 0.42 - i * r * 0.33]), 1.6, mix(roof, INK, 0.35), 0.55); });
}
const door = (b: Brush, x: number, y: number, w: number, h: number, c: string): void => { b.ink(box(x, y, w, h, w * 0.4), c, INK, 2.2); b.fill(oval(x + w * 0.74, y + h * 0.55, 1.5), CREAM); };
const pane = (b: Brush, x: number, y: number, w: number, h: number): void => { b.ink(box(x, y, w, h, 3), '#ffe9a6', INK, 2.2); b.line(poly([x + w / 2, y, x + w / 2, y + h], false), 1.6, INK, 0.7); b.fill(poly([x + 2, y + h - 2, x + 2, y + 3, x + w * 0.4, y + 3]), '#ffffff', 0.5); };

const HOUSES: Draw[] = [
  // 0 bakery
  (b) => {
    hut(b, '#f7d9b0', '#d9713f', 16, 14, 78, 74);
    b.ink(poly([20, 50, 90, 50, 94, 62, 16, 62]), CREAM, INK, 2.2);
    for (let i = 0; i < 4; i++) b.fill(poly([24 + i * 18, 51, 33 + i * 18, 51, 33 + i * 18.6, 61, 23 + i * 18.4, 61]), BRICK);
    pane(b, 24, 66, 24, 15); door(b, 60, 65, 18, 23, '#9b5b33');
    b.ink(path('M38 20 C36 8 74 8 72 20 C78 30 32 30 38 20 Z'), { from: [40, 8], to: [60, 28], stops: [[0, '#f8cf83'], [1, '#d38a35']] }, INK, 2.6);
    for (const x of [46, 55, 64]) b.line(flow([x - 3, 13, x + 2, 21]), 2, '#8a4f1e');
  },
  // 1 post office
  (b) => {
    hut(b, '#f3e3c3', '#c9503a', 14, 18, 82, 70, 0.55);
    b.ink(box(34, 24, 42, 27, 4), CREAM, INK, 2.6); b.line(path('M35 26 L55 40 L75 26'), 2.4, INK);
    b.fill(oval(55, 41, 4), BRICK);
    pane(b, 22, 64, 18, 15); door(b, 46, 63, 19, 25, '#5a7f8c');
    b.ink(box(76, 64, 13, 22, 6), '#d9603f', INK, 2.2); b.line(poly([79, 70, 86, 70], false), 2, INK);
  },
  // 2 bathhouse
  (b) => {
    hut(b, '#d9e6df', '#4b7f8f', 14, 22, 74, 66, 0.8);
    b.ink(box(84, 10, 13, 78, 3), { from: [84, 0], to: [97, 0], stops: [[0, '#e7ae8d'], [1, '#b46c4e']] }, INK, 2.6);
    b.fill(oval(90, 4, 8, 5), '#ffffff', 0.8).fill(oval(80, 0, 9, 5), '#ffffff', 0.6);
    b.ink(poly([28, 58, 74, 58, 74, 76, 28, 76]), '#35618a', INK, 2.2);
    for (const x of [43, 59]) b.line(poly([x, 59, x, 76], false), 1.6, CREAM);
    for (const x of [44, 51, 58]) b.line(flow([x, 38, x - 3, 33, x + 2, 28, x - 1, 23]), 2.6, CREAM);
    b.line(flow([38, 40, 51, 46, 64, 40]), 2.6, CREAM);
  },
  // 3 station
  (b) => {
    hut(b, '#f0d6a2', '#5b6b8c', 10, 26, 90, 62, 0.45);
    b.ink(box(38, 8, 34, 42, 5), { from: [38, 8], to: [72, 50], stops: [[0, '#fbe6bd'], [1, '#d7b377']] }, INK, 2.6);
    b.ink(poly([33, 12, 55, -4, 77, 12]), '#5b6b8c', INK, 2.6);
    b.ink(oval(55, 27, 11), CREAM, INK, 2.6); b.line(poly([55, 27, 55, 20], false), 2.4, INK).line(poly([55, 27, 60, 30], false), 2.4, INK);
    for (const x of [16, 78]) pane(b, x, 62, 16, 14);
    b.ink(path('M42 88 L42 70 C42 56 68 56 68 70 L68 88 Z'), '#54405a', INK, 2.4);
  },
  // 4 market
  (b) => {
    b.shade(oval(56, 88, 50, 9), '#3b334680', 0, 0, 6);
    b.ink(box(14, 54, 82, 32, 4), '#c58a4e', INK, 3);
    b.ink(poly([20, 22, 90, 22, 104, 50, 6, 50]), CREAM, INK, 3);
    for (let i = 0; i < 4; i++) b.fill(poly([24 + i * 18.5, 24, 32 + i * 18.5, 24, 29 + i * 25 - 3, 49, 16 + i * 25 - 3, 49]), GREEN);
    b.line(poly([6, 50, 104, 50], false), 3, INK);
    for (let i = 0; i < 6; i++) b.ink(oval(14 + i * 16.4, 51, 8, 6), i % 2 ? CREAM : GREEN, INK, 2);
    const c = ['#d9603f', '#f0a13a', '#8bbf55', '#d9603f', '#8b4a9c', '#f0a13a'];
    for (let i = 0; i < 6; i++) b.ink(oval(23 + i * 13, 67, 6), c[i], INK, 2);
    b.line(poly([14, 73, 96, 73], false), 2.4, INK);
    b.ink(box(46, 6, 18, 16, 8), '#f0a13a', INK, 2.4); b.line(flow([55, 6, 58, 1]), 3, '#5a8a3c');
  },
  // 5 school
  (b) => {
    hut(b, '#fbe3a2', '#8b5a3a', 10, 28, 90, 60, 0.4);
    b.ink(box(42, 14, 26, 40, 3), '#fbe3a2', INK, 2.6); b.ink(poly([36, 18, 55, 2, 74, 18]), '#8b5a3a', INK, 2.6);
    b.ink(path('M49 34 C49 22 61 22 61 34 L63 37 L47 37 Z'), '#e8b93c', INK, 2);
    for (const x of [16, 30, 68, 82]) pane(b, x, 60, 11, 13);
    door(b, 47, 64, 17, 24, '#4b7f8f');
    b.line(poly([94, 40, 94, 4], false), 2.6, INK); b.ink(path('M94 5 Q102 1 110 6 L110 17 Q102 12 94 17 Z'), BRICK, INK, 2);
  },
  // 6 pier
  (b) => {
    b.fill(path('M2 70 C20 60 90 60 108 72 C112 96 0 98 2 70 Z'), '#5fa8b0').line(flow([10, 84, 26, 80, 42, 85]), 2, CREAM, 0.8).line(flow([64, 88, 82, 84, 98, 88]), 2, CREAM, 0.8);
    for (const x of [26, 50, 74]) b.ink(box(x, 56, 8, 30, 2), '#7a4f31', INK, 2);
    b.ink(box(14, 50, 84, 13, 3), '#c58a4e', INK, 2.8);
    for (let i = 1; i < 6; i++) b.line(poly([14 + i * 14, 51, 14 + i * 14, 62], false), 1.6, INK, 0.6);
    hut(b, '#e9eef0', '#3f7f95', 22, 8, 42, 44, 0.7); b.ink(oval(43, 40, 7), '#ffffff', INK, 2.2); b.line(oval(43, 40, 4), 3, BRICK);
    b.ink(path('M72 44 L104 44 L98 54 L78 54 Z'), BRICK, INK, 2.4); b.line(poly([88, 44, 88, 16], false), 2.6, INK); b.ink(path('M90 18 Q104 28 102 40 L90 40 Z'), CREAM, INK, 2.2);
  },
  // 7 clock tower
  (b) => {
    b.shade(oval(60, 90, 36, 8), '#3b334680', 0, 0, 6);
    b.ink(poly([34, 88, 38, 24, 72, 24, 76, 88]), { from: [34, 0], to: [76, 0], stops: [[0, '#efd2c0'], [1, '#c08f7b']] }, INK, 3);
    for (const [x, y] of [[43, 74], [58, 66], [48, 82], [62, 80]]) b.line(poly([x, y, x + 8, y], false), 1.8, INK, 0.35);
    b.ink(poly([30, 26, 55, -4, 80, 26]), '#4d7a68', INK, 3); b.fill(poly([36, 23, 54, 2, 50, 23]), '#ffffff', 0.25);
    b.ink(oval(55, 42, 15), CREAM, INK, 3);
    for (let i = 0; i < 12; i += 3) b.fill(oval(55 + Math.sin(i / 6 * Math.PI) * 11, 42 - Math.cos(i / 6 * Math.PI) * 11, 1.4), INK);
    b.line(poly([55, 42, 50, 34], false), 2.6, INK).line(poly([55, 42, 64, 40], false), 2.2, BRICK);
    door(b, 47, 68, 16, 20, '#7a4f31');
  },
  // 8 water tower
  (b) => {
    b.shade(oval(60, 90, 36, 7), '#3b334680', 0, 0, 6);
    for (const [x, u] of [[36, 28], [55, 55], [74, 82]]) b.line(poly([x, 48, u, 88], false), 5, INK).line(poly([x, 48, u, 88], false), 2, '#b7a48c');
    b.line(poly([32, 70, 78, 70], false), 3, INK).line(poly([34, 52, 74, 86], false), 1.8, INK).line(poly([76, 52, 36, 86], false), 1.8, INK);
    b.ink(path('M24 18 L86 18 L86 46 C86 60 24 60 24 46 Z'), { from: [24, 0], to: [86, 0], stops: [[0, '#9fd0d6'], [0.4, '#d8f0ee'], [1, '#4f94a0']] }, INK, 3);
    b.ink(path('M18 20 C30 -4 80 -4 92 20 Z'), '#e08a5a', INK, 3);
    b.fill(path('M55 26 C64 38 66 50 55 50 C44 50 46 38 55 26 Z'), CREAM);
  },
];

// ───────── People ─────────

interface Look {
  skin: string; hair: string; cut: 'bald' | 'short' | 'bob' | 'bun' | 'curls' | 'long' | 'sides'; coat: string;
  hat?: 'cap' | 'beret' | 'chef' | 'helmet' | 'straw' | 'top' | 'beanie' | 'scarf'; hatColor?: string;
  glasses?: boolean; lip?: 'thin' | 'big' | 'beard'; mood?: 'smile' | 'laugh' | 'flat' | 'sulk' | 'puzzled' | 'proud'; sash?: boolean;
}
/** Head and shoulders, 150 x 150. */
function person(b: Brush, p: Look): void {
  const dark = mix(p.skin, '#8a3b2a', 0.35), pen = INK;
  // Hair behind the head.
  if (p.cut === 'long') b.ink(path('M38 60 C34 118 44 122 52 124 L98 124 C108 120 116 116 112 60 Z'), p.hair, pen, 3);
  if (p.cut === 'bob') b.ink(path('M36 58 C32 94 38 102 50 100 L100 100 C112 102 118 92 114 58 Z'), p.hair, pen, 3);
  if (p.cut === 'curls') for (const [x, y, r] of [[40, 56, 13], [36, 74, 12], [110, 56, 13], [114, 74, 12], [50, 36, 14], [75, 28, 16], [100, 36, 14]]) b.ink(oval(x, y, r), p.hair, pen, 3);
  if (p.cut === 'bun') b.ink(oval(75, 20, 15, 13), p.hair, pen, 3);
  // Shoulders.
  const coat = path('M14 152 C16 122 40 112 60 110 L90 110 C110 112 134 122 136 152 Z');
  b.ink(coat, { from: [20, 110], to: [130, 150], stops: [[0, mix(p.coat, '#ffffff', 0.2)], [1, mix(p.coat, INK, 0.15)]] }, pen, 3);
  b.ink(path('M62 98 L62 114 C66 124 84 124 88 114 L88 98 Z'), dark, pen, 2.6);
  b.line(path('M58 111 L75 128 L92 111'), 3, pen);
  if (p.sash) { b.inside(coat, () => { b.ink(poly([24, 108, 44, 106, 128, 156, 100, 160]), '#d9603f', pen, 2.6); b.line(poly([33, 108, 113, 158], false), 2, '#ffd98a'); }); b.ink(oval(96, 142, 9), '#f5c451', pen, 2.4); }
  // Head.
  for (const x of [38, 112]) b.ink(oval(x, 72, 8, 10), p.skin, pen, 2.8);
  const head = path('M40 62 C40 34 110 34 110 62 C112 92 96 108 75 108 C54 108 38 92 40 62 Z');
  b.ink(head, { at: [66, 58], r: 62, stops: [[0, mix(p.skin, '#ffffff', 0.25)], [0.7, p.skin], [1, mix(p.skin, dark, 0.5)]] }, pen, 3);
  b.glow(54, 84, 10, '#e8705a88').glow(96, 84, 10, '#e8705a88');
  // Hair in front.
  if (p.cut === 'short') b.ink(path('M39 62 C34 28 66 24 78 28 C112 24 116 50 111 64 C104 50 92 46 78 48 C62 50 48 48 39 62 Z'), p.hair, pen, 3);
  if (p.cut === 'bob' || p.cut === 'long') b.ink(path('M38 66 C34 28 60 22 76 24 C110 22 116 46 112 66 C102 56 96 48 90 42 C78 54 56 56 38 66 Z'), p.hair, pen, 3);
  if (p.cut === 'bun') b.ink(path('M39 60 C36 30 60 26 75 28 C100 26 114 36 111 60 C98 44 52 44 39 60 Z'), p.hair, pen, 3);
  if (p.cut === 'curls') for (const [x, y, r] of [[52, 44, 11], [68, 38, 11], [84, 38, 11], [98, 45, 11]]) b.ink(oval(x, y, r), p.hair, pen, 2.6);
  if (p.cut === 'sides') for (const s of [1, -1]) b.at(75, 0, () => b.ink(path('M-38 54 C-44 62 -44 78 -34 80 C-38 70 -34 62 -32 54 Z'), p.hair, pen, 2.6), 0, s, 1);
  // Face.
  const m = p.mood ?? 'smile', brow = m === 'sulk' ? 4 : m === 'puzzled' ? -4 : 0;
  b.line(flow([52, 60 - brow * 0.4, 58, 56, 66, 58 + brow]), 3.4, pen).line(flow([84, 58 + (m === 'puzzled' ? 3 : brow), 92, 56 - (m === 'puzzled' ? 5 : 0), 98, 60 - brow * 0.4]), 3.4, pen);
  if (m === 'laugh' || m === 'proud') { b.line(flow([54, 72, 60, 67, 66, 72]), 3.4, pen).line(flow([84, 72, 90, 67, 96, 72]), 3.4, pen); }
  else for (const x of [60, 90]) { b.fill(oval(x, 71, 4.2, 5.4), pen); b.fill(oval(x + 1.4, 69, 1.4), '#ffffff'); }
  b.line(flow([75, 72, 71, 82, 77, 84]), 2.8, mix(dark, INK, 0.3));
  if (m === 'smile') b.line(flow([63, 92, 75, 98, 87, 92]), 3.2, pen);
  if (m === 'proud') b.line(flow([64, 90, 76, 96, 90, 88]), 3.2, pen);
  if (m === 'laugh') b.ink(path('M61 90 C66 104 84 104 89 90 Z'), '#8a2f2a', pen, 2.6);
  if (m === 'flat') b.line(poly([65, 94, 85, 94], false), 3.2, pen);
  if (m === 'sulk') b.line(flow([64, 98, 75, 92, 86, 98]), 3.2, pen);
  if (m === 'puzzled') b.line(flow([66, 95, 72, 92, 78, 96, 85, 92]), 3.2, pen);
  if (p.lip === 'thin') b.line(flow([58, 90, 66, 87, 75, 89, 84, 87, 92, 90]), 3.6, p.hair);
  if (p.lip === 'big') b.ink(path('M75 86 C64 80 52 86 46 96 C58 98 70 96 75 91 C80 96 92 98 104 96 C98 86 86 80 75 86 Z'), p.hair, pen, 2.6);
  if (p.lip === 'beard') b.ink(path('M42 78 C46 90 58 88 75 88 C92 88 104 90 108 78 C108 112 92 122 75 122 C58 122 42 112 42 78 Z M64 96 L86 96 L80 101 L70 101 Z'), p.hair, pen, 2.8);
  if (p.glasses) { for (const x of [60, 90]) { b.fill(oval(x, 71, 12), '#ffffff', 0.35); b.line(oval(x, 71, 12), 3, pen); } b.line(flow([72, 70, 75, 68, 78, 70]), 3, pen); }
  // Hats.
  const hc = p.hatColor ?? BRICK;
  if (p.hat === 'cap') { b.ink(path('M38 50 C38 18 112 18 112 50 Z'), hc, pen, 3).ink(path('M36 48 C54 40 98 40 124 50 C122 58 104 54 90 54 L40 54 Z'), mix(hc, INK, 0.25), pen, 3); }
  if (p.hat === 'beret') b.ink(path('M34 48 C28 16 96 6 118 34 C124 46 112 50 104 46 C84 38 58 40 34 48 Z'), hc, pen, 3).line(flow([80, 16, 84, 8]), 4, pen);
  if (p.hat === 'chef') { for (const [x, y, r] of [[52, 22, 17], [98, 22, 17], [75, 14, 20]]) b.ink(oval(x, y, r), CREAM, pen, 3); b.fill(box(50, 14, 50, 22), CREAM).ink(box(44, 32, 62, 18, 4), CREAM, pen, 3); }
  if (p.hat === 'helmet') { b.ink(path('M34 56 C30 12 120 12 116 56 Z'), hc, pen, 3).fill(path('M46 44 C46 26 60 22 70 21 L66 44 Z'), '#ffffff', 0.35); b.ink(box(32, 50, 86, 9, 4), mix(hc, INK, 0.3), pen, 2.6); }
  if (p.hat === 'straw') { b.ink(oval(75, 46, 60, 13), '#ecca7a', pen, 3).ink(path('M46 44 C46 14 104 14 104 44 C90 50 60 50 46 44 Z'), '#f3d88f', pen, 3).line(flow([46, 40, 75, 46, 104, 40]), 6, hc); }
  if (p.hat === 'top') { b.ink(path('M46 40 L42 -2 C60 -8 90 -8 108 -2 L104 40 Z'), { from: [42, 0], to: [108, 0], stops: [[0, '#5a5168'], [0.35, '#7a7088'], [1, '#2d2738']] }, pen, 3).ink(oval(75, 40, 48, 9), '#3b3346', pen, 3).line(flow([46, 30, 75, 35, 104, 30]), 8, BRICK); }
  if (p.hat === 'beanie') { b.ink(path('M38 52 C36 16 114 16 112 52 Z'), hc, pen, 3).ink(box(35, 44, 80, 14, 7), mix(hc, '#ffffff', 0.35), pen, 3).ink(oval(75, 16, 10), mix(hc, '#ffffff', 0.35), pen, 3); }
  if (p.hat === 'scarf') { b.ink(path('M36 66 C30 20 120 20 114 66 C108 44 92 38 75 38 C58 38 42 44 36 66 Z'), hc, pen, 3); for (const [x, y] of [[50, 36], [75, 28], [100, 36]]) b.fill(oval(x, y, 3), CREAM); }
}

const PEACH = '#f6cfa8', TAN = '#d9a273', BROWN = '#a8704a', DEEP = '#7c4f36', ROSE = '#fbdcc4';
const BLACK = '#2f2a35', NUT = '#7b4a2c', GOLD = '#e0b04c', SILVER = '#cfc9c2', RUST = '#b5562c';
/** The 24 drivers of the maps; the text of each is in words.ts at the same place. */
const DRIVERS: Look[] = [
  { skin: PEACH, hair: NUT, cut: 'short', coat: '#5fa8b0', hat: 'beanie', hatColor: '#5fa8b0' },
  { skin: ROSE, hair: RUST, cut: 'bun', coat: '#d9603f' },
  { skin: TAN, hair: BLACK, cut: 'short', coat: '#f0a13a', glasses: true, mood: 'laugh' },
  { skin: PEACH, hair: SILVER, cut: 'sides', coat: '#6b7f5a', lip: 'big', mood: 'flat' },
  { skin: BROWN, hair: BLACK, cut: 'curls', coat: '#8b4a9c' },
  { skin: ROSE, hair: GOLD, cut: 'long', coat: '#4b7f8f', hat: 'beret', hatColor: '#8b4a9c' },
  { skin: PEACH, hair: BLACK, cut: 'short', coat: '#ffffff', hat: 'chef', lip: 'thin' },
  { skin: TAN, hair: NUT, cut: 'bob', coat: '#2f6fb5', hat: 'cap', hatColor: '#2f6fb5' },
  { skin: DEEP, hair: BLACK, cut: 'bald', coat: '#f7d65a', lip: 'beard', mood: 'laugh' },
  { skin: ROSE, hair: SILVER, cut: 'bun', coat: '#b56a8a', glasses: true, mood: 'proud' },
  { skin: PEACH, hair: NUT, cut: 'short', coat: '#6fae5c', hat: 'straw', hatColor: BRICK },
  { skin: BROWN, hair: BLACK, cut: 'long', coat: '#d9603f', mood: 'laugh' },
  { skin: TAN, hair: BLACK, cut: 'bob', coat: '#f5c451', glasses: true },
  { skin: PEACH, hair: RUST, cut: 'curls', coat: '#3f7f95', mood: 'puzzled' },
  { skin: ROSE, hair: NUT, cut: 'short', coat: '#d98aa0', hat: 'beanie', hatColor: '#f5c451', mood: 'laugh' },
  { skin: DEEP, hair: SILVER, cut: 'sides', coat: '#4d5b7c', hat: 'cap', hatColor: '#4d5b7c', lip: 'thin' },
  { skin: PEACH, hair: BLACK, cut: 'bald', coat: '#c58a4e', lip: 'big', mood: 'proud' },
  { skin: TAN, hair: NUT, cut: 'bun', coat: '#4b8f6d', hat: 'scarf', hatColor: '#d9603f' },
  { skin: ROSE, hair: GOLD, cut: 'short', coat: '#5b6b8c', hat: 'helmet', hatColor: '#f0a13a' },
  { skin: BROWN, hair: BLACK, cut: 'short', coat: '#e8dcc0', mood: 'proud', glasses: true },
  { skin: PEACH, hair: SILVER, cut: 'curls', coat: '#8b4a9c', mood: 'laugh' },
  { skin: DEEP, hair: BLACK, cut: 'bob', coat: '#d9603f', hat: 'beret', hatColor: '#f5c451' },
  { skin: TAN, hair: BLACK, cut: 'short', coat: '#6b7f5a', hat: 'helmet', hatColor: '#6fae5c', mood: 'flat' },
  { skin: PEACH, hair: SILVER, cut: 'sides', coat: '#3b3346', hat: 'top', lip: 'big', sash: true, mood: 'puzzled' },
];
const MAYOR: Look = DRIVERS[23];
const OLD: Look = { skin: ROSE, hair: SILVER, cut: 'sides', coat: '#7a6248', hat: 'cap', hatColor: '#8c7a5c', lip: 'beard', mood: 'smile' };

/** Somebody at the wheel, in the round window of a photo corner. */
const portrait = (p: Look, tint: string): Pic => ({ size: [150, 150], draw: (b) => {
  const frame = oval(75, 75, 70);
  b.shade(frame, '#00000060', 0, 5, 7).fill(frame, { from: [20, 10], to: [130, 140], stops: [[0, mix(tint, '#ffffff', 0.6)], [1, tint]] });
  b.inside(frame, () => { b.at(16, 24, () => person(b, p), 0, 0.79); });
  b.line(frame, 7, CREAM).line(oval(75, 75, 73.5), 2.6, INK, 1, 0.3).line(oval(75, 75, 66), 2, INK, 1, 0.3);
} });

// ───────── The map sheet of each quarter ─────────

const MW = 704, MH = 716;
function tree(b: Brush, x: number, y: number, r: number, c: string): void {
  b.fill(oval(x + 3, y + r * 0.9, r * 0.9, r * 0.35), '#3b3346', 0.16).line(poly([x, y + r * 0.4, x, y + r * 1.1], false), r * 0.25, mix(c, '#5a3a22', 0.75));
  b.fill(oval(x, y, r, r * 0.92), c).fill(oval(x - r * 0.3, y - r * 0.3, r * 0.5, r * 0.42), mix(c, '#ffffff', 0.3)).line(oval(x, y, r, r * 0.92), 1.8, mix(c, INK, 0.55), 0.8, 0.5);
}
/** Small roofs without a name, that make a place look lived in. */
function roof(b: Brush, x: number, y: number, s: number, c: string): void {
  b.fill(box(x - s * 0.8, y, s * 1.6, s * 0.8, 3), mix(PAPER, '#ffffff', 0.4)).line(box(x - s * 0.8, y, s * 1.6, s * 0.8, 3), 1.6, INK, 0.45);
  const top = path(`M${x - s} ${y + 3} C${x - s * 0.8} ${y - s * 0.9} ${x + s * 0.8} ${y - s * 0.9} ${x + s} ${y + 3} Z`);
  b.fill(top, c).line(top, 1.8, INK, 0.5);
}
function sheet(quarter: number): Pic {
  return { size: [MW, MH], scale: 1.25, draw: (b) => {
    const page = box(2, 2, MW - 4, MH - 4, 10), r = dice(quarter * 31 + 5);
    b.fill(page, PAPER);
    b.inside(page, () => {
      b.wash('#e3cf9f', 0.75, 150, quarter + 2);
      // Meadows: soft green patches in the water colour of the sheet.
      const land = ['#b7cf8c', '#cdbf8b', '#bccf9a', '#d2c98e', '#aed08c', '#b9d3b0', '#c4d3a0', '#c9ceaa', '#efe0bb'][quarter];
      for (let i = 0; i < 9; i++) { const x = r() * MW, y = r() * MH, q = 90 + r() * 90; b.shade(flow(Array.from({ length: 16 }, (_v, k) => k % 2 ? y + Math.sin(k / 16 * 6.28) * q * (0.7 + r() * 0.5) : x + Math.cos((k + 1) / 16 * 6.28) * q * (0.8 + r() * 0.6)), true), land, 0, 0, 9, 0.62); }
      const river = (pts: number[], wide: number): void => {
        b.line(flow(pts), wide + 7, '#4f8f98', 0.35).line(flow(pts), wide, '#8fc7c9').line(flow(pts), wide * 0.55, '#a9d8d6', 0.8);
        for (let i = 0; i < 9; i++) { const k = Math.floor(r() * (pts.length / 2 - 1)), t = r(), x = pts[k * 2] + (pts[k * 2 + 2] - pts[k * 2]) * t, y = pts[k * 2 + 1] + (pts[k * 2 + 3] - pts[k * 2 + 1]) * t; b.line(flow([x - 9, y, x - 3, y - 3, x + 3, y, x + 9, y - 3]), 1.8, CREAM, 0.8); }
      };
      const woods = (list: number[][], c = '#86b56a'): void => { for (const [x, y, n] of list) for (let i = 0; i < n; i++) tree(b, x + (r() - 0.5) * 70, y + (r() - 0.5) * 50 + i * 2, 11 + r() * 7, mix(c, '#d2bc62', r() * 0.45)); };
      const roofs = (list: number[][], colors: string[]): void => { for (const [x, y] of list) roof(b, x + (r() - 0.5) * 16, y + (r() - 0.5) * 12, 11 + r() * 5, mix(colors[Math.floor(r() * colors.length)], PAPER, 0.42)); };
      if (quarter === 0) { river([-20, 330, 120, 350, 250, 330, 380, 372, 520, 340, 730, 372], 46); woods([[90, 60, 4], [620, 70, 4], [350, 640, 5], [80, 620, 4], [640, 640, 3], [240, 200, 2]]); }
      if (quarter === 1) { roofs([[60, 60], [110, 80], [240, 90], [470, 80], [640, 60], [600, 90], [60, 350], [110, 330], [250, 350], [470, 340], [640, 350], [70, 640], [130, 660], [260, 640], [360, 660], [480, 640], [600, 660], [650, 620], [350, 60]], ['#c9503a', '#d98a4f', '#a8623f']); woods([[180, 360, 2], [560, 350, 2]]); }
      if (quarter === 2) { for (const o of [0, 26]) { b.line(flow([-10, 240 + o, 200, 236 + o, 420, 246 + o, 720, 232 + o]), 9, '#7d6a5c', 0.5); for (let x = 6; x < MW; x += 15) b.line(poly([x, 229 + o, x - 2, 249 + o], false), 3, '#7d6a5c', 0.5); b.line(flow([-10, 236 + o, 200, 232 + o, 420, 242 + o, 720, 228 + o]), 1.8, INK, 0.5); } woods([[60, 480, 3], [640, 500, 3], [350, 60, 2]]); roofs([[230, 470], [480, 460], [240, 690], [460, 30]], ['#5b6b8c', '#c9503a']); }
      if (quarter === 3) { const c = ['#d9603f', '#f0a13a', '#6fae5c', '#5fa8b0', '#8b4a9c']; for (const [x, y] of [[232, 240], [470, 236], [234, 476], [472, 480], [60, 230], [650, 240], [60, 480], [648, 476], [232, 30], [470, 690]]) for (let i = 0; i < 3; i++) { const u = x + (i - 1) * 32, k = c[Math.floor(r() * 5)]; b.fill(poly([u - 13, y, u + 13, y, u + 16, y + 13, u - 16, y + 13]), mix(k, PAPER, 0.35)).fill(poly([u - 4, y, u + 4, y, u + 5, y + 13, u - 5, y + 13]), CREAM, 0.8).line(poly([u - 13, y, u + 13, y, u + 16, y + 13, u - 16, y + 13]), 1.8, INK, 0.45); } }
      if (quarter === 4) { b.fill(oval(352, 476, 74, 46), '#d9a06a', 0.6).line(oval(352, 476, 58, 33), 2, CREAM, 0.9).line(oval(352, 476, 66, 40), 2, CREAM, 0.7); woods([[60, 230, 3], [650, 240, 3], [230, 60, 2], [476, 240, 3], [60, 690, 3], [640, 690, 3], [226, 250, 3], [60, 470, 2]], '#79b368'); }
      if (quarter === 5) { b.shade(path('M-20 560 C120 520 240 610 380 580 C520 550 620 610 740 570 L740 760 L-20 760 Z'), '#7fbfc4', 0, 0, 5).fill(path('M-20 590 C120 552 240 640 380 610 C520 580 620 640 740 600 L740 760 L-20 760 Z'), '#93cdcd'); for (let i = 0; i < 16; i++) { const x = r() * MW, y = 625 + r() * 80; b.line(flow([x - 10, y, x - 4, y - 4, x + 3, y, x + 10, y - 4]), 2, CREAM, 0.85); } for (const [x, y] of [[236, 682], [476, 676]]) { b.ink(path(`M${x - 18} ${y} L${x + 18} ${y} L${x + 11} ${y + 11} L${x - 11} ${y + 11} Z`), mix(BRICK, PAPER, 0.25), INK, 2).line(poly([x, y, x, y - 28], false), 2, INK).fill(path(`M${x + 2} ${y - 27} Q${x + 18} ${y - 14} ${x + 17} ${y - 4} L${x + 2} ${y - 4} Z`), CREAM).line(path(`M${x + 2} ${y - 27} Q${x + 18} ${y - 14} ${x + 17} ${y - 4} L${x + 2} ${y - 4} Z`), 1.8, INK); } woods([[60, 230, 3], [640, 240, 3], [350, 50, 2]]); roofs([[234, 240], [470, 470], [226, 470]], ['#3f7f95', '#c9503a']); }
      if (quarter === 6) { for (const [x, y, s] of [[234, 238, 1], [474, 470, 1.1], [62, 476, 0.8], [648, 230, 0.8], [232, 680, 0.8]]) { b.fill(oval(x, y, 44 * s, 26 * s), '#a59a8c', 0.8).fill(oval(x, y, 36 * s, 19 * s), '#8fd0cf').line(oval(x, y, 44 * s, 26 * s), 2, INK, 0.4, 0.8); for (const u of [-14, 0, 14]) b.line(flow([x + u * s, y - 6, x + (u - 5) * s, y - 18 * s, x + (u + 4) * s, y - 28 * s, x + (u - 2) * s, y - 40 * s]), 5 * s, '#ffffff', 0.55); } woods([[350, 60, 3], [60, 60, 2], [640, 690, 3], [476, 250, 3], [60, 250, 2]], '#7fae7a'); }
      if (quarter === 7) { for (const [x, y] of [[230, 236], [474, 240], [228, 470], [476, 474], [56, 236], [650, 470]]) for (let i = 0; i < 4; i++) { const u = x + (i % 2) * 38 - 32, v = y + Math.floor(i / 2) * 34 - 32, h = 24; b.fill(box(u, v, 28, h, 3), mix(['#9fb3bf', '#c9b7d0', '#e3c08f', '#a9c7b4'][Math.floor(r() * 4)], PAPER, 0.2)).line(box(u, v, 28, h, 3), 1.8, INK, 0.45); for (let k = 0; k < 6; k++) b.fill(box(u + 4 + (k % 3) * 8, v + 5 + Math.floor(k / 3) * 9, 4, 5), CREAM, 0.9); } b.line(poly([636, 262, 636, 186, 690, 186], false), 4, '#d98a4f').line(poly([616, 186, 640, 186], false), 4, '#d98a4f').line(poly([680, 187, 680, 214], false), 2, INK, 0.6); woods([[60, 690, 3], [350, 690, 2], [640, 60, 2]]); }
      if (quarter === 8) { for (let i = 1; i < 18; i++) b.line(poly([i * 40, 0, i * 40, MH], false), 1.2, '#7fa9b5', 0.35).line(poly([0, i * 40, MW, i * 40], false), 1.2, '#7fa9b5', 0.35); }
      // Folds of a map that has been in a glove box for years.
      for (const x of [MW / 3, MW * 2 / 3]) b.fill(box(x - 16, 0, 16, MH), { from: [x - 16, 0], to: [x, 0], stops: [[0, '#6b522a00'], [1, '#6b522a40']] }).fill(box(x, 0, 16, MH), { from: [x, 0], to: [x + 16, 0], stops: [[0, '#ffffff80'], [1, '#ffffff00']] });
      for (const y of [MH / 2]) b.fill(box(0, y - 16, MW, 16), { from: [0, y - 16], to: [0, y], stops: [[0, '#6b522a00'], [1, '#6b522a40']] }).fill(box(0, y, MW, 16), { from: [0, y], to: [0, y + 16], stops: [[0, '#ffffff80'], [1, '#ffffff00']] });
      b.fill(box(0, 0, MW, MH), { at: [MW / 2, MH / 2], r: 520, stops: [[0, '#8a5a2a00'], [0.72, '#8a5a2a00'], [1, '#8a5a2a55']] });
    });
    b.line(box(9, 9, MW - 18, MH - 18, 6), 2.4, INK, 0.55, 0.5).line(page, 3, INK, 1, 0.3).grain(0.05, 2.2, 9);
    // The rose of the winds in a corner.
    b.at(MW - 40, 42, () => { b.fill(oval(0, 0, 20), CREAM, 0.7).line(oval(0, 0, 20), 1.8, INK, 0.6).fill(poly([0, -26, 5, 0, -5, 0]), BRICK).fill(poly([0, 26, 5, 0, -5, 0]), INK); }, 14);
  } };
}

// ───────── The list ─────────

const PICS: Record<string, Pic> = {
  desk: { size: [W, H], scale: 1, draw: (b) => {
    b.fill(box(0, 0, W, H), { from: [0, 0], to: [W, H], stops: [[0, '#3c716b'], [0.5, DESK], [1, '#214543']] }).wash('#214543', 0.4, 240, 4).grain(0.1, 1.6, 8);
    b.fill(box(0, 0, W, H), { at: [W / 2, H * 0.4], r: 820, stops: [[0, '#ffffff14'], [0.6, '#00000000'], [1, '#0000005a']] });
    // Pencil shavings and the ring of a cup.
    b.line(oval(640, 1210, 60), 5, '#1a3a38', 0.4, 1).line(oval(60, 90, 48), 4, '#1a3a38', 0.3, 1);
  } },
  title: { size: [W, H], scale: 1.1, draw: (b) => titlePicture(b) },
  // The whole town on one sheet: a single road winds from quarter to quarter.
  atlas: { size: [W, H], scale: 1.1, draw: (b) => {
    b.fill(box(0, 0, W, H), PAPER).wash('#e3cf9f', 0.75, 170, 21);
    const r = dice(40), bands = ['#b7cf8c', '#d8c08a', '#bccf9a', '#dcc58e', '#aed08c', '#9fd0cf', '#c4d3a0', '#c9c7b4'];
    for (let q = 0; q < 8; q++) { const y = 182 + q * 118; b.shade(flow([-40, y - 40, 180, y - 58 + r() * 20, 400, y - 44, 600, y - 60 + r() * 20, 780, y - 44, 780, y + 46, 560, y + 60 - r() * 18, 340, y + 46, 150, y + 60 - r() * 18, -40, y + 46], true), bands[q], 0, 0, 10, 0.6); }
    const p: number[] = [110, 92];
    for (let q = 0; q < 8; q++) { const y = 182 + q * 118; if (q % 2) p.push(560, y - 6, 340, y + 8, 100, y - 2, 34, y + 58); else p.push(270, y - 4, 440, y + 8, 610, y - 2, 690, y + 58); }
    p.push(360, 1190);
    const road = flow(p);
    b.line(road, 34, INK, 0.85).line(road, 28, '#d9c79a').line(road, 2.4, CREAM, 0.9);
    for (let i = 0; i < 26; i++) { const q = Math.floor(r() * 8), y = 182 + q * 118 + (r() < 0.5 ? -50 : 50) + (r() - 0.5) * 12, x = 30 + r() * 660; if (i % 2) tree(b, x, y, 8 + r() * 5, mix('#86b56a', '#d2bc62', r() * 0.4)); else roof(b, x, y, 9 + r() * 4, mix(['#c9503a', '#5b6b8c', '#d98a4f'][i % 3], PAPER, 0.35)); }
    for (const x of [W / 3, W * 2 / 3]) b.fill(box(x - 16, 0, 16, H), { from: [x - 16, 0], to: [x, 0], stops: [[0, '#6b522a00'], [1, '#6b522a40']] }).fill(box(x, 0, 16, H), { from: [x, 0], to: [x + 16, 0], stops: [[0, '#ffffff80'], [1, '#ffffff00']] });
    b.fill(box(0, 0, W, H), { at: [W / 2, H / 2], r: 780, stops: [[0, '#8a5a2a00'], [0.7, '#8a5a2a00'], [1, '#8a5a2a66']] }).grain(0.05, 2.2, 9);
  } },
  sign: { size: [74, 70], draw: (b) => {
    b.shade(oval(38, 62, 28, 6), '#00000080', 0, 0, 4);
    for (const x of [18, 56]) b.ink(box(x - 3, 14, 7, 48, 3), '#a9713f', INK, 2.4);
    b.ink(box(5, 12, 64, 24, 5), CREAM, INK, 3);
    b.inside(box(6.5, 13.5, 61, 21, 4), () => { for (let i = -1; i < 5; i++) b.fill(poly([i * 18, 36, i * 18 + 10, 36, i * 18 + 24, 12, i * 18 + 14, 12]), BRICK); b.fill(box(5, 12, 64, 6), '#ffffff', 0.35); });
    b.line(box(5, 12, 64, 24, 5), 3, INK, 1, 0.3).ink(box(10, 42, 54, 9, 3), '#d49a5c', INK, 2.4);
    b.ink(oval(18, 9, 6), '#ffd45e', INK, 2.4).ink(oval(56, 9, 6), '#ffd45e', INK, 2.4);
  } },
  chalk: { size: [96, 96], draw: (b) => { b.line(flow([18, 30, 46, 10, 80, 26, 84, 62, 52, 86, 18, 70, 14, 40, 34, 16, 58, 12]), 6, '#ffffff', 0.95, 1.2).line(flow([18, 30, 46, 10, 80, 26, 84, 62, 52, 86, 18, 70, 14, 40, 34, 16, 58, 12]), 2.5, '#4b8f6d', 0.5, 1); } },
  ribbon: { size: [520, 120], draw: (b) => {
    const s = path('M0 44 C90 74 180 24 260 50 C340 76 430 26 520 52 L520 82 C430 56 340 106 260 80 C180 54 90 104 0 74 Z');
    b.shade(s, '#00000060', 0, 6, 6).ink(s, { from: [0, 40], to: [0, 90], stops: [[0, '#ea7a58'], [0.5, '#d9603f'], [1, '#a93a26']] }, INK, 3);
    for (const [x, t] of [[-34, -24], [34, 24], [-22, 34], [22, -34]]) b.at(260, 60, () => b.ink(oval(x, 0, 32, 17), '#e06a49', INK, 3).line(flow([x * 0.3, 0, x * 1.2, -2]), 2.4, '#8e2f1f'), t);
    b.ink(oval(260, 60, 16), '#f5c451', INK, 3);
  } },
  scissors: { size: [120, 120], draw: (b) => {
    for (const s of [1, -1]) b.at(60, 58, () => { b.ink(path('M-5 0 L-3 -54 C6 -50 9 -20 6 4 Z'), { from: [-5, 0], to: [8, 0], stops: [[0, '#ffffff'], [1, '#aab4bf']] }, INK, 2.8); b.line(oval(-9, 34, 13, 17), 8, INK).line(oval(-9, 34, 13, 17), 4, BRICK).line(poly([0, 4, -4, 20], false), 8, INK).line(poly([0, 4, -4, 20], false), 4, BRICK); }, 18 * s, s, 1);
    b.ink(oval(60, 58, 5), '#f5c451', INK, 2.4);
  } },
  flag: { size: [44, 52], draw: (b) => { b.line(poly([9, 4, 9, 48], false), 5, INK).line(poly([9, 4, 9, 48], false), 2, '#d49a5c').ink(path('M10 5 Q24 0 40 7 L36 17 L40 28 Q24 21 10 27 Z'), CREAM, INK, 2.6); for (let i = 0; i < 6; i++) if (i % 2 === 0) b.fill(box(13 + (i % 3) * 8, 7 + Math.floor(i / 3) * 9, 8, 8), INK, 0.85); } },
  dot0: dot(TRIP[0]), dot1: dot(TRIP[1]), dot2: dot(TRIP[2]),
  car0: car(TRIP[0], TRIP_DARK[0]), car1: car(TRIP[1], TRIP_DARK[1]), car2: car(TRIP[2], TRIP_DARK[2]),
  eye: icon((b) => { b.ink(path('M8 32 Q32 8 56 32 Q32 56 8 32 Z'), CREAM, INK, 3.4).ink(oval(32, 32, 10), TRIP[0], INK, 3).fill(oval(35, 29, 3), '#ffffff'); }),
  paper: icon((b) => { b.ink(box(10, 9, 44, 46, 3), CREAM, INK, 3.4).fill(box(16, 15, 32, 7), BRICK).fill(box(16, 27, 14, 14), FADED, 0.7); for (const y of [29, 34, 39]) b.line(poly([34, y, 48, y], false), 2.4, INK, 0.7); b.line(poly([16, 47, 48, 47], false), 2.4, INK, 0.7); }),
  piece: icon((b) => { b.at(32, 32, () => b.ink(box(-22, -7, 44, 14, 5), '#ffffff', INK, 3.2).fill(box(-22, -7, 9, 14, 3), '#c4bda8').line(box(-22, -7, 44, 14, 5), 3.2, INK), -38); b.line(flow([10, 58, 22, 54, 34, 59]), 4, '#ffffff', 0.9); }),
  menu: icon((b) => { for (const y of [18, 32, 46]) b.line(poly([14, y, 50, y], false), 6, INK, 1, 0.4); }),
  star: { size: [64, 64], draw: (b) => { const p: number[] = []; for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5, q = i % 2 ? 13 : 27; p.push(32 + Math.sin(a) * q, 34 - Math.cos(a) * q); } b.shade(poly(p), '#00000050', 0, 3, 3).ink(poly(p), { from: [10, 8], to: [50, 58], stops: [[0, '#ffe99a'], [1, '#eaa52c']] }, INK, 3); } },
  hollow: { size: [64, 64], draw: (b) => { const p: number[] = []; for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5, q = i % 2 ? 13 : 27; p.push(32 + Math.sin(a) * q, 34 - Math.cos(a) * q); } b.fill(poly(p), '#d8c9a3', 0.7).line(poly(p), 2.6, INK, 0.4); } },
  bench: { size: [200, 110], draw: (b) => { b.shade(oval(100, 98, 84, 8), '#00000060', 0, 0, 5); for (const x of [34, 166]) b.line(path(`M${x} 96 L${x} 40`), 9, INK).line(path(`M${x} 96 L${x} 40`), 4, '#6b7f5a'); for (const y of [30, 46, 66]) b.ink(box(14, y, 172, 11, 5), { from: [14, y], to: [14, y + 11], stops: [[0, '#e0a868'], [1, '#b9793f']] }, INK, 2.8); } },
  cover: { size: [630, 500], scale: 2, draw: (b) => { b.at(-45, -440, () => titlePicture(b, true)); } },
};
function dot(c: string): Pic { return { size: [18, 18], draw: (b) => { b.ink(oval(9, 9, 6.4), c, INK, 2.2).fill(oval(7, 7, 2), '#ffffff', 0.7); } }; }
function icon(draw: Draw): Pic { return { size: [64, 64], draw: draw }; }
/** A bean on wheels, seen from above, driving to the right. */
function car(c: string, dark: string): Pic {
  return { size: [32, 22], scale: 3, draw: (b) => {
    b.fill(oval(16.5, 12.4, 13.5, 8.4), '#2b2433', 0.25);
    for (const [x, y] of [[8, 3.6], [8, 18.4], [23, 3.6], [23, 18.4]]) b.fill(box(x - 3, y - 1.8, 6, 3.6, 1.6), '#2b2433');
    b.ink(path('M3 11 C2 3 9 3 15 3.4 C25 3 30 5 29.6 11 C30 17 25 19 15 18.6 C9 19 2 19 3 11 Z'), { from: [0, 2], to: [0, 20], stops: [[0, mix(c, '#ffffff', 0.45)], [0.5, c], [1, dark]] }, INK, 1.7, 0.2);
    b.fill(path('M19 5.6 C23 6 24 8 24 11 C24 14 23 16 19 16.4 C20.4 13 20.4 9 19 5.6 Z'), '#e8f6f4').line(path('M19 5.6 C23 6 24 8 24 11 C24 14 23 16 19 16.4 C20.4 13 20.4 9 19 5.6 Z'), 1.1, INK);
    b.fill(box(8, 6.6, 8, 8.8, 3.4), '#ffffff', 0.3);
    for (const y of [6, 16]) b.fill(oval(28, y, 1.6), '#fff2b0');
  } };
}
HOUSES.forEach((draw, i) => { PICS['house' + i] = { size: [112, 98], draw: (b) => { b.at(1, 5, () => draw(b), 0, 0.98); } }; });
DRIVERS.forEach((p, i) => { PICS['driver' + i] = portrait(p, ['#a9d3cf', '#f3cf8b', '#c9dca4', '#e8b8a0'][i % 4]); });
PICS.old = portrait(OLD, '#d9c79a');
for (const mood of ['proud', 'puzzled', 'sulk', 'flat', 'laugh'] as const) PICS['mayor-' + mood] = portrait({ ...MAYOR, mood: mood }, '#e8c27a');
for (let q = 0; q < 9; q++) PICS['map' + q] = sheet(q);

/** A sheet of map comes out of its folds, and the mayor stands over it with his scissors. */
function titlePicture(b: Brush, cover = false): void {
  b.fill(box(0, 0, W, H), { from: [0, 0], to: [0, H], stops: [[0, '#f8dfa4'], [0.42, '#f3c987'], [0.44, '#86b56a'], [1, '#4f8a55']] });
  b.glow(560, 250, 260, '#fff6d6', 0.9);
  // Hills with the town on them.
  const r = dice(77);
  b.fill(path('M0 470 C140 400 260 440 380 420 C520 396 620 420 720 380 L720 760 L0 760 Z'), '#a9c97a').fill(path('M0 540 C160 480 300 530 420 500 C560 470 640 500 720 470 L720 800 L0 800 Z'), '#93bd6b');
  for (let i = 0; i < 26; i++) { const x = 20 + r() * 680, y = 440 + r() * 70 + Math.abs(x - 360) * 0.04; if (i % 3) roof(b, x, y, 12 + r() * 8, mix(['#c9503a', '#d98a4f', '#5b6b8c', '#a8623f'][i % 4], '#f3c987', 0.25)); else tree(b, x, y, 12 + r() * 8, mix('#6fa55a', '#d2bc62', r() * 0.4)); }
  // Seven roads, all to the same place, and all of them full.
  const goal: [number, number] = [360, 560];
  for (let i = 0; i < 7; i++) {
    const x = -120 + i * 160, line = flow([x, 1330, x * 0.6 + 150, 1020, goal[0] + (i - 3) * 52, 780, goal[0] + (i - 3) * 8, goal[1]]);
    b.line(line, 58, INK, 0.9).line(line, 52, [GREEN, AMBER, BRICK, BRICK, BRICK, AMBER, GREEN][i]).line(line, 2.4, CREAM, 0.7);
    const p = line[0].p;
    for (let k = 0; k < p.length - 14; k += 2 * (1 + Math.floor(r() * 2) + (i === 0 || i === 6 ? 4 : 0))) {
      if (p[k + 1] > H + 20) continue;
      const a = Math.atan2(p[k + 3] - p[k + 1], p[k + 2] - p[k]) * 180 / Math.PI, s = 0.7 + Math.max(0, (p[k + 1] - 560) / 720) * 1.25, c = Math.floor(r() * 3), side = r() < 0.5 ? -11 : 11;
      b.at(p[k] + side * Math.sin(-a * Math.PI / 180), p[k + 1] + side * Math.cos(a * Math.PI / 180), () => { b.at(-16, -11, () => car(TRIP[c], TRIP_DARK[c]).draw(b)); }, a, s);
    }
  }
  b.at(296, 474, () => { hut(b, '#f0d6a2', '#5b6b8c', 10, 26, 108, 74, 0.5); b.ink(box(44, 0, 42, 52, 5), '#fbe6bd', INK, 3).ink(poly([37, 5, 65, -18, 93, 5]), '#5b6b8c', INK, 3).ink(oval(65, 26, 13), CREAM, INK, 3).line(path('M65 26 L65 17 M65 26 L71 30'), 2.6, INK).ink(path('M50 100 L50 78 C50 62 80 62 80 78 L80 100 Z'), '#54405a', INK, 2.6); });
  // The mayor, larger than the town he improves.
  b.at(217, cover ? 632 : 760, () => {
    b.shade(oval(178, 640, 190, 26), '#00000070', 0, 0, 14);
    b.at(0, 0, () => person(b, { ...MAYOR, mood: 'proud' }), 0, 2.32);
    b.fill(path('M20 352 L330 352 L352 720 L0 720 Z'), '#3b3346');
    b.line(path('M96 250 C60 300 40 340 70 372'), 60, INK).line(path('M96 250 C60 300 40 340 70 372'), 52, '#4a4156');
    b.line(path('M252 250 C300 300 320 330 292 366'), 60, INK).line(path('M252 250 C300 300 320 330 292 366'), 52, '#4a4156');
    b.ink(oval(76, 384, 27, 24), '#fbf7ee', INK, 4).ink(oval(286, 380, 27, 24), '#fbf7ee', INK, 4);
  }, 0, 0.8);
  b.at(100, cover ? 838 : 1010, () => PICS.ribbon.draw(b), 0, 1);
  b.at(cover ? 520 : 432, cover ? 800 : 930, () => PICS.scissors.draw(b), 64, 1.1);
  if (!cover) b.fill(box(0, 860, W, 420), { from: [0, 860], to: [0, H], stops: [[0, '#2f5d5a00'], [0.3, '#2f5d5ad8'], [1, '#214543']] });
}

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
