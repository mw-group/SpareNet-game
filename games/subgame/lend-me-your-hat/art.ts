// Every picture of the game. Each has a name: if FILES holds a picture of that name it is used, otherwise it is pressed out of clay here (clay.ts).
// Plump little people on a mint-green square. Coats are pale, so that hats, scarves and shoes are what one sees; each of the fifteen has its own outline.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { below, both, box, circle, curve, cut, join, line, mix, move, oval, Pic, poly, type Shape } from './clay';

/** Finished picture files by name, e.g. { title: 'pics/title.jpg' }. Empty for now: everything is painted. */
export const FILES: Record<string, string> = {};

export const MINT = '#8ccfb2', TOMATO = '#e2553d', MUSTARD = '#f0b63c', NAVY = '#2c3b68', CREAM = '#fff4dd', INK = '#2b2f52', PINK = '#f29bb0';
export const W = 720, H = 1280;
/** One person: this wide and high. */
export const PW = 118, PH = 152;

const rim = (c: string, w = 3): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#fff6e2', color2: '#f6e2bd', radius: 30, edge: 8, edgeColor: '#b98d5e', gloss: 0, highlight: 0, border: rim('#b98d5e', 0), text: { size: 30, color: INK } },
  buttons: {
    primary: { color: '#ee6a4f', color2: '#dd4f38', edgeColor: '#9c2f22', text: { color: '#fff7e8' } },
    navy: { color: '#3b4d84', color2: '#2f3f70', edgeColor: '#1a2445', text: { color: '#fff4dd' } },
    dull: { color: '#cfe0d2', color2: '#bfd3c4', edge: 4, edgeColor: '#8fae9c', text: { color: '#5d7a6c' } },
  },
  panel: { color: '#fff4ddf4', color2: '#f8e6c4f4', radius: 26, edge: 0, highlight: 0 },
  panels: {
    card: { color: '#fff4dd', color2: '#f8e6c4', radius: 26, highlight: 0, edge: 6, edgeColor: '#c89e6c' },
    done: { color: '#ffe08a', color2: '#f8cd62', radius: 26, highlight: 0, edge: 6, edgeColor: '#c98f2a' },
    dark: { color: '#2c3b68f0', color2: '#2c3b68f0', radius: 24, highlight: 0, edge: 0 },
    chip: { color: '#fff4ddf6', color2: '#fff4ddf6', radius: 18, highlight: 0, edge: 0 },
    picked: { color: '#ffd968', color2: '#ffd968', radius: 24, highlight: 0, edge: 0, border: rim(TOMATO, 5) },
    veil: { color: '#1e2a4fe0', color2: '#1e2a4fe0', radius: 0, highlight: 0, edge: 0 },
  },
  dialog: { title: { color: INK }, text: { color: INK } },
};

type Draw = (p: Pic) => void;
const PICS: Record<string, { size: [number, number]; draw: Draw; k: number }> = {};
/** The middle of a picture is 0, 0; y runs down. */
const add = (name: string, w: number, h: number, draw: Draw, k = 2): void => { PICS[name] = { size: [w, h], draw: draw, k: k }; };
/** Everything a person wears exists twice: for the square and, much finer, for the hand that looks closely. */
const wear = (name: string, draw: Draw): void => { add(name, PW, PH, draw, 2); add('big-' + name, PW * 2.4, PH * 2.4, (p) => { const q = new Pic(PW, PH, p.k * 2.4); draw(q); p.stamp(q, 0, 0); }, 1.7); };
const c = (p: Pic, s: Shape, color: string, round = 8, more: Record<string, unknown> = {}): Pic => p.clay(s, color, { round: round, auto: 26, press: 0.7, ...more });

// ───────── People ─────────

