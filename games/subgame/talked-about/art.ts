// Every picture of the game. Each has a name: if FILES holds a picture of that name it is used, otherwise it is pressed out of clay here (clay.ts).
// Fingermarks stay visible, colours come from the block; dark plum holds everything together.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { below, both, box, circle, curve, cut, grow, join, line, mix, move, oval, Pic, poly, type Shape } from './clay';

/** Finished picture files by name, e.g. { title: 'pics/title.jpg' }. Empty for now: everything is painted. */
export const FILES: Record<string, string> = {};

export const BRICK = '#cb4a30', WHEAT = '#efb53c', TEAL = '#1d9788', CREAM = '#fbeed8', PLUM = '#3b2340', ROSE = '#f2a78f', INK = '#33203a';
export const TONES = [BRICK, WHEAT, TEAL];
export const W = 720, H = 1280;
/** Where people stand, upwards from the middle of the screen. */
export const FLOOR = -95;

const edge = (c: string, w = 3): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#fbeed8', color2: '#f0d8b4', radius: 30, edge: 8, edgeColor: '#a9744f', gloss: 0, highlight: 0, border: edge('#8a5a45', 0), text: { size: 30, color: INK } },
  buttons: {
    primary: { color: '#d9553a', color2: '#c2412a', edgeColor: '#7d2418', text: { color: CREAM } },
    teal: { color: '#28a594', color2: '#1a8577', edgeColor: '#0e4f49', text: { color: CREAM } },
    dull: { color: '#cdb6a6', color2: '#bfa595', edgeColor: '#94796c', text: { color: '#5e4456' } },
  },
  panel: { color: '#fbeed8', color2: '#f6e3c6', radius: 24, edge: 5, edgeColor: '#b98a68', highlight: 0 },
  panels: {
    say: { color: '#fdf4e3', color2: '#f8e8cd', radius: 26, highlight: 0, edge: 5, edgeColor: '#b98a68' },
    dark: { color: '#3b2340f0', color2: '#2f1a34f0', radius: 26, highlight: 0, edge: 0 },
    card: { color: '#fbeed8', color2: '#f4dfc0', radius: 20, highlight: 0, edge: 5, edgeColor: '#a87a5c' },
    pick: { color: '#ffd873', color2: '#f7c14a', radius: 20, highlight: 0, edge: 5, edgeColor: '#a86a18' },
    fits: { color: '#bfe6cf', color2: '#9fd6bd', radius: 20, highlight: 0, edge: 5, edgeColor: '#1a7a6c' },
    wood: { color: '#8a4f36', color2: '#74402c', radius: 26, highlight: 0, edge: 7, edgeColor: '#47231c' },
    cloth: { color: '#fdf4e3', color2: '#fdf4e3', radius: 10, highlight: 0, edge: 0, border: edge(BRICK, 7) },
    veil: { color: '#2c1732f6', color2: '#3b2340f6', radius: 0, highlight: 0, edge: 0 },
  },
  dialog: { title: { color: INK }, text: { color: INK } },
};

type Draw = (p: Pic) => void;
const PICS: Record<string, { size: [number, number]; draw: Draw; k: number }> = {};
/** The middle of a picture is 0, 0; y runs down. */
const add = (name: string, w: number, h: number, draw: Draw, k = 2): void => { PICS[name] = { size: [w, h], draw: draw, k: k }; };
const rnd = (seed: number): (() => number) => { let a = seed * 7919 + 13; return () => { a = (a * 48271) % 2147483647; return a / 2147483647; }; };

// ───────── People ─────────

export interface Body { skin?: string; coat: string; under?: string; hair?: string; cut?: 'short' | 'bun' | 'long' | 'bald' | 'curls'; face?: 'beard' | 'moustache' | 'glasses' | 'both'; hat?: string; hatColor?: string; wide?: number; tall?: number; arms?: 'down' | 'up' | 'hips' | 'wave' | 'front'; apron?: string; brow?: number; mouth?: number }

