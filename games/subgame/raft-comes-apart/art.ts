// Every picture of the game, by name. A finished picture named in FILES is used as it is; every other one is painted here by the program.
// To put a finished picture in: save it as assets/<name>.png and add `<name>: '<name>.png'` to FILES. Nothing else changes.
// The look: watercolour that has run a little, and a soft pencil. Much white paper, one deep blue river, persimmon for what can be done.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { both, cutout, dice, only, oval, poly, rect, rod, Wash, type Sd } from './wash';

export const FILES: Record<string, string> = {};

// ───────── The colours of this game ─────────
export const PAPER = '#fbf6ea', BLUE = '#2f6f9f', DEEP = '#1f4468', MIST = '#a9cfdc', MOSS = '#7f9a4c', FRUIT = '#e2662e', PINE = '#e3a95c', OAK = '#94573a', CANE = '#8bb04a', PENCIL = '#4a4450';
export const INK = '#33303e', CREAM = '#fffaf0';
export const W = 720, H = 1280;
/** One log of the raft. */
export const CELL = 88;

const edge = (c: string, w = 3): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#fffaf0', color2: '#f3ead6', radius: 26, edge: 5, edgeColor: '#c9b896', gloss: 0, highlight: 0, border: edge('#6a6270', 2), text: { size: 30, color: INK } },
  buttons: {
    primary: { color: '#e8753c', color2: '#d9581f', edgeColor: '#93380f', border: edge('#7a3010', 2), text: { color: CREAM } },
    river: { color: '#3b7cab', color2: '#2c6590', edgeColor: '#173a58', border: edge('#173a58', 2), text: { color: CREAM } },
  },
  panel: { color: '#fffaf0', color2: '#fffaf0', radius: 18, edge: 0, highlight: 0, border: edge('#6a6270', 2) },
  panels: {
    say: { color: '#fffaf0f6', color2: '#fbf3e0f6', radius: 20, highlight: 0, edge: 0, border: edge('#6a6270', 2) },
    no: { color: '#f6ddd0', color2: '#f6ddd0', radius: 16, highlight: 0, edge: 0, border: edge('#b0482a', 2) },
    yes: { color: '#e6efcf', color2: '#e6efcf', radius: 16, highlight: 0, edge: 0, border: edge('#6d8a35', 2) },
    pick: { color: '#fff2c8b0', color2: '#fff2c8b0', radius: 30, highlight: 0, edge: 0, border: edge(FRUIT, 6) },
    veil: { color: '#fbf6eaf4', color2: '#eef3f0f4', radius: 0, highlight: 0, edge: 0 },
  },
  dialog: { title: { color: INK }, text: { color: INK } },
};

type Draw = (p: Wash) => void;
interface Pic { size: [number, number]; draw: Draw; seed?: number }
const PICS: Record<string, Pic> = {};
const add = (name: string, w: number, h: number, draw: Draw, seed = 1): void => { PICS[name] = { size: [w, h], draw: draw, seed: seed }; };

// ───────── Logs ─────────

add('pine', CELL, CELL, (p) => {
  p.bar(8, 3, 72, 74, PINE, { r: 14, rim: 0.42, to: '#f2cc86' }).circ(44, 74, 34, 11, '#f7e0b0', { rim: 0.4, rough: 1.4 });
  p.loop(44, 74, 24, 7, '#b27a3c', 1.6).loop(44, 74, 13, 4, '#b27a3c', 1.6).circ(44, 74, 3, 1.6, '#a86a2c', { rough: 0.6 });
  p.line([[20, 8], [21, 30], [19, 62]], '#a86a30', 1.8).line([[34, 6], [33, 40]], '#a86a30', 1.4).line([[52, 8], [54, 34], [52, 60]], '#a86a30', 1.8).line([[68, 10], [67, 50]], '#a86a30', 1.5).loop(44, 40, 6, 9, '#a0602a', 1.8);
  p.line([[8, 14], [80, 12]], '#6b5a48', 5, 0.8).line([[8, 56], [80, 57]], '#6b5a48', 5, 0.8);
}, 3);
add('oak', CELL, CELL, (p) => {
  p.bar(6, 2, 76, 76, OAK, { r: 12, rim: 0.5, to: '#b87a50' }).circ(44, 75, 36, 11, '#d6a679', { rim: 0.5, rough: 1.6 });
  p.loop(44, 75, 27, 8, '#6a3820', 2).loop(44, 75, 18, 5, '#6a3820', 1.8).loop(44, 75, 9, 2.6, '#6a3820', 1.6);
  for (const x of [15, 24, 33, 43, 54, 63, 73]) p.line([[x, 6 + x % 7], [x + 3, 24], [x - 2, 44], [x + 1, 62 - x % 5]], '#4e2818', 2.4, 0.75);
  p.circ(30, 34, 6, 8, '#5a2e1a', { rough: 1.6 }).circ(60, 22, 5, 6, '#5a2e1a', { rough: 1.4 });
  p.line([[6, 14], [82, 12]], '#e8d8b4', 5, 0.9).line([[6, 56], [82, 57]], '#e8d8b4', 5, 0.9);
}, 9);
add('bamboo', CELL, CELL, (p) => {
  for (let i = 0; i < 5; i++) { const x = 5 + i * 16, c = ['#8bb04a', '#9cbf58', '#7ba33e', '#a5c25c', '#86ab46'][i]; p.bar(x, 4 + (i * 5) % 7, 14, 72, c, { r: 6, rim: 0.42, rough: 1.2 }).circ(x + 7, 76 - (i * 3) % 4, 6.4, 5, '#dfe6a8', { rim: 0.5, rough: 0.7 }).circ(x + 7, 76 - (i * 3) % 4, 2.6, 2, '#5e7a2a', { rough: 0.4 }); const y = 22 + (i * 17) % 26; p.line([[x + 1, y], [x + 13, y]], '#4f6b22', 2.6).line([[x + 1, y + 30 > 68 ? y - 14 : y + 24], [x + 13, y + 30 > 68 ? y - 14 : y + 24]], '#4f6b22', 2.2); }
  p.line([[3, 12], [85, 11]], '#6b5a48', 4.6, 0.85).line([[3, 60], [85, 60]], '#6b5a48', 4.6, 0.85);
}, 5);
add('crack', CELL, CELL, (p) => { p.line([[44, 0], [36, 20], [52, 38], [38, 58], [46, 86]], '#b0301a', 7, 0.95, 0.2).line([[52, 38], [70, 46]], '#b0301a', 5, 0.95, 0.2).line([[36, 20], [18, 28]], '#b0301a', 5, 0.95, 0.2); });
add('gap', CELL, CELL, (p) => { p.bar(8, 8, 72, 72, '#dff0f4', { a: 0.3, r: 10, rim: 0.2 }); for (let i = 0; i < 4; i++) for (const [x0, y0, x1, y1] of [[10 + i * 18, 8, 20 + i * 18, 8], [10 + i * 18, 80, 20 + i * 18, 80], [8, 10 + i * 18, 8, 20 + i * 18], [80, 10 + i * 18, 80, 20 + i * 18]]) p.line([[x0, y0], [x1, y1]], CREAM, 3, 0.9, 0.2); });

// ───────── Growing wood, to be cut ─────────

