// Every picture of Lie of the Land, one name and one function each: painted clay on blue linen. A picture of the same
// name in PICTURES (made later by a painter) takes the place of the drawn one. Nothing else in the game draws.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { Pic, blob, box, cloud, curve, mix, noise, oval, type Wash } from './draw';
import { CELLS, N, OUT, STAY, near, type Board, type Tally, type Who } from './land';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};

export const C = { linen: '#38466a', night: '#27304c', cream: '#f3e8d2', ink: '#3b2f3a', clay: '#c96f49', gold: '#e3b04b', leaf: '#8fae52', water: '#3d9cc2', foam: '#c9eef2', wood: '#8a5c40' };
/** Ground from the lowest to the highest. */
export const GROUND = ['#2f6f80', '#6fa08c', '#a3bd58', '#e4b653', '#cf7b4c', '#efe5d4'];

type Draw = { width: number; height: number; k?: number; draw: (p: Pic) => void };
const list: Record<string, Draw> = {};
const add = (name: string, width: number, height: number, draw: (p: Pic) => void, k = 2): void => { list[name] = { width, height, draw, k }; };
const pt = (a: number, r: number, x = 0, y = 0): [number, number] => [x + Math.cos(a) * r, y + Math.sin(a) * r];

/** A lump of clay: soft shadow, light from the upper left, a darker rim, the uneven surface that thumbs leave. */
function clay(p: Pic, path: string, c: string, r: number, o: Wash & { lift?: number; x?: number; y?: number } = {}): void {
  const { lift = 3, x = 0, y = 0, ...w } = o;
  if (lift) p.fill(path, '#1c1526', { a: 0.32, blur: lift * 1.5, dy: lift, dx: lift * 0.4 });
  p.fill(path, { from: [x - r * 0.6, y - r], to: [x + r * 0.7, y + r], stops: [[0, mix(c, '#fff6df', 0.34)], [0.45, c], [1, mix(c, '#4a2438', 0.34)]] }, { grain: 0.09, patch: 7, rim: 0.22, reach: r * 0.14 + 1, ...w });
}
/** The lines of a finger tip. */
function print(p: Pic, x: number, y: number, r: number, turn: number, a = 0.1): void {
  p.at(x, y, turn, 1, 0.72, () => { for (let i = 1; i < 5; i++) p.line(curve([[-r * i * 0.22, r * 0.25], [-r * i * 0.16, -r * i * 0.2], [r * i * 0.16, -r * i * 0.2], [r * i * 0.22, r * 0.25]]), '#2a1a28', 0.9, { a, thin: 0.3 }); });
}

// ───────── The ground ─────────
/** Width and depth of a cell on the screen, and how much one step lifts it. */
export const CW = 76, CD = 60, UP = 12, BASE = 14;
/** Middle of the land on the screen: x of column 2.5 and the ground line of row 0. */
export const LAND = { x: 0, y: 222 };
export const cellX = (i: number): number => LAND.x + ((i % N) - 2.5) * CW;
/** Middle of the top of a piece of height h on cell i. */
export const cellY = (i: number, h = 0): number => LAND.y - Math.floor(i / N) * CD + h * UP;
export const TILE = { width: 88, height: 148 };
/** Where the picture of a tile goes so that it stands on its cell. */
export const tileY = (i: number): number => cellY(i) + 24;
const FOOT = 68;

function block(p: Pic, face: number, c: string, seed: number, marks: number): void {
  const w = CW - 2, top = FOOT - face - CD, h = CD - 1, j = (n: number): number => (noise(seed * 7.3 + n * 3.1, n) - 0.5) * 3;
  const l = -w / 2, r = w / 2, lid = `M${l + 9 + j(1)} ${top + j(2) * 0.6}L${r - 9} ${top + j(3) * 0.6}Q${r} ${top} ${r + j(4) * 0.4} ${top + 9}L${r} ${top + h - 7}Q${r} ${top + h} ${r - 8} ${top + h + j(5) * 0.5}L${l + 8} ${top + h + j(6) * 0.5}Q${l} ${top + h} ${l} ${top + h - 7}L${l + j(7) * 0.4} ${top + 9}Q${l} ${top} ${l + 9 + j(1)} ${top + j(2) * 0.6}Z`;
  const wall = `M${l} ${top + h - 12}L${r} ${top + h - 12}L${r - 0.5} ${FOOT - 5}Q${r - 1} ${FOOT} ${r - 6} ${FOOT}L${l + 6} ${FOOT}Q${l + 1} ${FOOT} ${l + 0.5} ${FOOT - 5}Z`;
  p.fill(wall, '#140f1e', { a: 0.35, blur: 3, dy: 2 });
  p.fill(wall, { from: [0, top + h - 10], to: [0, FOOT], stops: [[0, mix(c, '#3a2036', 0.2)], [1, mix(c, '#2c1b34', 0.52)]] }, { grain: 0.12, patch: 6, rim: 0.2, reach: 2 });
  for (let i = 0; i < marks; i++) { const y = FOOT - BASE - i * UP - 1; p.line(curve([[l + 5, y + j(i + 9) * 0.3], [0, y + j(i + 12) * 0.5], [r - 5, y]]), '#24162a', 1.6, { a: 0.42, thin: 0.06 }); p.line(curve([[l + 5, y + 1.6], [0, y + 1.8], [r - 5, y + 1.6]]), '#fff2d8', 0.9, { a: 0.2, thin: 0.06 }); }
  p.fill(lid, { from: [l, top], to: [r, top + h], stops: [[0, mix(c, '#fff8e4', 0.3)], [0.5, c], [1, mix(c, '#5a3048', 0.16)]] }, { grain: 0.12, patch: 9, rim: 0.16, reach: 3 });
  p.line(curve([[l + 7, top + h - 1.4], [0, top + h - 1 + j(8) * 0.3], [r - 7, top + h - 1.4]]), '#fff8e6', 1.8, { a: 0.42, thin: 0.12 });
  p.line(curve([[l + 1.6, top + h - 9], [l + 1.6, top + 9], [l + 9, top + 1.8], [r - 12, top + 1.6]]), '#fffbee', 1.4, { a: 0.35, thin: 0.2 });
}
/** What is pressed into the top, different for every height, so that colour is not the only sign. */
function skinOf(p: Pic, h: number, v: number, cy: number): void {
  const at = (n: number): [number, number] => [(noise(v * 5.1 + n * 1.7, h * 3.3) - 0.5) * 56, cy + (noise(n * 2.3 + 9, v * 4.7 + h) - 0.5) * 42];
  const dark = mix(GROUND[h], '#2a1a34', 0.4), pale = mix(GROUND[h], '#fffbe8', 0.5);
  if (h === 0) for (let i = 0; i < 5; i++) { const [x, y] = at(i); p.line(curve([[x - 8, y], [x - 3, y - 2], [x + 3, y + 1.5], [x + 8, y]]), i % 2 ? pale : dark, 1.4, { a: 0.4, thin: 0.4 }); }
  if (h === 1) for (let i = 0; i < 12; i++) { const [x, y] = at(i); p.fill(oval(x, y, 1.5, 1.1), i % 3 ? dark : pale, { a: 0.42 }); }
  if (h === 2) for (let i = 0; i < 9; i++) { const [x, y] = at(i); p.line(`M${x} ${y}L${x - 2} ${y - 5}M${x + 1} ${y}L${x + 3.4} ${y - 4.4}`, i % 3 ? mix(dark, '#3f6a2a', 0.4) : pale, 1.3, { a: 0.55 }); }
  if (h === 3) for (let i = 0; i < 4; i++) { const y = cy - 17 + i * 11; p.line(curve([[-28, y + 1], [-10, y - 1.5 + v], [10, y + 1], [28, y - 1]]), dark, 1.3, { a: 0.3, thin: 0.2 }); }
  if (h === 4) for (let i = 0; i < 3; i++) { const [x, y] = at(i); p.line(curve([[x - 7, y - 4], [x - 1, y - 1], [x + 1, y + 4], [x + 8, y + 5]]), dark, 1.5, { a: 0.42, thin: 0.4 }); }
  if (h === 5) for (let i = 0; i < 3; i++) { const [x, y] = at(i * 2); p.fill(blob([[x - 6, y + 2], [x - 1, y - 4], [x + 6, y - 1], [x + 3, y + 4]]), '#9d96a8', { a: 0.4 }); p.line(`M${x - 5} ${y + 1.4}L${x} ${y - 3.4}`, '#ffffff', 1.2, { a: 0.7 }); }
  const [x, y] = at(20); print(p, x * 0.5, cy + (y - cy) * 0.5, 12, v * 70 - 30, 0.09);
}
export const VARIANTS = 3;
for (let h = 0; h < 6; h++) for (let v = 0; v < VARIANTS; v++) add(`tile-${h}-${v}`, TILE.width, TILE.height, (p) => { const f = BASE + h * UP; block(p, f, GROUND[h], h * 3 + v + 1, h); skinOf(p, h, v, FOOT - f - CD / 2); });
add('rock', TILE.width, TILE.height, (p) => {
  const f = BASE + 5 * UP, cy = FOOT - f - CD / 2; block(p, f, '#8d8798', 31, 5);
  for (const [a, b, c, d] of [[-24, -8, -8, -20], [2, -16, 22, -12], [-14, 6, 6, 16], [14, 2, 28, 14]]) p.line(curve([[a, cy + b], [(a + c) / 2 + 3, cy + (b + d) / 2], [c, cy + d]]), '#3b3448', 1.8, { a: 0.5, thin: 0.3 });
  p.fill(blob([[-32, cy + 10], [-20, cy + 6], [-12, cy + 16], [-18, cy + 25], [-31, cy + 24]]), '#7f9a55', { grain: 0.2, patch: 4, rim: 0.3 }); p.fill(blob([[16, cy - 24], [30, cy - 25], [32, cy - 12], [22, cy - 14]]), '#7f9a55', { grain: 0.2, patch: 4, rim: 0.3 });
});
add('wall', TILE.width, TILE.height, (p) => {
  const y = FOOT - BASE - CD / 2;
  p.fill(box(0, y + 16, 78, 34, 6), '#140f1e', { a: 0.4, blur: 4 });
  for (const [x, b, w, h] of [[-24, 8, 26, 20], [2, 9, 25, 19], [26, 8, 23, 20], [-30, -7, 16, 17], [-10, -8, 24, 18], [16, -7, 26, 17], [-20, -21, 26, 15], [8, -22, 27, 15], [30, -20, 15, 14]]) clay(p, box(x, y + b, w, h, 6), mix('#a39a98', '#7d7688', noise(x, b) * 0.9), 13, { x, y: y + b, lift: 1.5 });
  p.fill(blob([[-34, y - 28], [-20, y - 32], [-6, y - 29], [-10, y - 25], [-28, y - 24]]), '#8fae52', { grain: 0.2, patch: 3 });
});
add('board', 516, 448, (p) => {
  p.fill(box(0, 10, 496, 418, 30), '#120e1c', { a: 0.5, blur: 12, dy: 6 });
  p.fill(box(0, 0, 500, 424, 28), { from: [-250, -210], to: [220, 210], stops: [[0, '#b98058'], [0.5, C.wood], [1, '#5f3b32']] }, { grain: 0.16, patch: 22, rim: 0.3, reach: 5 });
  for (let i = 0; i < 7; i++) p.line(curve([[-236, -196 + i * 65], [-80, -199 + i * 65.6], [90, -194 + i * 65], [236, -197 + i * 65]]), '#4a2c28', 1.2, { a: 0.35, thin: 0.1 });
  p.fill(box(0, 0, 468, 384, 14), '#241b2e', { rim: 0 }); p.fill(box(0, 0, 468, 384, 14), { from: [0, -192], to: [0, -140], stops: [[0, '#0d0914'], [1, '#0d091400']] }, { a: 0.7 });
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) { const x = (c - 2.5) * CW, y = (r - 2.5) * CD + 4; p.fill(box(x, y, CW - 12, CD - 12, 9), '#4a3b50', { a: 0.55, grain: 0.1, patch: 8 }); p.line(box(x, y, CW - 12, CD - 12, 9), '#7a6578', 1.1, { a: 0.4 }); }
}, 1.6);