const SKINS = ['#eab48a', '#d99a6c', '#f2c8a4', '#b87850'];
function hatOn(p: Pic, kind: string, x: number, y: number, c: string): void {
  // x, y is the top of the head.
  const h = (s: Shape, col: string, shadow = 5): void => { p.clay(s, col, { round: 12, shadow: shadow }); };
  if (kind === 'straw') { h(oval(x, y + 14, 92, 17), '#e6b851'); h(join([oval(x, y - 8, 46, 34), box(x, y + 4, 90, 24, 10)], 10), '#efc566'); p.clay(box(x, y + 5, 88, 12, 5), BRICK, { round: 5 }); }
  else if (kind === 'top') { h(oval(x, y + 14, 74, 14), PLUM); h(box(x, y - 40, 84, 104, 10), '#4a2d50'); p.clay(box(x, y - 2, 86, 15, 5), c, { round: 5 }); }
  else if (kind === 'baker') { for (const [a, b, r] of [[-30, -28, 30], [30, -28, 30], [0, -42, 36]]) h(circle(x + a, y + b, r), '#fff4e4', 3); h(box(x, y + 2, 84, 28, 8), '#fff4e4'); }
  else if (kind === 'sailor') { h(oval(x, y - 6, 62, 22), '#fff4e4'); h(box(x, y + 8, 88, 20, 8), '#2f5f8a'); p.clay(circle(x, y + 8, 7), WHEAT, { round: 5 }); }
  else if (kind === 'night') { h(poly(curve([[x - 46, y + 14], [x - 26, y - 34], [x + 24, y - 60], [x + 74, y - 34], [x + 66, y - 18], [x + 36, y - 22], [x + 46, y + 14]], 6)), '#7d8fc4'); h(circle(x + 74, y - 22, 15), CREAM); h(box(x, y + 12, 100, 20, 9), CREAM); }
  else if (kind === 'pan') { h(box(x + 74, y - 20, 74, 13, 6), '#5a3b30'); h(box(x, y - 14, 104, 54, 12), '#8d96a3'); h(box(x, y + 8, 112, 12, 5), '#b8bfc8'); }
  else if (kind === 'goose') { h(join([oval(x - 6, y - 14, 54, 30), poly([[x - 70, y - 40], [x - 40, y - 24], [x - 44, y - 4]], 5)], 12), '#fff6ea'); h(line(curve([[x + 30, y - 18], [x + 48, y - 48], [x + 40, y - 74]], 5, false), 12, 10), '#fff6ea'); h(oval(x + 44, y - 82, 17, 14), '#fff6ea'); h(poly([[x + 56, y - 88], [x + 80, y - 80], [x + 56, y - 74]], 3), '#ee8a2c', 2); p.clay(circle(x + 47, y - 85, 3.6), INK, { round: 2 }); }
  else if (kind === 'pot') { h(poly([[x - 40, y - 34], [x + 40, y - 34], [x + 30, y + 14], [x - 30, y + 14]], 5), '#c8623c'); h(box(x, y - 38, 96, 20, 6), '#d9734a'); h(line([[x, y - 46], [x, y - 84]], 5), '#4f8a3f', 2); for (const a of [-1, 1]) h(oval(x + a * 20, y - 74, 20, 10), '#5e9c4a', 2); h(circle(x, y - 96, 17), '#f0c03c', 3); h(circle(x, y - 96, 7), '#8a4a2c', 0); }
  else if (kind === 'crown') { h(poly([[x - 48, y + 14], [x - 54, y - 40], [x - 26, y - 14], [x, y - 52], [x + 26, y - 14], [x + 54, y - 40], [x + 48, y + 14]], 3), WHEAT); for (const a of [-28, 0, 28]) p.clay(circle(x + a, y, 7), [BRICK, TEAL, BRICK][(a + 28) / 28], { round: 5 }); }
  else if (kind === 'cap') { h(join([oval(x - 4, y - 4, 54, 26), oval(x + 34, y + 10, 40, 10)], 8), c); }
  else if (kind === 'turban') { for (const [a, b, r, q] of [[0, -4, 56, 22], [-6, -20, 46, 20], [4, -34, 32, 16]]) h(oval(x + a, y + b, r, q), c, 3); }
  else if (kind === 'scarf') { h(cut(oval(x, y + 30, 60, 56), oval(x, y + 48, 40, 42)), c); h(oval(x, y - 6, 46, 24), c, 0); }
  else if (kind === 'helmet') { h(oval(x, y - 2, 54, 32), '#8d96a3'); h(box(x, y + 14, 118, 12, 5), '#a8b0ba'); h(circle(x, y - 38, 10), BRICK); }
  else if (kind === 'chain') { h(oval(x, y - 4, 60, 26), PLUM); h(box(x, y + 10, 96, 14, 6), '#5a3a60'); }
  else if (kind === 'flower') { for (let i = 0; i < 5; i++) h(circle(x + 34 + Math.cos(i * 1.257) * 14, y + 6 + Math.sin(i * 1.257) * 14, 11), c, 2); h(circle(x + 34, y + 6, 8), WHEAT, 0); }
}
function person(p: Pic, b: Body): void {
  const w = b.wide ?? 1, tall = b.tall ?? 0, skin = b.skin ?? SKINS[0], hy = -92 - tall, foot = 214, bw = 74 * w, top = hy + 58;
  p.shadow(oval(0, foot + 2, 92 * w, 11), 0, 0, 12, 0.5);
  for (const a of [-1, 1]) { p.clay(line([[a * bw * 0.42, 130], [a * bw * 0.45, foot - 14]], 21), b.under ?? PLUM, { round: 15 }); p.clay(oval(a * (bw * 0.45 + 9), foot - 11, 33, 17), '#4a2a24', { round: 12, shadow: 4 }); }
  const shape = poly(curve([[-bw * 0.62, top + 10], [bw * 0.62, top + 10], [bw * 0.98, 60], [bw, 142], [0, 162], [-bw, 142], [-bw * 0.98, 60]], 4), 6);
  // Arms behind or in front of the coat.
  const arm = (a: number): [number, number][] => { const x = a * bw * 0.7, y = top + 32, how = b.arms ?? 'down'; if (how === 'up') return [[x, y], [a * (bw + 44), y - 14], [a * (bw + 52), y - 84]]; if (how === 'hips') return [[x, y], [a * (bw + 48), y + 52], [a * (bw * 0.86), y + 92]]; if (how === 'wave') return a > 0 ? [[x, y], [bw + 44, y - 4], [bw + 50, y - 78]] : [[x, y], [-bw - 24, y + 56], [-bw - 20, y + 104]]; if (how === 'front') return [[x, y], [a * (bw + 20), y + 62], [a * 26, y + 88]]; return [[x, y], [a * (bw + 22), y + 56], [a * (bw + 20), y + 106]]; };
  const limb = (a: number): void => { const pts = curve(arm(a), 3, false), end = pts[pts.length - 1]; p.clay(line(pts, 19, 16), mix(b.coat, PLUM, 0.12), { round: 14, shadow: 5 }); p.clay(circle(end[0], end[1], 18), skin, { round: 14 }); };
  if (b.arms !== 'front') { limb(-1); limb(1); }
  p.clay(shape, b.coat, { round: 34, shadow: 8, auto: 74 });
  if (b.apron) p.clay(both(poly(curve([[-bw * 0.5, top + 46], [bw * 0.5, top + 46], [bw * 0.72, 100], [bw * 0.6, 146], [-bw * 0.6, 146], [-bw * 0.72, 100]], 6)), grow(shape, -6)), b.apron, { round: 9, shadow: 3 });
  else for (const y of [56, 88, 120]) if (y > top + 26) p.clay(circle(0, y, 6.5), CREAM, { round: 5, shadow: 2 });
  if (b.arms === 'front') { limb(-1); limb(1); }
  // Head.
  if (b.cut === 'long') p.clay(oval(0, hy + 18, 62, 74), b.hair ?? PLUM, { round: 20, shadow: 5 });
  p.clay(circle(-55, hy + 6, 12), skin, { round: 9 }); p.clay(circle(55, hy + 6, 12), skin, { round: 9 });
  p.clay(oval(0, hy, 56, 58), skin, { round: 40, shadow: 7, auto: 90 });
  if (b.cut !== 'bald') p.clay(cut(oval(0, hy - 6, 60, 60), oval(b.cut === 'long' ? 0 : 6, hy + 26, 58, 56)), b.hair ?? '#5a3020', { round: 12 });
  if (b.cut === 'curls') for (let i = 0; i < 7; i++) p.clay(circle(Math.cos(Math.PI + i * 0.524) * 54, hy - 4 + Math.sin(Math.PI + i * 0.524) * 52, 17), b.hair ?? '#5a3020', { round: 13, shadow: 2 });
  if (b.cut === 'bun') p.clay(circle(0, hy - 66, 22), b.hair ?? '#d8d0cc', { round: 16, shadow: 3 });
  for (const a of [-1, 1]) { p.clay(circle(a * 21, hy - 2, 7), INK, { round: 6, shine: 1 }); p.clay(circle(a * 34, hy + 21, 11), mix(skin, BRICK, 0.34), { round: 11, grain: 0 }); p.clay(line([[a * 12, hy - 20 - (b.brow ?? 0) * 6], [a * 30, hy - 21 + (b.brow ?? 0) * 5]], 3.6), mix(b.hair ?? '#5a3020', PLUM, 0.3), { round: 3 }); }
  p.clay(oval(0, hy + 12, 12, 10), mix(skin, BRICK, 0.2), { round: 9, shadow: 2 });
  if (b.face === 'beard') p.clay(cut(oval(0, hy + 42, 44, 36), oval(0, hy + 16, 46, 22)), b.hair ?? '#5a3020', { round: 12, shadow: 4 });
  if (b.face === 'moustache' || b.face === 'both') for (const a of [-1, 1]) p.clay(line(curve([[a * 3, hy + 26], [a * 18, hy + 25], [a * 32, hy + 33]], 4, false), 8, 4), b.hair ?? '#5a3020', { round: 6, shadow: 2 });
  else { const m = b.mouth ?? 1; p.clay(line(curve([[-13, hy + 33 - m * 4], [0, hy + 33 + m * 3], [13, hy + 33 - m * 4]], 4, false), 3.4), '#7a2c2a', { round: 3 }); }
  if (b.face === 'glasses' || b.face === 'both') for (const a of [-1, 1]) p.fill({ d: (x, y) => Math.abs(Math.hypot(x - a * 21, y - hy + 2) - 16) - 2.6, box: [a * 21 - 20, hy - 22, a * 21 + 20, hy + 18] }, PLUM).fill(line([[a * 37, hy - 4], [a * 54, hy - 2]], 2.4), PLUM);
  if (b.hat) hatOn(p, b.hat, 0, hy - 52, b.hatColor ?? BRICK);
}
export const FOLK = 352, TALL = 470;
const folk = (name: string, b: Body): void => add(name, FOLK, TALL, (p) => person(p, b), 1.3);