add('treePine', 128, 140, (p) => { p.bar(57, 100, 14, 34, '#8a5a34', { r: 3 }); for (let i = 0; i < 4; i++) { const y = 96 - i * 24, w = 50 - i * 9; p.area([[64, y - 40], [64 + w, y + 10], [64 + w * 0.4, y + 5], [64, y + 14], [64 - w * 0.5, y + 5], [64 - w, y + 10]], i % 2 ? '#4f8060' : '#3f7056', { rough: 4, to: '#86a870' }); } p.line([[64, 6], [64, 98]], PENCIL, 1.4, 0.5).line([[40, 96], [30, 104]], PENCIL, 1.6, 0.6).line([[86, 72], [96, 80]], PENCIL, 1.6, 0.6); }, 11);
add('treeOak', 128, 140, (p) => { p.area([[52, 134], [58, 84], [44, 66], [62, 78], [72, 60], [72, 84], [80, 134]], '#7a4630', { rough: 1.8 }); for (const [x, y, r] of [[38, 60, 28], [66, 40, 32], [94, 62, 27], [64, 72, 26]]) p.circ(x, y, r, r * 0.86, '#c9803a', { rough: 6, to: '#a5a04a', rim: 0.35 }); for (let i = 0; i < 9; i++) { const r = dice(i + 4), x = 22 + r() * 84, y = 26 + r() * 54; p.loop(x, y, 6, 4, PENCIL, 1.4, 0.5, 0, 3); } }, 21);
add('treeBamboo', 128, 140, (p) => { for (let i = 0; i < 6; i++) { const x = 20 + i * 17, b = (i - 2.5) * 5; p.line([[x, 136], [x + b * 0.3, 80], [x + b, 14 + (i * 13) % 22]], i % 2 ? '#7ba33e' : '#9cbf58', 9, 0.95, 0.15); for (let k = 0; k < 4; k++) p.line([[x - 4 + b * k * 0.1, 118 - k * 26], [x + 6 + b * k * 0.1, 118 - k * 26]], '#4f6b22', 2); } for (let i = 0; i < 16; i++) { const r = dice(i + 50), x = 12 + r() * 104, y = 10 + r() * 62, d = r() < 0.5 ? -1 : 1; p.area([[x, y], [x + d * 13, y + 3], [x + d * 26, y + 13], [x + d * 11, y + 8]], '#6d9238', { rough: 1, rim: 0.2 }); } }, 31);

// ───────── People: a coat, a head, and what they carry ─────────