const COAT = ['#b7afc8', '#ccb99c', '#a9c0b0', '#c9aeb0', '#a9b7c9', '#c4c09c'], FACE = ['#f6d0a8', '#e6b088', '#f3c6a4', '#c98d64', '#f8dcbc', '#a56f4c'], HAIR = ['#6b4632', '#2f2b3d', '#b9643a', '#8d8a94', '#e0b25a', '#3b2a26'];
for (let i = 0; i < 8; i++) wear('body' + i, (p) => {
  const coat = i === 6 ? '#f2c24a' : i === 7 ? '#8fb7e0' : COAT[i % 6], skin = i === 6 ? '#f3c6a4' : i === 7 ? '#f8dcbc' : FACE[(i * 5) % 6], hair = i === 6 ? '#f4efe6' : i === 7 ? '#8a5030' : HAIR[i % 6];
  p.shadow(oval(0, 58, 32, 7), 0, 0, 6, 0.3);
  for (const a of [-1, 1]) { c(p, line([[a * 12, 40], [a * 13, 52]], 8), mix(coat, '#2c3b68', 0.35), 5); c(p, line([[a * 24, 18], [a * 32, 32]], 8, 7), mix(coat, '#2c3b68', 0.12), 6); c(p, circle(a * 33, 36, 6.5), skin, 5); }
  c(p, join([oval(0, 30, 28, 22), oval(0, 16, 21, 14)], 10), coat, 14);
  c(p, oval(0, -13, 33, 28), skin, 16, { shadow: 2 }); for (const a of [-1, 1]) c(p, circle(a * 32, -10, 6), skin, 5);
  c(p, cut(oval(0, -17, 35, 29), oval(0, -3, 37, 24)), hair, 8);
  for (const a of [-1, 1]) p.fill(circle(a * 20, -2, 6), (x, y) => [230, 100, 90, 0.38 * Math.max(0, 1 - Math.hypot(x - a * 20, y + 2) / 6)]);
  c(p, circle(0, -5, 4.2), mix(skin, '#c4553a', 0.32), 4);
});
const eyes: [string, Draw][] = [
  ['face0', (p) => { for (const a of [-1, 1]) { p.fill(oval(a * 12, -12, 3.9, 5), '#2b2438'); p.fill(circle(a * 12 + 1.2, -14, 1.5), '#ffffff'); } p.fill(line(curve([[-6, 4], [0, 7], [6, 4]], 5, false), 1.4), '#7a3a34'); }],
  ['face1', (p) => { for (const a of [-1, 1]) p.fill(line(curve([[a * 12 - 6, -11], [a * 12, -7.5], [a * 12 + 6, -11]], 5, false), 1.6), '#2b2438'); p.fill(oval(1, 6, 3, 3.8), '#7a3a34'); }],
  ['face2', (p) => { for (const a of [-1, 1]) p.fill(line(curve([[a * 12 - 6, -9], [a * 12, -14.5], [a * 12 + 6, -9]], 5, false), 1.8), '#2b2438'); p.fill(both(oval(0, 3, 8.5, 7), box(0, 8, 24, 10)), '#7a2f30'); p.fill(oval(0, 8, 4, 2.4), '#ee8f86'); }],
  ['face3', (p) => { for (const a of [-1, 1]) { p.fill(oval(a * 12, -12, 3.6, 4.6), '#2b2438'); p.fill(circle(a * 12 + 1.2, -14, 1.4), '#ffffff'); c(p, line(curve([[0, 1.5], [a * 9, 4], [a * 17, -1.5]], 5, false), 3.8, 1.4), '#f4efe6', 3); } }],
  ['face4', (p) => { for (const a of [-1, 1]) { p.fill(circle(a * 12, -12, 5.6), '#ffffff'); p.fill(circle(a * 12, -13, 2.8), '#2b2438'); } p.fill(oval(0, 5.5, 3.2, 3.6), '#7a3a34'); }],
];
for (const [n, d] of eyes) wear(n, d);

// ───────── What can be borrowed ─────────