export const HATPICS = ['straw', 'top', 'baker', 'sailor', 'night', 'pan', 'goose', 'pot', 'crown'];
const HERO: Body = { coat: TEAL, under: '#7d4a34', hair: '#8a4526', cut: 'short', arms: 'down' };
folk('hero', HERO);
HATPICS.forEach((h, i) => folk('hero' + i, { ...HERO, hat: h }));
HATPICS.forEach((h, i) => add('hat' + i, 190, 160, (p) => hatOn(p, h, -6, 40, BRICK), 1.5));
folk('carter', { coat: BRICK, under: '#5a3b30', hair: '#6a3a1e', cut: 'short', face: 'beard', hat: 'cap', hatColor: '#6d8a4a', wide: 1.28, arms: 'up' });
folk('pedlar', { coat: '#6d8a4a', hair: '#3a2430', face: 'moustache', hat: 'straw', wide: 0.92, arms: 'hips', apron: WHEAT });
folk('story', { coat: '#7a4a86', hair: '#d8d0cc', cut: 'long', face: 'moustache', hat: 'chain', wide: 0.86, tall: 14, arms: 'wave' });
folk('granny', { coat: '#c97a8f', hair: '#e8e0dc', cut: 'bun', face: 'glasses', wide: 1.05, tall: -22, arms: 'front', apron: CREAM, skin: SKINS[2] });
folk('kid', { coat: WHEAT, under: '#2f5f8a', hair: '#a8442a', cut: 'curls', wide: 0.76, tall: -50, arms: 'up', skin: SKINS[2] });
folk('mute', { coat: '#7c8894', under: '#4a5560', hair: '#3a3440', cut: 'short', hat: 'chain', wide: 0.8, tall: 22, arms: 'front', mouth: 0, skin: SKINS[3] });
/** The people behind the doors, in the order of skits.ts. */
const HOSTS: Body[] = [
  { coat: '#4a7fa0', face: 'moustache', hat: 'helmet', arms: 'hips' }, { coat: ROSE, cut: 'bun', hair: '#7a3c22', wide: 1.2, arms: 'wave', apron: CREAM }, { coat: WHEAT, cut: 'bald', wide: 1.35, arms: 'up', skin: SKINS[1], face: 'beard', hair: '#3a2430' },
  { coat: '#8f6aa8', cut: 'long', hair: '#c8a890', brow: -1, arms: 'hips', mouth: -1 }, { coat: '#2f5f8a', hat: 'sailor', face: 'beard', hair: '#e8e0dc', wide: 1.15, arms: 'wave' }, { coat: '#d9734a', hat: 'scarf', hatColor: TEAL, face: 'glasses', arms: 'front', mouth: -1 },
  { coat: '#5c8f7a', hat: 'straw', cut: 'short', arms: 'down', mouth: -1, brow: 1 }, { coat: '#a8553f', hat: 'cap', hatColor: '#d8a03c', wide: 1.2, face: 'both', arms: 'up' }, { coat: '#d58aa0', cut: 'curls', hair: '#2f2030', arms: 'hips', brow: -1, mouth: -1 },
  { coat: '#4a4058', hat: 'top', hatColor: WHEAT, wide: 0.82, arms: 'front', brow: -1 }, { coat: '#7fa06a', cut: 'bun', hair: '#f0e8e4', wide: 1.1, tall: -34, face: 'glasses', arms: 'front', skin: SKINS[2] }, { coat: '#c0a070', hat: 'chain', hatColor: PLUM, face: 'both', hair: '#8a7a70', arms: 'wave' },
  { coat: '#3f6f5c', hat: 'top', hatColor: BRICK, wide: 1.32, face: 'moustache', hair: '#d8d0cc', arms: 'front' }, { coat: '#fff0e0', cut: 'bun', hair: '#3a2430', arms: 'front', apron: '#9fd0c4', mouth: -1 }, { coat: '#9a86b8', hat: 'night', wide: 1.3, arms: 'down', mouth: 0, brow: 1 },
  { coat: '#8d96a3', hat: 'helmet', wide: 1.05, arms: 'wave', face: 'moustache' }, { coat: '#2e2436', cut: 'short', hair: '#1e1420', wide: 0.86, arms: 'front', apron: '#fff4e4', face: 'moustache' }, { coat: '#b8863c', cut: 'curls', hair: '#8a4526', wide: 1.1, arms: 'up' },
  { coat: '#5a5080', hat: 'turban', hatColor: '#d8c8e8', face: 'beard', hair: '#e8e0dc', arms: 'front' }, { coat: '#38506a', hat: 'chain', wide: 0.8, tall: 34, arms: 'front', mouth: 0 }, { coat: '#6a4a5c', hat: 'helmet', cut: 'short', arms: 'hips', brow: -1 },
  { coat: '#d9553a', hat: 'cap', hatColor: '#fff4e4', wide: 1.34, face: 'moustache', arms: 'up', apron: '#fff4e4' }, { coat: '#e09a3a', cut: 'bald', hair: '#e8e0dc', face: 'both', wide: 1.2, arms: 'up' }, { coat: '#6fa39a', hat: 'scarf', hatColor: '#f2d27a', wide: 1.1, arms: 'wave', skin: SKINS[1] },
  { coat: '#7a2f4a', hat: 'chain', hatColor: WHEAT, cut: 'long', hair: '#2f2030', arms: 'up' }, { coat: '#3a6f8a', face: 'glasses', cut: 'curls', hair: '#c86a3a', arms: 'wave', wide: 0.84 }, { coat: '#c04a6a', hat: 'top', hatColor: TEAL, face: 'moustache', arms: 'up', tall: 10 },
];
HOSTS.forEach((b, i) => folk('host' + i, b));

// ───────── Small things ─────────

const icon = (name: string, draw: Draw): void => add(name, 72, 72, draw, 2);
const kettle = (p: Pic, c: string, k = 1): void => { p.clay({ d: (x, y) => Math.abs(Math.hypot(x, y + 14 * k) - 13 * k) - 5 * k, box: [-20 * k, -34 * k, 20 * k, 6 * k] }, mix(c, PLUM, 0.2), { round: 5 }); p.clay(join([circle(0, 10 * k, 20 * k), box(0, 26 * k, 34 * k, 10 * k, 4 * k)], 8), c, { round: 13, shadow: 4 }); };
const heart = (x: number, y: number, k: number): Shape => join([circle(x - 11 * k, y - 7 * k, 14 * k), circle(x + 11 * k, y - 7 * k, 14 * k), poly([[x - 21 * k, y - 1 * k], [x + 21 * k, y - 1 * k], [x, y + 24 * k]], 3 * k)], 5 * k);
const spoon = (p: Pic, c: string, k = 1): void => { p.clay(line([[-20 * k, 24 * k], [6 * k, -4 * k]], 5.4 * k), mix(c, PLUM, 0.16), { round: 5, shadow: 3 }); p.clay(move(oval(0, 0, 13 * k, 18 * k), 14 * k, -14 * k, 44), c, { round: 9, shadow: 4 }); p.clay(move(oval(0, 0, 7 * k, 11 * k), 14 * k, -14 * k, 44), mix(c, PLUM, 0.3), { round: 5 }); };
icon('fame0', (p) => kettle(p, BRICK)); icon('fame1', (p) => p.clay(heart(0, 0, 1.12), WHEAT, { round: 14, shadow: 4 })); icon('fame2', (p) => spoon(p, TEAL, 1.05));
TONES.forEach((c, i) => {
  // One step of a pillar: a pressed disc. Below the ground it is dark and hollow.
  add('disc' + i, 64, 42, (p) => { p.clay(join([box(0, 2, 54, 32, 14), oval(0, 2, 29, 15)], 4), c, { round: 11, shine: 0.3, shadow: 3, auto: 40 }); });
  add('sunk' + i, 64, 42, (p) => { p.clay(box(0, 2, 54, 32, 14), mix(c, PLUM, 0.5), { round: 8, auto: 40 }); p.shadow(box(0, 2, 34, 16, 8), 0, 0, 3, 0.7).clay(box(0, 2, 24, 6, 3), CREAM, { round: 3 }); });
});
icon('ticket', (p) => { const t = cut(cut(box(0, 0, 58, 36, 6), circle(-29, 0, 7)), circle(29, 0, 7)); p.clay(move(t, 0, 0, -10), WHEAT, { round: 6, shadow: 4 }); p.clay(move(heart(0, 0, 0.42), 0, 0, -10), BRICK, { round: 5 }); });
icon('noTicket', (p) => { const t = cut(cut(box(0, 0, 58, 36, 6), circle(-29, 0, 7)), circle(29, 0, 7)); p.clay(move(t, 0, 0, -10), '#c9ab93', { round: 6 }); });
icon('menu', (p) => { for (const y of [-16, 0, 16]) p.clay(line([[-20, y], [20, y]], 5), INK, { round: 5 }); });
icon('back', (p) => { p.clay(line([[10, -22], [-12, 0], [10, 22]], 6), INK, { round: 5 }); });
icon('undo', (p) => { p.clay(line(curve([[-14, -12], [8, -18], [22, 0], [12, 18], [-10, 20]], 6, false), 5), INK, { round: 5 }); p.clay(poly([[-28, -10], [-8, -26], [-8, 4]], 2), INK, { round: 5 }); });
icon('pencil', (p) => { p.clay(line([[20, -20], [-10, 10]], 8), WHEAT, { round: 6, shadow: 3 }); p.clay(poly([[-18, 6], [-6, 18], [-24, 24]], 2), '#f0c8a0', { round: 4 }); p.clay(circle(-22, 22, 4), INK, { round: 3 }); p.clay(line([[20, -20], [24, -24]], 8), BRICK, { round: 6 }); });
icon('scope', (p) => { p.clay(line([[-22, 14], [-4, 4]], 8), BRICK, { round: 6, shadow: 3 }); p.clay(line([[-4, 4], [22, -12]], 12), '#8a4f36', { round: 8, shadow: 3 }); p.clay(oval(24, -13, 7, 13), '#9fd6d0', { round: 5, shine: 1 }); });
icon('coach', (p) => { p.clay(box(0, -4, 52, 34, 8), BRICK, { round: 8, shadow: 4 }); p.clay(box(-10, -8, 16, 14, 3), '#fbe0a0', { round: 4 }); p.clay(box(12, -8, 16, 14, 3), '#fbe0a0', { round: 4 }); for (const x of [-15, 15]) { p.clay(circle(x, 18, 11), PLUM, { round: 6 }); p.clay(circle(x, 18, 4), WHEAT, { round: 3 }); } });
icon('book', (p) => { p.clay(box(0, 0, 50, 56, 6), BRICK, { round: 7, shadow: 4 }); p.clay(box(3, 0, 38, 46, 3), CREAM, { round: 4 }); for (const y of [-12, 0, 12]) p.clay(line([[-8, y], [14, y]], 2), PLUM, { round: 2 }); });
icon('road', (p) => { p.clay(line(curve([[-22, 26], [18, 14], [-14, -4], [16, -24]], 6, false), 7, 4), '#d9a05a', { round: 5, shadow: 3 }); p.clay(circle(16, -26, 7), BRICK, { round: 5 }); });
icon('tick', (p) => { p.clay(line([[-20, 2], [-6, 16], [22, -16]], 7), TEAL, { round: 6, shadow: 3 }); });
icon('seat', (p) => { p.clay(box(0, -8, 44, 44, 12), BRICK, { round: 10, shadow: 3 }); p.clay(box(0, 18, 54, 18, 7), '#a83822', { round: 7, shadow: 3 }); });
add('finger', 84, 100, (p) => { p.clay(join([line([[-4, -38], [-2, 10]], 10), oval(8, 24, 28, 24), line([[-26, 6], [-10, 30]], 9)], 10), CREAM, { round: 12, shadow: 6 }); }, 1.5);
/** How the six tell it, as three little pillars before and after. */
const RULE: [string, number[], number[]][] = [['carter', [1, 2, 0], [1, 3, 0]], ['pedlar', [2, 1, 2], [0, 1, 2]], ['story', [1, 2, 3], [2, 3, 1]], ['granny', [3, 0, 1], [2, 1, 1]], ['kid', [1, 2, 0], [1, -2, 0]], ['mute', [2, 3, -2], [1, 2, -1]]];
for (const [n, a, b] of RULE) add('rule-' + n, 126, 72, (p) => {
  [a, b].forEach((list, q) => { const x0 = q ? 40 : -40; p.clay(box(x0, 12, 48, 4, 2), PLUM, { round: 2 }); list.forEach((v, i) => { const x = x0 + (i - 1) * 15; for (let j = 0; j < Math.abs(v); j++) p.clay(box(x, 12 + (v > 0 ? -7 - j * 10 : 7 + j * 10), 13, 9, 4), v > 0 ? TONES[i] : mix(TONES[i], PLUM, 0.5), { round: 4 }); }); });
  p.clay(poly([[-7, -8], [7, 0], [-7, 8]], 2), PLUM, { round: 3 });
}, 2);