type Item = (p: Wash) => void;
const L = (p: Wash, pts: [number, number][], c = PENCIL, w = 2): Wash => p.line(pts, c, w, 0.9, 0.3);
const ITEMS: Item[] = [
  (p) => { p.bar(48, 58, 44, 34, '#c8482e', { r: 6 }).circ(70, 58, 22, 8, '#f3e2bc', { rim: 0.4 }); L(p, [[49, 66], [56, 86], [63, 66], [70, 88], [77, 66], [84, 86], [91, 66]], CREAM, 2.6); L(p, [[60, 52], [48, 42]], '#8a5a34', 3); }, // drum
  (p) => { p.circ(70, 74, 19, 13, '#fdfaf2', { rim: 0.35 }).line([[82, 68], [88, 52], [84, 44]], '#fdfaf2', 9, 1, 0.1).circ(83, 43, 7, 6, '#fdfaf2', { rim: 0.35, rough: 1 }).area([[88, 42], [97, 45], [88, 47]], FRUIT, { rough: 0.6 }).circ(84, 42, 1.4, 1.4, INK, { rough: 0.2 }); L(p, [[58, 72], [70, 80], [82, 74]], '#9a9aa8'); }, // goose
  (p) => { p.bar(50, 56, 42, 36, '#8a6aa0', { r: 10 }).bar(56, 40, 28, 20, '#c9a05a', { r: 5 }); L(p, [[50, 72], [92, 70]], '#4a3258', 3); L(p, [[70, 56], [72, 92]], '#4a3258', 3); L(p, [[88, 56], [94, 36]], '#8a5a34', 3); p.circ(95, 34, 5, 7, '#d8c08a', { rough: 1 }); }, // the household
  (p) => { L(p, [[66, 96], [72, 6]], '#a8743c', 5); L(p, [[84, 98], [90, 8]], '#a8743c', 5); for (let i = 0; i < 7; i++) L(p, [[67 + i, 86 - i * 12], [84 + i, 88 - i * 12]], '#a8743c', 4); }, // ladder
  (p) => { for (const [x, y] of [[58, 66], [78, 66]]) p.bar(x - 10, y, 20, 28, '#eaa52c', { r: 6, to: '#f7cf6a' }).bar(x - 9, y - 7, 18, 8, '#fbf6ea', { r: 3, rim: 0.4 }); p.bar(50, 78, 16, 8, CREAM, { r: 2, rough: 1 }); }, // honey
  (p) => { L(p, [[78, 98], [82, 6]], '#c23a26', 6); for (let i = 0; i < 6; i += 2) L(p, [[78.4 + i * 0.6, 88 - i * 14], [79 + i * 0.6, 74 - i * 14]], CREAM, 6); p.bar(52, 72, 18, 22, '#f4ead0', { r: 2, rim: 0.4 }); L(p, [[56, 80], [66, 78]]); }, // measuring rod
  (p) => { for (const [x, y, c] of [[62, 62, '#f0a0b0'], [72, 56, '#fdfaf2'], [80, 64, '#f0a0b0'], [70, 68, '#e2662e']] as [number, number, string][]) p.circ(x, y, 8, 8, c, { rim: 0.4, rough: 2 }); p.area([[62, 72], [80, 72], [72, 96]], '#dfe8d0', { rim: 0.4 }); }, // flowers
  (p) => { p.bar(52, 16, 40, 80, '#4f8a78', { r: 2, rim: 0.4 }).bar(58, 24, 28, 28, '#3f7464', { r: 2 }).bar(58, 60, 28, 28, '#3f7464', { r: 2 }).circ(84, 56, 3.4, 3.4, '#f0c040', { rough: 0.4 }); }, // door
  (p) => { p.area([[50, 74], [92, 74], [84, 95], [58, 95]], '#c9a05a', { rim: 0.4 }); L(p, [[54, 82], [88, 81]], '#8a6430'); L(p, [[56, 74], [71, 54], [86, 74]], '#8a6430', 3); p.circ(64, 73, 6, 5, '#e2662e', { rough: 0.8 }).circ(76, 72, 6, 6, '#e2662e', { rough: 0.8 }); }, // basket
  (p) => { p.bar(48, 62, 42, 30, '#3f6f9f', { r: 5 }); L(p, [[48, 66], [69, 80], [90, 66]], '#1f3c5c', 2.6); for (let i = 0; i < 3; i++) p.bar(54 + i * 11, 52 - i % 2 * 5, 9, 14, CREAM, { r: 1, rim: 0.4, rough: 0.8 }); }, // post
  (p) => { p.area([[74, 14], [94, 40], [74, 72], [56, 40]], '#e2662e', { rim: 0.3, to: '#f3b050' }); L(p, [[74, 14], [74, 72]]); L(p, [[56, 40], [94, 40]]); L(p, [[74, 72], [66, 82], [78, 90], [70, 98]], '#2f6f9f', 2.4); }, // kite
  (p) => { p.bar(54, 38, 34, 58, '#7a4630', { r: 8 }).circ(71, 55, 12, 12, CREAM, { rim: 0.4 }).bar(63, 72, 16, 18, '#3a2620', { r: 3 }).circ(71, 82, 4.4, 4.4, '#f0c040', { rough: 0.4 }); L(p, [[71, 46], [71, 55], [78, 58]]); }, // clock
  (p) => { p.circ(70, 74, 18, 19, '#b85c3c', { rim: 0.45, to: '#d98a5c' }).bar(60, 50, 20, 9, '#8a3c24', { r: 3 }); L(p, [[54, 70], [62, 74], [70, 68], [78, 74], [87, 69]], CREAM, 2.6); }, // pot
  (p) => { p.area([[46, 84], [94, 84], [86, 96], [54, 96]], '#a8743c').circ(70, 70, 16, 14, '#e6d7f0', { rim: 0.4 }).circ(70, 64, 5, 4, '#9a78b8', { rough: 1 }); L(p, [[50, 84], [92, 84]], '#6a4420', 3); }, // yarn on a sledge
  (p) => { p.bar(48, 74, 46, 20, '#c9a05a', { r: 5 }); for (let i = 0; i < 4; i++) p.fill(oval(56 + i * 10, 68 - i % 2 * 4, 9, 7, 0.4), [40, 50, 98, 84], '#d8944a', { rim: 0.4, to: '#f0c27a', rough: 1.2 }); L(p, [[48, 82], [94, 82]], '#8a6430'); }, // bread
  (p) => { for (const [x, c] of [[62, '#2f6f9f'], [74, '#c8482e'], [86, '#e6b030']] as [number, string][]) { p.area([[x - 6, 90], [x, 22], [x + 6, 90]], c, { rough: 1.2 }); L(p, [[x, 90], [x, 98]], PENCIL, 3); } }, // umbrellas
  (p) => { p.circ(70, 76, 18, 18, '#a04a28', { to: '#c8743c' }).circ(70, 50, 13, 13, '#a04a28', { to: '#c8743c' }); L(p, [[70, 86], [72, 10]], '#4a2418', 5); L(p, [[62, 62], [62, 72]]); L(p, [[78, 62], [78, 72]]); }, // cello
  (p) => { p.area([[56, 78], [86, 78], [82, 97], [60, 97]], '#b85c3c'); L(p, [[71, 78], [71, 40]], '#6a4420', 4); for (const [x, y] of [[60, 44], [80, 40], [70, 28], [84, 56], [60, 58]]) p.circ(x, y, 10, 9, MOSS, { rough: 3 }); p.circ(64, 50, 4, 5, '#f0c040', { rough: 0.5 }).circ(80, 48, 4, 5, '#f0c040', { rough: 0.5 }); }, // pear tree
  (p) => { L(p, [[84, 98], [76, 24]], '#6a4420', 4); p.circ(74, 26, 26, 26, '#ffe49a', { a: 0.4, rim: 0, rough: 6 }).bar(65, 14, 20, 26, '#f7c84a', { r: 4, rim: 0.5 }); L(p, [[64, 14], [86, 14]], INK, 4); L(p, [[64, 40], [86, 40]], INK, 4); }, // lamp
  (p) => { p.circ(70, 64, 19, 19, '#5b9cc0', { rim: 0.4 }).circ(64, 58, 9, 7, MOSS, { rough: 3 }).circ(78, 70, 7, 8, MOSS, { rough: 3 }); L(p, [[56, 84], [70, 90], [86, 82]], '#a8743c', 4); L(p, [[70, 90], [70, 98]], '#a8743c', 5); }, // globe
  (p) => { L(p, [[56, 98], [88, 8]], '#a8743c', 4); L(p, [[88, 8], [92, 60]], PENCIL, 1.4); p.fill(oval(88, 68, 12, 7, -0.9), [70, 50, 98, 90], '#8fa8b8', { rim: 0.5, rough: 1 }); }, // fishing rod
  (p) => { p.area([[56, 90], [60, 58], [66, 48], [78, 48], [84, 58], [88, 90]], '#e6b030', { rim: 0.5, to: '#f7d878' }).circ(72, 93, 6, 5, '#a8741c', { rough: 0.6 }); L(p, [[54, 90], [90, 90]], '#a8741c', 4); L(p, [[66, 48], [72, 38], [78, 48]], '#a8741c', 3); }, // great bell
  (p) => { p.bar(50, 44, 44, 34, CREAM, { r: 2, rim: 0.4 }).circ(64, 60, 9, 7, '#7fb4cc', { rough: 3 }).circ(80, 64, 8, 6, MOSS, { rough: 3 }).circ(82, 52, 4, 4, FRUIT, { rough: 1 }); L(p, [[56, 98], [66, 78]], '#a8743c', 4); L(p, [[90, 98], [80, 78]], '#a8743c', 4); }, // painting
  (p) => { p.circ(70, 78, 17, 16, '#c8482e', { rough: 3 }); L(p, [[56, 74], [70, 66], [86, 78]], '#8a2a18'); L(p, [[56, 84], [72, 92], [84, 82]], '#8a2a18'); L(p, [[54, 60], [84, 92]], '#a8a4b0', 3); L(p, [[88, 58], [60, 92]], '#a8a4b0', 3); }, // knitting
  (p) => { p.circ(66, 74, 24, 13, '#f4ead8', { rim: 0.4 }); L(p, [[48, 68], [84, 80]], '#7fa0c0', 3); L(p, [[56, 62], [90, 72]], '#7fa0c0', 3); }, // pillow
  (p) => { p.circ(70, 78, 22, 18, '#5a6070', { rim: 0.5, to: '#8a90a0' }).circ(70, 63, 22, 7, '#c86a3c', { rough: 1.6 }); L(p, [[48, 68], [44, 56]], INK, 4); L(p, [[92, 68], [96, 56]], INK, 4); L(p, [[64, 52], [60, 42], [66, 34]], '#a8a4b0', 2); L(p, [[76, 52], [80, 42], [74, 32]], '#a8a4b0', 2); }, // stew
  (p) => { L(p, [[56, 32], [92, 26]], '#a8743c', 4); L(p, [[62, 32], [64, 62]], PENCIL, 1.2); L(p, [[86, 28], [80, 62]], PENCIL, 1.2); p.circ(72, 60, 7, 7, '#f4d0a8', { rim: 0.4, rough: 0.8 }).area([[62, 68], [82, 68], [86, 90], [58, 90]], '#c8482e', { rough: 1.4 }); L(p, [[64, 90], [62, 99]]); L(p, [[80, 90], [82, 99]]); }, // puppet
  (p) => { p.fill(rod(56, 72, 92, 36, 7, 10), [40, 20, 100, 90], '#3a5478', { rim: 0.4 }).fill(rod(90, 38, 94, 34, 11, 11), [70, 18, 100, 58], '#e6b030', { rim: 0.4, rough: 1 }); L(p, [[70, 62], [60, 98]], '#a8743c', 3); L(p, [[70, 62], [84, 98]], '#a8743c', 3); }, // telescope
];
/** coat, coat below, hair, skin, head: 0 short hair, 1 bun, 2 long, 3 cap, 4 straw hat, 5 scarf, 6 bald with beard, 7 high hat, 8 curls */
const FOLK: [string, string, string, string, number][] = [
  ['#3f6f9f', '#6a9cc0', '#33283a', '#f2c9a0', 3], ['#e8c25a', '#f2dc94', '#7a4a34', '#f4d2ae', 5], ['#7fa05a', '#a8c080', '#33283a', '#eab98c', 1], ['#c8723c', '#e2a060', '#a04a28', '#f4d2ae', 0], ['#f0ead8', '#fdfaf2', '#8a5a34', '#e0a878', 4], ['#5a6070', '#8a90a0', '#6a6270', '#f2c9a0', 7], ['#33303e', '#5a5668', '#33283a', '#f4d2ae', 0],
  ['#a8743c', '#c9a05a', '#6a4430', '#d89c6c', 6], ['#8a6aa0', '#b098c4', '#d8d4dc', '#f2c9a0', 1], ['#2f6f9f', '#5b9cc0', '#a04a28', '#f4d2ae', 3], ['#5b9c8c', '#8cc0b0', '#33283a', '#b87850', 8], ['#7a4630', '#a87050', '#d8d4dc', '#f2c9a0', 6], ['#c86a4c', '#e09a78', '#33283a', '#8a5638', 5], ['#d8a0b0', '#f0c4d0', '#c9a05a', '#f4d2ae', 2],
  ['#fdfaf2', '#fffdf6', '#7a4a34', '#eab98c', 7], ['#c8482e', '#e07a5c', '#33283a', '#f2c9a0', 4], ['#3a2c40', '#5e4c68', '#8a5a34', '#f4d2ae', 2], ['#7f9a4c', '#a8c078', '#6a6270', '#d89c6c', 4], ['#4a5478', '#7a86a8', '#33283a', '#f2c9a0', 3], ['#94573a', '#bc8460', '#d8d4dc', '#f4d2ae', 1], ['#3f7f8c', '#74aab4', '#8a5a34', '#eab98c', 4],
  ['#6a6270', '#948c9c', '#33283a', '#b87850', 6], ['#e6d2b0', '#f4e6cc', '#a04a28', '#f4d2ae', 8], ['#b84c5c', '#d88490', '#d8d4dc', '#f2c9a0', 1], ['#8fa8c0', '#b8cadc', '#33283a', '#f2c9a0', 0], ['#fdfaf2', '#fffdf6', '#33283a', '#d89c6c', 7], ['#8a3c5c', '#b86c88', '#33283a', '#f4d2ae', 2], ['#2a3a5c', '#4c6088', '#c9c4d0', '#8a5638', 5]];
