// Everything that is seen, one name and one function each. A drawn picture with the same name in PICTURES takes the
// place of the painted one, and nothing else in the game has to change.
import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, poly, rgb, ringed, soft, type RGB, type Shape } from './brush';
import { PAL, TINT } from './look';
import { SHELLS, thing } from './rules';

/** name → file in assets, filled in when drawn pictures arrive (list: art-tool/manifests/one-crab-home.json). */
export const PICTURES: Record<string, string> = {};
/** Things are painted for cells of this size. */
export const CELL = 80;
type P2 = [number, number];
const R = '#d9483c', Y = '#e8ac2e', K = '#ee7f9e', B = '#7278cf', WOOD = '#b57a4a', IRON = '#7d8794', BONE = '#f7ecd6', DARK = '#4a2f2a', TEAL = '#4fa8a4';
const goods = (w: number, h: number, draw: (p: Pic) => void) => (): Pic => { const p = new Pic(w * CELL, h * CELL, 1.5); draw(p); return p; };

const MAKE: Record<string, () => Pic> = {
  // ───────── Things, lying as in rules.ts ─────────
  bed: goods(2, 1, (p) => { p.clay(box(0, 8, 150, 56, 18), WOOD, { shadow: 7 }); p.clay(box(8, -2, 128, 48, 18), '#f3ead8', { round: 14 }); p.clay(box(26, 0, 94, 52, 20), '#5aaeb4', { round: 14, shadow: 3 }); for (const x of [2, 28, 54]) p.fill(circle(x, 2, 5), '#fff5e0', 0.85); p.clay(oval(-46, -4, 22, 17), '#fffaf0', { round: 12, shadow: 3 }); }),
  lamp: goods(1, 1, (p) => { p.shadow(circle(0, -4, 20), 0, 0, 20, 0.75, '#ffd76a'); p.clay(box(0, 24, 44, 14, 6), '#9a8f94', { shadow: 5 }); p.clay(join([oval(0, 6, 24, 22), oval(0, -14, 15, 14)], 8), '#a8a0a4', { round: 12, shadow: 4 }); p.fill(oval(0, 0, 12, 15), '#ffe48a'); p.fill(oval(0, 4, 6, 9), '#ff9a3c'); p.clay(circle(0, -30, 5), R, { round: 4 }); }),
  bead: goods(1, 1, (p) => { p.clay(circle(0, 2, 29), '#7b86e0', { round: 24, shine: 1, shadow: 7, grain: 0.3 }); p.fill(line(curve([[-16, 12], [-2, 0], [14, 6]], 6, false), 5, 2), '#c7e6ff', 0.8); p.fill(oval(-10, -10, 7, 5), '#ffffff', 0.9); }),
  nail: goods(1, 1, (p) => { p.clay(move(line([[0, -22], [0, 30]], 8, 2.5), 0, 0, 24), IRON, { round: 6, shine: 0.7, shadow: 5 }); p.clay(move(oval(0, 0, 20, 8), 9, -21, 24), '#c0564a', { round: 6, shine: 0.5, shadow: 3 }); }),
  cork: goods(1, 1, (p) => { p.clay(move(poly([[-18, -26], [18, -26], [23, 26], [-23, 26]], 5), 0, 0, -10), '#d9a06a', { round: 10, shadow: 6, grain: 2.4 }); for (const [x, y] of [[-6, -8], [9, 4], [-10, 14], [4, 18], [6, -16]]) p.fill(circle(x, y, 2.4), '#8f5c34', 0.7); }),
  thimble: goods(1, 1, (p) => { p.clay(join([poly([[-17, -18], [17, -18], [24, 24], [-24, 24]], 6), oval(0, -18, 17, 10)], 5), '#e9c25a', { round: 12, shine: 0.9, shadow: 6 }); for (let j = 0; j < 4; j++) for (let i = 0; i < 4 + (j > 1 ? 1 : 0); i++) p.fill(circle((i - (j > 1 ? 2 : 1.5)) * 9, -16 + j * 9, 2), '#a87c1e', 0.6); p.clay(box(0, 26, 54, 8, 4), '#f3d47c', { round: 4, shine: 0.9 }); }),
  comb: goods(2, 1, (p) => { p.clay(line(curve([[-64, -14], [0, -20], [62, -12]], 6, false), 7), BONE, { shadow: 5 }); for (let i = 0; i < 10; i++) p.clay(line([[-56 + i * 12.4, -14], [-57 + i * 12.8, 26 - Math.abs(i - 4.5) * 2]], 3.2, 1.6), BONE, { round: 3 }); p.clay(poly([[58, -14], [74, -28], [72, 2]], 3), Y, { round: 5 }); }),
  cap: goods(2, 1, (p) => { p.clay(join(Array.from({ length: 18 }, (_, i): Shape => circle(Math.cos(i * 0.349) * 58, Math.sin(i * 0.349) * 27, 8)).concat(oval(0, 0, 60, 29)), 3), R, { round: 9, shine: 0.8, shadow: 7 }); p.fill(oval(0, -1, 40, 17), '#f7c9a8'); p.clay(poly([[-12, -10], [12, -10], [12, 2], [0, 12], [-12, 2]], 2), R, { round: 4 }); }),
  yarn: goods(2, 1, (p) => { p.clay(circle(-26, 0, 31), '#f0a0b0', { round: 22, shadow: 7 }); for (const a of [-30, 0, 30, 65]) p.fill(both(move(ringed(oval(0, 0, 40, 14), 1.6), -26, 0, a), circle(-26, 0, 30)), '#c9607a', 0.6); p.clay(line(curve([[2, 14], [22, 26], [40, 8], [58, 18], [68, 4]], 8, false), 4), '#f0a0b0', { round: 4, shadow: 3 }); }),
  stamp: goods(2, 1, (p) => { p.clay(box(0, 0, 124, 60, 2), BONE, { round: 4, shadow: 5 }); for (let i = 0; i < 9; i++) for (const y of [-30, 30]) p.fill(circle(-56 + i * 14, y, 3.4), '#c79a66'); p.fill(box(0, 0, 104, 42, 2), '#7f8fd8'); p.fill(both(box(0, 0, 104, 42, 2), circle(26, 24, 26)), '#4a5ab0'); p.fill(circle(-24, -5, 9), '#ffe9a0'); p.fill(line([[-44, 12], [6, 12]], 2), BONE); }),
  abacus: goods(2, 1, (p) => { for (const y of [-12, 12]) p.clay(line([[-68, y], [68, y]], 3), WOOD, { round: 3, shadow: 3 }); for (const [x, y] of [[-48, -12], [-30, -12], [26, -12], [-10, 12], [8, 12], [44, 12]]) p.clay(oval(x, y, 9, 13), Y, { round: 8, shine: 0.6, shadow: 3 }); for (const x of [-70, 70]) p.clay(box(x, 0, 11, 54, 4), '#8f5a34', { round: 5, shadow: 3 }); }),
  conch: goods(2, 2, (p) => { p.clay(join([line(curve([[-44, 48], [-46, 4], [-30, -34], [10, -42], [44, -44]], 6, false), 28, 15), circle(-44, 40, 28)], 6), '#e2583c', { round: 20, shadow: 8, shine: 0.6 }); for (const [x, y, a] of [[-44, 8, 0], [-30, -28, 45], [8, -42, 90]] as [number, number, number][]) p.fill(move(oval(0, 0, 25, 3), x, y, a), '#a8341f', 0.55); p.fill(oval(-44, 52, 18, 11), '#5a2420'); p.clay(circle(60, -44, 9), Y, { round: 6 }); }),
  crayon: goods(3, 1, (p) => { p.clay(box(-10, 0, 180, 46, 8), B, { round: 14, shadow: 7 }); p.clay(box(-14, 0, 96, 48, 4), '#f1ecff', { round: 8 }); p.fill(line(curve([[-50, 4], [-34, -8], [-16, 6], [4, -6], [20, 4]], 6, false), 3), '#5a5fb8'); p.clay(poly([[80, -18], [106, -6], [104, 8], [80, 18]], 4), mix(B, '#ffffff', 0.15), { round: 9 }); }),
  peg: goods(3, 1, (p) => { for (const s of [-1, 1]) p.clay(line([[-104, s * 16], [6, s * 7], [104, s * 12]], 12, 9), s < 0 ? '#d49a5e' : '#c0834a', { round: 9, shadow: 5 }); p.clay(ringed(oval(4, 0, 15, 19), 4), IRON, { round: 3, shine: 0.8, shadow: 2 }); p.fill(circle(-84, -16, 4), R); p.fill(circle(-84, 16, 4), Y); }),
  sandglass: goods(2, 2, (p) => { p.clay(line([[-52, 44], [52, 44], [52, 44]], 14), WOOD, { shadow: 6 }); p.clay(line([[-52, -46], [-52, 44]], 14), WOOD, { shadow: 6 }); p.clay(join([oval(-6, -22, 40, 26), oval(28, 14, 27, 20)], 8), '#cfe9e6', { round: 14, shine: 1 }); p.fill(both(oval(-6, -18, 33, 20), box(-6, -8, 90, 22)), '#f0b83a'); p.fill(oval(30, 20, 18, 9), '#f0b83a'); p.fill(line([[8, -6], [24, 12]], 2), '#f0b83a'); }),
  soldier: goods(3, 1, (p) => { p.clay(box(94, 0, 26, 60, 6), '#5a8f5c', { shadow: 5 }); p.clay(line([[10, -10], [84, -12]], 9), '#40507e', { round: 8, shadow: 4 }); p.clay(line([[10, 10], [84, 12]], 9), '#40507e', { round: 8 }); p.clay(box(-14, 0, 62, 44, 12), R, { round: 14, shadow: 5 }); for (const x of [-32, -14, 4]) p.fill(circle(x, 0, 3.4), '#ffe08a'); p.clay(circle(-60, 0, 18), '#f3c6a0', { round: 13, shadow: 4 }); for (const y of [-6, 6]) p.fill(circle(-57, y, 2.6), DARK); p.clay(box(-90, 0, 38, 36, 9), '#33304a', { round: 10, shadow: 4 }); p.fill(circle(-88, 0, 5), Y); }),
  bowl: goods(2, 2, (p) => { p.clay(join([oval(-30, -32, 42, 38), oval(26, -40, 44, 28), oval(-38, 22, 30, 48)], 26), K, { round: 20, shadow: 8, shine: 0.6 }); for (let i = 0; i < 6; i++) p.fill(line([[-66, -66], [-66 + Math.cos(i * 0.31) * 108, -66 + Math.sin(i * 0.31) * 108]], 1.8), '#b8456a', 0.35); p.fill(oval(-22, -28, 26, 18), '#ffe3ea', 0.8); }),
  button: goods(2, 2, (p) => { p.clay(circle(0, 0, 70), K, { round: 14, shadow: 9, shine: 0.5 }); p.clay(circle(0, 0, 52), '#f59ab4', { round: 8 }); for (const [x, y] of [[-15, -15], [15, -15], [-15, 15], [15, 15]]) { p.fill(circle(x, y, 9), '#a83a5e'); p.fill(circle(x, y + 2, 7), '#6a2038'); } }),
  spoon: goods(4, 1, (p) => { p.clay(line([[-30, 0], [142, 0]], 9, 13), '#d8dee6', { round: 9, shine: 1, shadow: 6 }); p.clay(oval(-88, 0, 58, 32), '#d8dee6', { round: 12, shine: 1, shadow: 7 }); p.fill(oval(-88, 2, 42, 20), '#9fb0c2', 0.8); p.fill(oval(-100, -6, 16, 6), '#ffffff', 0.8); p.clay(circle(128, 0, 9), K, { round: 6 }); }),
  quill: goods(4, 1, (p) => { p.clay(poly(curve([[-60, 6], [-10, -26], [80, -30], [148, -8], [90, 24], [0, 24]], 7), 2), '#8d96e4', { round: 10, shadow: 6 }); for (let i = 0; i < 9; i++) p.fill(line([[-26 + i * 18, 1], [-8 + i * 18, i % 2 ? 19 : -22]], 1.3), '#5a62b4', 0.5); p.clay(line(curve([[-150, 14], [-60, 4], [140, -8]], 6, false), 3.4, 2), BONE, { round: 3, shadow: 3 }); p.fill(line([[-154, 16], [-138, 13]], 3), '#33304a'); }),
  scope: goods(2, 3, (p) => { p.clay(line([[-40, -92], [-40, 74]], 30), '#6a66c8', { round: 18, shadow: 8, shine: 0.6 }); p.clay(line([[-40, 80], [66, 80]], 24, 30), '#8f7ae0', { round: 16, shadow: 6, shine: 0.6 }); for (const [y, c] of [[-76, Y], [-36, K], [6, TEAL], [44, R]] as [number, string][]) p.fill(box(-40, y, 58, 8, 3), c); p.fill(oval(84, 80, 10, 24), '#fff3c0'); for (let i = 0; i < 6; i++) p.fill(circle(84 + Math.cos(i) * 4, 80 + Math.sin(i * 1.047) * 14, 3.5), [R, Y, TEAL, K, B, '#fff'][i]); }),
  bell: goods(2, 2, (p) => { p.clay(circle(0, 56, 14), '#a8743a', { round: 9, shadow: 5 }); p.clay(poly(curve([[-20, -50], [20, -50], [40, 0], [66, 44], [-66, 44], [-40, 0]], 7), 4), '#f0bf4a', { round: 22, shine: 1, shadow: 9 }); p.fill(box(0, 32, 108, 7, 3), '#b97a24', 0.7); p.clay(ringed(circle(0, -58, 10), 4), '#c98a34', { round: 3 }); p.clay(join([circle(-13, -40, 11), circle(13, -40, 11)], 6), K, { round: 8, shadow: 3 }); }),
  compass: goods(2, 2, (p) => { p.clay(circle(0, 0, 70), '#c9964a', { round: 12, shine: 0.8, shadow: 9 }); p.fill(circle(0, 0, 54), '#fdf3dc'); for (let i = 0; i < 12; i++) p.fill(circle(Math.cos(i * 0.5236) * 45, Math.sin(i * 0.5236) * 45, i % 3 ? 2 : 4), DARK); p.clay(move(poly([[0, -40], [9, 0], [-9, 0]], 1), 0, 0, 28), R, { round: 4, shadow: 2 }); p.clay(move(poly([[0, 40], [9, 0], [-9, 0]], 1), 0, 0, 28), IRON, { round: 4 }); p.fill(circle(0, 0, 5), Y); }),
  starfish: goods(3, 2, (p) => { p.clay(join([line([[-96, -40], [0, -36]], 18, 32), line([[96, -40], [0, -36]], 18, 32), line([[0, 58], [0, -30]], 18, 32), line([[-44, -60], [0, -36]], 12, 22), line([[44, -60], [0, -36]], 12, 22)], 18), '#f0885e', { round: 18, shadow: 7 }); for (const [x, y] of [[-70, -40], [-44, -38], [70, -40], [44, -38], [0, 34], [0, 8], [0, -34]]) p.fill(circle(x, y, 4), '#ffd9b0'); for (const s of [-1, 1]) p.fill(line(curve([[s * 14 - 6, -22], [s * 14, -18], [s * 14 + 6, -22]], 5, false), 2), '#8f3a28'); }),
  coral: goods(3, 2, (p) => { p.clay(join([line([[0, 70], [0, -30]], 17, 13), line([[0, -20], [-60, -34], [-100, -58]], 13, 9), line([[0, -28], [62, -32], [102, -56]], 13, 9), line([[-48, -34], [-50, -66]], 9, 8), line([[46, -32], [52, -66]], 9, 8), line([[0, -30], [4, -66]], 11, 8)], 8), '#e8607a', { round: 11, shadow: 7 }); for (const [x, y] of [[-100, -58], [102, -56], [-50, -66], [52, -66], [4, -66]]) p.fill(circle(x, y, 5), '#ffd0c4'); }),
  bridge: goods(3, 2, (p) => { p.clay(join([line([[-96, -40], [30, -40]], 24), line([[-30, 40], [96, 40]], 24), line([[0, -40], [0, 40]], 34)], 12), '#e0b070', { round: 12, shadow: 8 }); p.fill(poly(curve([[-12, -12], [0, -24], [12, -12], [0, 12]], 5)), '#8a5a34'); for (const [x, y] of [[-58, -40], [58, 40]]) { p.fill(circle(x, y, 9), '#8a5a34'); p.fill(circle(x, y, 4), B); } for (const x of [-90, -60, -30]) p.fill(line([[x, -62], [x + 4, -54]], 1.8), '#6f74c8'); }),
  kite: goods(3, 2, (p) => { p.clay(line(curve([[-108, -34], [-60, -54], [-14, -28], [10, 26], [58, 50], [108, 34]], 8, false), 5), '#fff2dc', { round: 4, shadow: 5 }); for (const [x, y, c, a] of [[-82, -46, B, 10], [-32, -40, K, 30], [2, 10, Y, 80], [44, 44, TEAL, 20], [92, 40, B, -10]] as [number, number, string, number][]) for (const s of [-1, 1]) p.clay(move(poly([[0, 0], [s * 26, -17], [s * 26, 17]], 4), x, y, a), c, { round: 8, shadow: 4 }); }),
  lens: goods(2, 3, (p) => { p.clay(line([[-40, 20], [-40, 100]], 15, 19), WOOD, { round: 12, shadow: 7 }); p.clay(circle(0, -40, 72), Y, { round: 10, shine: 0.8, shadow: 9 }); p.fill(circle(0, -40, 57), '#cfeef0'); p.fill(circle(8, -32, 40), '#e6f8f8'); p.fill(move(oval(0, 0, 30, 9), -18, -66, -32), '#ffffff', 0.9); p.fill(circle(20, -22, 7), '#e8a0a0', 0.8); }),
  tower: goods(2, 3, (p) => { p.clay(box(0, -40, 150, 72, 14), '#8f99a6', { round: 12, shadow: 8 }); p.clay(box(0, -44, 126, 48, 8), '#a8b2bd', { round: 8 }); p.clay(poly([[-66, 104], [-14, 104], [-20, -30], [-60, -30]], 4), '#fff2e0', { round: 12, shadow: 6 }); for (const y of [0, 44, 86]) p.fill(both(poly([[-66, 104], [-14, 104], [-20, -30], [-60, -30]], 4), box(-40, y, 80, 20)), R); p.shadow(circle(-40, -56, 16), 0, 0, 24, 0.8, '#ffe07a'); p.clay(box(-40, -54, 34, 30, 6), '#ffe48a', { round: 8, shine: 0.8 }); p.clay(poly([[-64, -70], [-16, -70], [-40, -104]], 4), '#5a5fb0', { round: 8, shadow: 3 }); p.clay(oval(44, -44, 20, 12), TEAL, { round: 8 }); }),
  frame: goods(2, 3, (p) => { p.clay(poly([[-62, 34], [-20, 34], [-28, 112], [-50, 112]], 4), '#9a5c3c', { round: 10, shadow: 6 }); p.clay(box(0, -40, 150, 148, 14), '#c9784c', { round: 12, shadow: 9 }); p.fill(box(0, -40, 112, 110, 6), '#fbe9d0'); for (const [x, c] of [[-26, K], [24, TEAL]] as [number, string][]) { p.fill(both(oval(x, 14, 28, 36), box(0, -40, 112, 110)), c); p.fill(circle(x, -40, 20), '#f3c6a0'); p.fill(line(curve([[x - 8, -34], [x, -29], [x + 8, -34]], 5, false), 2), DARK); for (const s of [-1, 1]) p.fill(circle(x + s * 7, -44, 2.4), DARK); } }),
  anchor: goods(2, 3, (p) => { p.clay(box(-40, -4, 66, 224, 12), '#8f5a3a', { round: 12, shadow: 8 }); p.clay(box(30, 80, 86, 66, 12), '#8f5a3a', { round: 12, shadow: 6 }); p.clay(join([line([[-40, -70], [-40, 78]], 8), line(curve([[-62, 52], [-40, 88], [8, 88], [54, 70]], 6, false), 8), line([[-60, -36], [-20, -36]], 7)], 4), R, { round: 7, shadow: 4, shine: 0.6 }); p.clay(ringed(circle(-40, -84, 11), 5), R, { round: 5 }); }),
  // ───────── Small signs ─────────
  mark0: () => mark((p, c) => { for (const s of [-1, 0, 1]) p.clay(line(curve([[s * 9 - 3, -13 + Math.abs(s) * 4], [s * 8, 2], [s * 5, 13]], 5, false), 4.6, 1.8), c, { round: 4 }); }, 0),
  mark1: () => mark((p, c) => { p.clay(box(0, -9, 32, 9, 4), c, { round: 4 }); for (const x of [-12, -4, 4, 12]) p.clay(line([[x, -8], [x, 13]], 2.6), c, { round: 2 }); }, 1),
  mark2: () => mark((p, c) => p.clay(poly(curve([[0, 15], [-16, -1], [-13, -13], [0, -8], [13, -13], [16, -1]], 5), 1), c, { round: 7 }), 2),
  mark3: () => mark((p, c) => p.clay(cut(circle(-1, 0, 16), circle(8, -5, 13)), c, { round: 6 }), 3),
  paw0() { const p = new Pic(44, 44, 2); p.fill(circle(0, 0, 15), '#b98a58', 0.45); return p; },
  sand() { const p = new Pic(44, 44, 2); p.shadow(circle(0, 0, 9), 0, 0, 12, 0.6, '#fff0a0'); for (const [x, y, r] of [[0, -8, 6], [-9, 5, 7], [8, 6, 6.5]]) p.clay(circle(x, y, r), '#ffd76a', { round: 6, shine: 1 }); return p; },
  glint() { const p = new Pic(120, 120, 1); p.shadow(circle(0, 0, 34), 0, 0, 40, 0.8, '#9fe6f0'); return p; },
  warm() { const p = new Pic(120, 120, 1); p.shadow(circle(0, 0, 34), 0, 0, 40, 0.9, '#ffe08a'); return p; },
  hand() { const p = new Pic(90, 110, 1.6); p.clay(join([line([[-4, -36], [-2, 16]], 10), oval(6, 24, 26, 22), line([[14, 8], [16, 24]], 9), line([[28, 12], [28, 24]], 8)], 7), '#fff8ec', { round: 10, shadow: 8 }); return p; },
  drop() { const p = new Pic(30, 30, 1.5); p.fill(circle(0, 0, 9), '#e9fbf6', 0.9); return p; },
  sheen() { const p = new Pic(200, 60, 1); p.fill(oval(0, 0, 90, 20), '#8a5a34', 0.28); return p; },
  // ───────── Crabs ─────────
  peek: () => crab('peek'), scared: () => crab('scared'), happy: () => crab('happy'), run: () => crab('run'), run2: () => crab('run2'), eight: () => crab('eight'),
  gull() { const p = new Pic(420, 150, 1); p.fill(join([line(curve([[-200, -30], [-90, -50], [0, 10], [90, -50], [200, -30]], 8, false), 14, 14), oval(0, 14, 40, 18)], 12), '#7a5030', 0.3); return p; },
  foot() { const p = new Pic(200, 260, 1.2); p.clay(line([[10, -130], [0, 60]], 44, 38), '#f0bf96', { round: 30, shadow: 12 }); p.clay(join([oval(-18, 88, 62, 28), oval(20, 70, 36, 34)], 14), '#f0bf96', { round: 22, shadow: 12 }); for (let i = 0; i < 4; i++) p.clay(circle(-74 + i * 9, 78 + i * 8, 10 - i), '#f5c9a4', { round: 8 }); return p; },
  // ───────── The beach ─────────
  beach: () => beach(false), title: () => beach(true),
  wave() {
    const p = new Pic(760, 560, 0.7), top = (x: number): number => -262 + Math.sin(x * 0.016) * 12 + Math.sin(x * 0.041 + 1) * 6, sea: Shape = { d: (x, y) => top(x) - y, box: [-380, -290, 380, 280] };
    p.fill(sea, (x, y, d) => { const u = Math.min(1, -d / 130), q = noise(x * 0.02, y * 0.05) * 14, f = Math.max(0, 1 + d / 20); return [mixn(130, 47, u) + q + f * 90, mixn(208, 150, u) + q + f * 45, mixn(204, 165, u) + q + f * 45, 0.62 + 0.36 * u + f * 0.2]; });
    p.fill({ d: (x, y) => Math.abs(y - top(x) - 5) - 7 - noise(x * 0.05, 3) * 7, box: [-380, -290, 380, -220] }, '#f4fffb', 0.95); p.fill({ d: (x, y) => Math.abs(y - top(x + 40) - 44) - 2.5 - noise(x * 0.04, 9) * 4, box: [-380, -250, 380, -170] }, '#ddf8f2', 0.6); return p;
  },
};
function mixn(a: number, b: number, t: number): number { return a + (b - a) * t; }
function mark(draw: (p: Pic, c: string) => void, k: number): Pic { const p = new Pic(44, 44, 2); draw(p, TINT[k]); return p; }