// ───────── Behind the doors: one thing for each ─────────

const wood = '#a8653c';
const THINGS: Draw[] = [
  (p) => { for (const x of [-40, 0, 40]) p.clay(line([[x, 0], [x, 40]], 6), '#7a4530', { round: 5 }); p.clay(line(curve([[-58, 6], [-30, -20], [0, -28], [30, -20], [58, 6]], 5, false), 9), wood, { round: 7, shadow: 4 }); p.clay(line([[-56, 14], [56, 14]], 8), '#c98a55', { round: 7, shadow: 4 }); },
  (p) => { for (const [x, y, c] of [[-34, 6, BRICK], [0, -4, WHEAT], [34, 6, TEAL]] as [number, number, string][]) { p.clay(oval(x, y + 24, 16, 22), c, { round: 12, shadow: 4 }); p.clay(circle(x, y - 8, 15), SKINS[2], { round: 12, shadow: 3 }); p.clay(circle(x - 5, y - 8, 2.4), INK, { round: 2 }); p.clay(circle(x + 5, y - 8, 2.4), INK, { round: 2 }); } },
  (p) => { p.clay(line(curve([[-56, 16], [-30, -14], [0, 12], [30, -14], [56, 14]], 6, false), 9), '#d8a868', { round: 7, shadow: 4 }); p.clay(box(0, 6, 16, 28, 5), BRICK, { round: 6, shadow: 3 }); },
  (p) => { p.clay(join([oval(-6, 0, 40, 18), poly([[28, 0], [56, -20], [56, 20]], 4)], 8), '#8fb8c4', { round: 13, shadow: 4 }); p.clay(circle(-30, -4, 4), INK, { round: 3 }); p.clay(heart(4, 2, 0.6), BRICK, { round: 6 }); },
  (p) => { p.clay(poly(curve([[-56, 0], [-40, 30], [40, 30], [56, 0], [0, 6]], 5)), BRICK, { round: 11, shadow: 4 }); p.clay(line([[0, 4], [0, -46]], 4), wood, { round: 3 }); p.clay(poly([[6, -44], [6, -4], [42, -6]], 3), CREAM, { round: 6 }); },
  (p) => { p.clay(box(0, 18, 108, 34, 10), '#7d8fc4', { round: 9, shadow: 4 }); p.clay(box(-34, -4, 36, 22, 9), CREAM, { round: 8 }); p.clay(oval(-20, -8, 26, 12), '#c88a5a', { round: 9, shadow: 3 }); p.clay(circle(-34, -11, 3), INK, { round: 2 }); },
  (p) => { p.clay(box(0, 20, 78, 38, 8), '#9a8f98', { round: 9, shadow: 4, auto: 40 }); p.clay(oval(0, 2, 40, 11), '#2f4a6a', { round: 6 }); for (const x of [-34, 34]) p.clay(line([[x, 0], [x, -36]], 5), wood, { round: 4 }); p.clay(poly([[-50, -32], [0, -58], [50, -32]], 4), BRICK, { round: 8, shadow: 3 }); },
  (p) => { p.clay(oval(0, 10, 44, 32), '#8a5a44', { round: 20, shadow: 4 }); p.clay(oval(0, 24, 26, 16), '#e0b090', { round: 10 }); for (const a of [-1, 1]) { p.clay(line(curve([[a * 28, -14], [a * 50, -24], [a * 46, -46]], 5, false), 8, 3), CREAM, { round: 6 }); p.clay(circle(a * 16, 2, 4), INK, { round: 3 }); p.clay(circle(a * 9, 24, 3.6), '#8a4a3c', { round: 2 }); } },
  (p) => { p.clay(poly([[-36, -18], [36, -18], [26, 40], [-26, 40]], 5), wood, { round: 10, shadow: 4 }); p.clay(box(0, 0, 68, 7, 3), '#8d96a3', { round: 3 }); p.clay({ d: (x, y) => Math.max(Math.abs(Math.hypot(x, y + 18) - 34) - 4, y + 18), box: [-40, -58, 40, -16] }, '#8d96a3', { round: 4 }); p.fill(line([[4, -18], [-6, 4], [6, 20], [-2, 40]], 2.4), INK); },
  (p) => { p.clay(line([[-44, -30], [-44, 42]], 6), wood, { round: 5 }); p.clay(line([[-44, -8], [54, -26]], 8), BRICK, { round: 6, shadow: 4 }); for (let i = 0; i < 3; i++) p.clay(line([[-20 + i * 28, -12 - i * 5], [-12 + i * 28, -14 - i * 5]], 8), CREAM, { round: 5 }); p.clay(circle(28, 26, 15), WHEAT, { round: 9, shadow: 3 }); },
  (p) => { p.clay(poly([[-58, 40], [58, 40], [58, -34]], 4), '#6d8a4a', { round: 9, shadow: 4, auto: 50 }); p.clay(line([[-14, -2], [-4, 20]], 4), wood, { round: 3 }); p.clay(circle(-18, -22, 13), '#e8e0dc', { round: 9, shadow: 3 }); },
  (p) => { p.clay(move(poly([[-22, 42], [22, 42], [16, -30], [-16, -30]], 3), 0, 0, 9), '#d8b890', { round: 9, shadow: 4, auto: 40 }); p.clay(move(poly([[-26, -30], [26, -30], [0, -58]], 3), 0, 0, 9), BRICK, { round: 8 }); p.clay(move(box(0, 6, 12, 18, 6), 0, 0, 9), PLUM, { round: 4 }); },
  (p) => { p.clay(oval(-6, 14, 38, 24), '#fff6ea', { round: 15, shadow: 4 }); p.clay(line(curve([[22, 6], [34, -18], [26, -38]], 5, false), 10, 8), '#fff6ea', { round: 8, shadow: 3 }); p.clay(circle(28, -44, 12), '#fff6ea', { round: 9 }); p.clay(poly([[38, -48], [58, -42], [38, -36]], 2), '#ee8a2c', { round: 4 }); p.clay(circle(31, -46, 2.6), INK, { round: 2 }); },
  (p) => { p.clay(box(0, 8, 84, 60, 12), PLUM, { round: 10, shadow: 4 }); p.clay(box(0, -26, 30, 12, 5), '#5a3a60', { round: 5 }); p.clay(join([box(0, 8, 40, 13, 4), box(0, 8, 13, 40, 4)]), CREAM, { round: 5 }); },
  (p) => { p.clay(line([[-52, -20], [-52, 40]], 5), wood, { round: 4 }); p.clay(line([[52, -20], [52, 40]], 5), wood, { round: 4 }); p.clay(line(curve([[-52, -14], [-24, 16], [24, 16], [52, -14]], 6, false), 12), '#9a86b8', { round: 9, shadow: 4 }); },
  (p) => { p.clay(move(box(0, 10, 66, 56, 4), 0, 0, -12), '#d8a07a', { round: 8, shadow: 4, auto: 40 }); p.clay(move(poly([[-44, -18], [44, -18], [0, -52]], 3), 0, 0, -12), '#7a4a86', { round: 8 }); p.fill(line([[14, -14], [4, 6], [16, 18], [8, 38]], 2.6), INK); },
  (p) => { p.clay(oval(0, 10, 52, 24), '#fff4e4', { round: 9, shadow: 4 }); p.clay(oval(0, 8, 34, 14), '#e8d8c0', { round: 5 }); p.clay(oval(2, 4, 20, 10), '#c86a3a', { round: 7, shadow: 2 }); p.clay(line([[-60, -20], [-60, 34]], 4), '#8d96a3', { round: 3 }); p.clay(line([[60, -20], [60, 34]], 4), '#8d96a3', { round: 3 }); },
  (p) => { p.clay(box(0, 8, 70, 14, 5), wood, { round: 6, shadow: 4 }); p.clay(box(-30, -20, 12, 62, 5), wood, { round: 6 }); for (const x of [-28, 28]) p.clay(line([[x, 14], [x, 44]], 5), '#7a4530', { round: 4 }); p.clay(box(-2, -4, 50, 14, 6), BRICK, { round: 6 }); },
  (p) => { p.clay(oval(0, -6, 48, 32), '#fdf4e3', { round: 14, shadow: 4 }); p.clay(circle(-28, 34, 8), '#fdf4e3', { round: 6 }); p.clay(line([[-18, -6], [18, -6]], 4), PLUM, { round: 3 }); },
  (p) => { p.clay(oval(-6, 0, 38, 38), '#f6d27a', { round: 16, shadow: 4 }); p.clay(oval(16, -10, 34, 34), '#4b3a66', { round: 3 }); for (const [x, y] of [[26, -26], [44, 4], [24, 22]]) p.clay(circle(x, y, 5), CREAM, { round: 4 }); },
  (p) => { for (const a of [-1, 1]) p.clay({ d: (x, y) => Math.abs(Math.hypot(x - a * 26, y - 8) - 19) - 6, box: [a * 26 - 26, -18, a * 26 + 26, 34] }, '#8d96a3', { round: 5, shadow: 3 }); p.clay(line([[-8, -4], [0, -12], [8, -4]], 4), '#8d96a3', { round: 3 }); },
  (p) => { p.clay(line([[0, -40], [0, 38]], 5), wood, { round: 4 }); p.clay(line([[-46, -26], [46, -34]], 5), wood, { round: 4, shadow: 3 }); p.clay(oval(-42, 8, 24, 8), WHEAT, { round: 5, shadow: 3 }); p.clay(oval(42, 0, 24, 8), WHEAT, { round: 5, shadow: 3 }); for (const [x, y] of [[-42, -24], [42, -32]]) for (const a of [-16, 16]) p.fill(line([[x, y], [x + a, y + 30]], 1.4), PLUM); p.clay(box(0, 40, 50, 10, 4), wood, { round: 4 }); },
  (p) => { p.clay(box(0, 20, 92, 34, 9), '#fff4e4', { round: 9, shadow: 4 }); p.clay(box(0, 2, 92, 14, 7), ROSE, { round: 6 }); for (const x of [-28, 0, 28]) { p.clay(line([[x, -6], [x, -26]], 4), TEAL, { round: 3 }); p.clay(oval(x, -34, 5, 8), WHEAT, { round: 4 }); } },
  (p) => { p.clay(line([[-62, 26], [62, 26]], 5), wood, { round: 4, shadow: 3 }); p.clay(box(0, 2, 62, 56, 8), BRICK, { round: 9, shadow: 4 }); p.clay(box(0, 2, 40, 36, 5), '#fbe0a0', { round: 5 }); p.clay(poly([[-40, -26], [40, -26], [0, -48]], 3), WHEAT, { round: 7 }); },
  (p) => { for (const a of [-1, 1]) p.clay(poly(curve([[a * 60, -40], [a * 10, -40], [a * 24, 0], [a * 46, 44], [a * 60, 44]], 5)), BRICK, { round: 9, shadow: 4 }); p.clay(poly([[0, -26], [7, -8], [25, -7], [11, 5], [16, 23], [0, 13], [-16, 23], [-11, 5], [-25, -7], [-7, -8]], 1), WHEAT, { round: 7, shadow: 3 }); },
  (p) => { p.clay(move(box(0, 0, 60, 76, 4), 0, 0, -7), CREAM, { round: 6, shadow: 4 }); for (const y of [-20, -4, 12]) p.fill(line([[-18, y + 2], [20, y - 3]], 2.4), PLUM); p.clay(line([[44, -36], [8, 26]], 6), TEAL, { round: 5, shadow: 3 }); },
  (p) => { p.clay(oval(0, 14, 50, 22), '#9a8f98', { round: 9, shadow: 4 }); p.clay(oval(0, 10, 38, 14), '#24406a', { round: 4 }); p.clay(circle(4, 8, 12), '#f8dc86', { round: 8 }); p.clay(line(curve([[4, 0], [8, -24], [30, -40]], 5, false), 3), PLUM, { round: 2 }); },
];
THINGS.forEach((d, i) => add('thing' + i, 140, 120, d, 1.6));