// ───────── What grows and stands on it ─────────
const crown = (p: Pic, x: number, y: number, r: number, c: string): void => { clay(p, blob([0, 1, 2, 3, 4, 5, 6].map((i) => pt(i * 0.8976, r * (0.92 + 0.16 * noise(i * 2.1 + x, r)), x, y))), c, r, { x, y, lift: 2 }); for (let i = 0; i < 4; i++) { const [a, b] = pt(3.5 + i * 0.6, r * 0.55, x, y); p.fill(oval(a, b, r * 0.12), '#fff8d8', { a: 0.3 }); } };
const stem = (p: Pic, x: number, y: number, h: number, w = 4): void => { p.fill(`M${x - w / 2} ${y}L${x - w / 3} ${y - h}L${x + w / 3} ${y - h}L${x + w / 2} ${y}Z`, '#7a4a36', { rim: 0.4, reach: 1 }); };
const foot = (p: Pic, y: number, w: number): void => { p.fill(oval(1, y, w, w * 0.32), '#1c1526', { a: 0.36, blur: 2.5 }); };
add('deco-tree', 40, 48, (p) => { foot(p, 19, 11); stem(p, 0, 20, 16); crown(p, 0, -5, 12, '#6f9c48'); });
add('deco-bush', 40, 30, (p) => { foot(p, 9, 13); crown(p, -6, 3, 7.5, '#7fa84e'); crown(p, 6, 4, 6.5, '#95b85a'); });
add('deco-pine', 36, 54, (p) => { foot(p, 22, 9); stem(p, 0, 23, 10); for (let i = 0; i < 3; i++) { const y = 14 - i * 12, w = 13 - i * 3.2; clay(p, `M0 ${y - 19}C${w * 0.5} ${y - 8} ${w} ${y - 3} ${w} ${y}Q0 ${y + 5} ${-w} ${y}C${-w} ${y - 3} ${-w * 0.5} ${y - 8} 0 ${y - 19}Z`, '#4f7f63', 13, { y: y - 8, lift: 1.4 }); } });
add('deco-reed', 34, 44, (p) => { foot(p, 18, 8); for (const [x, h, b] of [[-7, 26, -4], [-1, 34, 1], [6, 28, 5]]) { p.line(curve([[x * 0.5, 18], [x, 18 - h * 0.6], [x + b, 18 - h]]), '#5c8752', 2.2); clay(p, box(x + b, 14 - h, 4.6, 11, 2.3), '#8a5a3c', 5, { x: x + b, y: 14 - h, lift: 0 }); } });
add('deco-stone', 34, 26, (p) => { foot(p, 7, 12); clay(p, blob([[-11, 5], [-9, -4], [-1, -8], [7, -4], [9, 5], [0, 8]]), '#a59dab', 10, { lift: 1 }); clay(p, blob([[5, 8], [6, 2], [12, 2], [14, 8], [9, 10]]), '#bdb4b8', 5, { x: 9, y: 6, lift: 1 }); });
add('deco-sheep', 40, 34, (p) => { foot(p, 12, 12); for (const x of [-7, 5]) p.fill(box(x, 9, 3, 8, 1), '#4a3440'); crown(p, 0, 0, 10, '#f4ead8'); clay(p, oval(-11, -2, 4.6, 5.4), '#5a4350', 5, { x: -11, y: -2, lift: 0 }); p.fill(oval(-12.6, -3, 0.9), '#fff'); });