/** Sand to every edge of the screen. Beside a tall middle there is only more sand, laid over whatever runs out of it. */
export function sand(ctx: Ctx, name = 'beach'): void {
  const f = ctx.screen.full, s = Math.max(1, f.height / 1640), w = 720 * s, put = (k: number): void => { const a = ctx.world.spawn({ x: k * w, y: 0, image: pic(ctx, k ? 'beach' : name), layer: k ? 60 : -50 }); a.scaleX = k % 2 ? -s : s; a.scaleY = s; };
  put(0); for (let k = 1; (k - 0.5) * w < f.width / 2; k++) { put(k); put(-k); }
}
/** The water, as wide as the screen; what lies beside the middle follows it. */
export function water(ctx: Ctx, y: number): Actor {
  const main = ctx.world.spawn({ x: 0, y, image: pic(ctx, 'wave'), layer: 18 }), n = Math.ceil((ctx.screen.full.width / 2 - 360) / 720);
  for (let k = 1; k <= n; k++) for (const s of [-1, 1]) { const a = ctx.world.spawn({ x: s * k * 720, y, image: pic(ctx, 'wave'), layer: 61, update: (q) => { if (main.alive) q.y = main.y; } }); a.scaleX = k % 2 ? -1 : 1; }
  return main;
}
function beach(title: boolean): Pic {
  const p = new Pic(720, 1640, 0.6), a = rgb('#f6ddae'), b = rgb('#e6bf88');
  p.fill(box(0, 0, 720, 1640), (x, y) => { const t = Math.min(1, Math.max(0, (y + 640) / 1280)), n = (soft(x * 0.012, y * 0.02) - 0.5) * 26 + (noise(x * 0.9, y * 0.9) - 0.5) * 12, r = Math.sin(y * 0.055 + soft(x * 0.01, y * 0.006) * 9) * 3.5; return [mixn(a[0], b[0], t) + n + r, mixn(a[1], b[1], t) + n + r, mixn(a[2], b[2], t) + n * 0.8 + r]; });
  for (const [x, y, r, c] of [[-300, -560, 12, '#c9a890'], [310, -300, 9, '#a88f86'], [-322, 90, 10, '#b9a08c'], [300, 190, 14, '#cdb6a0'], [-250, 360, 8, '#a8948a'], [334, -40, 7, '#e8cdb8']] as [number, number, number, string][]) p.clay(oval(x, y, r * 1.4, r), c, { round: r, shadow: 5 });
  if (title) for (let i = 0; i < 11; i++) for (const s of [-1, 1]) p.shadow(oval(-290 + i * 58, 60 - i * 7 + s * 13, 5, 7), 0, 0, 5, 0.32, '#8a5a34');
  return p;
}