// ───────── Doors ─────────

const DOORS = [['#cb4a30', '#8a2a1c'], ['#e0a02c', '#8f5a14'], ['#1d9788', '#0f5750']];
DOORS.forEach(([c, d], i) => {
  const frame = i === 1 ? join([box(0, 30, 176, 220, 10), circle(0, -80, 88)]) : i === 2 ? poly([[-88, 140], [-88, -90], [0, -136], [88, -90], [88, 140]], 4) : box(0, 0, 176, 280, 16);
  const hole = i === 1 ? join([box(0, 36, 140, 208, 4), circle(0, -74, 70)]) : i === 2 ? poly([[-68, 140], [-68, -78], [0, -112], [68, -78], [68, 140]], 3) : box(0, 14, 140, 252, 8);
  const base = (p: Pic): void => { p.clay(frame, '#e8cfa8', { round: 14, shadow: 8, auto: 80 }); };
  add('shut' + i, 200, 296, (p) => { base(p); p.clay(hole, c, { round: 12, auto: 80 }); p.shadow(line([[0, -70], [0, 134]], 1.4), 0, 0, 2, 0.6); for (const y of [-30, 60]) p.clay(line([[-50, y], [50, y]], 7), d, { round: 5, shadow: 2 }); p.clay(circle(46, 20, 9), WHEAT, { round: 7, shadow: 3 }); });
  add('open' + i, 200, 296, (p) => { base(p); p.fill(hole, (x, y) => { const g = Math.max(0, 1 - Math.hypot(x / 90, (y - 30) / 150)); return [255, 190 + g * 50, 92 + g * 110]; }); p.shadow(hole, 0, 14, 12, 0.28, '#7a2c1a', hole); p.clay(both(poly([[-70, 146], [-70, -150], [-38, -120], [-38, 124]], 3), grow(frame, -4)), c, { round: 7, shadow: 5 }); p.clay(circle(-46, 20, 7), WHEAT, { round: 5 }); });
});
add('banner', 660, 130, (p) => { p.clay(poly(curve([[-320, -44], [-100, -30], [100, -30], [320, -44], [316, 40], [100, 52], [-100, 52], [-316, 40]], 6)), CREAM, { round: 9, shadow: 9, auto: 130 }); for (const a of [-1, 1]) { p.clay(circle(a * 312, -42, 13), BRICK, { round: 9, shadow: 3 }); p.clay(circle(a * 306, 34, 9), TEAL, { round: 6 }); } }, 1);
/** The talk on its way, kneaded further out of shape each time. */
for (let i = 0; i < 6; i++) add('talk' + i, 600, 330, (p) => {
  const r = rnd(i + 3), n = 12, f = i * 0.055, pts: [number, number][] = [];
  for (let q = 0; q < n; q++) { const a = (q / n) * Math.PI * 2, k = 1 + (r() - 0.5) * 2 * f + (i > 2 ? Math.sin(a * 3 + i) * 0.045 * (i - 2) : 0); pts.push([Math.cos(a) * 252 * k, Math.sin(a) * 112 * k - 14]); }
  p.clay(join([poly(curve(pts, 5), 8), poly([[-150, 70], [-90, 80], [-150, 152]], 8)], 30), ['#fdf4e3', '#fbeccb', '#f8dfb4', '#f5cf9c', '#f3bf8c', '#f2b083'][i], { round: 26, shadow: 10, auto: 90, press: 0.6 + i * 0.35 });
}, 1);