const HOUSE = { width: 92, height: 104 };
const roof = (p: Pic, x: number, y: number, w: number, h: number, c: string): void => { clay(p, `M${x - w / 2} ${y}Q${x - w * 0.24} ${y - h * 0.62} ${x} ${y - h}Q${x + w * 0.24} ${y - h * 0.62} ${x + w / 2} ${y}Q${x} ${y + 6} ${x - w / 2} ${y}Z`, c, w / 2, { x, y: y - h / 2, lift: 2 }); for (let i = 1; i < 4; i++) p.line(curve([[x - (w / 2) * (1 - i * 0.22), y - h * i * 0.21], [x, y + 4 - h * i * 0.23], [x + (w / 2) * (1 - i * 0.22), y - h * i * 0.21]]), '#4a1f2c', 1, { a: 0.3, thin: 0.2 }); };
const hut = (p: Pic, x: number, y: number, w: number, h: number, c: string): void => clay(p, box(x, y - h / 2, w, h, 4), c, Math.max(w, h) / 2, { x, y: y - h / 2, lift: 2 });
const pane = (p: Pic, x: number, y: number, w = 7, h = 8): void => { p.fill(box(x, y, w + 2.6, h + 2.6, 2), '#5b3434'); p.fill(box(x, y, w, h, 1.4), { from: [x, y - h], to: [x, y + h], stops: [[0, '#fff3b4'], [1, '#f2a945']] }); };
add('orchard', HOUSE.width, HOUSE.height, (p) => { foot(p, 36, 32); for (const [x, y, r] of [[-17, 6, 15], [17, 4, 15], [0, 20, 16]]) { stem(p, x, y + 18, 14, 5); crown(p, x, y - 4, r, '#6d9a45'); for (let i = 0; i < 6; i++) { const [a, b] = pt(i * 1.05 + x, r * 0.62, x, y - 3); clay(p, oval(a, b, 2.9), '#e2583f', 3, { x: a, y: b, lift: 0.8 }); } } });
add('wheel', HOUSE.width, HOUSE.height, (p) => {
  foot(p, 36, 34); hut(p, 13, 36, 36, 34, '#ecd9b4'); roof(p, 13, 6, 50, 26, '#a8503c'); pane(p, 20, 18); p.fill(box(6, 27, 11, 18, 4), '#6d4334', { rim: 0.3 });
  p.at(-19, 17, 0, 1, 1, () => { p.fill(oval(0, 3, 21), '#1c1526', { a: 0.3, blur: 3 }); for (let i = 0; i < 8; i++) p.at(0, 0, i * 45, 1, 1, () => { p.fill(box(10, 0, 19, 3, 1), '#8a5a3c', { rim: 0.3 }); p.fill(box(19, 0, 5, 11, 1.5), '#a66f47', { rim: 0.4, reach: 1 }); }); p.line(oval(0, 0, 15), '#7a4a34', 4); p.line(oval(0, 0, 15), '#c08a5c', 1.4, { a: 0.7 }); clay(p, oval(0, 0, 4.4), '#d8a05c', 5, { lift: 0 }); });
});
add('ferry', HOUSE.width, HOUSE.height, (p) => {
  p.fill(oval(0, 28, 36, 8), '#123a52', { a: 0.45, blur: 3 });
  clay(p, 'M-38 12Q0 24 38 10Q34 32 18 34L-18 35Q-34 32 -38 12Z', '#b46a42', 30, { y: 22, lift: 2 }); p.fill('M-33 14Q0 25 33 12Q0 19 -33 14Z', '#5f3428', { a: 0.8 }); p.line('M-30 23Q0 32 31 21', '#7a4030', 1.4, { a: 0.6 });
  stem(p, -3, 18, 50, 4); clay(p, 'M0 -34Q24 -22 24 2Q10 6 0 4Z', '#f3e4c4', 22, { x: 12, y: -14, lift: 1.6 }); p.line('M2 -20Q13 -16 20 -12M2 -8Q13 -5 23 -4', '#c96f49', 2, { a: 0.7 }); clay(p, 'M-6 -30Q-18 -18 -18 0Q-10 3 -6 2Z', '#e9c98c', 14, { x: -12, y: -14, lift: 1 });
  clay(p, oval(-20, 6, 5), '#e0a47c', 5, { x: -20, y: 6, lift: 0 }); p.fill('M-28 3L-12 3L-20 -4Z', '#e3b04b', { rim: 0.4 });
});
add('inn', HOUSE.width, HOUSE.height, (p) => {
  foot(p, 38, 34); hut(p, 0, 38, 56, 30, '#f0dfc0'); roof(p, 0, 11, 72, 20, '#4f6f8a'); hut(p, 0, -4, 38, 20, '#f0dfc0'); roof(p, 0, -22, 54, 22, '#4f6f8a');
  for (const x of [-20, 20]) pane(p, x, 22, 9, 9); pane(p, -8, -13); pane(p, 8, -13); p.fill(box(0, 28, 14, 20, 3), '#7a4634', { rim: 0.3 }); p.fill(box(0, 28, 1, 18), '#3b2028');
  for (const x of [-12, 12]) { p.fill(oval(x, 16, 9), { at: [x, 16], r: 9, stops: [[0, '#ffcf6acc'], [1, '#ffcf6a00']] }); clay(p, oval(x, 16, 3.6, 4.6), '#e8643f', 4, { x, y: 16, lift: 0 }); }
});
add('lookout', HOUSE.width, HOUSE.height, (p) => {
  foot(p, 38, 22); for (const x of [-15, 15]) p.fill(`M${x - 3} 40L${x * 0.55 - 2} -14L${x * 0.55 + 2} -14L${x + 3} 40Z`, '#8a5a3c', { rim: 0.4, reach: 1.4 }); p.line('M-14 32L11 8M14 32L-11 8M-12 8L12 8M-10 6L8 -12M10 6L-8 -12', '#6d4334', 2.4);
  clay(p, box(0, -16, 36, 7, 3), '#b8784e', 18, { y: -16 }); hut(p, 0, -18, 24, 16, '#ecd9b4'); pane(p, 0, -26, 10, 7); roof(p, 0, -33, 38, 17, '#c96f49'); p.line('M0 -49L0 -46', '#6d4334', 2); p.fill('M0 -51L12 -47.5L0 -44.5Z', C.gold, { rim: 0.4 });
});
add('tray', HOUSE.width, HOUSE.height, (p) => { foot(p, 26, 36); clay(p, box(0, 14, 78, 22, 10), '#a96b46', 34, { y: 14 }); p.fill(box(0, 10, 68, 10, 5), '#4f2f2c', { a: 0.7 }); [2, 3, 1, 4].forEach((h, i) => clay(p, box(-25.5 + i * 17, 0 - (i % 2) * 2, 15, 17, 4), GROUND[h], 9, { x: -25 + i * 17, lift: 1.4 })); });
add('shovel', HOUSE.width, HOUSE.height, (p) => { p.at(2, 0, 34, 1, 1, () => { p.fill(box(0, 0, 9, 78, 4), '#1c1526', { a: 0.3, blur: 4, dx: 3, dy: 4 }); clay(p, box(0, -12, 6.4, 52, 3), '#b07a4c', 14, { lift: 0 }); p.line(curve([[-9, -40], [0, -44], [9, -40]]), '#8a5a3c', 6); clay(p, 'M-14 13L14 13Q17 34 0 45Q-17 34 -14 13Z', '#a9b4bf', 16, { y: 28, lift: 0 }); p.line('M0 16L0 36', '#5f6a7c', 2, { a: 0.5 }); }); });