function person(p: Wash, who: number): void {
  const [coat, low, hair, skin, head] = who < 0 ? ['#e2662e', '#f0a060', '#33283a', '#eab98c', 4] as [string, string, string, string, number] : FOLK[who], behind = [2, 3, 5, 7, 10, 11, 15, 16, 18, 20].includes(who);
  p.circ(48, 102, 34, 6, '#1f4468', { a: 0.25, rim: 0, rough: 2 });
  if (head === 2) p.circ(38, 38, 18, 24, hair, { rough: 2 });
  if (who >= 0 && behind) ITEMS[who](p);
  p.area([[27, 52], [51, 52], [60, 100], [18, 100]], coat, { rough: 2, to: low, mix: (_x, y) => Math.max(0, Math.min(1, (y - 60) / 40)), rim: 0.36 });
  L(p, [[39, 58], [40, 98]], '#33303e', 1.4); L(p, [[28, 56], [22, 78]], '#33303e', 1.4);
  p.circ(39, 36, 14.5, 15, skin, { rim: 0.24, rough: 1, pale: 0.15 }).circ(31, 41, 3.4, 2.4, '#e88a70', { a: 0.5, rim: 0, rough: 0.6 }).circ(47, 41, 3.4, 2.4, '#e88a70', { a: 0.5, rim: 0, rough: 0.6 });
  p.circ(34, 37, 1.7, 2.1, INK, { rough: 0.2, pale: 0 }).circ(45, 37, 1.7, 2.1, INK, { rough: 0.2, pale: 0 }); L(p, [[36, 43], [39.5, 45], [43, 43]], '#8a3c2c', 1.8);
  const top = (d: number): Sd => only(oval(39, 34, 16.5, 17), (_x, y) => y - d);
  if (head === 0 || head === 2) p.fill(cutout(top(33), oval(44, 40, 11, 12)), [18, 10, 62, 44], hair, { rough: 1.4 });
  else if (head === 1) p.fill(cutout(top(33), oval(40, 41, 12, 12)), [18, 10, 62, 44], hair, { rough: 1.4 }).circ(39, 14, 8, 7, hair, { rough: 1.4 });
  else if (head === 3) { p.fill(top(29), [18, 10, 62, 40], coat, { rough: 1.2, rim: 0.4 }); L(p, [[22, 30], [59, 30]], INK, 4); }
  else if (head === 4) { p.fill(top(29), [18, 8, 62, 40], '#e0bc6a', { rough: 1, rim: 0.4 }).circ(39, 28, 28, 6.5, '#ecd08a', { rim: 0.5, rough: 1.4 }); L(p, [[25, 24], [53, 24]], who < 0 ? '#2f6f9f' : '#a05a34', 4); }
  else if (head === 5) p.fill(cutout(oval(39, 34, 18, 19), oval(40, 38, 11.5, 12)), [16, 10, 64, 58], who === 1 ? '#c8482e' : who === 12 ? '#e6b030' : '#8a6aa0', { rough: 1.4, rim: 0.4 });
  else if (head === 6) { p.fill(only(oval(39, 44, 15, 17), (_x, y) => 42 - y), [18, 36, 62, 66], hair, { rough: 2 }); L(p, [[35, 47], [43, 47]], '#8a3c2c', 1.8); }
  else if (head === 7) { const c = who === 5 ? '#5a6070' : '#fdfaf2'; p.bar(26, 2, 27, 24, c, { r: who === 5 ? 2 : 9, rim: 0.45, rough: 1.2 }).bar(22, 23, 35, 6, c, { r: 3, rim: 0.45, rough: 1 }); }
  else for (const [x, y] of [[26, 26], [33, 19], [42, 18], [51, 24], [55, 33], [23, 35]]) p.circ(x, y, 7.6, 7.6, hair, { rough: 1.6 });
  if (who < 0) { L(p, [[76, 4], [66, 100]], '#8a5a34', 5); p.circ(65.5, 96, 7, 12, '#a8743c', { rough: 1 }); L(p, [[52, 60], [70, 66]], '#e2662e', 8); p.circ(71, 66, 5, 5, skin, { rough: 0.6 }); }
  else { if (!behind) ITEMS[who](p); if (who === 24) { L(p, [[31, 37], [37, 38]], INK, 2); L(p, [[42, 38], [48, 37]], INK, 2); } }
}
for (let i = 0; i < 28; i++) add('guest' + i, 100, 110, (p) => person(p, i), i + 2);
add('azhou', 100, 110, (p) => person(p, -1), 40);

// ───────── The six rivers ─────────

/** meadow, second green, tree, accent, water, rock */
export const LAND: [string, string, string, string, string, string][] = [
  ['#c9d68c', '#a8c070', '#8fae58', '#e8c25a', '#5b9cc0', '#8a8a94'], ['#e4dcc0', '#c8cda0', '#a5b080', '#fdfaf2', '#6aa6bc', '#9a968c'], ['#d2c4b4', '#a89c98', '#7c7482', '#b85c6c', '#47789c', '#5e5a6c'],
  ['#ecc890', '#e09c5c', '#cf5a30', '#f0b84a', '#3f7f9c', '#8a7468'], ['#bcd6c0', '#86b0a0', '#4c8074', '#f2dc94', '#3f8cb8', '#78848c'], ['#f0d8a4', '#d8b46c', '#9c8a48', '#e2662e', '#4a74a8', '#86788a']];