// ───────── Towns ─────────

/** Sky, light at the horizon, far hills, ground, dark ground below, walls, roofs. */
const LAND: { sky: string; glow: string; hill: string; floor: string; deep: string; walls: string[]; roofs: string[] }[] = [
  { sky: '#f0a58f', glow: '#fbd9b0', hill: '#d9805f', floor: '#c4693f', deep: '#8a3f34', walls: ['#fbe6c4', '#f2c078', '#efd0b0'], roofs: [TEAL, BRICK, '#8a4f7a'] },
  { sky: '#6fb8b0', glow: '#d8ecc8', hill: '#3f8f86', floor: '#4f7f6c', deep: '#27524e', walls: ['#f7dcc0', '#f0b89a', '#fbeed8'], roofs: [BRICK, '#c9722e', PLUM] },
  { sky: '#f4c65e', glow: '#fdecc0', hill: '#e09a48', floor: '#e0b070', deep: '#a8663c', walls: ['#9fd0c4', '#fbeed8', '#f2a78f'], roofs: ['#2f6f8a', BRICK, '#2f6f8a'] },
  { sky: '#b79acb', glow: '#f6d6d0', hill: '#8a6aa0', floor: '#8f6a86', deep: '#573a5e', walls: ['#fbeed8', '#e8c0b0', '#d8c8e0'], roofs: ['#5a3a70', WHEAT, '#5a3a70'] },
  { sky: '#ee8a5c', glow: '#fbd08a', hill: '#c95a3c', floor: '#a8553f', deep: '#6e2f30', walls: ['#fbe0b4', '#f4c48c', '#fbeed8'], roofs: [PLUM, TEAL, '#a83822'] },
  { sky: '#a6d2c4', glow: '#f6f0cc', hill: '#6fae8c', floor: '#7fa062', deep: '#3f6446', walls: ['#fff4e4', '#f6d79a', '#f2b8a4'], roofs: ['#d9734a', '#d9734a', '#8a4f36'] },
  { sky: '#c5707c', glow: '#f4b890', hill: '#8a4658', floor: '#7d5a5c', deep: '#4a2f3e', walls: ['#b8a4a8', '#a08e98', '#c8b4b0'], roofs: ['#5a4456', '#5a4456', BRICK] },
  { sky: '#473a72', glow: '#8a78b4', hill: '#352a58', floor: '#4a4072', deep: '#282044', walls: ['#7d74a8', '#9088b8', '#6c639a'], roofs: ['#2c2350', '#3a2f62', '#2c2350'] },
  { sky: '#f8c04c', glow: '#fde6a8', hill: '#e88a3c', floor: '#c86a3a', deep: '#8a3a30', walls: ['#fbeed8', '#f2a78f', '#9fd0c4'], roofs: [BRICK, TEAL, '#8a4f7a'] },
  { sky: '#7a2f52', glow: '#e8784c', hill: '#54203f', floor: '#5a2a44', deep: '#33182e', walls: ['#c86a5a', '#a8485a', '#d88a5a'], roofs: ['#3b1c38', '#3b1c38', '#3b1c38'] },
];
const G = -FLOOR;
function sky(p: Pic, l: (typeof LAND)[0], w: number, h: number, ground: number): void {
  // Thumbed bands of clay, lighter towards the ground.
  const n = 6, step = (ground + h / 2) / n; for (let i = 0; i < n; i++) { const y0 = -h / 2 + step * i - 40; p.clay(below(y0, w, h / 2), mix(l.sky, l.glow, i / (n - 1)), { round: 14, auto: 150, wave: [16, 0.011 + i * 0.002, i * 2.1], only: y0 + step + 36 }); }
}
function hills(p: Pic, l: (typeof LAND)[0], w: number, ground: number, seed: number): void { const r = rnd(seed); for (let q = 0; q < 2; q++) { const pts: [number, number][] = []; for (let i = 0; i <= 6; i++) pts.push([-w / 2 - 40 + (i * (w + 80)) / 6, ground - 60 + q * 34 - r() * (150 - q * 60)]); p.clay(below(0, w, ground + 60, curve(pts, 9, false)), mix(l.hill, l.glow, 0.34 - q * 0.3), { round: 24, shadow: 9, auto: 120, only: ground + 60 }); } }
function house(p: Pic, x: number, y: number, w: number, h: number, wall: string, roof: string, kind: number, light = '#fbd98a'): void {
  p.clay(box(x, y - h / 2, w, h, 10), wall, { round: 15, shadow: 8, auto: 90 });
  if (kind === 0) p.clay(poly([[x - w / 2 - 14, y - h + 8], [x + w / 2 + 14, y - h + 8], [x + w * 0.1, y - h - w * 0.52]], 9), roof, { round: 13, shadow: 6, auto: 70 });
  else if (kind === 1) p.clay(both(oval(x, y - h + 10, w / 2 + 14, w * 0.46), box(x, y - h - w * 0.23 + 10, w + 40, w * 0.5)), roof, { round: 13, shadow: 6, auto: 70 });
  else if (kind === 2) { p.clay(box(x, y - h - 4, w + 26, 26, 11), roof, { round: 10, shadow: 6 }); for (let i = -1; i <= 1; i++) p.clay(box(x + i * w * 0.36, y - h - 26, w * 0.2, 24, 5), wall, { round: 7 }); }
  else p.clay(poly([[x - w / 2 - 12, y - h + 8], [x - w * 0.24, y - h - 44], [x + w * 0.24, y - h - 44], [x + w / 2 + 12, y - h + 8]], 8), roof, { round: 13, shadow: 6, auto: 70 });
  const rows = Math.max(1, Math.floor(h / 92)); for (let q = 0; q < rows; q++) for (const a of w > 120 ? [-1, 1] : [0]) { const wx = x + a * w * 0.23, wy = y - h + 48 + q * 78; if (wy > y - 34) continue; p.clay(box(wx, wy, 38, 46, 8), mix(wall, PLUM, 0.35), { round: 5 }); p.clay(box(wx, wy, 27, 35, 5), light, { round: 5 }); p.fill(line([[wx, wy - 17], [wx, wy + 17]], 1.8), mix(wall, PLUM, 0.35)); }
}
const tree = (p: Pic, x: number, y: number, k: number, c: string): void => { p.clay(line([[x, y], [x, y - 70 * k]], 9 * k), '#7a4530', { round: 7 }); p.clay(join([circle(x, y - 104 * k, 40 * k), circle(x - 28 * k, y - 80 * k, 28 * k), circle(x + 28 * k, y - 82 * k, 30 * k)], 14), c, { round: 22, shadow: 7, auto: 60 }); };
/** What makes each town itself. */
const DECOR: ((p: Pic, l: (typeof LAND)[0]) => void)[] = [
  (p) => { house(p, 6, G, 118, 330, '#fbe6c4', BRICK, 0); p.clay(circle(6, G - 262, 44), PLUM, { round: 9, shadow: 5 }); p.clay(circle(6, G - 262, 36), CREAM, { round: 6 }); p.clay(line([[6, G - 262], [6, G - 286]], 4), INK, { round: 3 }); p.clay(line([[6, G - 262], [24, G - 254]], 4), INK, { round: 3 }); },
  (p) => { p.clay(cut(cut(box(0, G - 30, 800, 84, 8), circle(-170, G + 34, 88)), circle(170, G + 34, 88)), '#a88a80', { round: 13, shadow: 8, auto: 80 }); for (const x of [-330, 0, 330]) { p.clay(line([[x, G - 70], [x, G - 160]], 8), '#7a4530', { round: 6 }); p.clay(circle(x, G - 172, 19), WHEAT, { round: 12, shadow: 4 }); } },
  (p) => { for (const x of [-300, -20, 260]) p.clay(line([[x, G], [x, G - 200]], 9), '#7a4530', { round: 7, shadow: 5 }); p.fill(line(curve([[-300, G - 190], [-160, G - 160], [-20, G - 190], [120, G - 160], [260, G - 190]], 8, false), 2.6), PLUM); for (let i = 0; i < 9; i++) { const x = -270 + i * 64, y = G - 148 + Math.abs(((i * 64) % 280) - 140) * -0.12; p.clay(join([oval(x, y + 26, 12, 28), poly([[x - 14, y + 66], [x + 14, y + 66], [x, y + 44]], 2)], 6), ['#8fb8c4', '#e8c8a8', '#c98a6a'][i % 3], { round: 9, shadow: 5 }); } },
  (p) => { for (const [x, c] of [[-220, BRICK], [0, WHEAT], [220, TEAL]] as [number, string][]) { p.clay(box(x, G - 28, 116, 62, 12), '#a89aa8', { round: 13, shadow: 7, auto: 44 }); p.clay(oval(x, G - 58, 60, 15), '#2f3f66', { round: 7 }); for (const a of [-50, 50]) p.clay(line([[x + a, G - 58], [x + a, G - 142]], 7), '#7a4530', { round: 6 }); p.clay(poly([[x - 78, G - 136], [x + 78, G - 136], [x, G - 190]], 7), c, { round: 12, shadow: 6 }); } },
  (p, l) => { p.clay(poly([[-420, G + 60], [420, G + 60], [420, G - 250], [-420, G - 10]], 10), l.floor, { round: 20, shadow: 9, auto: 110 }); house(p, 220, G - 176, 130, 120, l.walls[0], l.roofs[0], 0); house(p, 40, G - 110, 110, 110, l.walls[1], l.roofs[1], 1); house(p, -210, G - 60, 100, 100, l.walls[2], l.roofs[2], 3); },
  (p) => { p.clay(oval(110, G - 2, 190, 26), '#4f9ab0', { round: 10, auto: 70 }); for (const [x, y, k] of [[60, G - 14, 1], [170, G - 6, 0.8], [-150, G - 4, 1.05], [-230, G + 2, 0.85]]) { p.clay(oval(x, y - 16 * k, 38 * k, 24 * k), '#fff6ea', { round: 14, shadow: 6 }); p.clay(line(curve([[x + 26 * k, y - 24 * k], [x + 40 * k, y - 52 * k], [x + 32 * k, y - 74 * k]], 5, false), 9 * k, 7 * k), '#fff6ea', { round: 7 }); p.clay(circle(x + 34 * k, y - 78 * k, 12 * k), '#fff6ea', { round: 8 }); p.clay(poly([[x + 44 * k, y - 82 * k], [x + 62 * k, y - 76 * k], [x + 44 * k, y - 70 * k]], 2), '#ee8a2c', { round: 4 }); p.clay(circle(x + 37 * k, y - 80 * k, 2.6 * k), INK, { round: 2 }); } },
  (p) => { p.clay(join([box(-60, G - 80, 460, 160, 6), ...[-250, -170, -90, -10, 70, 150].map((x) => box(x, G - 172, 46, 46, 5))]), '#8f7d88', { round: 13, shadow: 9, auto: 70 }); p.clay(line([[60, G - 214], [210, G - 262]], 26, 20), '#4a3f50', { round: 17, shadow: 7 }); p.clay(circle(58, G - 206, 36), '#5a4a5c', { round: 18, shadow: 6 }); p.clay(circle(212, G - 263, 13), '#2a1f2e', { round: 6 }); },
  (p) => { p.clay(circle(190, -330, 58), '#f6e2a4', { round: 30, auto: 60 }); for (const [x, y] of [[-250, -400], [-120, -300], [40, -430], [300, -210], [-310, -230]]) p.clay(circle(x, y, 7), '#f6e2a4', { round: 5 }); tree(p, -270, G, 1.2, '#4f6a8a'); tree(p, 270, G, 1, '#5a6f96'); },
  (p) => { for (const [x, c] of [[-230, BRICK], [0, TEAL], [230, '#8a4f7a']] as [number, string][]) { for (const a of [-86, 86]) p.clay(line([[x + a, G], [x + a, G - 150]], 7), '#7a4530', { round: 6 }); p.clay(box(x, G - 34, 180, 66, 8), '#b8784a', { round: 11, shadow: 7, auto: 60 }); for (let i = 0; i < 5; i++) p.clay(both(box(x - 84 + i * 42, G - 156, 42, 66, 4), box(x, G - 156, 212, 66, 4)), i % 2 ? CREAM : c, { round: 8, shadow: 4 }); for (let i = 0; i < 6; i++) p.clay(circle(x - 66 + i * 26, G - 76, 14), [WHEAT, BRICK, '#6d9a4a'][i % 3], { round: 10, shadow: 3 }); } },
  (p) => { p.clay(join([box(0, G - 130, 560, 280, 8), poly([[-320, G - 260], [320, G - 260], [0, G - 400]], 8)]), '#a83a42', { round: 18, shadow: 12, auto: 110 }); p.clay(box(0, G - 110, 420, 220, 10), '#2a1228', { round: 9 }); for (const a of [-1, 1]) p.clay(poly(curve([[a * 216, G - 224], [a * 40, G - 224], [a * 96, G - 130], [a * 150, G - 4], [a * 216, G - 4]], 6)), BRICK, { round: 15, shadow: 8, auto: 60 }); p.clay(circle(0, G - 300, 34), WHEAT, { round: 16, shadow: 5 }); for (let i = 0; i < 9; i++) p.clay(circle(-240 + i * 60, G - 252, 9), '#fbe08a', { round: 6, shine: 1 }); },
];
LAND.forEach((l, i) => {
  add('town' + i, W, H, (p) => {
    sky(p, l, W, H, G); hills(p, l, W, G, i + 2);
    const r = rnd(i + 11), far = i !== 4 && i !== 9 && i !== 6; if (far) for (const [x, w, h] of [[-300, 130, 190], [-170, 100, 150], [170, 110, 170], [300, 140, 210]]) house(p, x + r() * 20, G + 4, w, h * (0.85 + r() * 0.3), l.walls[Math.floor(r() * 3)], l.roofs[Math.floor(r() * 3)], Math.floor(r() * 4), i === 7 ? '#c8b27a' : '#fbd98a');
    DECOR[i](p, l);
    p.clay(below(G - 6, p.w, p.h / 2), l.floor, { round: 20, shadow: 8, auto: 130, wave: [5, 0.02, i] });
    p.clay(below(G + 36, p.w, p.h / 2), l.deep, { round: 22, shadow: 7, auto: 150, wave: [8, 0.013, i + 1] });
  }, 1);
  add('room' + i, W, H, (p) => {
    const wall = mix(l.walls[i % 3], l.sky, 0.45); p.clay(box(0, 0, 900, 1400), wall, { auto: 150 });
    for (let q = -4; q <= 4; q++) p.clay(box(q * 90 + 45, -120, 40, 1000, 4), mix(wall, l.glow, 0.35), { round: 8, auto: 120 });
    p.clay(box(-200, -190, 190, 230, 14), mix(wall, PLUM, 0.5), { round: 10, shadow: 6 }); p.clay(box(-200, -190, 156, 196, 9), l.sky, { round: 8, auto: 80 }); p.clay(box(-200, -190, 12, 196, 4), mix(wall, PLUM, 0.5), { round: 5 });
    p.clay(box(190, -240, 200, 18, 6), '#7a4530', { round: 7, shadow: 6 }); for (let q = 0; q < 4; q++) p.clay(join([box(120 + q * 46, -272, 30, 40 + (q % 2) * 16, 8)]), [BRICK, WHEAT, TEAL, ROSE][(q + i) % 4], { round: 9, shadow: 4 });
    p.clay(below(170, p.w, p.h / 2), l.deep, { round: 16, shadow: 9, auto: 130 }); p.clay(oval(0, 240, 320, 52), l.roofs[0], { round: 12, shadow: 4, auto: 80 }); p.clay(oval(0, 240, 250, 36), l.roofs[1], { round: 9, auto: 80 });
  }, 1);
});
/** The road between two towns, painted in the colours of the one ahead. */
LAND.forEach((l, i) => add('way' + i, W, H, (p) => { sky(p, l, W, H, G + 40); hills(p, l, W, G + 20, i + 40); p.clay(below(G, p.w, p.h / 2), l.floor, { round: 22, shadow: 9, auto: 130, wave: [9, 0.012, i] }); p.clay(poly([[-420, G + 74], [420, G + 74], [420, G + 190], [-420, G + 190]]), mix(l.glow, l.floor, 0.35), { round: 16, auto: 110, wave: [6, 0.014, i + 2] }); p.clay(below(G + 196, p.w, p.h / 2), l.deep, { round: 22, shadow: 7, auto: 150, wave: [8, 0.012, i + 1] }); }, 1));
add('roadTree', 190, 230, (p) => tree(p, 0, 108, 1.4, '#5e9468'), 1.2);
add('roadStone', 120, 90, (p) => { p.clay(join([oval(-10, 18, 40, 22), oval(22, 24, 26, 16)], 8), '#a08e98', { round: 15, shadow: 6 }); }, 1.2);