// ───────── People: busts of clay ─────────
interface Face { x: number; y: number; s: number; skin: string; hair: string; cut: 'bun' | 'bob' | 'short' | 'long' | 'braid' | 'bald' | 'curl'; coat: string; trim: string; hat?: 'straw' | 'scarf' | 'cap' | 'band' | 'beret'; hatc?: string; beard?: string; brow?: number; old?: boolean; glass?: boolean }
function person(p: Pic, f: Face, glad: boolean): void {
  p.at(f.x, f.y, 0, f.s, f.s, () => {
    const dark = mix(f.hair, '#1c1526', 0.3);
    if (f.cut === 'long' || f.cut === 'bob') clay(p, f.cut === 'long' ? 'M-25 -22Q-30 6 -24 30Q0 40 24 30Q30 6 25 -22Z' : 'M-26 -20Q-31 0 -24 10Q0 16 24 10Q31 0 26 -20Z', f.hair, 30, { lift: 2 });
    if (f.cut === 'braid') for (const x of [-26, 26]) for (let i = 0; i < 4; i++) clay(p, oval(x + (x > 0 ? 1 : -1) * i * 0.6, 4 + i * 9, 6.4 - i * 0.6), f.hair, 6, { x, y: 4 + i * 9, lift: 1 });
    clay(p, 'M-40 58Q-41 30 -20 23Q0 17 20 23Q41 30 40 58Z', f.coat, 36, { y: 42 });
    p.fill('M-12 21L0 40L12 21Q0 14 -12 21Z', f.trim, { rim: 0.3, reach: 2 }); p.line('M-13 21L0 41L13 21', mix(f.coat, '#1c1526', 0.35), 2.2, { a: 0.7 });
    clay(p, box(0, 16, 15, 16, 6), mix(f.skin, '#8a3f3a', 0.16), 9, { y: 16, lift: 0 });
    for (const x of [-22.5, 22.5]) clay(p, oval(x, -6, 5, 6), f.skin, 6, { x, y: -6, lift: 0 });
    clay(p, 'M-23 -12C-24 -32 24 -32 23 -12C23 6 13 18 0 18C-13 18 -23 6 -23 -12Z', f.skin, 26, { y: -6 });
    // Hair in front.
    if (f.cut !== 'bald') clay(p, f.cut === 'bun' ? 'M-24 -10C-27 -36 27 -36 24 -10C18 -22 6 -25 0 -24C-6 -25 -18 -22 -24 -10Z' : f.cut === 'curl' ? 'M-26 -8Q-32 -18 -24 -24Q-22 -36 -10 -33Q0 -41 10 -33Q22 -36 24 -24Q32 -18 26 -8Q18 -18 8 -17Q0 -22 -8 -17Q-18 -18 -26 -8Z' : 'M-25 -8C-28 -37 28 -37 25 -8C22 -16 17 -20 11 -22C2 -13 -13 -14 -19 -19C-22 -16 -24 -12 -25 -8Z', f.hair, 24, { y: -24, lift: 0 });
    if (f.cut === 'bun') { clay(p, oval(0, -38, 9.5), f.hair, 10, { y: -38, lift: 1 }); p.line('M-9 -37L10 -41', C.gold, 2.6); }
    // Face.
    const by = -14 - (glad ? 1.5 : 0), b = f.brow ?? 0;
    for (const s of [-1, 1]) {
      p.line(curve([[s * 14, by + b * -1.5 + 1], [s * 9.5, by - 2], [s * 5, by + b * 1.5]]), f.cut === 'bald' ? (f.beard ?? '#6d5a5a') : dark, f.old ? 2.6 : 2.2, { thin: 0.35 });
      if (glad) p.line(curve([[s * 9.5 - 4, -5], [s * 9.5, -8.6], [s * 9.5 + 4, -5]]), '#2c2030', 2.3, { thin: 0.2 });
      else { p.fill(oval(s * 9.5, -6.4, 2.7, 3.2), '#2c2030'); p.fill(oval(s * 9.5 - 0.8, -7.6, 0.9), '#fff'); }
      p.fill(oval(s * 14, 1, 5, 3.4), '#e2604c', { a: glad ? 0.36 : 0.22, blur: 2 });
      if (f.old) p.line(curve([[s * 15, -3], [s * 17.5, -1.6], [s * 18.5, 1]]), '#7a3a34', 0.9, { a: 0.5 });
      if (f.glass) p.line(oval(s * 9.5, -6, 6.6), '#4a3440', 1.6);
    }
    if (f.glass) p.line('M-3 -6L3 -6', '#4a3440', 1.6);
    clay(p, 'M-3.6 2Q-3 -6 0 -6Q3 -6 3.6 2Q0 5 -3.6 2Z', mix(f.skin, '#d8705a', 0.22), 4, { lift: 0 });
    if (f.beard) clay(p, 'M-21 2Q-20 28 0 33Q20 28 21 2Q12 9 6 7Q0 5 -6 7Q-12 9 -21 2Z', f.beard, 20, { y: 16, lift: 1.4 });
    if (glad) p.fill('M-6.5 9Q0 11 6.5 9Q5 16.5 0 16.5Q-5 16.5 -6.5 9Z', '#7a2a34'); else p.line(curve([[-4.6, 10.4], [0, 11.8], [4.6, 10.2]]), '#7a2a34', 1.8, { thin: 0.25 });
    // Hats.
    const h = f.hatc ?? C.gold;
    if (f.hat === 'straw') { clay(p, 'M-42 -17Q0 -32 42 -17Q38 -9 0 -20Q-38 -9 -42 -17Z', h, 36, { y: -18 }); clay(p, 'M-21 -20Q-17 -44 0 -45Q17 -44 21 -20Q0 -28 -21 -20Z', h, 20, { y: -32, lift: 0 }); for (let i = -3; i < 4; i++) p.line(curve([[i * 5, -42 + Math.abs(i) * 1.6], [i * 9, -21], [i * 11.5, -15 + Math.abs(i)]]), '#8a5a2c', 1, { a: 0.4 }); p.line('M-20.5 -23Q0 -31 20.5 -23', C.clay, 3.4); }
    if (f.hat === 'scarf') { clay(p, 'M-26 -8C-30 -40 30 -40 26 -8C20 -22 -20 -22 -26 -8Z', h, 26, { y: -24, lift: 0 }); for (const [x, y] of [[-14, -25], [0, -29], [14, -25], [-6, -20], [8, -20]]) p.fill(oval(x, y, 2), '#fff4dc', { a: 0.8 }); clay(p, 'M20 -10Q32 -4 34 8Q26 8 21 0Z', h, 9, { x: 27, y: 0, lift: 1 }); }
    if (f.hat === 'cap') { clay(p, 'M-25 -16Q-28 -42 2 -42Q28 -40 25 -16Q0 -25 -25 -16Z', h, 24, { y: -28, lift: 0 }); clay(p, 'M-27 -17Q-10 -26 14 -21Q-8 -10 -31 -10Z', mix(h, '#1c1526', 0.2), 16, { x: -10, y: -17, lift: 1 }); }
    if (f.hat === 'band') p.line('M-24 -17Q0 -26 24 -17', h, 6.4, { rim: 0.4 });
    if (f.hat === 'beret') { clay(p, 'M-26 -19Q-38 -34 -12 -43Q20 -48 30 -30Q32 -20 24 -18Q0 -28 -26 -19Z', h, 28, { y: -32, lift: 1 }); p.line('M0 -44L2 -50', h, 3); }
  });
}
const one = (f: Omit<Face, 'x' | 'y' | 's'>): Face[] => [{ x: 0, y: 6, s: 1, ...f }];
const FOLK: Record<Who, { faces: Face[]; more?: (p: Pic, glad: boolean) => void }> = {
  tea: { faces: one({ skin: '#e6b08c', hair: '#d9d3d0', cut: 'bun', coat: '#6f8f7a', trim: '#f3e8d2', old: true }), more: (p) => { clay(p, 'M18 40Q17 26 30 25Q43 26 42 40Q42 54 30 54Q18 54 18 40Z', '#4a6a78', 13, { x: 30, y: 40 }); p.line(curve([[20, 30], [30, 16], [40, 30]]), '#3b4a58', 2.8); clay(p, 'M42 36L52 29L50 37L42 44Z', '#4a6a78', 6, { x: 47, y: 36, lift: 0 }); p.line(curve([[52, 26], [49, 20], [54, 14]]), '#f3e8d2', 2, { a: 0.5, thin: 0.4 }); } },
  goose: { faces: one({ skin: '#dd9d72', hair: '#5a3428', cut: 'short', coat: '#c98a45', trim: '#f3e8d2', hat: 'cap', hatc: '#7a8a4c' }), more: (p, g) => { clay(p, 'M20 60Q18 38 32 36Q48 40 46 60Z', '#fbf4e6', 16, { x: 33, y: 50 }); p.line(curve([[32, 44], [27, 32], [32, 21]]), '#fbf4e6', 7.4); clay(p, oval(32, 18, 6.4, 5.8), '#fbf4e6', 7, { x: 32, y: 18, lift: 0 }); clay(p, 'M37 16L49 18.5L37 22Z', '#e8893c', 6, { x: 42, y: 19, lift: 0 }); p.fill(oval(34, 16.5, 1.2), '#2c2030'); if (g) p.line('M38 20.5L46 23', '#a8502a', 1.4); } },
  fruit: { faces: [{ x: -21, y: 8, s: 0.8, skin: '#e2a67c', hair: '#8a3f2c', cut: 'braid', coat: '#d9694f', trim: '#fbe7c0' }, { x: 22, y: 14, s: 0.76, skin: '#d99a70', hair: '#7a3626', cut: 'curl', coat: '#5f8f6a', trim: '#fbe7c0' }], more: (p) => { for (const [x, y] of [[-6, 50], [5, 48], [0, 40]]) { clay(p, oval(x, y, 6.4), '#e2482f', 7, { x, y, lift: 1 }); p.line(`M${x} ${y - 6}L${x + 1.6} ${y - 10}`, '#5a3428', 1.6); } } },
  fisher: { faces: one({ skin: '#cf8f68', hair: '#8d8a90', cut: 'short', coat: '#4c6a8a', trim: '#e6d3a8', hat: 'straw', hatc: '#d8b56a', beard: '#b4afb2', old: true }), more: (p) => { p.line(curve([[42, 58], [47, 10], [40, -44]]), '#8a5a3c', 3); p.line(curve([[40, -44], [52, -20], [52, 6]]), '#f3e8d2', 1, { a: 0.8 }); clay(p, oval(52, 10, 3), '#e2583f', 3, { x: 52, y: 10, lift: 0 }); } },
  boat: { faces: one({ skin: '#b87850', hair: '#33232c', cut: 'long', coat: '#2f7f86', trim: '#f0d9a8', hat: 'scarf', hatc: '#d9583f', brow: 0.6 }), more: (p) => { p.at(43, 10, 8, 1, 1, () => { clay(p, box(0, 10, 5, 90, 2.5), '#a66f47', 12, { lift: 1 }); clay(p, 'M-7 -28Q-9 -52 0 -55Q9 -52 7 -28Q0 -22 -7 -28Z', '#c08a5c', 14, { y: -40, lift: 1 }); }); } },
  miller: { faces: one({ skin: '#ecb894', hair: '#c98a45', cut: 'short', coat: '#f0e6d4', trim: '#8fae52', hat: 'beret', hatc: '#f6efe0', beard: '#c98a45' }), more: (p) => { for (const [x, y] of [[-17, 6], [20, -14], [-30, 40], [14, 44]]) p.fill(oval(x, y, 4, 3), '#fffdf4', { a: 0.6, blur: 1.5 }); p.line(curve([[-38, 50], [-42, 26], [-36, 4]]), '#b98a3c', 2); for (let i = 0; i < 5; i++) for (const s of [-1, 1]) clay(p, oval(-37 + s * 3.4, 2 + i * 6, 2.4, 3.8), C.gold, 3, { x: -37, y: 2 + i * 6, lift: 0 }); } },
  quarry: { faces: [{ x: 0, y: 2, s: 1.14, skin: '#a9683f', hair: '#2c2026', cut: 'bald', coat: '#7a6a80', trim: '#d9b48a', hat: 'band', hatc: '#d9583f', beard: '#3b2a30', brow: 0.8 }], more: (p) => { p.at(38, 28, 18, 1, 1, () => { clay(p, box(0, 12, 6, 52, 3), '#a66f47', 10, { lift: 1 }); clay(p, box(0, -14, 26, 14, 4), '#8d8798', 13, { y: -14 }); }); } },
  inn: { faces: [{ x: -21, y: 10, s: 0.8, skin: '#e6b08c', hair: '#4a2c30', cut: 'bun', coat: '#a84f64', trim: '#fbe7c0' }, { x: 22, y: 6, s: 0.84, skin: '#d99a70', hair: '#4a3a3c', cut: 'short', coat: '#46607e', trim: '#fbe7c0', beard: '#5a4a4a' }], more: (p) => { p.line('M0 26L0 32', '#4a3440', 2); p.fill(oval(0, 42, 18), { at: [0, 42], r: 18, stops: [[0, '#ffcf6aaa'], [1, '#ffcf6a00']] }); clay(p, box(0, 42, 15, 20, 6), '#ef8a45', 10, { y: 42 }); p.line('M-7 37L7 37M-7 47L7 47', '#a84a2c', 1.2, { a: 0.6 }); } },
  lotus: { faces: one({ skin: '#dda07a', hair: '#2f3a34', cut: 'bob', coat: '#d98a9a', trim: '#f6eedc', hat: 'straw', hatc: '#9ab07a' }), more: (p) => { p.line(curve([[-34, 60], [-40, 36], [-36, 14]]), '#5c8752', 3); for (const [t, s] of [[-52, 0.85], [52, 0.85], [-26, 1], [26, 1], [0, 1.05]]) p.at(-36, 14, t, s, s, () => clay(p, 'M0 3C-7 -4 -6 -14 0 -20C6 -14 7 -4 0 3Z', '#f2b3bd', 10, { y: -8, lift: 0.8 })); } },
  map: { faces: one({ skin: '#ecbd98', hair: '#6a5a78', cut: 'long', coat: '#4a4470', trim: '#f3e8d2', hat: 'beret', hatc: '#c96f49', glass: true }), more: (p) => { p.at(27, 42, -14, 1, 1, () => { clay(p, box(0, 0, 38, 26, 3), '#f3e4c0', 18); p.line(curve([[-14, 6], [-5, -4], [4, 4], [14, -6]]), C.water, 2.6); p.line('M-12 -7L-8 -2M-8 -7L-12 -2', C.clay, 1.8); }); p.at(-36, 40, 24, 1, 1, () => { clay(p, box(0, 0, 4, 34, 2), '#d9694f', 8, { lift: 1 }); p.fill('M-2 -17L2 -17L0 -23Z', '#2c2030'); }); } },
};
export const FOLKS = Object.keys(FOLK) as Who[];
for (const w of FOLKS) for (const glad of [false, true]) add(`who-${w}${glad ? '-glad' : ''}`, 124, 124, (p) => {
  p.within(box(0, 0, 118, 118, 30), () => {
    const c = ({ tea: '#8fae9a', goose: '#a9c3cf', fruit: '#e8c98a', fisher: '#7fb0bd', boat: '#e0a884', miller: '#9fb56a', quarry: '#c9b7a6', inn: '#6a6488', lotus: '#a7c0a2', map: '#d9b07a' } as Record<Who, string>)[w];
    p.fill(box(0, 0, 118, 118), { from: [-50, -60], to: [50, 60], stops: [[0, mix(c, '#fffbe8', 0.35)], [1, mix(c, '#3b2f4a', 0.25)]] }, { grain: 0.1, patch: 12 });
    p.at(0, 3, 0, 1, 1, () => { for (const f of FOLK[w].faces) person(p, f, glad); FOLK[w].more?.(p, glad); });
  });
  p.line(box(0, 0, 117, 117, 29), '#fff4dc', 3, { a: 0.85 });
});