const bootOf = (p: Pic, a: number, draw: (x: number) => void): void => { void p; draw(a * 13); };
const both2 = (p: Pic, draw: (x: number, a: number) => void): void => { for (const a of [-1, 1]) bootOf(p, a, (x) => draw(x, a)); };
const HATS: Draw[] = [
  // Bowler: a round black ball with a rolled brim.
  (p) => { c(p, both(oval(0, -36, 25, 27), box(0, -52, 80, 40)), '#37406b', 12, { shine: 0.7 }); c(p, both(box(0, -38, 51, 9, 3), box(0, -38, 80, 20)), TOMATO, 4); c(p, line(curve([[-39, -36], [-22, -31], [0, -30], [22, -31], [39, -36]], 6, false), 5.5), '#2f3760', 5, { shine: 0.7, shadow: 2 }); },
  // Straw: wide and flat.
  (p) => { c(p, oval(0, -33, 54, 10), '#f1c65a', 8, { shadow: 3 }); for (let i = 0; i < 5; i++) p.fill(both(cut(oval(0, -33, 50 - i * 8, 8.6 - i * 1.4), oval(0, -33, 48.5 - i * 8, 7.6 - i * 1.4)), box(0, -33, 120, 30)), '#c9932f', 0.6); c(p, both(oval(0, -40, 25, 17), box(0, -51, 80, 24)), '#f5d072', 8); c(p, box(0, -41, 50, 7, 3), '#3f9a78', 3); },
  // Knitted: ribs, a turned-up edge and a pompon.
  (p) => { c(p, both(oval(0, -30, 32, 30), box(0, -47, 80, 34)), '#de4f43', 10); for (let i = -3; i <= 3; i++) p.fill(line(curve([[i * 8.4, -34], [i * 7, -48], [i * 2.4, -58]], 5, false), 1.2), '#a83028', 0.75); c(p, box(0, -33, 70, 13, 6), '#fff0d8', 6, { shadow: 2 }); for (let i = -6; i <= 6; i++) p.fill(line([[i * 5.4, -37], [i * 5.4, -29]], 0.9), '#d8b48c', 0.8); c(p, circle(0, -60, 9.5), '#fff0d8', 8, { grain: 3 }); },
  // Beret: a soft plate that hangs to one side.
  (p) => { c(p, join([oval(8, -42, 38, 13), oval(26, -38, 20, 12)], 8), '#8f5bb5', 11, { shadow: 3 }); c(p, box(-1, -33, 56, 7, 3), '#6f4193', 3); c(p, line([[8, -54], [11, -62]], 2.8), '#6f4193', 2); },
  // Chef: high, with a cloud on top.
  (p) => { c(p, join([circle(-17, -55, 14), circle(17, -55, 14), circle(0, -59, 15), oval(0, -48, 27, 12)], 5), '#ffffff', 9, { shadow: 2 }); c(p, box(0, -38, 50, 17, 4), '#fbfaf5', 6); for (let i = -2; i <= 2; i++) p.fill(line([[i * 9.5, -44], [i * 9.5, -33]], 0.9), '#b9c0cf', 0.9); },
];
const SCARVES: Draw[] = [
  // Plain red with one short end.
  (p) => { c(p, line([[14, 18], [17, 38]], 7.5), '#c93528', 5, { shadow: 2 }); c(p, line(curve([[-24, 11], [0, 19], [24, 11]], 6, false), 8.5), TOMATO, 7, { shadow: 2 }); c(p, circle(14, 17, 8), '#d8442f', 6); },
  // Striped, both ends in front.
  (p) => { const s = (h: Shape, x: number, y: number): void => { c(p, h, '#fdf6e6', 6, { shadow: 2 }); for (let i = -4; i <= 4; i++) p.fill(line([[x + i * 11 - 4, y - 16], [x + i * 11 + 4, y + 30]], 2.8), '#3568ad', 0.95, h); }; s(line([[-9, 18], [-13, 42]], 7), -9, 24); s(line([[9, 18], [13, 38]], 7), 9, 24); s(line(curve([[-24, 10], [0, 18], [24, 10]], 6, false), 8.5), 0, 10); },
  // Bow tie.
  (p) => { for (const a of [-1, 1]) c(p, poly([[a * 3, 15], [a * 25, 4], [a * 26, 27]], 4), '#2f9e6c', 6, { shadow: 2 }); c(p, circle(0, 15.5, 6.5), '#1f7a50', 5); for (const a of [-1, 1]) for (const [x, y] of [[15, 12], [20, 19], [12, 18]]) p.fill(circle(a * x, y, 1.9), '#fff4dd'); },
  // Three large flowers.
  (p) => { c(p, line(curve([[-26, 9], [0, 18], [26, 9]], 6, false), 6), '#4e9a55', 5, { shadow: 2 }); for (const [x, y, k] of [[-19, 14, '#f58ab0'], [19, 14, '#f58ab0'], [0, 21, '#ff9fc0']] as [number, number, string][]) { c(p, join([0, 1, 2, 3, 4].map((i) => circle(x + Math.cos(i * 1.257 - 1.57) * 7, y + Math.sin(i * 1.257 - 1.57) * 7, 6)), 2), k, 5, { shadow: 2 }); c(p, circle(x, y, 4.6), MUSTARD, 4); } },
  // So long that it lies on the ground.
  (p) => { c(p, line(curve([[14, 14], [22, 30], [16, 46], [30, 58], [46, 56]], 6, false), 7), '#ef8a2c', 5, { shadow: 2 }); c(p, line(curve([[-13, 14], [-20, 32], [-15, 48], [-32, 58]], 6, false), 7), '#ef8a2c', 5, { shadow: 2 }); c(p, line(curve([[-25, 8], [0, 16], [25, 8]], 6, false), 7), '#f59d3f', 6); c(p, line(curve([[-24, 16], [0, 24], [24, 16]], 6, false), 7), '#ef8a2c', 6, { shadow: 1 }); for (const [x, y] of [[50, 56], [-36, 59]]) for (let i = -1; i <= 1; i++) c(p, line([[x, y], [x + Math.sign(x) * 6, y + i * 4]], 1.8), '#c96a18', 1.5); },
];
const SHOES: Draw[] = [
  // Rain boots, high and yellow.
  (p) => both2(p, (x, a) => { c(p, join([box(x, 45, 17, 25, 6), oval(x + a * 5, 57, 13, 7.5)], 4), '#ffcf33', 6, { shine: 0.9, shadow: 2 }); p.fill(box(x, 36, 17, 3.4, 1.5), '#d99a12'); }),
  // Leather shoes: low, dark, with a light sole.
  (p) => both2(p, (x, a) => { c(p, both(oval(x + a * 6, 58, 16, 12), box(x, 50, 60, 18)), '#7a4128', 5, { shine: 1, shadow: 2 }); c(p, line([[x - a * 7, 61], [x + a * 21, 61]], 2.4), '#f3dcb4', 2); p.fill(line([[x + a * 2, 49], [x + a * 9, 52]], 1.1), '#f3dcb4'); }),
  // Geta: a board on two teeth, red strap.
  (p) => both2(p, (x, a) => { for (const q of [-7, 7]) c(p, box(x + a * 3 + q, 60, 5, 8, 1), '#c9975a', 2); c(p, box(x + a * 3, 54, 29, 6.5, 3), '#e6bd84', 3, { shadow: 2 }); c(p, line(curve([[x + a * 3 - 9, 51], [x + a * 3, 44], [x + a * 3 + 9, 51]], 5, false), 2.8), '#d6382c', 2); }),
  // Rabbit slippers.
  (p) => both2(p, (x, a) => { for (const q of [-4, 5]) c(p, line([[x + a * 7 + q, 50], [x + a * 7 + q * 1.7, 37]], 3.6, 3), '#fbd6de', 3); c(p, oval(x + a * 5, 56, 16, 9), '#fbd6de', 7, { shadow: 2, grain: 2 }); for (const q of [-4, 4]) p.fill(circle(x + a * 7 + q, 54, 1.6), '#2b2438'); p.fill(circle(x + a * 7, 57.5, 1.7), TOMATO); }),
  // Ice skates: white boots on steel.
  (p) => both2(p, (x, a) => { c(p, line(curve([[x - a * 7, 61.5], [x + a * 14, 61.5], [x + a * 20, 57.5]], 5, false), 1.9), '#8896a8', 1.5, { shine: 1 }); for (const q of [-4, 9]) c(p, box(x + a * q, 57.5, 3.4, 6, 1), '#8896a8', 1); c(p, join([box(x, 44, 16, 17, 5), oval(x + a * 5, 51, 12, 6)], 4), '#eef4fb', 6, { shadow: 2 }); for (const q of [39, 43.5, 48]) p.fill(line([[x - 4, q], [x + 5, q]], 1), '#3568ad'); }),
];
HATS.forEach((d, i) => wear('w0-' + i, d)); SCARVES.forEach((d, i) => wear('w1-' + i, d)); SHOES.forEach((d, i) => wear('w2-' + i, d));
/** The string that keeps a hat on. */
wear('tied', (p) => { for (const a of [-1, 1]) p.fill(line(curve([[a * 31, -30], [a * 33, -6], [a * 18, 10], [a * 4, 12]], 6, false), 1.9), '#2b2f52'); for (const a of [-1, 1]) c(p, oval(a * 7, 13, 6, 3.8), '#2b2f52', 3); c(p, circle(0, 13, 3), '#444a78', 2); });
/** For the one who goes with everybody. */
wear('star', (p) => { const pts: [number, number][] = []; for (let i = 0; i < 10; i++) { const r = i % 2 ? 6 : 13, a = i * 0.6283 - 1.5708; pts.push([24 + Math.cos(a) * r, 30 + Math.sin(a) * r]); } c(p, poly(pts, 1.5), TOMATO, 4, { shadow: 2 }); });
// Twenty things of one's own, only for show: seven hats, seven for the neck, six pairs of shoes.
const OWN: Draw[] = [
  (p) => { c(p, poly(curve([[-32, -30], [-26, -50], [0, -62], [30, -54], [47, -34], [49, -18], [40, -20], [30, -36], [31, -30]], 6)), '#5a7fc4', 9, { shadow: 2 }); for (const [x, y] of [[-12, -46], [8, -52], [26, -46]]) p.fill(circle(x, y, 3), MUSTARD); c(p, box(0, -31, 68, 11, 5), CREAM, 5); c(p, circle(45, -16, 7), CREAM, 6); },
  (p) => { c(p, poly([[-56, -26], [0, -64], [56, -26]], 3), '#d9b26a', 7, { shadow: 3 }); for (let i = 1; i < 5; i++) p.fill(line(curve([[-11 * i, -64 + i * 8 + 1], [0, -61 + i * 9], [11 * i, -64 + i * 8 + 1]], 5, false), 1), '#9a7434'); },
  (p) => { c(p, line([[30, -44], [57, -50]], 4.5), '#5b3a2c', 4); c(p, join([box(0, -46, 62, 30, 9), box(0, -34, 70, 7, 3)], 2), '#8d9bb0', 9, { shine: 1, shadow: 3 }); },
  (p) => { c(p, poly([[-46, -46], [-30, -28], [30, -28], [46, -46], [16, -42], [0, -64], [-16, -42]], 2), '#fdfaf0', 5, { shadow: 3 }); p.fill(line([[-16, -42], [0, -30], [16, -42]], 1), '#9fb0c8'); for (let i = 0; i < 4; i++) p.fill(line([[-26 + i * 14, -35], [-18 + i * 14, -35]], 1), '#8a94a8', 0.7); },
  (p) => { c(p, poly([[-21, -60], [21, -60], [29, -32], [-29, -32]], 3), '#c9683c', 7, { shadow: 3 }); c(p, box(0, -32, 66, 10, 4), '#d97a4c', 5); c(p, line([[0, -60], [0, -64]], 2), '#3f9a58', 2); },
  (p) => { c(p, poly([[-30, -30], [-33, -56], [-17, -44], [0, -63], [17, -44], [33, -56], [30, -30]], 3), '#d79a4e', 7, { shadow: 3 }); for (const [x, y] of [[-20, -37], [0, -40], [20, -37], [-9, -34], [10, -34]]) p.fill(circle(x, y, 2.8), '#5b3322'); },
  (p) => { c(p, both(oval(0, -30, 34, 32), box(0, -48, 90, 36)), '#47a06a', 10, { shadow: 2 }); for (const a of [-1, 1]) { c(p, circle(a * 19, -58, 9), '#5cb880', 7); p.fill(circle(a * 19, -59, 4.4), '#ffffff'); p.fill(circle(a * 19, -59, 2.3), '#22283c'); } p.fill(line(curve([[-14, -40], [0, -35], [14, -40]], 5, false), 1.6), '#1f5a3a'); },
  (p) => { for (const a of [-1, 1]) c(p, poly(curve([[a * 4, 16], [a * 34, -4], [a * 48, 14], [a * 36, 36]], 6)), '#e8479a', 10, { shadow: 3 }); for (const a of [-1, 1]) for (const [x, y] of [[24, 10], [34, 20], [22, 22]]) p.fill(circle(a * x, y, 3), '#ffe08a'); c(p, circle(0, 17, 9), '#b92c74', 7); },
  (p) => { const s = poly(curve([[-24, 9], [24, 9], [40, 44], [24, 50], [8, 45], [-8, 50], [-24, 45], [-40, 44]], 6)); c(p, s, '#fff8ee', 8, { shadow: 3 }); for (let i = -4; i <= 4; i++) { p.fill(line([[i * 10, 0], [i * 10, 60]], 1.9), TOMATO, 0.75, s); p.fill(line([[-50, i * 10 + 24], [50, i * 10 + 24]], 1.9), TOMATO, 0.75, s); } },
  (p) => { p.fill(line(curve([[-28, 8], [0, 24], [28, 8]], 6, false), 1.6), INK); [[-24, 12, TOMATO], [-13, 19, MUSTARD], [0, 23, '#3f9a78'], [13, 19, '#3568ad'], [24, 12, PINK]].forEach(([x, y, k]) => c(p, poly([[(x as number) - 6, y as number], [(x as number) + 6, y as number], [x as number, (y as number) + 15]], 1), k as string, 3, { shadow: 1 })); },
  (p) => { for (let i = 0; i < 6; i++) { const x = -27 + i * 10.8, y = 12 + Math.sin((i / 5) * 3.14) * 12; c(p, oval(x, y, 7.5, 5.4), '#a8452e', 5, { shine: 0.8, shadow: 1 }); } },
  (p) => { for (let j = 0; j < 4; j++) c(p, line(curve([[-26, 8 + j * 9], [0, 17 + j * 9], [26, 8 + j * 9]], 6, false), 5.6), [TOMATO, MUSTARD, '#3f9a78', '#3568ad'][j], 5, { shadow: 1 }); },
  (p) => { for (const a of [-1, 1]) c(p, line([[a * 15, 8], [0, 32]], 4), '#3568ad', 3); c(p, circle(0, 38, 12), MUSTARD, 6, { shine: 0.9, shadow: 2 }); p.fill(line([[-1, 33], [1, 33], [1, 43]], 1.5), '#a8741c'); },
  (p) => { for (let i = 0; i < 9; i++) { const t = -1.3 + i * 0.325; c(p, move(oval(0, 0, 5, 12), Math.sin(t) * 25, 4 + Math.cos(t) * 14, -t * 40), i % 2 ? '#4ea05c' : '#79bd58', 4, { shadow: 1 }); } },
  (p) => both2(p, (x, a) => { c(p, join([box(x, 45, 20, 22, 6), oval(x + a * 5, 56, 15, 8)], 5), '#4a6ea8', 6, { shadow: 2 }); c(p, box(x, 35, 25, 9, 4), '#fdf6e8', 5, { grain: 3 }); }),
  (p) => { c(p, join([box(-13, 45, 17, 25, 6), oval(-18, 57, 13, 7.5)], 4), '#ffcf33', 6, { shine: 0.9, shadow: 2 }); for (const q of [-7, 7]) c(p, box(16 + q, 60, 5, 8, 1), '#c9975a', 2); c(p, box(16, 54, 29, 6.5, 3), '#e6bd84', 3); c(p, line(curve([[7, 51], [16, 44], [25, 51]], 5, false), 2.8), '#d6382c', 2); },
  (p) => both2(p, (x, a) => { c(p, oval(x + a * 5, 56, 17, 9), '#8a5a3c', 7, { shadow: 2, grain: 3 }); for (const q of [-8, -2, 4, 10]) c(p, poly([[x + a * 5 + q - 2, 62], [x + a * 5 + q + 3, 62], [x + a * 5 + q + 1, 66]], 0.5), CREAM, 1); }),
  (p) => both2(p, (x, a) => { c(p, join([box(x, 43, 16, 17, 5), oval(x + a * 5, 49, 12, 6)], 4), '#ee5b8a', 6, { shadow: 2 }); for (const q of [-4, 11]) c(p, circle(x + a * q, 60, 5), '#f7d35a', 3); }),
  (p) => both2(p, (x, a) => { const s = join([box(x, 45, 15, 20, 6), oval(x + a * 4, 57, 12, 6)], 4); c(p, s, '#7fc4d6', 6, { shadow: 2 }); for (const y of [38, 44, 50]) p.fill(box(x, y, 30, 2.4), TOMATO, 0.9, s); c(p, circle(x + a * 13, 58, 4), '#f8dcbc', 3); }),
  (p) => both2(p, (x, a) => { for (let i = 0; i < 3; i++) c(p, box(x + a * 2, 61 - i * 6, 25 - i * 2, 6, 2), ['#3568ad', TOMATO, '#3f9a78'][i], 2); c(p, both(oval(x + a * 4, 48, 14, 11), box(x, 41, 60, 14)), '#2f2b3d', 5, { shine: 1, shadow: 2 }); }),
];
OWN.forEach((d, i) => wear('own' + i, d));