// ───────── Pages ─────────

function bubble(p: Pic, x: number, y: number, rx: number, ry: number, c = '#fdf4e3'): void { const pts: [number, number][] = []; for (let q = 0; q < 14; q++) { const a = (q / 14) * Math.PI * 2, k = 1 + Math.sin(q * 2.3) * 0.035; pts.push([x + Math.cos(a) * rx * k, y + Math.sin(a) * ry * k]); } p.clay(join([poly(curve(pts, 4), 8), poly([[x - rx * 0.1, y + ry * 0.8], [x + rx * 0.26, y + ry * 0.76], [x - rx * 0.08, y + ry * 1.42]], 10)], 36), c, { round: 34, shadow: 14, auto: 110, press: 1.3 }); }
const paste = (p: Pic, name: string, x: number, y: number, k: number): void => { const q = PICS[name], src = new Pic(q.size[0], q.size[1], p.k * k); q.draw(src); p.stamp(src, x, y); };
add('title', W, H, (p) => {
  const l = LAND[4]; sky(p, l, W, H, 330); hills(p, l, W, 330, 5);
  house(p, -280, 336, 130, 210, l.walls[0], TEAL, 0); house(p, -150, 336, 110, 150, l.walls[1], '#8a4f7a', 1); house(p, 292, 336, 130, 180, l.walls[2], BRICK, 3); house(p, 170, 336, 100, 240, '#f2c078', PLUM, 2);
  p.clay(below(320, p.w, p.h / 2), l.floor, { round: 24, shadow: 9, auto: 130, wave: [8, 0.013, 1] }); p.clay(below(430, p.w, p.h / 2), l.deep, { round: 24, shadow: 9, auto: 150, wave: [9, 0.012, 3] });
  bubble(p, 0, -270, 326, 236);
}, 1);
add('cover', 1260, 1000, (p) => {
  const l = LAND[4]; sky(p, l, 1260, 1000, 240); hills(p, l, 1260, 250, 5); house(p, -500, 270, 190, 300, l.walls[0], TEAL, 0); house(p, -310, 270, 160, 200, l.walls[1], '#8a4f7a', 1); house(p, 520, 270, 190, 260, l.walls[2], BRICK, 3); house(p, 330, 270, 150, 340, '#f2c078', PLUM, 2);
  p.clay(below(250, p.w, p.h / 2), l.floor, { round: 26, shadow: 9, auto: 140, wave: [9, 0.01, 1] }); bubble(p, 170, -230, 330, 170); p.clay(heart(270, -240, 2.2), WHEAT, { round: 22, shadow: 8 }); const k = new Pic(140, 140, 2); kettle(k, BRICK, 1.9); p.stamp(k, 90, -250); const q = new Pic(140, 140, 2); spoon(q, TEAL, 1.9); p.stamp(q, 378, -226);
  paste(p, 'hero0', -130, 120, 1.5); paste(p, 'carter', 330, 230, 1); paste(p, 'kid', 530, 290, 0.86); paste(p, 'granny', -470, 270, 0.95);
}, 1);
/** The road as a whole: a rolled-out snake of clay with ten lumps on it. */
export const STOPS: [number, number][] = [[-210, -430], [60, -440], [240, -340], [90, -230], [-150, -210], [-250, -90], [-50, -10], [190, 40], [150, 190], [-120, 260]];
add('roads', W, H, (p) => {
  p.clay(box(0, 0, 900, 1400), '#5f9a7c', { auto: 150 }); for (const [x, y, a, b, c] of [[-260, 420, 260, 160, '#6fae8c'], [300, -520, 260, 140, '#6fae8c'], [330, 260, 200, 180, '#4f9ab0'], [-330, -300, 130, 100, '#6fae8c']] as [number, number, number, number, string][]) p.clay(oval(x, y, a, b), c, { round: 20, auto: 120 });
  const pts = STOPS.map(([x, y]) => [x, -y] as [number, number]); p.clay(line(curve(pts, 9, false), 27), '#e8bf86', { round: 14, shadow: 8, auto: 70 });
  pts.forEach(([x, y], i) => { const l = LAND[i]; house(p, x - 22, y - 18, 58, 62, l.walls[0], l.roofs[0], i % 4); house(p, x + 26, y - 12, 48, 46, l.walls[1], l.roofs[1], (i + 1) % 4); });
}, 1);
add('stall', W, H, (p) => {
  p.clay(box(0, 0, 900, 1400), '#2f7f78', { auto: 150 }); for (let i = 0; i < 9; i++) p.clay(both(box(-360 + i * 90, -560, 90, 190, 26), box(0, -560, 900, 190)), i % 2 ? CREAM : BRICK, { round: 16, shadow: 9, auto: 80 });
  p.clay(box(0, 610, 900, 160, 10), '#8a4f36', { round: 14, shadow: 9, auto: 110 });
}, 1);
add('pages', W, H, (p) => { p.clay(box(0, 0, 900, 1400), '#5a3058', { auto: 150 }); p.clay(box(0, 20, 704, 1040, 16), '#a83a2c', { round: 12, shadow: 12, auto: 120 }); for (const a of [-1, 1]) p.clay(box(a * 169, 16, 334, 1008, 10), '#fbf0da', { round: 14, shadow: 5, auto: 140, press: 0.4 }); for (let i = -4; i <= 4; i++) p.clay(line([[-13, i * 110 + 16], [13, i * 110 + 16]], 6), '#8d96a3', { round: 5, shadow: 3 }); }, 1);
add('stage', W, H, (p) => {
  const l = LAND[9]; p.clay(box(0, 0, 900, 1400), '#2a1228', { auto: 150 }); p.clay(box(0, -110, 660, 640, 10), '#6a4a86', { round: 12, auto: 130 }); p.clay(circle(170, -300, 60), '#f6e2a4', { round: 26, shadow: 5, auto: 60 }); hills(p, { ...l, hill: '#3f5f7a', glow: '#8a78b4' }, 640, 180, 9);
  p.clay(box(0, 262, 760, 150, 8), '#a8653c', { round: 14, shadow: 9, auto: 90 }); for (let i = -4; i <= 4; i++) p.fill(line([[i * 82, 192], [i * 96, 336]], 1.6), '#6a3a24');
  for (const a of [-1, 1]) for (let q = 0; q < 3; q++) p.clay(poly(curve([[a * 400, -480], [a * (250 + q * 34), -480], [a * (262 + q * 34), -100], [a * (230 + q * 44), 260], [a * 400, 280]], 6)), mix(BRICK, PLUM, q * 0.12), { round: 20, shadow: 9, auto: 90 });
  p.clay(poly(curve([[-420, -640], [420, -640], [420, -420], [260, -350], [130, -410], [0, -350], [-130, -410], [-260, -350], [-420, -420]], 6)), BRICK, { round: 24, shadow: 12, auto: 100 }); for (let i = -3; i <= 3; i++) p.clay(circle(i * 100, 336, 16), '#fbe08a', { round: 10, shine: 1, shadow: 5 });
}, 1);
add('crowd', W, 300, (p) => { for (let i = 0; i < 8; i++) { const x = -330 + i * 95 + (i % 2) * 14, y = 40 + (i % 3) * 22; p.clay(oval(x, y + 90, 62, 74), mix(['#7a4a86', '#3a6f8a', BRICK, '#5c8f7a'][i % 4], '#1c0c1e', 0.55), { round: 24, shadow: 6 }); p.clay(circle(x, y, 38), mix(['#5a3020', '#d8d0cc', '#2f2030'][i % 3], '#1c0c1e', 0.45), { round: 22, shadow: 6 }); } hatOn(p, 'top', 60, -2, WHEAT); }, 1);
add('ropes', 220, 760, (p) => { for (const x of [-60, -20, 40]) p.clay(line(curve([[x, -400], [x + 8, 0], [x - 4, 400]], 6, false), 6), '#d8b078', { round: 5, shadow: 5 }); p.clay(circle(-60, 90, 30), '#8a4f36', { round: 10, shadow: 4 }); p.clay(box(20, 170, 90, 60, 8), '#7a4530', { round: 10, shadow: 6, auto: 40 }); }, 1);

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