// ───────── Small things ─────────
add('mark', 76, 60, (p) => { p.fill(box(0, 0, 66, 50, 10), '#fff2b0', { a: 0.34 }); p.line(box(0, 0, 66, 50, 10), '#fff0a8', 3.4, { a: 0.95 }); p.line(box(0, 0, 70, 54, 12), '#ffdf7a', 5, { a: 0.4, blur: 3 }); });
add('spot', 88, 72, (p) => { p.line(box(0, 0, 76, 60, 12), '#1c1526', 7, { a: 0.5 }); p.line(box(0, 0, 76, 60, 12), '#ffffff', 4); });
add('drop', 10, 34, (p) => { p.fill('M0 -16Q3.4 4 3.4 9Q3 15 0 15Q-3 15 -3.4 9Q-3.4 4 0 -16Z', { from: [0, -16], to: [0, 15], stops: [[0, '#d9f3f800'], [0.5, '#c4ebf4bb'], [1, '#f0fcff']] }); });
add('cloud', 300, 130, (p) => { p.fill(blob([[-120, 30], [-80, -10], [0, -20], [80, -8], [122, 30], [60, 44], [-60, 44]]), '#1c1526', { a: 0.3, blur: 12, dy: 12 }); for (const [x, y, r] of [[-86, 14, 32], [84, 16, 34], [-44, -10, 42], [40, -14, 46], [0, 12, 44]]) clay(p, blob([0, 1, 2, 3, 4, 5, 6, 7].map((i) => pt(i * 0.785, r * (0.95 + 0.1 * noise(i + x, 2)), x, y))), '#c9cede', r, { x, y, lift: 2 }); print(p, -40, -14, 20, -20, 0.07); print(p, 44, -16, 22, 30, 0.07); });
add('coin', 40, 40, (p) => { clay(p, oval(0, 0, 16), C.gold, 17, { lift: 2 }); p.line(oval(0, 0, 11.4), '#8a5a22', 1.6, { a: 0.5 }); p.line(curve([[-6, 3], [-2, -4], [2, 3], [6, -4]]), '#8a5a22', 2.4, { a: 0.7 }); });
add('flower', 34, 34, (p) => { for (let i = 0; i < 5; i++) { const [x, y] = pt(i * 1.2566 - 1.57, 8); clay(p, oval(x, y, 6), '#ef9aa4', 7, { x, y, lift: 1 }); } clay(p, oval(0, 0, 4.6), C.gold, 5, { lift: 0 }); });
add('flower-none', 34, 34, (p) => { for (let i = 0; i < 5; i++) { const [x, y] = pt(i * 1.2566 - 1.57, 8); p.line(oval(x, y, 5), '#fff4dc', 1.4, { a: 0.4 }); } });
add('tick', 34, 34, (p) => { clay(p, oval(0, 0, 13), C.leaf, 14, { lift: 1.5 }); p.line('M-6 0L-1.6 5L7 -5.4', '#fffdf0', 3.8); });
add('b-pause', 60, 60, (p) => { clay(p, box(0, 0, 50, 50, 16), C.cream, 28); for (const x of [-6, 6]) p.fill(box(x, 0, 6, 20, 2.4), C.ink); });
add('b-shovel', 60, 60, (p) => { clay(p, box(0, 0, 50, 50, 16), C.cream, 28); p.at(0, 0, 0, 0.52, 0.52, () => list.shovel.draw(p)); });
add('b-undo', 60, 60, (p) => { clay(p, box(0, 0, 50, 50, 16), C.cream, 28); p.line(curve([[-9, -4], [4, -7], [11, 2], [4, 10], [-5, 10]]), C.ink, 4); p.fill('M-15 -4L-5 -13L-4 4Z', C.ink); });
add('plinth', 116, 40, (p) => { clay(p, oval(0, 0, 52, 14), '#5a6a92', 40, { lift: 3 }); p.line(oval(0, -2, 44, 10), '#fff4dc', 1.4, { a: 0.18 }); });
const STAMP = 92;
const water = (p: Pic, d: string, w: number): void => { p.line(d, '#2a6f96', w + 3); p.line(d, C.water, w); p.line(d, C.foam, w * 0.26, { a: 0.8 }); };
const STAMPED: Record<string, (p: Pic) => void> = {
  river6: (p) => water(p, 'M-30 -12Q-8 -20 0 0Q8 18 30 10', 7), river8: (p) => water(p, 'M-30 -20Q8 -26 6 -6Q-26 2 -8 16Q8 26 30 16', 7), river10: (p) => water(p, 'M-26 -26Q26 -28 22 -10Q-26 -6 -22 8Q24 8 24 26', 7), river12: (p) => { water(p, 'M-28 -28Q28 -28 25 -14Q-28 -14 -25 1Q26 1 25 14Q-10 16 -12 30', 6.4); p.at(27, 27, 0, 0.5, 0.5, () => list.flower.draw(p)); },
  lake: (p) => { p.fill(oval(0, 3, 24, 15), '#2a6f96'); p.fill(oval(0, 2, 21, 12.5), C.water); p.line('M-10 -1Q-4 -4 3 -2', C.foam, 2.4); }, lakes: (p) => { for (const [x, y] of [[-14, -10], [13, 11]]) { p.fill(oval(x, y, 16, 11), '#2a6f96'); p.fill(oval(x, y - 1, 13.5, 8.5), C.water); p.line(`M${x - 6} ${y - 3}Q${x} ${y - 5} ${x + 5} ${y - 3}`, C.foam, 2); } },
  wide: (p) => { p.fill(blob([[-30, 0], [-14, -18], [10, -14], [30, -2], [18, 18], [-12, 18]]), '#2a6f96'); p.fill(blob([[-26, 0], [-12, -14], [9, -11], [26, -1], [16, 14], [-11, 14]]), C.water); p.at(2, 0, 0, 0.42, 0.42, () => list.ferry.draw(p)); },
  spring: (p) => spring(p, 0, 6, 1), springs: (p) => { spring(p, -15, 0, 0.78); spring(p, 15, 12, 0.78); }, three: (p) => { spring(p, 0, -8, 0.7); spring(p, -19, 14, 0.7); spring(p, 19, 14, 0.7); },
  full: (p) => { for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) clay(p, box(-21 + c * 14, -21 + r * 14, 13, 13, 3), GROUND[(r + c) % 5 + (r > 1 ? 0 : 1)], 7, { x: -21 + c * 14, y: -21 + r * 14, lift: 0.8 }); },
  two: (p) => { water(p, 'M-26 -26Q-14 -6 -24 24', 6.4); water(p, 'M24 -26Q8 -4 22 26', 6.4); p.at(-1, 2, 0, 0.62, 0.62, () => list['deco-pine'].draw(p)); }, middle: (p) => { p.line(box(0, 0, 52, 52, 6), '#8a5a3c', 3); water(p, 'M-32 -14Q0 -14 0 0Q0 14 32 14', 7); },
  orchard: (p) => { water(p, 'M-28 -22Q-30 26 0 26Q30 26 28 -22', 6); p.at(0, -4, 0, 0.6, 0.6, () => list.orchard.draw(p)); }, intoLake: (p) => { p.fill(oval(8, 13, 23, 13), '#2a6f96'); p.fill(oval(8, 12, 20, 10.5), C.water); water(p, 'M-28 -26Q8 -24 4 8', 6.4); },
  oneMouth: (p) => { water(p, 'M-28 -24Q-4 -14 0 4', 4); water(p, 'M28 -24Q6 -12 0 4', 4); water(p, 'M0 -30L0 4', 4); water(p, 'M0 4L0 30', 9); }, stairs: (p) => { for (let i = 0; i < 4; i++) clay(p, box(-21 + i * 14, 10 + i * 4, 14, 34 - i * 8, 3), GROUND[4 - i], 9, { x: -21 + i * 14, y: 10, lift: 0.8 }); water(p, 'M-28 -9L-14 -9L-14 -1L0 -1L0 7L14 7L14 15L30 15', 4); },
  across: (p) => { p.line('M-31 -24L-31 24M31 -24L31 24', '#8a5a3c', 4); water(p, 'M-30 4Q-14 -14 0 2Q14 16 30 -2', 7.4); }, meet: (p) => { water(p, 'M-26 -26Q-12 -4 0 4', 5.4); water(p, 'M26 -26Q12 -4 0 4', 5.4); water(p, 'M0 4L0 30', 8); }, great: (p) => water(p, 'M-6 -30Q14 -6 2 30', 19),
  straight: (p) => { water(p, 'M-32 0L32 0', 8); p.at(-14, -16, 0, 0.5, 0.5, () => list['deco-tree'].draw(p)); p.at(14, 18, 0, 0.5, 0.5, () => list['deco-tree'].draw(p)); }, snake: (p) => water(p, 'M-30 -20L-12 -20L-12 16L4 16L4 -16L20 -16L20 22L32 22', 5.4),
  terrace: (p) => { clay(p, box(0, 8, 58, 26, 8), GROUND[2], 28, { y: 8 }); p.at(-14, -6, 0, 0.7, 0.7, () => list['deco-tree'].draw(p)); p.at(12, 0, 0, 0.8, 0.8, () => list['deco-sheep'].draw(p)); }, village: (p) => { p.at(-15, 6, 0, 0.42, 0.42, () => list.wheel.draw(p)); p.at(15, 6, 0, 0.42, 0.42, () => list.inn.draw(p)); p.at(0, -14, 0, 0.42, 0.42, () => list.lookout.draw(p)); },
};
function spring(p: Pic, x: number, y: number, s: number): void { p.at(x, y, 0, s, s, () => { clay(p, 'M-20 14Q-12 -12 0 -13Q12 -12 20 14Q0 20 -20 14Z', GROUND[4], 18); for (const d of [-1, 0, 1]) p.line(curve([[0, -10], [d * 6, -26 - (d ? 0 : 4)], [d * 13, -14]]), C.foam, 3, { thin: 0.3 }); p.fill(oval(0, -9, 7, 3), C.water); }); }
for (const [n, draw] of Object.entries(STAMPED)) add('stamp-' + n, STAMP, STAMP, (p) => { clay(p, oval(0, 0, 42), '#e9dcc0', 44, { lift: 2 }); p.line(oval(0, 0, 38), C.clay, 1.6, { a: 0.55 }); p.within(oval(0, 0, 37), () => p.at(0, 0, 0, 0.92, 0.92, () => draw(p))); });
add('stamp-none', STAMP, STAMP, (p) => { p.fill(oval(0, 0, 40), '#1c1526', { a: 0.28 }); p.line(oval(0, 0, 38), '#fff4dc', 1.6, { a: 0.3 }); });