function bush(p: Wash, x: number, y: number, r: number, k: number, kind: number): void {
  const c = LAND[k];
  if (kind === 0) { p.line([[x, y + r], [x + 2, y]], '#7a5a44', Math.max(3, r * 0.16)); for (let i = 0; i < 3; i++) p.circ(x + (i - 1) * r * 0.6, y - r * 0.2 - (i % 2) * r * 0.5, r * 0.66, r * 0.58, i % 2 ? c[2] : c[1], { rough: 5, rim: 0.3, to: c[3] }); }
  else if (kind === 1) { p.line([[x, y + r], [x, y - r]], '#7a5a44', 3); for (let i = 0; i < 6; i++) { const d = (i - 2.5) * r * 0.32; p.line([[x, y - r], [x + d * 0.8, y - r * 0.7], [x + d * 1.3, y + r * 0.5]], c[2], 5, 0.7, 0.4); } }
  else if (kind === 2) p.area([[x - r, y + r * 0.6], [x - r * 0.5, y - r * 0.5], [x + r * 0.1, y - r * 0.8], [x + r * 0.8, y - r * 0.1], [x + r, y + r * 0.6]], c[5], { rough: 3, rim: 0.45 }).line([[x - r * 0.4, y - r * 0.4], [x - r * 0.1, y + r * 0.3]], PENCIL, 2, 0.6);
  else for (let i = 0; i < 7; i++) p.line([[x + (i - 3) * r * 0.2, y + r * 0.6], [x + (i - 3) * r * 0.34, y - r * 0.5 - (i % 3) * r * 0.2]], i % 2 ? c[2] : c[1], 3, 0.85, 0.3);
}
const KIND = [[1, 3, 1], [3, 0, 3], [2, 2, 0], [0, 0, 3], [0, 2, 1], [3, 0, 2]];
const currents = (p: Wash, x0: number, x1: number, y0: number, y1: number, n: number, seed: number): void => { const r = dice(seed); for (let i = 0; i < n; i++) { const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0), w = 14 + r() * 34; p.line([[x, y], [x + w * 0.5, y - 4], [x + w, y]], CREAM, 2.4, 0.55, 0.4); } };
for (let k = 0; k < 6; k++) {
  // The landing: two arms come together from above; the raft lies in the pool; the shore is below.
  add('land' + k, W, H, (p) => {
    const c = LAND[k], r = dice(k + 5);
    p.paper().fill((_x, y) => y - H, [0, 0, W, H], c[0], { a: 0.5, rough: 0, rim: 0, pale: 0.6, to: c[1] });
    const island = poly([322, -20], [398, -20], [404, 300], [388, 470], [360, 540], [332, 470], [316, 300]), stream = poly([14, -20], [706, -20], [700, 520], [688, 760], [640, 862], [500, 880], [250, 886], [90, 866], [34, 770], [20, 520]);
    p.fill(cutout(stream, island), [0, 0, W, 900], c[4], { rough: 9, rim: 0.36, pale: 0.55, to: '#8fc4d4' });
    p.fill(island, [300, 0, 420, 560], c[1], { rough: 5, rim: 0.3, to: c[0] });
    for (let i = 0; i < 6; i++) bush(p, 348 + (i % 2) * 24, 150 + i * 62, 22, k, KIND[k][i % 3]);
    currents(p, 40, 300, 190, 860, 22, k + 30); currents(p, 420, 680, 190, 860, 22, k + 60);
    p.line([[40, 868], [150, 884], [300, 890], [480, 888], [620, 872], [690, 840]], PENCIL, 3, 0.6);
    // The meadow and a small landing stage.
    p.area([[-10, 884], [250, 900], [500, 896], [730, 850], [730, 1290], [-10, 1290]], c[0], { a: 0.5, rough: 8, rim: 0.12, to: c[1] });
    for (let i = 0; i < 26; i++) { const x = r() * W, y = 910 + r() * 350; p.line([[x, y], [x + 4, y - 10], [x + 8, y]], c[2], 2, 0.6); }
    for (let i = 0; i < 6; i++) p.bar(334 + (i % 2) * 2, 862 + i * 16, 54, 13, '#c9a878', { r: 2, rim: 0.4, rough: 1.4 });
  }, k + 3);
  // Both sides of the river on the way, each a piece that repeats.
  for (const side of [0, 1]) for (const hard of [0, 1]) add((hard ? 'cliff' : 'bank') + side + k, 400, 640, (p) => {
    const c = LAND[k], r = dice(k * 7 + side + hard * 3), m = (x: number): number => (side ? 399 - x : x), at = (y: number): number => 360 + Math.sin(y / 640 * Math.PI * 2 + k) * 16 + Math.sin(y / 640 * Math.PI * 6) * (hard ? 3 : 8);
    const shore: Sd = (x, y) => m(x) - at(y);
    p.fill(shore, [0, 0, 400, 640], hard ? c[5] : c[0], { rough: 0, rim: 0.4, pale: 0.4, to: hard ? '#6a6472' : c[1] });
    if (!hard) p.fill((x, y) => Math.abs(m(x) - at(y) + 12) - 5, [0, 0, 400, 640], '#fbf0d4', { rim: 0, rough: 0, a: 0.8 });
    for (let i = 0; i < 9; i++) { const y = 60 + (i * 67) % 540, x = 40 + r() * 230; if (hard) { p.line([[m(x + 60), y], [m(x + 100), y + 24], [m(x + 88), y + 60]], '#3c3848', 3, 0.6); p.line([[m(330), y], [m(344), y + 26]], '#3c3848', 3, 0.7); } else bush(p, m(x), y, 26 + r() * 20, k, KIND[k][i % 3]); }
  }, k * 4 + side + hard * 2);
  add('stream' + k, W, H, (p) => { p.paper().fill(() => -40, [0, 0, W, H], LAND[k][4], { rough: 0, rim: 0, pale: 0.6, to: '#8fc4d4', a: 0.95 }); }, k + 8);
  // A strip of each river for the page where one is chosen.
  add('strip' + k, 664, 158, (p) => {
    const c = LAND[k], body = rect(6, 6, 652, 146, 26);
    p.fill(body, [0, 0, 664, 158], c[0], { rim: 0.3, rough: 4, to: c[1] }).fill(only(body, (x, y) => Math.abs(y - 84 - Math.sin(x / 90 + k) * 18) - 26 - (k === 4 ? 14 : 0) + (k === 0 ? 6 : 0)), [0, 0, 664, 158], c[4], { rim: 0.36, rough: 4, to: '#9ccada' });
    for (let i = 0; i < 9; i++) { const x = 60 + i * 66, y = i % 2 ? 26 : 134; bush(p, x, y, 15, k, KIND[k][i % 3]); }
  }, k + 12);
}
add('wave', 130, 30, (p) => { p.line([[4, 20], [24, 9], [46, 18], [70, 8], [94, 18], [126, 10]], CREAM, 4, 0.85, 0.3); });
add('tooth', 120, 120, (p) => { p.circ(60, 98, 54, 16, CREAM, { a: 0.8, rough: 6, rim: 0 }).area([[16, 98], [34, 40], [52, 12], [68, 34], [90, 46], [106, 98]], '#4c4a5c', { rough: 3, rim: 0.5, to: '#8a86a0' }).line([[52, 14], [56, 50], [44, 90]], '#2c2a3a', 3, 0.7).line([[74, 40], [80, 88]], '#2c2a3a', 2.4, 0.6); }, 6);
add('stones', W, 420, (p) => { const r = dice(9); p.fill(oval(360, 210, 322, 170), [0, 0, W, 420], '#f0dcae', { a: 0.72, rough: 16, rim: 0.1 }); for (let i = 0; i < 70; i++) { const x = 40 + r() * 640, y = 40 + r() * 340, q = 8 + r() * 15; if (oval(360, 210, 305, 155)(x, y) < 0) p.circ(x, y, q, q * 0.72, ['#c9b48c', '#a8a49c', '#e0c89c', '#b8a08c'][i % 4], { rough: 1.6, rim: 0.4 }); } }, 7);
add('foam', 90, 90, (p) => { p.circ(45, 45, 32, 32, CREAM, { a: 0.75, rough: 10, rim: 0 }); }, 14);