/** The hero, his neighbour; body in clay, eyes on stalks. */
function crab(what: string): Pic {
  const p = new Pic(230, 210, 1.5), c = what === 'eight' ? '#5fb3a8' : PAL.crab, d = mix(c, '#7a2a20', 0.25), runs = what.startsWith('run'), low = what === 'scared';
  if (runs) { const s = what === 'run' ? 1 : -1; for (let i = 0; i < 3; i++) for (const q of [-1, 1]) p.clay(line(curve([[q * (26 + i * 12), 40], [q * (52 + i * 14), 48 + s * q * (i - 1) * 9], [q * (50 + i * 18), 78 - (i % 2 ? s : -s) * q * 8]], 6, false), 7, 4), d, { round: 5, shadow: 3 }); p.clay(line(curve([[34, 20], [76, 8], [84, -26], [62, -38]], 8, false), 22, 9), '#f8c0a0', { round: 16, shadow: 6 }); for (const [x, y] of [[62, 14], [80, -8]]) p.fill(circle(x, y, 6), '#ffe0d0', 0.6); }
  else for (const s of [-1, 1]) for (let i = 0; i < 2; i++) p.clay(line(curve([[s * (24 + i * 14), 56], [s * (52 + i * 14), 58], [s * (58 + i * 16), 88]], 6, false), 7, 4), d, { round: 5, shadow: 3 });
  p.clay(join([oval(0, 34, 54, 38), oval(0, 52, 46, 26)], 10), c, { round: 28, shadow: 9, shine: 0.45 });
  const ey = low ? -8 : -42; for (const s of [-1, 1]) { p.clay(line(curve([[s * 14, 10], [s * 20, (ey + 10) / 2], [s * 22, ey]], 6, false), 6), c, { round: 5, shadow: 2 }); p.clay(circle(s * 22, ey, 18), '#fffaf0', { round: 12, shadow: 3, shine: 0.5, grain: 0.3 }); }
  for (const s of [-1, 1]) if (what === 'happy') p.fill(line(curve([[s * 22 - 9, ey + 3], [s * 22, ey - 7], [s * 22 + 9, ey + 3]], 6, false), 3), DARK); else { const lx = runs ? -4 : what === 'eight' ? 3 : 0, ly = low ? 4 : 0; p.fill(circle(s * 22 + lx, ey + ly, low ? 6 : 9), DARK); p.fill(circle(s * 22 + lx - 3, ey + ly - 4, 3), '#ffffff'); }
  for (const s of [-1, 1]) p.shadow(oval(s * 34, 36, 7, 5), 0, 0, 7, 0.5, '#e0405a');
  if (what === 'eight') p.clay(oval(0, 40, 13, 10), '#8a2f3a', { round: 6 }); else if (low) p.fill(line(curve([[-10, 40], [-3, 36], [3, 41], [10, 37]], 5, false), 2.6), DARK); else if (runs) p.fill(oval(0, 40, 8, 10), '#8a2f3a'); else p.fill(line(curve([[-10, 34], [0, 41], [10, 34]], 6, false), 2.6), DARK);
  for (const s of [-1, 1]) { const x = s * (runs ? 66 : 64), y = runs ? -4 : low ? 48 : what === 'happy' || what === 'eight' ? 4 : 30; p.clay(line([[s * 42, 38], [x, y + 12]], 9), d, { round: 7, shadow: 3 }); p.clay(cut(oval(x, y, 24, 21), move(poly([[0, 0], [30, -11], [30, 11]]), x - s * 2, y - 6, s > 0 ? -60 : -120)), c, { round: 14, shadow: 5, shine: 0.5 }); }
  return p;
}