/** Blue linen with a stitched border: the table everything stands on. */
add('table', 600, 1200, (p) => {
  const { w, h, d } = p;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const x = i / w - 0.5, y = j / h - 0.42, v = 1.12 - 0.62 * (x * x * 1.5 + y * y * 1.9) + (cloud(i * 0.006, j * 0.006) - 0.5) * 0.16, t = ((i & 3) < 2 ? 0.014 : -0.012) + ((j & 3) < 2 ? 0.012 : -0.012) + (noise(i * 0.9, j * 0.13) - 0.5) * 0.035 + (noise(i * 0.13, j * 0.9) - 0.5) * 0.035, o = (j * w + i) * 4;
    d[o] = 0.22 * v + t; d[o + 1] = 0.29 * v + t; d[o + 2] = 0.44 * v + t; d[o + 3] = 1;
  }
}, 1);

/** The picture in the list of games; the game itself never shows it. */
add('cover', 836, 470.5, (p) => {
  const { w, h, k, d } = p;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const x = (i - w / 2) / k, y = (j - h / 2) / k, v = 1.25 - Math.hypot(x / 640, y / 420) * 0.75 + (cloud(x * 0.01, y * 0.01) - 0.5) * 0.14, t = (noise(i * 0.7, j * 0.1) - 0.5) * 0.03 + (noise(i * 0.1, j * 0.7) - 0.5) * 0.03, o = (j * w + i) * 4; d[o] = 0.24 * v + t; d[o + 1] = 0.32 * v + t; d[o + 2] = 0.48 * v + t; d[o + 3] = 1; }
  const m = ['4543221', '3432110', '2321101', '3432112', '4543223'].map((r) => [...r].map(Number)), s = 1.18, X = (c: number): number => (c - 3) * CW * s, Y = (r: number, q: number): number => (r - 1.7) * CD * s - q * UP * s + 34;
  m.forEach((row, r) => row.forEach((q, c) => p.at(X(c), Y(r, 0) - 24 * s, 0, s, s, () => list[`tile-${q}-${(r * 3 + c) % 3}`].draw(p))));
  const way: [number, number][] = [[1, 0], [1, 1], [2, 1], [3, 1], [4, 1], [5, 1], [6, 1]].map(([c, r], i) => { const q = m[Math.round(r)][Math.min(6, c)]; return [X(c) + (i % 2 ? 9 : -9), Y(r, q) + (i % 2 ? -7 : 8)]; });
  way.push([311, way[way.length - 1][1] + 8]);
  for (const [a, b, c] of [['#24506e', 34, 0.55], ['#2f86b4', 28, 1], [C.water, 21, 1]] as [string, number, number][]) p.line(curve(way), a, b, { a: c });
  for (const o of [-6, 1, 7]) p.line(curve(way.map(([x, y], i) => [x, y + o + (i % 2 ? 2 : -2)] as [number, number])), C.foam, 2.6, { a: 0.75, thin: 0.3 });
  const put = (n: string, c: number, r: number, z = 1): void => { const q = m[r][c]; p.at(X(c), Y(r, q) - 26 * z, 0, z * 1.25, z * 1.25, () => list[n].draw(p)); };
  put('deco-pine', 0, 0); put('lookout', 1, 0, 0.9); put('deco-tree', 3, 0); put('deco-bush', 4, 0); put('wheel', 4, 2, 0.95); put('inn', 1, 3, 1); put('orchard', 3, 3, 0.95); put('deco-sheep', 0, 2); put('deco-pine', 6, 4); put('deco-tree', 5, 3);
  p.at(238, -186, 0, 0.92, 0.92, () => list.cloud.draw(p)); p.at(-292, -206, 0, 0.7, 0.7, () => list.cloud.draw(p));
  for (let i = 0; i < 26; i++) p.at(130 + noise(i * 3.3, 1) * 250, -130 + noise(i * 1.9, 5) * 160, 8, 0.8, 0.8, () => list.drop.draw(p));
});