// ───────── Signs ─────────

const icon = (name: string, draw: Draw): void => add(name, 64, 64, draw);
icon('back', (p) => c(p, poly([[-24, 0], [2, -22], [2, -9], [24, -9], [24, 9], [2, 9], [2, 22]], 3), TOMATO, 6, { shadow: 2 }));
icon('menu', (p) => { for (const y of [-15, 0, 15]) c(p, line([[-19, y], [19, y]], 5.5), NAVY, 5, { shadow: 2 }); });
icon('lend', (p) => { c(p, poly([[-29, -10], [-13, -25], [-13, -16], [20, -16], [20, -4], [-13, -4], [-13, 5]], 2), TOMATO, 4, { shadow: 2 }); c(p, poly([[29, 12], [13, -3], [13, 6], [-20, 6], [-20, 18], [13, 18], [13, 27]], 2), '#3f9a78', 4, { shadow: 2 }); });
icon('candy', (p) => { for (const a of [-1, 1]) c(p, poly([[a * 13, 0], [a * 29, -12], [a * 29, 12]], 2), PINK, 4, { shadow: 2 }); c(p, circle(0, 0, 16), TOMATO, 9, { shine: 1, shadow: 2 }); p.fill(line(curve([[-8, -6], [0, -2], [9, 7]], 5, false), 2.6), CREAM); });
const starShape = (r: number): Shape => { const pts: [number, number][] = []; for (let i = 0; i < 10; i++) { const q = i % 2 ? r * 0.5 : r, a = i * 0.6283 - 1.5708; pts.push([Math.cos(a) * q, 2 + Math.sin(a) * q]); } return poly(pts, 3); };
icon('starOn', (p) => c(p, starShape(25), MUSTARD, 9, { shine: 0.6, shadow: 3 })); icon('starOff', (p) => c(p, starShape(25), '#c9b691', 6, { shine: 0 }));
icon('tick', (p) => c(p, line([[-18, 2], [-5, 16], [19, -15]], 6.5), '#3f9a58', 6, { shadow: 2 }));
icon('trunk', (p) => { c(p, box(0, 8, 54, 34, 5), '#a8653c', 6, { shadow: 2 }); c(p, both(oval(0, -6, 27, 20), box(0, -16, 60, 20)), '#bf7a48', 6); c(p, box(0, 4, 10, 13, 2), MUSTARD, 3); });
icon('photo', (p) => { c(p, box(0, 0, 56, 46, 4), CREAM, 5, { shadow: 2 }); c(p, box(0, -3, 46, 32, 2), '#7fc4d6', 3); for (const x of [-13, 0, 13]) { c(p, circle(x, -4, 5), '#f3c6a4', 4); c(p, oval(x, 8, 7, 6), [TOMATO, '#3f9a78', NAVY][(x + 13) / 13], 4); } });
icon('sun', (p) => { for (let i = 0; i < 8; i++) c(p, line([[Math.cos(i * 0.785) * 20, Math.sin(i * 0.785) * 20], [Math.cos(i * 0.785) * 27, Math.sin(i * 0.785) * 27]], 3.5), MUSTARD, 3); c(p, circle(0, 0, 15), '#f7c84c', 9, { shadow: 2 }); });
icon('me', (p) => { c(p, oval(0, 18, 20, 13), '#8fb7e0', 8, { shadow: 2 }); c(p, circle(0, -4, 17), '#f8dcbc', 9); c(p, cut(circle(0, -8, 18.5), oval(0, 4, 20, 14)), '#8a5030', 6); for (const a of [-1, 1]) p.fill(circle(a * 6, -2, 2.4), '#2b2438'); });
icon('lock', (p) => { p.fill(cut(oval(0, -8, 16, 18), oval(0, -8, 9, 11)), '#8fae9c'); c(p, box(0, 10, 42, 30, 7), '#a9c4b2', 7, { shadow: 2 }); });
icon('drum', (p) => { c(p, both(box(0, 4, 48, 34, 4), oval(0, 4, 28, 26)), TOMATO, 6, { shadow: 2 }); c(p, oval(0, -12, 25, 9), CREAM, 5); c(p, line([[6, -16], [24, -29]], 3), '#a8653c', 3); });
add('hand', 84, 96, (p) => { c(p, line([[0, -36], [0, 4]], 11), CREAM, 9, { shadow: 4 }); c(p, join([oval(6, 18, 27, 22), line([[-19, 14], [-30, 0]], 8)], 8), CREAM, 14, { shadow: 4 }); c(p, box(6, 42, 44, 14, 6), TOMATO, 6); });
add('arrow', 64, 64, (p) => c(p, poly([[26, 0], [0, -26], [0, -11], [-24, -11], [-24, 11], [0, 11], [0, 26]], 3), MUSTARD, 7, { shadow: 3 }));
add('zzz', 60, 60, (p) => { for (const [x, y, k] of [[-14, 14, 0.6], [2, 0, 0.8], [18, -16, 1]] as [number, number, number][]) c(p, join([line([[x - 9 * k, y - 9 * k], [x + 9 * k, y - 9 * k], [x - 9 * k, y + 9 * k], [x + 9 * k, y + 9 * k]], 2.6 * k + 0.5)]), '#7d8fd0', 2, { shadow: 2 }); });
add('spot', PW, 132, (p) => p.fill(box(0, 0, PW - 4, 126, 26), '#ffe28a', 0.8));
add('spark', 40, 40, (p) => c(p, starShape(15), '#ffd95a', 6));