// ───────── The twelve shells ─────────

interface Coat { a: string; b: string; ring: number; }
const COAT: Record<string, Coat> = { winkle: { a: '#8a7a9a', b: '#c9b8c8', ring: 0 }, whelk: { a: '#c98a5a', b: '#f0d0a0', ring: 1 }, moon: { a: '#d9b8a0', b: '#f8e6d4', ring: 2 }, turret: { a: '#b87a6a', b: '#f0c8a8', ring: 1 }, coconut: { a: '#7a4e34', b: '#9a6a46', ring: 3 }, turban: { a: '#5a8a78', b: '#a8c8a0', ring: 1 }, teacup: { a: '#f2efe6', b: '#5a86c0', ring: 4 }, conch: { a: '#e89a7a', b: '#fbd8b8', ring: 1 }, trumpet: { a: '#e8b430', b: '#e2583c', ring: 4 }, triton: { a: '#b8683c', b: '#f3d8a8', ring: 1 }, lampshade: { a: '#8fc8c4', b: '#f0f8e8', ring: 5 }, great: { a: '#a8523a', b: '#f8dca8', ring: 1 } };
/** Twelve patterns of paint, colours that go over the wall in stripes, waves or dots. */
const PAINTS: [string, string][] = [['#4fa8a4', '#f6e6b0'], ['#d9483c', '#fff2dc'], ['#e8ac2e', '#7a4a8a'], ['#5a86c0', '#fff2dc'], ['#e87a9a', '#fbe0a0'], ['#3f8a5c', '#f0c84a'], ['#6f74c8', '#f8c8d8'], ['#e2703c', '#4a6a8a'], ['#fff2dc', '#d9483c'], ['#2f7a88', '#f8b86a'], ['#8a5ab0', '#a8e0c8'], ['#f0c84a', '#c0405a']];
function tint(id: string, painted: number): (x: number, y: number) => RGB {
  const k = COAT[id], a = rgb(k.a), b = rgb(k.b), c = painted >= 0 ? rgb(PAINTS[painted % 12][0]) : a, d = painted >= 0 ? rgb(PAINTS[painted % 12][1]) : b, dots = painted >= 0 && painted % 3 === 2;
  return (x, y) => {
    let t: number; if (painted >= 0) t = dots ? (Math.hypot(((x + 900) % 46) - 23, ((y + 900) % 46) - 23) < 11 ? 1 : 0) : painted % 3 ? (Math.sin(y * 0.11 + Math.sin(x * 0.05) * 2) > 0.25 ? 1 : 0) : Math.sin((x + y * 0.5) * 0.12) > 0.2 ? 1 : 0;
    else t = k.ring === 0 ? noise(x * 0.04, y * 0.04) : k.ring === 1 ? 0.5 + 0.5 * Math.sin((x * 0.5 + y) * 0.13 + noise(x * 0.02, y * 0.02) * 4) : k.ring === 2 ? 0.5 + 0.5 * Math.sin(Math.hypot(x - 60, y + 40) * 0.06) : k.ring === 3 ? noise(x * 0.3, y * 0.05) : k.ring === 4 ? (Math.abs(((y + 800) % 90) - 45) < 9 ? 1 : 0) : 0.5 + 0.5 * Math.sin(x * 0.09);
    return [0, 1, 2].map((i) => c[i] + (d[i] - c[i]) * t) as RGB;
  };
}
/** What makes each shell itself, around a room of w × h. */
function extra(id: string, w: number, h: number): Shape[] {
  const x = w / 2, y = h / 2, coil = (cx: number, cy: number, r: number): Shape[] => [circle(cx, cy, r), circle(cx + r * 0.8, cy - r * 0.75, r * 0.62), circle(cx + r * 1.3, cy - r * 1.25, r * 0.36)];
  switch (id) {
    case 'winkle': return coil(x * 0.5, -y * 0.8, 60); case 'whelk': return coil(x * 0.9, -y * 0.55, 60); case 'moon': return [circle(x * 0.55, -y * 0.3, y * 1.15)]; case 'turret': return [...coil(x + 10, -y - 4, 50), line([[-x, y], [-x * 0.4, y * 0.4]], 40)];
    case 'coconut': return [oval(0, 0, x + 52, y + 56)]; case 'turban': return [...coil(x * 0.7, -y * 0.86, 66), circle(-x - 6, -y * 0.1, 40), circle(-x * 0.8, y * 0.9, 32)]; case 'teacup': return [ringed(oval(x + 48, -y * 0.15, 46, 66), 15), box(0, y + 40, w * 0.62, 26, 10)];
    case 'conch': return [...coil(x * 0.95, -y * 0.8, 58), poly([[-x - 30, y * 0.2], [-x + 30, -y * 0.5], [-x + 30, y * 0.6]], 16)]; case 'trumpet': return [poly([[-x - 40, -y - 46], [x + 44, -y - 46], [x + 20, -y + 10], [-x - 20, -y + 10]], 12), line([[-x * 0.7, y], [-x * 0.7, y + 66]], 20)];
    case 'triton': return [...coil(x * 0.8, y * 0.6, 60), circle(-x * 0.9, -y * 0.7, 50)]; case 'lampshade': return [box(0, -y - 44, w * 0.4, 34, 12), box(0, y + 36, w * 0.8, 24, 10)]; default: return [...coil(x * 0.86, -y * 0.86, 74), circle(-x * 0.95, y * 0.55, 60)];
  }
}
/** The cut-open shell of home `i`: wall and floor for cells of `c`. The middle of the picture is the middle of the grid. */
export function shellPic(i: number, painted: number, c: number): Pic {
  const s = SHELLS[i], w = s.grid[0].length * c, h = s.grid.length * c, rows = s.grid.map((r, y): Shape => { const a = r.indexOf('#'), b = r.lastIndexOf('#'); return box(-w / 2 + ((a + b + 1) * c) / 2, -h / 2 + (y + 0.5) * c, (b - a + 1) * c, c, 10); }), room = join(rows), k = 1;
  const p = new Pic(Math.min(720, w + 210), h + 190, k), wall = join([grow(join(rows, 30), 32), ...extra(s.id, w, h)], 26), t = tint(s.id, painted);
  p.clay(wall, COAT[s.id].a, { round: 26, shadow: 16, tint: t, shine: s.id === 'lampshade' || s.id === 'teacup' ? 0.9 : 0.35 }); p.clay(grow(room, 13), '#fbe6d2', { round: 10, grain: 0.6 }); p.fill(grow(room, 3), '#a87560');
  for (let y = 0; y < s.grid.length; y++) for (let x = 0; x < s.grid[0].length; x++) if (s.grid[y][x] === '#') { const q = box(-w / 2 + (x + 0.5) * c, -h / 2 + (y + 0.5) * c, c - 5, c - 5, 13); p.fill(q, (x + y) % 2 ? '#f7d9c0' : '#fbe4cf'); p.shadow({ d: (a, b) => -q.d(a, b), box: q.box }, 0, 3, 7, 0.25, '#8a4a3a', q); }
  return p;
}
/** Shells from outside, for the street and the run. `painted` as above. */
function outside(i: number, painted: number): Pic {
  const p = new Pic(170, 150, 1.4), s = SHELLS[i], t = tint(s.id, painted), t2 = (x: number, y: number): RGB => t(x * 2.4, y * 2.4), o = { round: 20, shadow: 8, tint: t2, shine: 0.5 }, a = COAT[s.id].a, k = 0.62 + i * 0.03, q = (z: Shape): Shape => ({ d: (x, y) => z.d(x / k, (y - 62) / k + 62) * k, box: [z.box[0] * k, (z.box[1] - 62) * k + 62, z.box[2] * k, (z.box[3] - 62) * k + 62] });
  const coil = (n: number, r0: number, dx: number, dy: number, f: number): Shape => { const l: Shape[] = []; let x = -16, y = 26, r = r0; for (let j = 0; j < n; j++) { l.push(circle(x, y, r)); x += r * dx; y -= r * dy; r *= f; } return join(l, 7); };
  const body: Record<string, () => Shape> = { winkle: () => coil(4, 38, 0.75, 0.75, 0.66), whelk: () => coil(5, 36, 0.8, 0.6, 0.72), moon: () => coil(3, 46, 0.62, 0.5, 0.5), turret: () => coil(7, 28, 0.62, 0.62, 0.84), coconut: () => both(oval(0, 22, 66, 48), box(0, 40, 150, 70)), turban: () => join([coil(4, 44, 0.6, 0.7, 0.62), circle(-58, 14, 12), circle(-36, -16, 12)], 8), teacup: () => join([poly([[-46, -20], [46, -20], [34, 58], [-34, 58]], 8), ringed(oval(54, 14, 18, 24), 7)], 4), conch: () => join([coil(5, 40, 0.7, 0.55, 0.68), poly([[-62, 40], [-20, -10], [-10, 60]], 10)], 10), trumpet: () => join([poly([[-70, -20], [-70, 62], [-10, 34], [-10, 8]], 6), line([[-10, 21], [66, 21]], 12)], 8), triton: () => coil(6, 40, 0.66, 0.6, 0.76), lampshade: () => join([poly([[-30, -40], [30, -40], [60, 48], [-60, 48]], 8), box(0, -48, 34, 14, 5)], 4), great: () => coil(6, 44, 0.62, 0.6, 0.76) };
  const shape = q(body[s.id]()); p.clay(shape, a, o); if (s.id === 'coconut') p.clay(q(oval(0, 10, 58, 12)), '#fff2e0', { round: 6 }); else if (s.id !== 'teacup' && s.id !== 'lampshade') p.fill(q(oval(s.id === 'trumpet' ? -70 : -28, s.id === 'trumpet' ? 21 : 40, s.id === 'trumpet' ? 9 : 17, s.id === 'trumpet' ? 36 : 14)), '#5a3030', 0.85); return p;
}
/** The little crab of an old shell: 0 brave, 1 neat, 2 friendly, 3 dreamy, 4 nothing at all. */
function tenant(m: number): Pic {
  const p = new Pic(130, 130, 1.6), c = ['#e8705a', '#e8c25a', '#f09ab0', '#8f94dc', '#b8a898'][m], d = mix(c, '#5a2a30', 0.25);
  for (const s of [-1, 1]) p.clay(line(curve([[s * 14, 38], [s * 34, 40], [s * 38, 56]], 5, false), 5, 3), d, { round: 4 }); p.clay(oval(0, 26, 33, 25), c, { round: 18, shadow: 6, shine: 0.5 });
  for (const s of [-1, 1]) { p.clay(line([[s * 9, 10], [s * 13, -14]], 4.4), c, { round: 4 }); p.clay(circle(s * 13, -18, 11.5), '#fffaf0', { round: 8, shadow: 2 }); const up = m === 3 ? -4 : 1; if (m === 2) p.fill(line(curve([[s * 13 - 6, -16], [s * 13, -22], [s * 13 + 6, -16]], 5, false), 2.2), DARK); else p.fill(circle(s * 13, -18 + up, 5.6), DARK); p.clay(circle(s * 40, m === 0 && s > 0 ? -4 : 20, 12), c, { round: 9, shadow: 3 }); }
  p.fill(line(curve(m === 0 ? [[-7, 31], [0, 29], [7, 31]] : [[-7, 28], [0, 33], [7, 28]], 5, false), 2), DARK);
  if (m === 0) { p.clay(both(oval(0, -28, 26, 17), box(0, -40, 60, 26)), '#8a94a0', { round: 8, shine: 0.8 }); p.clay(line([[40, -46], [40, 48]], 2.6), WOOD, { round: 2 }); p.clay(poly([[40, -58], [47, -42], [33, -42]], 1), '#c8d0d8', { round: 3 }); }
  if (m === 1) { p.clay(line([[-52, -30], [-40, 30]], 2.6), WOOD, { round: 2 }); p.clay(poly([[-44, 28], [-32, 26], [-26, 52], [-48, 56]], 2), Y, { round: 5 }); p.clay(line(curve([[-22, -30], [0, -38], [22, -30]], 5, false), 6), '#ffffff', { round: 5 }); }
  if (m === 2) { p.clay(oval(44, 6, 18, 9), '#ffffff', { round: 5, shadow: 3 }); p.fill(line(curve([[40, -6], [44, -14], [40, -22]], 5, false), 1.8), '#ffffff', 0.8); p.clay(poly(curve([[0, 12], [-8, 3], [-5, -4], [0, -1], [5, -4], [8, 3]], 4)), R, { round: 3 }); }
  if (m === 3) { p.clay(poly([[-24, -28], [20, -30], [34, -56]], 6), B, { round: 8, shadow: 2 }); p.clay(circle(35, -57, 6), '#fff2b0', { round: 5 }); p.fill(cut(circle(48, -28, 9), circle(52, -31, 8)), '#ffe48a'); }
  return p;
}
for (let i = 0; i < 12; i++) for (let k = -1; k < 12; k++) MAKE[`out.${i}.${k}`] = () => outside(i, k);
for (let m = 0; m < 5; m++) MAKE['t' + m] = () => tenant(m);
export { MAKE };

// ───────── Getting a picture ─────────

const made = new Set<string>();
/** The name to use as `image`: the drawn file when there is one, else painted now (once) under a name of its own. */
export function pic(ctx: Ctx, name: string): string {
  if (PICTURES[name]) return name; const id = 'art.' + name;
  if (!made.has(id)) { const p = MAKE[name](); paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); made.add(id); } return id;
}
const last: Record<string, string> = {};
/** The cut-open shell; one is kept for each `use`. */
export function room(ctx: Ctx, i: number, painted: number, c: number, use = 'home'): string {
  const id = `room.${use}.${i}.${painted}.${c}`; if (id === last[use]) return id; const p = shellPic(i, painted, c), old = last[use]; paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); last[use] = id; if (old) ctx.time.after(0.1, () => paint(ctx).drop(old)); return id;
}
export const sizeOf = (id: string): [number, number] => { const c = thing(id).cells; return [Math.max(...c.map((q) => q[0])) + 1, Math.max(...c.map((q) => q[1])) + 1]; };