// ───────── The four waters as signs: count the squares, the drops, the rocks ─────────

const SQ = 42;
const square = (p: Wash, x: number, y: number, c = CREAM): void => { for (const [a, b, d, e] of [[0, 0, 1, 0], [1, 0, 1, 1], [1, 1, 0, 1], [0, 1, 0, 0]]) p.line([[x + 4 + a * (SQ - 8), y + 4 + b * (SQ - 8)], [x + 4 + d * (SQ - 8), y + 4 + e * (SQ - 8)]], c, 3, 0.95, 0.1); };
const drop = (p: Wash, x: number, y: number, r: number, c: string): void => { p.fill(both(oval(x, y + r * 0.3, r * 0.72, r * 0.7), poly([x, y - r * 1.05], [x + r * 0.62, y], [x - r * 0.62, y])), [x - r * 2, y - r * 2, x + r * 2, y + r * 2], c, { rough: 0.8, rim: 0.4 }).circ(x - r * 0.24, y + r * 0.3, r * 0.16, r * 0.26, CREAM, { rough: 0.2, rim: 0, pale: 0 }); };
for (const w of [1, 2]) for (const l of [2, 3, 4, 5]) add('gorge' + w + 'x' + l, 300, 136, (p) => {
  const x0 = 150 - l * SQ / 2, y0 = 68 - w * SQ / 2;
  p.fill(only(cutout(rect(4, 4, 292, 128, 16), rect(x0 - 6, y0 - 3, l * SQ + 12, w * SQ + 6, 4)), (x, y) => (Math.abs(y - 68) < w * SQ / 2 + 3 ? Math.max(x0 - 60 - x, x - (x0 + l * SQ + 60)) * -1 : -9) > 60 ? 9 : -9), [0, 0, 300, 136], '#6a6678', { rough: 3, rim: 0.5, to: '#9a94a8' });
  p.fill(rect(0, y0 - 3, 300, w * SQ + 6), [0, y0 - 3, 300, y0 + w * SQ + 3], '#2c5f8c', { rough: 1.6, rim: 0.4 });
  for (let i = 0; i < l; i++) for (let k = 0; k < w; k++) square(p, x0 + i * SQ, y0 + k * SQ);
  for (const [x, y, u, v] of [[30, 14, 44, 34], [90, 10, 82, 30], [220, 16, 236, 34], [262, 104, 250, 126], [56, 122, 70, 104], [188, 124, 196, 106]]) if (Math.abs(y - 68) > w * SQ / 2 + 6 && Math.abs(v - 68) > w * SQ / 2 + 6) p.line([[x, y], [u, v]], '#3c3848', 2.6, 0.7);
}, w * 5 + l);
for (let n = 3; n <= 7; n++) add('lake' + n, 300, 136, (p) => {
  p.circ(150, 68, 142, 60, '#7fbcd2', { rough: 8, rim: 0.4, to: '#b4dbe4' }).line([[18, 58], [34, 50], [52, 58], [70, 50]], CREAM, 3).line([[226, 92], [244, 84], [262, 92], [282, 84]], CREAM, 3).line([[222, 34], [240, 26], [258, 34]], CREAM, 3).line([[36, 100], [54, 92], [72, 100]], CREAM, 3);
  const top = Math.ceil(n / 2); for (let i = 0; i < n; i++) { const row = i < top ? 0 : 1, m = row ? n - top : top; square(p, 150 + ((row ? i - top : i) - m / 2) * SQ, 26 + row * SQ, '#1f4468'); }
}, n);
for (let n = 1; n <= 5; n++) add('shoal' + n, 300, 136, (p) => {
  const r = dice(n); p.circ(150, 74, 142, 54, '#f0dcae', { rough: 8, rim: 0.2 }); for (let i = 0; i < 26; i++) { const x = 24 + r() * 252, y = 34 + r() * 82; p.circ(x, y, 9, 6, i % 2 ? '#cdb78e' : '#b4aa9c', { rough: 1.2, rim: 0.4 }); }
  for (let i = 0; i < n; i++) drop(p, 150 + (i - (n - 1) / 2) * 48, 66, 23, '#2f7fb4');
}, n + 9);
for (let n = 1; n <= 3; n++) add('reef' + n, 300, 136, (p) => { for (let i = 0; i < n; i++) { const x = 150 + (i - (n - 1) / 2) * 88; p.circ(x, 108, 44, 13, CREAM, { a: 0.85, rough: 6, rim: 0 }).area([[x - 36, 108], [x - 20, 52], [x - 6, 18], [x + 10, 44], [x + 24, 56], [x + 38, 108]], '#4c4a5c', { rough: 3, rim: 0.5, to: '#8a86a0' }).line([[x - 5, 22], [x - 2, 60], [x - 12, 100]], '#2c2a3a', 3, 0.7); } }, n + 20);

// ───────── Small signs ─────────