export const PICTURE_NAMES = Object.keys(list);
/** Draws a picture anew. */
export function drawing(name: string): Pic { const l = list[name], p = new Pic(l.width, l.height, l.k); l.draw(p); return p; }
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].width, height: list[name].height });
const made = new Set<string>();
/** Makes sure that these pictures exist; draws the ones that no painter has made. */
export function need(ctx: Ctx, names: string[]): void {
  const tool = paint(ctx);
  for (const n of names) if (!PICTURES[n] && !made.has(n)) { tool.write(n, drawing(n).bytes(), sizeOf(n)); made.add(n); }
}
/** A land as a small picture for the book: squares of ground and the longest river. */
export function mini(ctx: Ctx, name: string, b: Board, t: Tally): void {
  const p = new Pic(100, 88, 2);
  p.fill(box(0, 1, 94, 82, 8), '#5f3b32', { rim: 0.3 });
  b.forEach((h, i) => { const x = ((i % N) - 2.5) * 14.6, y = (Math.floor(i / N) - 2.5) * 12.6; if (h >= 0) p.fill(box(x, y - h * 0.8, 14, 12.4 + h * 0.8, 2.4), { from: [0, y - 6], to: [0, y + 6], stops: [[0, mix(GROUND[h], '#ffffff', 0.12)], [1, GROUND[h]]] }, { rim: 0.2, reach: 1.4 }); else if (h < -1) p.fill(box(x, y, 13, 11, 3), '#a39a98'); });
  const at = (i: number): [number, number] => [((i % N) - 2.5) * 14.6, (Math.floor(i / N) - 2.5) * 12.6 - Math.max(0, b[i]) * 0.8];
  for (const l of t.lakes) for (const i of l) p.fill(oval(...at(i), 7.4, 6.2), C.water);
  if (t.river.length > 1) { p.line(curve(t.river.map(at)), '#24608a', 6.4); p.line(curve(t.river.map(at)), '#5cb8d8', 3.8); }
  paint(ctx).write(name, p.bytes(), { width: 100, height: 88 });
}