// ───────── Places ─────────

const flags = (p: Pic, x0: number, x1: number, y: number, sag: number, n: number): void => { const at = (t: number): [number, number] => [x0 + (x1 - x0) * t, y + Math.sin(t * Math.PI) * sag]; p.fill(line(curve([0, 0.25, 0.5, 0.75, 1].map(at), 8, false), 2), '#7a5a44'); for (let i = 0; i < n; i++) { const [x, q] = at((i + 0.5) / n); c(p, poly([[x - 17, q], [x + 17, q], [x, q + 36]], 2), [TOMATO, CREAM, MUSTARD, '#3568ad', PINK][i % 5], 5, { shadow: 3 }); } };
const house = (p: Pic, x: number, y: number, w: number, h: number, wall: string, roof: string, kind: number): void => {
  c(p, box(x, y - h / 2, w, h, 10), wall, 14, { shadow: 8, auto: 80 });
  if (kind % 3 === 0) c(p, poly([[x - w / 2 - 16, y - h], [x, y - h - 80], [x + w / 2 + 16, y - h]], 9), roof, 14, { shadow: 8, auto: 60 });
  else if (kind % 3 === 1) c(p, both(oval(x, y - h + 6, w / 2 + 14, 74), box(x, y - h - 44, w + 60, 100)), roof, 16, { shadow: 8, auto: 60 });
  else { c(p, box(x, y - h - 18, w + 30, 40, 12), roof, 12, { shadow: 8, auto: 60 }); c(p, box(x + w * 0.25, y - h - 52, 26, 42, 5), mix(roof, INK, 0.3), 6); }
  for (let j = 0; j * 92 + 60 < h - 40; j++) for (const a of [-1, 1]) { const u = x + a * w * 0.23, v = y - h + 56 + j * 92; c(p, box(u, v, w * 0.25 + 9, 58, 9), CREAM, 6, { auto: 0 }); c(p, box(u, v, w * 0.25 - 3, 46, 5), j % 2 === (a > 0 ? 1 : 0) ? '#ffd977' : '#5f86a8', 5, { auto: 0, shine: 0.7 }); }
};
const tiles = (p: Pic, y0: number, y1: number, w: number): void => {
  p.clay(box(0, (y0 + y1) / 2, w + 40, y1 - y0 + 40), '#74b79b', { round: 6, auto: 130 }); let r = 0;
  for (let y = y0; y < y1; y += 74, r++) for (let x = -w / 2 - 60 + (r % 2) * 46; x < w / 2 + 60; x += 92) p.clay(box(x + 42, y + 34, 86, 68, 15), mix('#93d3b7', (r * 3 + Math.round(x / 92)) % 5 === 0 ? CREAM : '#7cc3a4', (((r * 7 + Math.round((x + 999) / 92) * 5) % 9) / 9) * 0.5), { round: 9, auto: 92, press: 0.6 });
};
/** A whole person into a picture. */
const person = (p: Pic, x: number, y: number, k: number, names: string[]): void => { const q = new Pic(PW * k * 1.1, PH * k * 1.1, p.k), z = new Pic(PW * 1.1, PH * 1.1, p.k * k); for (const n of names) PICS[n].draw(z); const u = q as { px: Float32Array }; if (z.width === q.width && z.height === q.height) u.px.set(z.px); p.stamp(z.width === q.width ? q : z, x, y); };
/** The large pictures reach past the 720 by 1280 of the game, for tall phones and wide windows. */
const FULLW = 980, FULLH = 1700;
add('square', FULLW, FULLH, (p) => {
  p.clay(box(0, -660, 1100, 500), '#a9dbe6', { auto: 150 }); ([[-440, 140, 190, '#bfe0d2', '#3568ad'], [440, 150, 200, '#f2a98f', '#3f9a78'], [-300, 150, 220, '#f6d9a4', TOMATO], [-160, 130, 160, '#f2a98f', '#3f9a78'], [-20, 150, 240, '#fbeccb', '#3568ad'], [140, 150, 170, '#f3c25c', '#8f5bb5'], [296, 140, 230, '#bfe0d2', TOMATO]] as [number, number, number, string, string][]).forEach(([x, w, h, a, b], i) => house(p, x, -440, w, h * 0.72, a, b, i));
  tiles(p, -470, 860, FULLW);
}, 1);
add('street', FULLW, 150, (p) => { p.clay(box(0, 12, 1060, 140), '#efd3a0', { round: 14, shadow: 8, auto: 100 }); for (let i = 0; i < 12; i++) p.clay(box(-467 + i * 85, 64, 78, 22, 7), '#d9b57c', { round: 6 }); }, 1);
add('title', FULLW, FULLH, (p) => {
  p.clay(box(0, 0, 1100, 1840), '#9fd6e2', { auto: 170 }); for (const [x, y] of [[-240, -250], [230, -170]]) p.clay(join([circle(x - 50, y + 12, 34), circle(x, y, 48), circle(x + 52, y + 14, 32)], 14), '#fdfaf2', { round: 24, auto: 70 });
  ([[-450, 150, 250, '#bfe0d2', '#8f5bb5'], [430, 150, 270, '#f2a98f', TOMATO], [-290, 180, 330, '#f6d9a4', TOMATO], [-110, 170, 220, '#f2a98f', '#3f9a78'], [70, 170, 300, '#fbeccb', '#3568ad'], [262, 200, 240, '#f3c25c', '#8f5bb5']] as [number, number, number, string, string][]).forEach(([x, w, h, a, b], i) => house(p, x, 210, w, h, a, b, i));
  tiles(p, 190, 860, FULLW); flags(p, -520, 520, -120, 70, 17);
}, 1);
add('evening', FULLW, FULLH, (p) => { p.clay(box(0, 0, 1100, 1840), '#46588f', { auto: 170 }); flags(p, -520, 520, -650, 60, 17); }, 1);
add('cover', 1260, 1000, (p) => {
  p.clay(box(0, 0, 1400, 1100), '#9fd6e2', { auto: 170 }); ([[-520, 220, 330, '#f6d9a4', TOMATO], [-300, 200, 250, '#f2a98f', '#3f9a78'], [-90, 200, 340, '#fbeccb', '#3568ad'], [130, 210, 230, '#bfe0d2', TOMATO], [340, 200, 330, '#f3c25c', '#8f5bb5'], [550, 210, 260, '#f2a98f', '#3568ad']] as [number, number, number, string, string][]).forEach(([x, w, h, a, b], i) => house(p, x, 0, w, h, a, b, i));
  tiles(p, -20, 520, 1260); flags(p, -660, 660, -470, 70, 21);
  person(p, -430, 210, 2.6, ['body0', 'w2-0', 'w1-1', 'face2', 'w0-1']); person(p, -140, 230, 2.9, ['body3', 'w2-2', 'w1-0', 'face4', 'w0-0']); person(p, 170, 230, 2.9, ['body7', 'w2-4', 'w1-0', 'face2', 'w0-0']); person(p, 455, 210, 2.6, ['body2', 'w2-3', 'w1-3', 'face0', 'w0-4']);
}, 1);

// ─────────

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
/** For the cover and the contact sheets. */
export function drawn(name: string): Pic { const q = PICS[name], p = new Pic(q.size[0], q.size[1], q.k); q.draw(p); return p; }

const ready = new Set<string>();
/** Makes sure a picture can be shown, and gives its size. */
export function picture(ctx: Ctx, name: string): [number, number] {
  const size = SIZES[name];
  if (!size) throw new Error('no picture named ' + name);
  if (!FILES[name] && !ready.has(name)) { paint(ctx).write(name, drawn(name).done(), { width: size[0], height: size[1] }); ready.add(name); }
  return size;
}
/** Gives the memory of large pictures back, all but those named. */
export function clear(ctx: Ctx, ...keep: string[]): void { for (const n of [...ready]) if (SIZES[n][0] * SIZES[n][1] > 200000 && !keep.includes(n)) { ready.delete(n); paint(ctx).drop(n); } }