const icon = (name: string, draw: Draw, seed = 2): void => add(name, 64, 64, draw, seed);
const bell = (p: Wash, on: boolean): void => { const c = on ? '#f0b430' : '#d8d2c6'; p.area([[12, 48], [18, 24], [26, 12], [38, 12], [46, 24], [52, 48]], c, { rough: 1.2, rim: 0.5, to: on ? '#fbe08a' : '#ece8de' }).circ(32, 53, 7, 6, on ? '#a8641c' : '#b8b0a4', { rough: 0.6 }).line([[10, 48], [54, 48]], on ? '#a8641c' : '#a8a094', 5, 0.95, 0.1).loop(32, 9, 5, 5, on ? '#a8641c' : '#a8a094', 3); };
icon('bell', (p) => bell(p, true)); icon('noBell', (p) => bell(p, false));
icon('sun', (p) => { p.circ(32, 32, 15, 15, '#f0a030', { rough: 1.4, rim: 0.4, to: '#f7cf6a' }); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; p.line([[32 + Math.cos(a) * 20, 32 + Math.sin(a) * 20], [32 + Math.cos(a) * 28, 32 + Math.sin(a) * 28]], '#e2862e', 4, 0.95, 0.2); } });
icon('noSun', (p) => { p.loop(32, 32, 14, 14, '#a8a094', 3); });
icon('sack', (p) => { p.area([[14, 56], [10, 36], [22, 20], [42, 20], [54, 36], [50, 56]], '#b89468', { rough: 1.6, rim: 0.5, to: '#d8b88a' }).area([[22, 20], [18, 8], [32, 13], [46, 8], [42, 20]], '#b89468', { rough: 1, rim: 0.5 }).line([[20, 21], [44, 21]], '#7a4630', 4, 0.95, 0.1); });
icon('drop', (p) => drop(p, 32, 34, 25, '#2f7fb4')); icon('noDrop', (p) => drop(p, 32, 34, 25, '#d6dcdc'));
icon('mGorge', (p) => { p.bar(4, 4, 56, 18, '#6a6678', { r: 5, rim: 0.5 }).bar(4, 42, 56, 18, '#6a6678', { r: 5, rim: 0.5 }).line([[6, 32], [58, 32]], BLUE, 8, 0.95, 0.1); });
icon('mLake', (p) => { for (const y of [20, 42]) p.line([[4, y + 6], [16, y - 5], [32, y + 6], [46, y - 5], [60, y + 5]], BLUE, 8, 0.95, 0.1); });
icon('mReef', (p) => { p.area([[8, 56], [20, 26], [30, 6], [42, 28], [56, 56]], '#4c4a5c', { rough: 1.4, rim: 0.4 }); });
icon('menu', (p) => { for (const y of [17, 32, 47]) p.line([[12, y], [52, y + 1]], INK, 6, 0.95, 0.15); });
icon('back', (p) => { p.line([[42, 10], [20, 32], [42, 54]], INK, 7, 0.95, 0.15); });
icon('undo', (p) => { p.loop(34, 36, 18, 17, INK, 6, 0.95, -2.6, 2.4).area([[6, 26], [26, 14], [26, 38]], INK, { rough: 1 }); });
icon('map', (p) => { p.area([[8, 14], [24, 8], [40, 14], [56, 8], [56, 50], [40, 56], [24, 50], [8, 56]], '#f7ecd0', { rough: 1, rim: 0.5 }).line([[16, 46], [26, 34], [36, 38], [48, 18]], BLUE, 5, 0.95, 0.1).line([[24, 10], [24, 50]], PENCIL, 1.6).line([[40, 14], [40, 55]], PENCIL, 1.6); });
icon('think', (p) => { p.circ(32, 26, 24, 18, CREAM, { rough: 2, rim: 0.5 }).circ(18, 50, 6, 5, CREAM, { rough: 1, rim: 0.5 }).circ(9, 59, 3, 3, CREAM, { rough: 0.6, rim: 0.5 }); for (const x of [22, 32, 42]) p.circ(x, 26, 3, 3, INK, { rough: 0.4 }); });
icon('rope', (p) => { p.loop(32, 32, 20, 16, '#b8864a', 7, 0.95).loop(32, 34, 11, 8, '#a06c34', 6, 0.95).line([[48, 42], [58, 56]], '#b8864a', 6, 0.95, 0.1); });
icon('reed', (p) => { p.fill(rod(10, 52, 52, 14, 7, 6), [0, 0, 64, 64], '#a5b45a', { rim: 0.5 }); for (let i = 0; i < 3; i++) p.circ(26 + i * 9, 38 - i * 8, 2.6, 2.6, INK, { rough: 0.3 }); });
icon('flag', (p) => { p.line([[16, 6], [18, 60]], '#7a4630', 5, 0.95, 0.1).area([[18, 8], [56, 14], [42, 24], [56, 36], [18, 34]], FRUIT, { rough: 1.6, rim: 0.4 }); });
icon('noFlag', (p) => { p.line([[16, 6], [18, 60]], '#a8a094', 4, 0.9, 0.1).line([[18, 8], [56, 14], [42, 24], [56, 36], [18, 34]], '#a8a094', 3); });
icon('house', (p) => { p.area([[8, 34], [32, 10], [56, 34]], FRUIT, { rough: 1.4 }).bar(14, 32, 36, 24, '#f7ecd0', { r: 2, rim: 0.4 }).bar(27, 40, 11, 16, '#7a4630', { r: 1, rough: 0.8 }); });
icon('walk', (p) => { p.circ(24, 14, 7, 7, INK, { rough: 0.6 }).line([[24, 22], [26, 40], [16, 56]], INK, 6, 0.95, 0.1).line([[26, 40], [36, 54]], INK, 6, 0.95, 0.1).line([[25, 28], [38, 34]], INK, 5, 0.95, 0.1).area([[42, 22], [58, 32], [42, 42]], '#b0482a', { rough: 0.8 }); });
icon('tick', (p) => { p.line([[10, 34], [26, 50], [54, 14]], '#5d8a2c', 9, 0.95, 0.1); }); icon('cross', (p) => { p.line([[14, 14], [50, 50]], '#b0482a', 8, 0.95, 0.1).line([[50, 14], [14, 50]], '#b0482a', 8, 0.95, 0.1); });
icon('ear', (p) => { p.circ(24, 34, 9, 12, INK, { rough: 0.8 }); for (const r of [14, 23]) p.loop(28, 34, r, r + 3, INK, 4, 0.9, -0.8, 0.8); });
add('finger', 76, 92, (p) => { p.fill(both(rect(28, 6, 16, 46, 8), rect(18, 40, 46, 38, 16), rod(18, 52, 12, 44, 7)), [0, 0, 76, 92], CREAM, { rough: 0.8, rim: 0.2 }).line([[28, 44], [28, 12], [36, 6], [44, 12], [44, 40], [60, 44], [65, 56], [60, 78], [26, 78], [8, 46], [16, 40], [28, 52]], INK, 3.4, 0.95, 0.1); });
add('sign', 92, 104, (p) => { p.bar(41, 52, 11, 50, '#8a5a34', { r: 2, rough: 1.2 }).bar(6, 6, 80, 56, '#d8a868', { r: 6, rim: 0.5, to: '#f0cc94' }).line([[12, 24], [80, 22]], '#a8743c', 1.6, 0.5).line([[14, 48], [78, 49]], '#a8743c', 1.6, 0.5); }, 4);
add('spot', 76, 76, (p) => { p.circ(38, 38, 33, 32, PAPER, { rim: 0.2, rough: 2 }).loop(38, 38, 32, 31, PENCIL, 3); }); add('spotNow', 76, 76, (p) => { p.circ(38, 38, 34, 33, FRUIT, { rim: 0.4, rough: 2 }); }); add('spotSea', 76, 76, (p) => { p.circ(38, 38, 34, 33, BLUE, { rim: 0.4, rough: 2 }); }); add('spotWas', 76, 76, (p) => { p.circ(38, 38, 33, 32, '#f0c090', { rim: 0.3, rough: 2 }).loop(38, 38, 32, 31, PENCIL, 3); });

// ───────── Large pages ─────────