// ───────── The water ─────────
const COLS = 246, ROWS = 236, LEFT = LAND.x - 246, TOP = LAND.y + 104;
type P2 = [number, number];
/** Shows how the rain runs over the land: worked out once, then only coloured from frame to frame. */
export class Rain {
  private p: Pixels;
  private n = 0;
  private at = new Int32Array(COLS * ROWS); private when = new Float32Array(COLS * ROWS); private side = new Float32Array(COLS * ROWS); private way = new Float32Array(COLS * ROWS); private fall = new Uint8Array(COLS * ROWS); private rich = new Float32Array(COLS * ROWS); private cov = new Float32Array(COLS * ROWS);
  /** Second at which the water passes each cell, and at which everything has arrived. */
  readonly pass: number[] = []; end = 0;
  constructor(ctx: Ctx, layer: number) { this.p = pixels(ctx, { x: LEFT + COLS, y: TOP - ROWS, width: COLS * 2, height: ROWS * 2, cols: COLS, rows: ROWS, layer, smooth: true }); }
  set y(v: number) { this.p.y = TOP - ROWS + v; }
  clear(): void { this.n = 0; this.p.data.fill(0); this.p.paint(); }
  plan(b: Board, t: Tally): void {
    const f = t.flow, mask = new Int32Array(COLS * ROWS).fill(-1), T = this.pass; T.length = 0; this.n = 0;
    const J = (i: number, k: number): number => noise(i * 1.73 + k * 9.1, k * 4.4 + b[i]) - 0.5, mid = (i: number): P2 => [cellX(i) + J(i, 1) * 26, cellY(i, b[i]) + J(i, 2) * 18];
    const wide = (n: number): number => (n < 3 ? 1.5 + n * 0.6 : Math.min(17, 2.6 + 2.45 * Math.sqrt(n)));
    for (let i = 0; i < CELLS; i++) T[i] = b[i] < 0 ? 0 : 0.3 + (5 - b[i]) * 0.42;
    for (const i of f.order) if (f.to[i] >= 0) T[f.to[i]] = Math.max(T[f.to[i]], T[i] + 0.3);
    this.end = Math.max(...T) + 0.9;
    const lay = (x: number, y: number, c: number, when: number, side: number, way: number, rich: number, fall = 0): void => {
      const q = Math.round((TOP - y) / 2) * COLS + Math.round((x - LEFT) / 2);
      if (q < 0 || q >= COLS * ROWS || c <= 0) return;
      let k = mask[q]; if (k < 0) { k = mask[q] = this.n++; this.at[k] = q; this.cov[k] = 0; this.when[k] = 1e9; this.rich[k] = 0; }
      if (when < this.when[k]) this.when[k] = when;
      if (c > this.cov[k] || rich > this.rich[k] + 1.5) { this.cov[k] = Math.max(c, this.cov[k]); this.side[k] = side; this.way[k] = way; this.rich[k] = rich; this.fall[k] = fall; }
    };
    /** One bend: from a through the pull of c to e, its half width from u to v. */
    const bend = (a: P2, c: P2, e: P2, u: number, v: number, t0: number, t1: number, s0: number, fall = 0): void => {
      const len = Math.hypot(c[0] - a[0], c[1] - a[1]) + Math.hypot(e[0] - c[0], e[1] - c[1]), n = Math.max(3, Math.ceil(len / 1.6));
      for (let k = 0; k <= n; k++) {
        const s = k / n, o = 1 - s, x = o * o * a[0] + 2 * o * s * c[0] + s * s * e[0], y = o * o * a[1] + 2 * o * s * c[1] + s * s * e[1], w = u + (v - u) * s;
        let dx = 2 * o * (c[0] - a[0]) + 2 * s * (e[0] - c[0]), dy = 2 * o * (c[1] - a[1]) + 2 * s * (e[1] - c[1]); const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l;
        const R = w + 2;
        for (let q = -R; q <= R; q += 1) lay(x - dy * q, y + dx * q * 0.9, Math.min(1, w + 0.8 - Math.abs(q)), t0 + (t1 - t0) * s + Math.abs(q) * 0.012, q / w, s0 + s * len, w, fall);
      }
    };
    const D: P2[] = [[0, CD / 2], [CW / 2, 0], [0, -CD / 2], [-CW / 2, 0]];
    const gate = (i: number, d: number): P2 => { const [x, y] = [cellX(i) + D[d][0], cellY(i, b[i]) + D[d][1]]; return d % 2 ? [x, y + J(i, 3) * 20] : [x + J(i, 3) * 26, y]; };
    const dir = (i: number): number => (f.to[i] >= 0 ? near[i].indexOf(f.to[i]) : near[i].indexOf(-1));
    const dist = Array<number>(CELLS).fill(0);
    for (const i of f.order) {
      const come = near[i].map((j, d) => ({ j, d })).filter(({ j }) => j >= 0 && f.to[j] === i), m = mid(i), v = wide(f.water[i]);
      if (f.lake[i] >= 0) {
        // The top of a lake cell, joined to its neighbours; higher ground in front hides its lower edge.
        const same = near[i].map((j) => j >= 0 && f.lake[j] === f.lake[i]), south = near[i][2] >= 0 && b[near[i][2]] > b[i] ? UP : 0, x0 = cellX(i) - CW / 2 + (same[3] ? 0 : 5), x1 = cellX(i) + CW / 2 - (same[1] ? 0 : 5), y1 = cellY(i, b[i]) + CD / 2 - (same[0] ? 0 : 4), y0 = cellY(i, b[i]) - CD / 2 + (same[2] ? 0 : 4 + south);
        for (let y = y0; y <= y1; y += 1) for (let x = x0; x <= x1; x += 1) { const ex = Math.min(same[3] ? 99 : x - x0, same[1] ? 99 : x1 - x), ey = Math.min(same[2] ? 99 : y - y0, same[0] ? 99 : y1 - y), e = ex < 12 && ey < 12 ? 12 - Math.hypot(12 - ex, 12 - ey) : Math.min(ex, ey), far = Math.hypot(x - m[0], y - m[1]); if (e > 0) lay(x, y, Math.min(1, e / 1.6), T[i] + far * 0.012, Math.max(0, 1 - e / 9), (x + y) * 0.5, 30, 2); }
      } else if (f.to[i] === STAY) bend([m[0] - 8, m[1]], m, [m[0] + 8, m[1]], 3 + f.water[i], 3 + f.water[i], T[i], T[i] + 0.4, 0, 2);
      const out = f.to[i] === STAY ? null : dir(i), e = out === null ? m : gate(i, out), t1 = f.to[i] >= 0 ? (T[i] + T[f.to[i]]) / 2 : T[i] + 0.3;
      if (!come.length && out !== null) bend(m, [(m[0] + e[0]) / 2, (m[1] + e[1]) / 2], e, v * 0.4, v, T[i], t1, 0);
      for (const { j, d } of come) {
        const o = gate(j, (d + 2) % 4), u = wide(f.water[j]), drop = (b[j] - b[i]) * UP, a: P2 = [o[0], d === 2 ? o[1] : o[1] - drop];
        if (drop && d !== 2) bend(o, [o[0], o[1] - drop / 2], a, u, u, (T[j] + T[i]) / 2 - 0.05, (T[j] + T[i]) / 2, dist[j], 1);
        bend(a, m, e, u, out === null ? u : v, (T[j] + T[i]) / 2, t1, dist[j] + 10);
        dist[i] = Math.max(dist[i], dist[j] + 76);
      }
      if (f.to[i] === OUT && out !== null) { const deep = out === 2 ? b[i] * UP + BASE : 7; if (out === 2) bend(e, [e[0], e[1] - deep / 2], [e[0], e[1] - deep], v, v * 0.9, t1, t1 + 0.3, dist[i] + 40, 1); }
    }
  }
  /** t is the time since the first drop. */
  draw(t: number, clock: number): void {
    const { data } = this.p;
    for (let k = 0; k < this.n; k++) {
      const age = t - this.when[k], q = this.at[k] * 4;
      if (age <= 0) { data[q + 3] = 0; continue; }
      const kind = this.fall[k], s = Math.abs(this.side[k]), w = this.way[k], r = this.rich[k], big = Math.min(1, r / 9);
      let l: number;
      if (kind === 2) l = 0.16 + 0.2 * Math.max(0, Math.sin(w * 0.16 + clock * 1.1 + Math.sin(w * 0.05) * 3)) * (1 - s) + 0.5 * s * s;
      else { const a = Math.sin(w * 0.21 - clock * 5.2 + this.side[k] * 2.2), c = Math.sin(w * 0.093 - clock * 3.4 - this.side[k] * 3.1); l = 0.12 + 0.3 * Math.max(0, a * 0.6 + c * 0.55) + (s > 0.62 ? (s - 0.62) * 1.25 : 0) + (kind === 1 ? 0.34 : 0); }
      l = Math.min(0.92, l);
      data[q] = 44 + (214 - 44) * l; data[q + 1] = 140 + (244 - 140) * l; data[q + 2] = 184 + (248 - 184) * l;
      data[q + 3] = Math.min(1, age / 0.22) * this.cov[k] * (150 + 105 * big);
    }
    this.p.paint();
  }
}