add('page', W, H, (p) => { p.paper('#f8f1e0', 0.06); const r = dice(3); for (let i = 0; i < 5; i++) p.circ(80 + r() * 560, 120 + i * 260, 260, 150, '#dfe9e4', { a: 0.4, rough: 40, rim: 0 }); });
function sky(p: Wash, y1: number): void { p.paper().fill((_x, y) => y - y1, [0, 0, W, y1 + 30], '#f6c98a', { a: 0.55, rough: 0, rim: 0, pale: 0.8, to: '#9ccada', mix: (_x, y) => 1 - y / y1 }); }
add('sea', W, H, (p) => {
  sky(p, 470); p.circ(520, 330, 58, 58, '#f0803c', { rough: 3, rim: 0.2 });
  p.area([[-10, 470], [120, 420], [260, 450], [330, 470]], '#8a9cac', { a: 0.7, rough: 6 }).fill((_x, y) => 468 - y, [0, 460, W, H], '#3f7fa8', { rough: 3, rim: 0.3, pale: 0.5, to: '#8fc4d4' });
  for (let i = 0; i < 9; i++) p.line([[520 - 66 + i * 6, 486 + i * 13], [520, 483 + i * 13], [520 + 62 - i * 5, 487 + i * 13]], '#f7a85c', 5, 0.8, 0.3); currents(p, 20, 660, 500, 1240, 50, 4);
  p.area([[-10, 1080], [240, 1130], [520, 1110], [730, 1150], [730, 1290], [-10, 1290]], '#f0dcae', { rough: 8, rim: 0.3 });
}, 5);
function bigRaft(p: Wash, cx: number, cy: number, k: number): void {
  // Azhou on a raft of pine, oak and bamboo, seen from above at a slant.
  p.circ(cx, cy + 70 * k, 190 * k, 60 * k, DEEP, { a: 0.35, rough: 12, rim: 0 });
  for (let i = 0; i < 6; i++) { const x = cx + (i - 2.5) * 58 * k, c = [PINE, OAK, PINE, CANE, PINE, OAK][i]; p.fill(rod(x, cy - 70 * k, x + (i - 2.5) * 5 * k, cy + 74 * k, 27 * k), [x - 60 * k, cy - 120 * k, x + 70 * k, cy + 130 * k], c, { rim: 0.45, rough: 3 }).circ(x + (i - 2.5) * 5 * k, cy + 80 * k, 26 * k, 13 * k, i === 3 ? '#dfe6a8' : '#f3d8a4', { rim: 0.5, rough: 1.4 }).loop(x + (i - 2.5) * 5 * k, cy + 80 * k, 15 * k, 7 * k, '#8a5a34', 2.2); }
  p.line([[cx - 172 * k, cy - 44 * k], [cx + 172 * k, cy - 48 * k]], '#6b5a48', 8 * k).line([[cx - 178 * k, cy + 36 * k], [cx + 178 * k, cy + 34 * k]], '#6b5a48', 8 * k);
  const x = cx - 24 * k, y = cy - 40 * k;
  p.area([[x - 38 * k, y - 78 * k], [x + 30 * k, y - 78 * k], [x + 50 * k, y + 50 * k], [x - 56 * k, y + 50 * k]], FRUIT, { a: 1, pale: 0.12, rough: 4, rim: 0.4, to: '#f0a060', mix: (_x, q) => Math.max(0, (q - y) / (60 * k)) });
  p.line([[x + 92 * k, y - 210 * k], [x + 58 * k, y + 92 * k]], '#8a5a34', 11 * k, 0.95, 0.2).line([[x + 26 * k, y - 60 * k], [x + 74 * k, y - 36 * k]], '#d95a26', 22 * k, 0.95, 0.1).circ(x + 76 * k, y - 36 * k, 13 * k, 13 * k, '#eab98c', { rough: 1 });
  p.circ(x - 4 * k, y - 108 * k, 38 * k, 38 * k, '#eab98c', { rough: 1.4, rim: 0.24, pale: 0.1 }).circ(x - 16 * k, y - 104 * k, 4 * k, 5 * k, INK, { rough: 0.3 }).circ(x + 12 * k, y - 104 * k, 4 * k, 5 * k, INK, { rough: 0.3 }).line([[x - 12 * k, y - 88 * k], [x - 2 * k, y - 83 * k], [x + 8 * k, y - 88 * k]], '#8a3c2c', 3.4 * k, 0.95, 0.1).circ(x - 24 * k, y - 92 * k, 8 * k, 5 * k, '#e88a70', { a: 0.5, rim: 0 }).circ(x + 20 * k, y - 92 * k, 8 * k, 5 * k, '#e88a70', { a: 0.5, rim: 0 });
  p.fill(only(oval(x - 4 * k, y - 122 * k, 42 * k, 42 * k), (_x, q) => q - (y - 126 * k)), [x - 60 * k, y - 175 * k, x + 50 * k, y - 110 * k], '#e0bc6a', { rough: 1.6, rim: 0.4 }).circ(x - 4 * k, y - 126 * k, 74 * k, 17 * k, '#ecd08a', { rim: 0.5, rough: 2.4 }).line([[x - 42 * k, y - 138 * k], [x + 34 * k, y - 138 * k]], BLUE, 9 * k, 0.95, 0.1);
  // Three bells on a cord.
  for (let i = 0; i < 3; i++) { const bx = cx + (74 + i * 38) * k, by = cy - (30 - i * 4) * k; p.area([[bx - 15 * k, by + 16 * k], [bx - 9 * k, by - 12 * k], [bx + 9 * k, by - 12 * k], [bx + 15 * k, by + 16 * k]], '#f0b430', { rough: 1.2, rim: 0.5 }).circ(bx, by + 20 * k, 5 * k, 4 * k, '#a8641c', { rough: 0.5 }); }
  p.line([[cx + 44 * k, cy - 66 * k], [cx + 112 * k, cy - 44 * k], [cx + 172 * k, cy - 56 * k]], '#6b5a48', 4 * k);
}
function valley(p: Wash, w: number, h: number, flip = 1): void {
  // Hills, and a river that winds towards us.
  p.fill((_x, y) => y - h * 0.34, [0, 0, w, h * 0.36], '#f6c98a', { a: 0.6, rough: 0, rim: 0, pale: 0.9, to: '#9ccada', mix: (_x, y) => Math.max(0, 1 - y / (h * 0.34)) });
  p.area([[-20, h * 0.34], [w * 0.2, h * 0.2], [w * 0.42, h * 0.3], [w * 0.64, h * 0.17], [w * 0.86, h * 0.28], [w + 20, h * 0.2], [w + 20, h * 0.4], [-20, h * 0.4]], '#8fa8b8', { a: 0.75, rough: 9, rim: 0.2 });
  p.fill((_x, y) => h * 0.33 - y, [0, h * 0.3, w, h], '#c9d68c', { a: 0.8, rough: 6, rim: 0.2, to: '#ecc890' });
  const mid = (y: number): number => { const t = (y / h - 0.33) / 0.67; return w * 0.5 + flip * Math.sin(t * 7.2 + 0.4) * w * 0.2 * (0.5 + t * 0.4); };
  p.fill((x, y) => Math.abs(x - mid(y)) - 8 - (Math.max(0, y / h - 0.33) ** 1.35) * w * 0.86, [0, h * 0.33, w, h], '#3f7fa8', { rough: 7, rim: 0.4, to: '#8fc4d4', pale: 0.5 });
  const r = dice(12); for (let i = 0; i < 26; i++) { const t = 0.05 + i / 27, y = h * (0.35 + t * 0.6), x = r() * w; if (Math.abs(x - mid(y)) > 40 + t ** 1.35 * w * 0.62) bush(p, x, y, 14 + t * 40, i % 3 ? 3 : 0, [0, 0, 3][i % 3]); }
}
add('title', W, H, (p) => { p.paper(); valley(p, W, H); bigRaft(p, 370, 900, 1.15); currents(p, 120, 560, 1040, 1200, 12, 3); }, 9);
add('cover', 1260, 1000, (p) => { p.paper(); valley(p, 1260, 1000, -1); bigRaft(p, 640, 690, 1.9); }, 19);

// ─────────

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
export const drawn = (name: string): Wash => { const q = PICS[name], p = new Wash(q.size[0], q.size[1], q.seed ?? 1); q.draw(p); return p; };

const ready = new Set<string>();
/** Makes sure a picture can be shown, and gives its size. */
export function picture(ctx: Ctx, name: string): [number, number] {
  const size = SIZES[name];
  if (!size) throw new Error('no picture named ' + name);
  if (!FILES[name] && !ready.has(name)) { paint(ctx).write(name, drawn(name).pixels(), { width: size[0], height: size[1] }); ready.add(name); }
  return size;
}
/** Gives the memory of large pictures back, all but those named. */
export function clear(ctx: Ctx, ...keep: string[]): void { for (const n of [...ready]) if (SIZES[n][0] * SIZES[n][1] > 200000 && !keep.includes(n)) { ready.delete(n); paint(ctx).drop(n); } }
