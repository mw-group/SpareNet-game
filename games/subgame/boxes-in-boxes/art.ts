// Every picture of the game, by name. A finished picture named in FILES is used as it is; every other one is painted here by the program.
// To put a finished picture in: save it as assets/<name>.png and add `<name>: '<name>.png'` to FILES. Nothing else changes.
// The look: thick clay and old wood, lit from the upper left. No outlines anywhere: shapes are told apart by light and shadow.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { box, Brush, dice, flow, mix, oval, path, poly, type Shape } from './brush';

export const FILES: Record<string, string> = {};

// ───────── The colours of this game ─────────
export const INK = '#3a2620';
export const PAPER = '#f8eed9';
export const CREAM = '#fff8ea';
export const WOOD = '#6b432c';
export const PLASTER = '#e6cfa9';
export const INDIGO = '#2f4668';
export const SEAL = '#d63d2a';
export const FADED = '#7d6353';
/** Red, blue, yellow, green clay: r b y g. */
export const CLAY: Record<string, string> = { r: '#c8553d', b: '#4a6fa5', y: '#e0a93a', g: '#6f9458' };

export const W = 720, H = 1280;

export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#f6e6c6', color2: '#e6cb9b', radius: 16, edge: 8, edgeColor: '#a9814f', gloss: 0, highlight: 0.7, shadow: { color: '#2a150a66', dy: 5, blur: 8 }, text: { size: 28, color: INK } },
  buttons: {
    primary: { color: '#d8644a', color2: '#bd4a33', edgeColor: '#7c2a1b', text: { color: CREAM } },
    dark: { color: '#7d5237', color2: '#67412b', edgeColor: '#3b2317', text: { color: CREAM } },
    blue: { color: '#4d6f9f', color2: '#3b5984', edgeColor: '#22375a', text: { color: CREAM } },
    off: { color: '#c9b592', color2: '#bba680', edgeColor: '#92805f', text: { color: '#7d6353' } },
  },
  panel: { color: '#fbf1dc', color2: '#f0dfbd', radius: 22, edge: 7, edgeColor: '#bf9a66', shadow: { color: '#2a150a77', dy: 8, blur: 16 } },
  panels: {
    note: { color: '#fffaf0', color2: '#f7ead0', radius: 16, shadow: { color: '#2a150a55', dy: 4, blur: 8 } },
    card: { color: '#f3e2c0', color2: '#e7d0a6', radius: 14, shadow: { color: '#2a150a66', dy: 4, blur: 7 } },
    now: { color: '#fffaf0', color2: '#f7ead0', radius: 26, shadow: { color: '#2a150a66', dy: 6, blur: 12 } },
    dim: { color: '#3d261acc', color2: '#3d261acc', radius: 18 },
    veil: { color: '#2a170fdd', color2: '#2a170fdd', radius: 0 },
    glow: { color: '#ffe9a855', color2: '#ffe9a855', radius: 40 },
  },
  dialog: { title: { color: INK }, text: { color: FADED } },
};

type Draw = (b: Brush) => void;
interface Pic { size: [number, number]; scale?: number; draw: Draw }
const PICS: Record<string, Pic> = {};

// ───────── Boxes ─────────

/** Width and height of a box by its number. */
export const boxSize = (n: number): [number, number] => [66 + 40 * (n - 1), 62 + 44 * (n - 1)];
/** How far below the middle of its box the middle of the next one lies. */
export const nestled = (outer: number, inner: number): number => 6 * (outer - inner) + 4;

const DIGITS = ['', 'M3 4 L9 0 L9 20', 'M1 6 C1 -2 13 -2 13 5 C13 10 3 13 1 20 L14 20', 'M1 3 C4 -2 13 -1 12 5 C12 9 8 10 5 10 C10 10 14 11 13 16 C12 22 3 22 0 17', 'M10 20 L10 0 L0 14 L14 14', 'M13 0 L3 0 L2 9 C8 6 14 8 13 14 C12 21 3 22 0 17'];
/** A number pressed into the clay, its middle at x, y. */
function digit(b: Brush, n: number, x: number, y: number, s = 1, tint = CREAM): void {
  b.at(x - 7 * s, y - 10 * s, () => { b.at(0.8, 1.6, () => b.line(path(DIGITS[n]), 4.6, '#2a120a', 0.45)); b.line(path(DIGITS[n]), 4.2, tint); }, 0, s);
}
/** Each colour has its mark: round, three corners, square, cross. */
function mark(b: Brush, c: string, x: number, y: number, r: number, tint = CREAM): void {
  const s: Record<string, Shape> = { r: oval(x, y, r), b: poly([x, y - r * 1.1, x + r * 1.1, y + r * 0.85, x - r * 1.1, y + r * 0.85]), y: box(x - r * 0.88, y - r * 0.88, r * 1.76, r * 1.76, 2) };
  if (c === 'g') { b.line(poly([x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8], false), r * 0.7, tint).line(poly([x + r * 0.8, y - r * 0.8, x - r * 0.8, y + r * 0.8], false), r * 0.7, tint); return; }
  b.fill(s[c], tint);
}

/** The papers one can buy: each is laid over the clay in a lighter tone. */
type Paper = (b: Brush, w: number, h: number, c: string) => void;
const grid = (w: number, h: number, dx: number, dy: number, fn: (x: number, y: number, i: number, j: number) => void): void => { for (let j = 0; j * dy < h + dy; j++) for (let i = 0; i * dx < w + dx; i++) fn(i * dx, j * dy, i, j); };
export const PAPERS: Paper[] = [
  () => undefined,
  (b, w, h, c) => grid(w, h, 15, 13, (x, y, _i, j) => b.fill(oval(x + (j % 2) * 7.5, y, 2.8), c)),
  (b, w, h, c) => { for (let x = 4; x < w; x += 12) b.line(poly([x, 0, x, h], false), 3.4, c); },
  (b, w, h, c) => grid(w, h, 26, 12, (x, y, _i, j) => { for (const r of [12, 7]) b.line(oval(x + (j % 2) * 13, y + 9, r), 1.9, c); }),
  (b, w, h, c) => grid(w, h, 18, 18, (x, y, i, j) => { if ((i + j) % 2) b.fill(box(x, y, 18, 18), c, 0.75); }),
  (b, w, h, c) => grid(w, h, 22, 20, (x, y, _i, j) => { b.at(x + (j % 2) * 11, y, () => b.fill(path('M0 -7 C6 -4 6 4 0 7 C-6 4 -6 -4 0 -7 Z'), c), j % 2 ? 40 : -40); }),
  (b, w, h, c) => grid(w, h, 20, 17, (x, y, _i, j) => { const u = x + (j % 2) * 10; for (let k = 0; k < 3; k++) b.at(u, y, () => b.line(poly([0, -5.5, 0, 5.5], false), 1.8, c), k * 60); }),
  (b, w, h, c) => grid(w, h, 16, 15, (x, y) => b.line(poly([x, y + 6, x + 8, y, x + 16, y + 6], false), 2.6, c)),
  (b, w, h, c) => grid(w, h, 30, 22, (x, y, _i, j) => { const u = x + (j % 2) * 15; b.fill(oval(u - 6, y + 1, 5, 4), c).fill(oval(u, y - 2, 6, 5), c).fill(oval(u + 6, y + 1, 5, 4), c); }),
  (b, w, h, c) => { for (let x = 6; x < w; x += 19) { b.line(poly([x, 0, x, h], false), 5, c, 0.8); for (let y = (x * 7) % 23; y < h; y += 27) b.line(poly([x - 4, y, x + 4, y], false), 2, '#2a120a', 0.3); } },
  (b, w, h, c) => grid(w, h, 24, 24, (x, y) => { b.line(poly([x, y - 12, x + 12, y, x, y + 12, x - 12, y], true), 1.7, c).line(poly([x - 12, y, x + 12, y], false), 1.7, c).line(poly([x, y - 12, x, y + 12], false), 1.7, c); }),
  (b, w, h, c) => { const r = dice(31); for (let i = 0; i < w * h / 500; i++) { const x = r() * w, y = r() * h; b.line(flow([x, y, x + 9 - r() * 6, y + 9, x + 4 + r() * 10, y + 18]), 1.6, c); } },
  (b, w, h, c) => grid(w, h, 27, 23, (x, y, _i, j) => { const p: number[] = []; for (let k = 0; k < 10; k++) { const a = k * Math.PI / 5, q = k % 2 ? 3 : 7; p.push(x + (j % 2) * 13 + Math.sin(a) * q, y - Math.cos(a) * q); } b.fill(poly(p), c); }),
];
let paper = 0;

function clayBox(b: Brush, w: number, h: number, c: string, n: number, pattern = paper): void {
  const base = CLAY[c], r = 15 + n * 3, body = box(0, 0, w, h, r), light = mix(base, '#fff3d6', 0.4), dark = mix(base, '#3a1208', 0.5);
  b.shade(box(3, 6, w - 2, h - 2, r), '#1d0c05', 3, 6, 7, 0.55);
  b.fill(body, { from: [0, 0], to: [w * 0.8, h], stops: [[0, light], [0.35, base], [1, mix(base, dark, 0.5)]] });
  b.inside(body, () => {
    b.at(0, 0, () => PAPERS[pattern](b, w, h, mix(base, '#fff3d6', 0.62)));
    // Where thumbs smoothed the clay.
    const q = dice(n * 17 + c.charCodeAt(0));
    for (let i = 0; i < n; i++) { const x = q() * w, y = q() < 0.5 ? h - 6 : q() * h; for (let k = 0; k < 4; k++) b.line(flow([x - 9, y + k * 3, x, y - 5 + k * 3, x + 9, y + k * 3]), 1, dark, 0.16); }
    b.line(box(2, 2, w - 4, h - 4, r - 2), 3, '#fff6df', 0.28);
    b.line(flow([w - 3, h * 0.2, w - 2, h - r, w - r, h - 3, w * 0.2, h - 2]), 5, dark, 0.35);
  });
  // The band that carries number and mark is always plain clay.
  b.fill(box(7, 4, w - 14, 24, 11), mix(base, dark, 0.22), 0.85);
  const x = n > 1 ? 13 : 10, y = 29, ww = w - x * 2, hh = h - y - (n > 1 ? 7 : 6), hole = box(x, y, ww, hh, Math.max(8, r - 7));
  b.fill(hole, { from: [0, y], to: [0, y + hh], stops: [[0, mix(dark, '#1a0803', 0.72)], [0.35, mix(dark, '#1a0803', 0.42)], [1, mix(base, dark, 0.8)]] });
  b.inside(hole, () => { b.shade(box(x - 6, y - 14, ww + 12, 18), '#120500', 0, 0, 7, 0.6); });
  b.line(flow([x + 3, y + hh - 5, x + 9, y + hh - 0.5, x + ww - 9, y + hh - 0.5, x + ww - 3, y + hh - 5]), 2.2, light, 0.6);
  digit(b, n, n > 1 ? 23 : 19, 16.5, n > 1 ? 0.98 : 0.86);
  mark(b, c, w - (n > 1 ? 23 : 18), 16.5, n > 1 ? 8 : 7);
}
const PAD = 14;
for (const c of 'rbyg') for (let n = 1; n <= 5; n++) {
  const [w, h] = boxSize(n);
  PICS[`box-${c}${n}`] = { size: [w + PAD * 2, h + PAD * 2], draw: (b) => { b.at(PAD, PAD, () => clayBox(b, w, h, c, n)); } };
  PICS[`chip-${c}${n}`] = { size: [48, 38], draw: (b) => {
    const base = CLAY[c], s = box(3, 2, 42, 31, 9);
    b.shade(s, '#1d0c05', 1, 3, 3, 0.5).fill(s, { from: [0, 0], to: [40, 36], stops: [[0, mix(base, '#fff3d6', 0.3)], [0.5, base], [1, mix(base, '#3a1208', 0.25)]] });
    b.line(flow([8, 5, 24, 4, 40, 5]), 1.6, '#fff6df', 0.5);
    digit(b, n, 16, 17.5, 0.95); mark(b, c, 34, 18, 5.6);
  } };
}
for (let i = 0; i < PAPERS.length; i++) PICS['paper' + i] = { size: [174, 178], draw: (b) => { b.at(14, 12, () => clayBox(b, 146, 150, 'rbyg'[i % 4], 3, i)); } };
PICS.seal = { size: [40, 30], draw: (b) => {
  const s = poly([4, 5, 36, 3, 37, 25, 3, 26]);
  b.shade(s, '#1d0c05', 1, 3, 3, 0.5).fill(s, { from: [0, 0], to: [0, 30], stops: [[0, '#e8543c'], [1, '#c23221']] }).line(oval(20, 15, 6.5), 1.8, '#ffe2c0', 0.9).line(poly([20, 11, 20, 19], false), 1.8, '#ffe2c0', 0.9);
} };
PICS.torn = { size: [34, 30], draw: (b) => {
  const s = poly([5, 6, 22, 4, 18, 10, 24, 14, 17, 18, 21, 25, 4, 25]);
  b.shade(s, '#1d0c05', 1, 3, 3, 0.5).fill(s, '#d63d2a').line(poly([22, 4, 18, 10, 24, 14, 17, 18, 21, 25], false), 2, '#ffd9c2');
} };

// ───────── Wood ─────────

/** A plank with its grain. */
function plank(b: Brush, x: number, y: number, w: number, h: number, tint: string, seed: number, r = 4, down = false): void {
  const s = box(x, y, w, h, r), q = dice(seed), dark = mix(tint, '#1f0d05', 0.45);
  b.fill(s, { from: [x, y], to: down ? [x + w, y] : [x, y + h], stops: [[0, mix(tint, '#ffe6bd', 0.2)], [0.25, tint], [1, mix(tint, dark, 0.4)]] });
  b.inside(s, () => {
    const n = Math.round((down ? w : h) / 9);
    for (let i = 0; i < n; i++) {
      const u = (i + q()) * 9, a = q() * 7;
      b.line(down ? flow([x + u, y - 4, x + u + a, y + h * 0.35, x + u - a, y + h * 0.7, x + u, y + h + 4]) : flow([x - 4, y + u, x + w * 0.35, y + u + a, x + w * 0.7, y + u - a, x + w + 4, y + u]), 1 + q() * 1.6, dark, 0.1 + q() * 0.16);
    }
  });
}
/** Where each compartment of the shelf lies on the screen, and how large its boxes are drawn. */
export const TRAY = { x: 0, y: -80 };
export function slotAt(slots: number, i: number): { x: number; y: number; scale: number } {
  if (slots === 4) return { x: (i % 2 ? 126 : -126), y: TRAY.y + (i < 2 ? 133 : -133), scale: 1 };
  const row = slots === 5 && i > 2 ? 1 : 0, many = row ? 2 : 3, k = row ? i - 3 : i;
  return { x: (k - (many - 1) / 2) * 232, y: TRAY.y + (slots === 5 ? (row ? -126 : 126) : 0), scale: 0.93 };
}
for (const n of [3, 4, 5]) {
  const w = n === 4 ? 536 : 716, h = n === 3 ? 288 : n === 4 ? 552 : 530;
  PICS['tray' + n] = { size: [w + 20, h + 28], scale: 1.5, draw: (b) => {
    b.shade(box(12, 12, w - 4, h, 26), '#1d0c05', 0, 9, 12, 0.7);
    plank(b, 10, 8, w, h, '#7a4d31', 5, 26);
    b.line(box(13, 11, w - 6, h - 6, 24), 3, '#ffdfae', 0.25);
    for (let i = 0; i < n; i++) {
      const s = slotAt(n, i), cw = n === 4 ? 240 : 222, ch = n === 4 ? 254 : 242, x = 10 + w / 2 + s.x - cw / 2, y = 8 + h / 2 - (s.y - TRAY.y) - ch / 2, hole = box(x, y, cw, ch, 20);
      b.fill(hole, '#4a2b1b').inside(hole, () => {
        plank(b, x, y, cw, ch, '#5a3623', 9 + i, 0);
        b.shade(box(x - 10, y - 18, cw + 20, 26), '#120500', 0, 0, 10, 0.75).shade(box(x - 18, y, 24, ch), '#120500', 0, 0, 10, 0.5);
      });
      b.line(flow([x + 12, y + ch, x + cw / 2, y + ch + 1, x + cw - 12, y + ch]), 3, '#e9b983', 0.4);
    }
  } };
}

// ───────── People of clay ─────────

interface Look { skin: string; hair: string; cut: 'none' | 'short' | 'bob' | 'buns' | 'tuft' | 'sides' | 'long' | 'knot'; coat: string; hat?: string; hatColor?: string; beard?: boolean; lip?: boolean; glasses?: boolean; mood?: 'smile' | 'open' | 'flat' | 'gap' | 'sly'; brow?: string }
/** A ball or lump of clay. */
function lump(b: Brush, s: Shape, tint: string, x: number, y: number, r: number): void {
  b.shade(s, '#1d0c05', 1, 3, 4, 0.35);
  b.fill(s, { at: [x - r * 0.35, y - r * 0.45], r: r * 1.75, stops: [[0, mix(tint, '#fff6e2', 0.5)], [0.35, tint], [1, mix(tint, '#3a1208', 0.5)]] });
}
const ball = (b: Brush, x: number, y: number, r: number, tint: string, ry = r): void => lump(b, oval(x, y, r, ry), tint, x, y, Math.max(r, ry));
function face(b: Brush, p: Look, cx = 95, cy = 92): void {
  const ink = '#2b1812';
  for (const s of [-1, 1]) {
    b.fill(oval(cx + s * 21, cy + 2, 5, 6.4), ink).fill(oval(cx + s * 21 - 1.6, cy - 0.6, 1.8), '#ffffff');
    b.line(flow([cx + s * 13, cy - 15, cx + s * 21, cy - 18, cx + s * 30, cy - 14]), 4, p.brow ?? mix(p.hair, ink, 0.3));
    b.glow(cx + s * 33, cy + 17, 13, '#e2603f77');
  }
  ball(b, cx, cy + 11, 8, mix(p.skin, '#d0603f', 0.18), 7);
  if (p.beard) {
    lump(b, path(`M${cx - 48} ${cy + 6} C${cx - 40} ${cy + 24} ${cx - 16} ${cy + 20} ${cx} ${cy + 21} C${cx + 16} ${cy + 20} ${cx + 40} ${cy + 24} ${cx + 48} ${cy + 6} C${cx + 52} ${cy + 48} ${cx + 26} ${cy + 72} ${cx} ${cy + 72} C${cx - 26} ${cy + 72} ${cx - 52} ${cy + 48} ${cx - 48} ${cy + 6} Z`), p.hair, cx, cy + 34, 40);
    b.line(flow([cx - 9, cy + 33, cx, cy + 37, cx + 9, cy + 33]), 3.6, ink);
  } else if (p.mood === 'open' || p.mood === 'gap') {
    b.fill(path(`M${cx - 14} ${cy + 24} C${cx - 10} ${cy + 42} ${cx + 10} ${cy + 42} ${cx + 14} ${cy + 24} Z`), '#7a2a1f');
    b.fill(p.mood === 'gap' ? box(cx - 10, cy + 24, 7, 6, 2) : box(cx - 9, cy + 24, 18, 5, 2), '#ffffff');
  } else if (p.mood === 'flat') b.line(poly([cx - 9, cy + 29, cx + 9, cy + 29], false), 3.6, ink);
  else if (p.mood === 'sly') b.line(flow([cx - 11, cy + 27, cx + 2, cy + 31, cx + 13, cy + 24]), 3.6, ink);
  else b.line(flow([cx - 12, cy + 26, cx, cy + 32, cx + 12, cy + 26]), 3.6, ink);
  if (p.lip) { for (const s of [-1, 1]) lump(b, oval(cx + s * 12, cy + 22, 14, 6, s * -14), p.hair, cx + s * 12, cy + 22, 13); }
  if (p.glasses) { for (const s of [-1, 1]) b.fill(oval(cx + s * 21, cy + 2, 14), '#ffffff', 0.25).line(oval(cx + s * 21, cy + 2, 14), 3.2, '#5a4030'); b.line(flow([cx - 7, cy, cx, cy - 3, cx + 7, cy]), 3.2, '#5a4030'); }
}
/** Head and shoulders, 190 x 200, sitting on the lower edge. */
function bust(b: Brush, p: Look, cx = 95): void {
  const cy = 92, hc = p.hatColor ?? CLAY.r;
  if (p.cut === 'long') lump(b, path(`M${cx - 58} ${cy - 10} C${cx - 72} ${cy + 60} ${cx - 50} ${cy + 78} ${cx - 34} ${cy + 80} L${cx + 34} ${cy + 80} C${cx + 50} ${cy + 78} ${cx + 72} ${cy + 60} ${cx + 58} ${cy - 10} Z`), p.hair, cx, cy + 20, 60);
  if (p.cut === 'bob') lump(b, path(`M${cx - 60} ${cy - 20} C${cx - 72} ${cy + 30} ${cx - 60} ${cy + 46} ${cx - 40} ${cy + 46} L${cx + 40} ${cy + 46} C${cx + 60} ${cy + 46} ${cx + 72} ${cy + 30} ${cx + 60} ${cy - 20} Z`), p.hair, cx, cy, 60);
  if (p.cut === 'buns') for (const s of [-1, 1]) ball(b, cx + s * 52, cy - 40, 20, p.hair);
  if (p.cut === 'knot') ball(b, cx, cy - 62, 20, p.hair, 17);
  const coat = path(`M${cx - 82} 200 C${cx - 82} 154 ${cx - 50} 140 ${cx - 24} 138 L${cx + 24} 138 C${cx + 50} 140 ${cx + 82} 154 ${cx + 82} 200 Z`);
  lump(b, coat, p.coat, cx, 168, 70);
  b.line(flow([cx - 27, 140, cx, 158, cx + 27, 140]), 7, mix(p.coat, '#fff3d6', 0.55));
  for (const s of [-1, 1]) ball(b, cx + s * 54, cy + 6, 11, p.skin, 13);
  ball(b, cx, cy, 54, p.skin, 52);
  if (p.cut === 'short') lump(b, path(`M${cx - 55} ${cy - 2} C${cx - 64} ${cy - 66} ${cx + 64} ${cy - 66} ${cx + 55} ${cy - 2} C${cx + 44} ${cy - 24} ${cx + 20} ${cy - 30} ${cx - 6} ${cy - 27} C${cx - 28} ${cy - 25} ${cx - 46} ${cy - 20} ${cx - 55} ${cy - 2} Z`), p.hair, cx, cy - 34, 50);
  if (p.cut === 'bob' || p.cut === 'long' || p.cut === 'buns') lump(b, path(`M${cx - 57} ${cy} C${cx - 64} ${cy - 66} ${cx + 64} ${cy - 66} ${cx + 57} ${cy} C${cx + 46} ${cy - 12} ${cx + 30} ${cy - 20} ${cx + 18} ${cy - 34} C${cx} ${cy - 18} ${cx - 34} ${cy - 16} ${cx - 57} ${cy} Z`), p.hair, cx, cy - 34, 52);
  if (p.cut === 'knot') lump(b, path(`M${cx - 55} ${cy - 6} C${cx - 58} ${cy - 62} ${cx + 58} ${cy - 62} ${cx + 55} ${cy - 6} C${cx + 36} ${cy - 34} ${cx - 36} ${cy - 34} ${cx - 55} ${cy - 6} Z`), p.hair, cx, cy - 36, 50);
  if (p.cut === 'sides') for (const s of [-1, 1]) { ball(b, cx + s * 52, cy - 12, 13, p.hair, 17); ball(b, cx + s * 55, cy + 8, 11, p.hair, 13); }
  if (p.cut === 'tuft') { ball(b, cx - 10, cy - 52, 11, p.hair, 9); ball(b, cx + 6, cy - 57, 12, p.hair, 10); }
  face(b, p, cx, cy);
  if (p.hat === 'cap') { lump(b, path(`M${cx - 55} ${cy - 18} C${cx - 54} ${cy - 72} ${cx + 54} ${cy - 72} ${cx + 55} ${cy - 18} Z`), hc, cx, cy - 40, 50); lump(b, path(`M${cx - 56} ${cy - 24} C${cx - 20} ${cy - 34} ${cx + 40} ${cy - 32} ${cx + 74} ${cy - 16} C${cx + 60} ${cy - 10} ${cx + 10} ${cy - 16} ${cx - 56} ${cy - 14} Z`), mix(hc, '#1d0c05', 0.25), cx, cy - 20, 50); }
  if (p.hat === 'band') { lump(b, path(`M${cx - 57} ${cy - 16} C${cx - 40} ${cy - 40} ${cx + 40} ${cy - 40} ${cx + 57} ${cy - 16} L${cx + 55} ${cy - 30} C${cx + 36} ${cy - 54} ${cx - 36} ${cy - 54} ${cx - 55} ${cy - 30} Z`), hc, cx, cy - 34, 50); ball(b, cx + 58, cy - 20, 9, hc); }
  if (p.hat === 'straw') { lump(b, oval(cx, cy - 26, 84, 17), '#e3c07a', cx, cy - 26, 70); lump(b, path(`M${cx - 42} ${cy - 28} C${cx - 42} ${cy - 76} ${cx + 42} ${cy - 76} ${cx + 42} ${cy - 28} C${cx + 20} ${cy - 20} ${cx - 20} ${cy - 20} ${cx - 42} ${cy - 28} Z`), '#ecd08f', cx, cy - 44, 40); b.line(flow([cx - 42, cy - 34, cx, cy - 26, cx + 42, cy - 34]), 8, hc); }
  if (p.hat === 'top') { lump(b, box(cx - 36, cy - 90, 72, 62, 9), hc, cx, cy - 60, 40); lump(b, oval(cx, cy - 30, 62, 11), hc, cx, cy - 30, 50); b.line(flow([cx - 35, cy - 42, cx, cy - 37, cx + 35, cy - 42]), 8, CLAY.r); }
  if (p.hat === 'net') { lump(b, path(`M${cx - 56} ${cy - 16} C${cx - 56} ${cy - 70} ${cx + 56} ${cy - 70} ${cx + 56} ${cy - 16} C${cx + 30} ${cy - 30} ${cx - 30} ${cy - 30} ${cx - 56} ${cy - 16} Z`), hc, cx, cy - 40, 50); for (const [x, y] of [[-26, -40], [2, -50], [28, -38]]) b.fill(oval(cx + x, cy + y, 4), CREAM); }
}
/** The grey cat, sitting, 150 x 150. */
function cat(b: Brush): void {
  const g = '#8f8a86';
  b.shade(oval(75, 142, 50, 8), '#1d0c05', 0, 0, 5, 0.5);
  b.line(flow([110, 134, 138, 126, 136, 98, 124, 92]), 15, mix(g, '#3a2620', 0.25));
  lump(b, path('M38 144 C30 96 52 70 75 70 C98 70 120 96 112 144 Z'), g, 75, 104, 46);
  lump(b, poly([38, 46, 40, 6, 66, 26]), g, 46, 24, 20); lump(b, poly([112, 46, 110, 6, 84, 26]), g, 100, 24, 20);
  b.fill(poly([44, 34, 45, 16, 58, 27]), '#d99a88').fill(poly([106, 34, 105, 16, 92, 27]), '#d99a88');
  ball(b, 75, 48, 42, g, 36);
  for (const s of [-1, 1]) { b.fill(oval(75 + s * 17, 46, 7.5, 6.5), '#e8c95a').fill(oval(75 + s * 17, 46, 2.4, 6), '#2b1812'); b.line(poly([75 + s * 24, 60, 75 + s * 48, 56], false), 1.6, '#ffffff', 0.7).line(poly([75 + s * 24, 64, 75 + s * 46, 66], false), 1.6, '#ffffff', 0.7); }
  b.fill(poly([70, 56, 80, 56, 75, 62]), '#c9705c').line(flow([66, 66, 71, 68, 75, 63, 79, 68, 84, 66]), 2.4, '#2b1812');
  for (const x of [60, 90]) ball(b, x, 140, 12, mix(g, '#ffffff', 0.25), 8);
  for (let i = 0; i < 3; i++) b.line(flow([66 + i * 9, 16, 66 + i * 9, 24]), 3, '#5f5a58', 0.7);
}
const P = '#f0c59c', R = '#f7d8bd', T = '#cf9566', B = '#a06a45', D = '#744a33';
/** The ten who come again: the text of each is in words.ts at the same place. The cat is number 4. */
const REGULARS: (Look | null)[] = [
  { skin: R, hair: '#5a3826', cut: 'buns', coat: '#e2917a', mood: 'gap' },
  { skin: P, hair: '#d8d0c6', cut: 'sides', coat: '#5b6a55', lip: true, glasses: true },
  { skin: T, hair: '#33241d', cut: 'short', coat: INDIGO, hat: 'cap', hatColor: INDIGO, mood: 'open' },
  null, null,
  { skin: P, hair: '#7b4a2c', cut: 'tuft', coat: '#6f9458', hat: 'net', hatColor: '#6f9458', glasses: true, mood: 'open' },
  { skin: R, hair: '#e6dfd6', cut: 'sides', coat: '#7a5a86', beard: true, brow: '#cfc6ba' },
  { skin: T, hair: '#b9b2aa', cut: 'knot', coat: '#4c8790', mood: 'smile' },
  { skin: P, hair: '#2f221d', cut: 'short', coat: '#c98f3a', hat: 'band', hatColor: CREAM, mood: 'open' },
  { skin: B, hair: '#eae3d9', cut: 'none', coat: '#7c2a1b', lip: true, mood: 'sly', brow: '#eae3d9', hat: 'band', hatColor: SEAL },
];
const PASSING: Look[] = [
  { skin: D, hair: '#211815', cut: 'bob', coat: '#e0a93a' }, { skin: R, hair: '#c98f3a', cut: 'long', coat: '#4a6fa5', mood: 'open' }, { skin: P, hair: '#33241d', cut: 'none', coat: '#c8553d', lip: true, mood: 'flat' },
  { skin: T, hair: '#33241d', cut: 'tuft', coat: '#8c9c5a', hat: 'straw', hatColor: '#6f9458' }, { skin: D, hair: '#3a2a24', cut: 'short', coat: '#ece0ca', glasses: true, mood: 'smile' }, { skin: P, hair: '#8a4b2c', cut: 'knot', coat: '#9a6a8c', mood: 'sly' },
];
const seat = (draw: Draw): Pic => ({ size: [190, 200], draw: draw });
REGULARS.forEach((p, i) => { if (p) PICS['who' + i] = seat((b) => bust(b, p)); });
PICS.who3 = seat((b) => {
  const one: Look = { skin: P, hair: '#a5532c', cut: 'bob', coat: '#6f9458', mood: 'smile' };
  b.at(8, 56, () => bust(b, one, 72), 0, 0.72); b.at(20, 56, () => bust(b, { ...one, coat: '#e0a93a', mood: 'open' }, 156), 0, 0.72);
});
PICS.who4 = seat((b) => { b.at(12, 26, () => cat(b), 0, 1.14); });
PASSING.forEach((p, i) => { PICS['guest' + i] = seat((b) => bust(b, p)); });
PICS.cat = { size: [150, 152], draw: cat };

// ───────── What lies inside ─────────

const thing = (draw: Draw): Pic => ({ size: [130, 120], draw: (b) => { b.shade(oval(65, 104, 40, 8), '#1d0c05', 0, 0, 6, 0.45); draw(b); } });
PICS.item0 = thing((b) => lump(b, path('M42 34 C48 20 60 30 65 32 C70 30 84 20 89 36 C94 54 84 62 82 80 C80 100 70 98 68 78 C67 70 63 70 62 78 C60 98 50 100 48 80 C46 62 38 52 42 34 Z'), '#fbf4e6', 64, 56, 34));
PICS.item1 = thing((b) => { const p: number[] = []; for (let i = 0; i < 90; i++) { const a = i * 0.21, r = 4 + i * 0.43; p.push(65 + Math.cos(a) * r, 62 + Math.sin(a) * r * 0.92); } b.shade(flow(p), '#1d0c05', 1, 3, 3, 0.4).line(flow(p), 5, '#8a6a33').line(flow(p), 2, '#f2d48a'); });
PICS.item2 = thing((b) => { b.at(65, 60, () => { const s = box(-34, -40, 68, 80, 3); b.shade(s, '#1d0c05', 1, 4, 5, 0.4).fill(s, CREAM); for (let i = 0; i < 8; i++) for (const x of [-34, 34]) b.fill(oval(x, -35 + i * 10, 3), '#e2cfa6'); b.fill(box(-26, -32, 52, 56), '#7fa9bd').fill(oval(10, -14, 9), '#f6d98a').fill(path('M-26 24 L-26 6 C-10 -8 4 8 26 -2 L26 24 Z'), '#4c7f6a').line(poly([-22, 32, 18, 32], false), 3, '#a98a63'); }, -8); });
PICS.item3 = thing((b) => { for (const s of [-1, 1]) { b.at(65 + s * 14, 62, () => { lump(b, path('M0 -26 C24 -26 34 -12 34 0 C34 12 24 26 0 26 L-4 14 L4 4 L-4 -8 Z'), s < 0 ? '#e2917a' : '#e06a52', 14, 0, 26); b.line(flow([8, -16, 20, 0, 8, 16]), 4, CREAM, 0.8); }, 0, s, 1); } });
PICS.item4 = thing((b) => { b.at(65, 60, () => { lump(b, path('M0 -48 C22 -30 22 14 4 42 L-4 42 C-22 14 -22 -30 0 -48 Z'), '#c9c5c1', 0, 0, 34); b.line(poly([0, -40, 0, 56], false), 3, '#7d7672'); for (let i = 0; i < 7; i++) for (const s of [-1, 1]) b.line(poly([0, -26 + i * 10, s * 15, -36 + i * 10], false), 1.4, '#8f8a86', 0.8); }, 32); });
PICS.item5 = thing((b) => { for (const s of [-1, 1]) for (const y of [46, 62, 78]) b.line(flow([65 + s * 20, y, 65 + s * 40, y - 6, 65 + s * 46, y + 8]), 4.4, '#2b1812'); ball(b, 65, 38, 17, '#3a2a24', 13); lump(b, oval(65, 66, 28, 33), '#3f7d6b', 65, 66, 32); b.line(poly([65, 36, 65, 98], false), 2.4, '#1f3d34'); b.line(flow([60, 28, 54, 18, 46, 18]), 3, '#2b1812').line(flow([70, 28, 76, 18, 84, 18]), 3, '#2b1812'); for (const s of [-1, 1]) b.line(flow([65 + s * 5, 34, 65 + s * 9, 35]), 2.6, CREAM); });
PICS.item6 = thing((b) => { b.at(65, 60, () => { const s = path('M-42 -30 L38 -34 L42 28 L-36 32 Z'); b.shade(s, '#1d0c05', 1, 4, 5, 0.4).fill(s, CREAM).fill(poly([38, -34, 24, -33, 39, -18]), '#e2cfa6'); b.line(flow([-26, -8, -12, -14, 0, -4, 14, -12, 26, -8]), 4, INDIGO).line(flow([-24, 10, -6, 4, 10, 12, 20, 8]), 4, INDIGO).line(poly([-24, 20, 24, 18], false), 3, SEAL); }, -6); });
PICS.item7 = thing((b) => { lump(b, path('M14 98 C30 84 46 58 66 56 C86 58 100 84 118 98 Z'), '#e6cf9a', 62, 78, 44); const q = dice(8); for (let i = 0; i < 40; i++) { const x = 24 + q() * 84; b.fill(oval(x, 97 - q() * Math.max(2, 36 - Math.abs(x - 66) * 0.72), 1.2), '#a98a50', 0.7); } b.at(82, 62, () => { lump(b, path('M0 16 C-22 10 -18 -16 0 -18 C18 -16 22 10 0 16 Z'), '#f2b9a5', 0, 0, 18); for (const x of [-9, 0, 9]) b.line(poly([0, 14, x, -13], false), 1.8, '#c9705c', 0.8); }, 14); });
PICS.item8 = thing((b) => { b.at(28, 26, () => { const s = path('M4 8 C22 0 56 4 72 2 C78 20 70 44 74 66 C50 74 22 66 2 70 C6 48 -4 28 4 8 Z'); lump(b, s, '#d9b487', 36, 34, 40); b.fill(path('M14 22 C30 16 48 20 62 18 C64 32 60 42 62 56 C46 60 28 54 14 58 C18 44 10 34 14 22 Z'), '#7a5334'); for (const [x, y] of [[10, 12], [66, 60], [64, 10]]) for (let k = 0; k < 3; k++) b.line(oval(x, y, 3 + k * 2.6), 0.9, '#8a5f38', 0.6); }, 4); });
PICS.item9 = thing((b) => { b.at(65, 60, () => { b.shade(path('M-14 -34 L14 -34 L14 40 L-14 40 Z'), '#1d0c05', 2, 4, 6, 0.35); b.line(oval(0, -26, 17), 9, '#9a7430').line(oval(-1, -27, 17), 3.4, '#f2d48a'); b.line(poly([0, -8, 0, 44], false), 9, '#9a7430').line(poly([-1, -8, -1, 44], false), 3.4, '#f2d48a'); b.line(poly([0, 42, 17, 42], false), 9, '#9a7430').line(poly([0, 28, 13, 28], false), 9, '#9a7430'); }, 28); });

// ───────── Small things ─────────

const icon = (draw: Draw): Pic => ({ size: [64, 64], draw: draw });
PICS.menu = icon((b) => { for (const y of [19, 32, 45]) b.line(poly([15, y, 49, y], false), 7, INK); });
PICS.undo = icon((b) => { b.line(path('M22 24 L42 24 C56 24 56 46 42 46 L26 46'), 7, INK).fill(poly([26, 10, 26, 38, 9, 24]), INK); });
PICS.last = icon((b) => { b.line(path('M30 22 L44 22 C57 22 57 45 44 45 L22 45'), 6.4, INK).fill(poly([32, 9, 32, 35, 17, 22]), INK).fill(oval(15, 40, 6.5), INK).fill(path('M4 58 C4 46 26 46 26 58 Z'), INK); });
PICS.lamp = icon((b) => { b.glow(32, 32, 28, '#ffd873aa'); b.line(path('M22 16 C22 6 42 6 42 16'), 4, INK).ink(box(17, 16, 30, 36, 10), '#ffe08a', INK, 4.6, 0).line(poly([19, 27, 45, 27], false), 3, INK).line(poly([19, 41, 45, 41], false), 3, INK); });
PICS.again = icon((b) => { b.line(path('M46 20 C36 8 14 14 13 32 C13 50 36 56 47 43'), 7, INK).fill(poly([51, 8, 52, 29, 33, 24]), INK); });
PICS.tally = { size: [36, 116], draw: (b) => { const s = path('M9 8 C12 3 24 3 27 8 L25 106 C22 111 14 111 11 106 Z'); b.shade(s, '#1d0c05', 2, 4, 4, 0.45).fill(s, { from: [9, 0], to: [27, 0], stops: [[0, '#f0dd9f'], [0.4, '#d9bd6b'], [1, '#9d7c36']] }); for (const y of [38, 72]) b.line(flow([11, y, 18, y + 2, 25, y]), 2.4, '#8a6a2c'); b.fill(oval(18, 20, 5), SEAL); } };
PICS.notally = { size: [36, 116], draw: (b) => { b.fill(path('M9 8 C12 3 24 3 27 8 L25 106 C22 111 14 111 11 106 Z'), '#3a2620', 0.28); } };
PICS.sticks = icon((b) => { for (const [x, t] of [[20, -14], [32, 0], [44, 14]]) b.at(x, 34, () => { b.fill(box(-5, -24, 10, 48, 4), { from: [-5, 0], to: [5, 0], stops: [[0, '#f0dd9f'], [1, '#a5823a']] }).fill(oval(0, -16, 2.8), SEAL); }, t); });
PICS.lock = icon((b) => { b.line(path('M22 32 L22 22 C22 8 42 8 42 22 L42 32'), 6, FADED).fill(box(14, 30, 36, 26, 7), FADED).fill(oval(32, 42, 4.4), PAPER); });
PICS.tea = { size: [170, 130], draw: (b) => { b.shade(oval(85, 112, 62, 10), '#1d0c05', 0, 0, 7, 0.5); for (const [x, s] of [[66, 1], [98, -1]]) b.line(flow([x, 38, x + 8 * s, 26, x - 4 * s, 14, x + 5 * s, 2]), 5, '#ffffff', 0.35); lump(b, path('M30 46 C30 96 50 112 85 112 C120 112 140 96 140 46 Z'), '#5f7f74', 80, 70, 56); b.fill(oval(85, 47, 55, 13), mix('#5f7f74', '#ffffff', 0.35)).fill(oval(85, 48, 48, 9.6), '#a9a04a'); } };
PICS.curtain = { size: [720, 150], draw: (b) => { for (let i = 0; i < 5; i++) { const x = i * 144, s = path(`M${x + 2} 0 L${x + 142} 0 C${x + 140} 60 ${x + 146} 100 ${x + 139} 142 C${x + 100} 150 ${x + 44} 138 ${x + 5} 146 C${x - 2} 100 ${x + 4} 60 ${x + 2} 0 Z`); b.shade(s, '#1d0c05', 0, 5, 6, 0.4).fill(s, { from: [x, 0], to: [x + 144, 0], stops: [[0, '#a13c2b'], [0.5, '#c8553d'], [1, '#94331f']] }); b.line(box(x + 52, 46, 40, 40, 8), 5, CREAM, 0.9).line(box(x + 61, 57, 22, 22, 5), 4.4, CREAM, 0.9); } } };
PICS.lantern = { size: [120, 180], draw: (b) => { b.glow(60, 96, 60, '#ffd873aa'); b.line(poly([60, 0, 60, 34], false), 4, '#3a2620'); lump(b, path('M30 46 C10 80 10 120 30 148 L90 148 C110 120 110 80 90 46 Z'), '#f4c65f', 60, 96, 52); for (const y of [64, 82, 100, 118, 134]) b.line(flow([18, y, 60, y + 5, 102, y]), 2, '#b97a22', 0.6); b.fill(box(32, 36, 56, 12, 4), '#3a2620').fill(box(32, 146, 56, 11, 4), '#3a2620'); } };
PICS.cushion = { size: [190, 70], draw: (b) => { b.shade(oval(95, 56, 82, 10), '#1d0c05', 0, 0, 6, 0.5); lump(b, path('M12 38 C6 18 40 12 95 12 C150 12 184 18 178 38 C184 58 150 62 95 62 C40 62 6 58 12 38 Z'), '#4a6fa5', 95, 34, 70); for (const x of [50, 95, 140]) b.fill(oval(x, 34, 5, 3.6), CREAM); } };
PICS.cloth = { size: [700, 470], scale: 1.5, draw: (b) => { const s = path('M350 8 C470 60 610 90 690 240 C600 380 480 420 350 464 C230 420 90 380 10 240 C100 90 230 60 350 8 Z'); b.shade(s, '#1d0c05', 0, 8, 14, 0.6).fill(s, { from: [0, 0], to: [700, 470], stops: [[0, '#4a6890'], [0.5, INDIGO], [1, '#22344f']] }); b.inside(s, () => { const q = dice(4); grid(700, 470, 52, 46, (x, y, _i, j) => { b.line(oval(x + (j % 2) * 26, y, 11), 3, '#c9d6e6', 0.28 + q() * 0.08); }); for (let i = 0; i < 9; i++) b.line(flow([q() * 700, 0, 350 + (q() - 0.5) * 300, 240, q() * 700, 470]), 14, '#16243a', 0.12); }); } };

// ───────── Places ─────────

/** The wall behind the guests and the table in front. */
PICS.shop = { size: [W, H], scale: 1.25, draw: (b) => {
  b.fill(box(0, 0, W, H), { from: [0, 0], to: [0, 460], stops: [[0, '#d9b98a'], [0.4, PLASTER], [1, '#d6b98c']] });
  b.wash('#c79f6b', 0.35, 130, 8).grain(0.05, 5, 4);
  b.glow(560, 150, 330, '#fff2c4', 0.55);
  // A window with the last light, far to the right.
  b.shade(box(548, 96, 150, 190, 8), '#1d0c05', 0, 4, 8, 0.4).fill(box(548, 96, 150, 190, 8), '#6b432c').fill(box(558, 106, 130, 170, 4), { from: [0, 106], to: [0, 276], stops: [[0, '#f8dfa0'], [1, '#eaa66e']] });
  b.fill(path('M558 276 L558 236 C590 214 620 240 650 222 C668 214 680 222 688 226 L688 276 Z'), '#a5754f', 0.8);
  for (const s of [poly([623, 106, 623, 276], false), poly([558, 190, 688, 190], false)]) b.line(s, 7, '#6b432c');
  plank(b, 0, 0, W, 66, '#5d3a26', 21, 0);
  b.shade(box(0, 60, W, 8), '#1d0c05', 0, 4, 8, 0.6);
  for (let i = 0; i < 6; i++) plank(b, -4, 446 + i * 142, W + 8, 143, ['#a8713f', '#9d6839', '#b07a47'][i % 3], 30 + i, 0);
  b.shade(box(0, 440, W, 10), '#1d0c05', 0, 0, 10, 0.55).line(poly([0, 449, W, 449], false), 4, '#e8bd84', 0.7);
} };
/** Rows of finished boxes, under the shop's curtain. */
function shelves(b: Brush, cover = false): void {
  b.fill(box(0, 0, W, H), { from: [0, 0], to: [0, H], stops: [[0, '#caa06b'], [1, '#8a5a36']] }).wash('#6b432c', 0.4, 150, 3);
  for (let i = 0; i < 8; i++) plank(b, i * 92, 0, 92, H, i % 2 ? '#7f5234' : '#885a3a', 60 + i, 0, true);
  b.glow(360, 640, 520, '#ffdc9a', 0.5);
  const q = dice(12), rows: [number, number[][]][] = [[668, [[60, 3, 0], [225, 5, 2], [430, 2, 3], [525, 4, 1]]], [950, [[30, 4, 1], [215, 2, 0], [330, 5, 3], [560, 3, 2]]]];
  for (const [y, list] of rows) {
    b.shade(box(0, y, W, 24), '#1d0c05', 0, 10, 12, 0.6);
    plank(b, -4, y, W + 8, 26, '#6b432c', y, 3);
    for (const [x, n, c] of list) {
      const key = 'rbyg'[c], [w, h] = boxSize(n);
      b.at(x, y - h + 1, () => {
        clayBox(b, w, h, key, n, [0, 3, 1, 5, 2, 10][Math.floor(q() * 6)]);
        for (let k = n - 1, u = 0, v = 0, m = n; k > 0 && k > n - 4; k -= 1 + Math.floor(q() * 1.4)) { const [w1, h1] = boxSize(k), [w0, h0] = boxSize(m); u += (w0 - w1) / 2; v += (h0 - h1) / 2 + nestled(m, k); const uu = u, vv = v, kk = k; b.at(uu, vv, () => clayBox(b, w1, h1, 'rbyg'[(c + kk + 1) % 4], kk, 0)); m = k; }
      });
    }
  }
  b.at(238, 668 - 238 - 118, () => cat(b), 0, 0.84);
  if (cover) return;
  plank(b, -4, 1016, W + 8, 280, '#a8713f', 71, 0);
  b.shade(box(0, 1008, W, 10), '#1d0c05', 0, 0, 12, 0.6).line(poly([0, 1018, W, 1018], false), 5, '#e8bd84', 0.8);
}
PICS.title = { size: [W, H], scale: 1.25, draw: (b) => {
  shelves(b);
  // The shop's curtain carries the name.
  b.line(poly([-4, 26, W + 4, 26], false), 16, '#3a2620');
  for (let i = 0; i < 4; i++) {
    const x = i * 180, s = path(`M${x + 2} 20 L${x + 178} 20 C${x + 174} 110 ${x + 182} 190 ${x + 174} ${268 + (i % 2) * 8} C${x + 120} ${280 - (i % 2) * 10} ${x + 60} 262 ${x + 6} ${274 - (i % 2) * 6} C${x - 2} 190 ${x + 6} 110 ${x + 2} 20 Z`);
    b.shade(s, '#1d0c05', 0, 8, 10, 0.55).fill(s, { from: [x, 0], to: [x + 180, 0], stops: [[0, '#26395a'], [0.35, '#3a5480'], [0.7, INDIGO], [1, '#22324e']] });
    b.inside(s, () => { for (const y of [246, 256]) b.line(flow([x, y, x + 90, y + 4, x + 180, y]), 3, '#c9d6e6', 0.5); });
  }
} };
PICS.cover = { size: [630, 500], draw: (b) => { b.at(-2, -236, () => shelves(b, true), 0, 0.885); b.at(-8, -14, () => PICS.curtain.draw(b), 0, 0.9, 0.36); } };
/** The hand that shows a move once in the first shop. */
PICS.hand = { size: [84, 112], draw: (b) => {
  const parts = [box(30, 6, 20, 62, 10), box(16, 44, 56, 46, 20), box(6, 50, 24, 20, 10), box(22, 80, 44, 26, 8)];
  for (const p of parts) b.shade(p, '#1d0c05', 0, 4, 6, 0.4);
  parts.forEach((p, i) => { b.line(p, 6, '#ffffff', 1); if (i < 3) b.fill(p, { from: [0, 6], to: [0, 90], stops: [[0, '#ffd9b4'], [1, '#e9a878']] }); });
  parts.forEach((p, i) => b.fill(p, i < 3 ? { from: [0, 6], to: [0, 92], stops: [[0, '#ffdcb9'], [1, '#e6a372']] } : '#c94f38'));
  b.fill(box(34, 10, 12, 13, 6), '#fff0e2');
} };
/** A chest of thirty drawers. */
export const drawerAt = (i: number): { x: number; y: number } => ({ x: (i % 5 - 2) * 132, y: 424 - Math.floor(i / 5) * 132 });
PICS.chest = { size: [W, H], scale: 1.25, draw: (b) => {
  b.fill(box(0, 0, W, H), '#8a5a36').wash('#5d3a26', 0.5, 160, 3);
  plank(b, 0, 0, W, H, '#7a4d31', 5, 0, true);
  b.glow(360, 300, 480, '#ffdc9a', 0.35);
  b.fill(box(18, 134, W - 36, 812, 18), '#4a2b1b').line(box(18, 134, W - 36, 812, 18), 4, '#d9a56f', 0.35);
  for (let i = 0; i < 30; i++) {
    const p = drawerAt(i), x = W / 2 + p.x - 62, y = H / 2 - p.y - 62;
    b.shade(box(x, y, 124, 124, 10), '#0f0501', 0, 3, 5, 0.6);
    plank(b, x, y, 124, 124, ['#a8713f', '#b07a47', '#9d6839'][(i * 7) % 3], 90 + i, 10);
    b.line(box(x + 6, y + 6, 112, 112, 7), 2, '#ffe0ae', 0.3).line(box(x + 9, y + 9, 106, 106, 6), 2, '#3a2010', 0.25);
  }
} };
PICS.label = { size: [84, 58], draw: (b) => { b.shade(box(4, 3, 76, 50, 6), '#1d0c05', 0, 3, 3, 0.45).fill(box(4, 3, 76, 50, 6), '#9a7430').fill(box(8, 7, 68, 42, 3), { from: [0, 7], to: [0, 49], stops: [[0, CREAM], [1, '#efdfbd']] }); } };
PICS.knob = { size: [44, 34], draw: (b) => { b.line(path('M8 8 C8 34 36 34 36 8'), 6, '#6e4f1c').line(path('M8 7 C8 32 36 32 36 7'), 2.4, '#f2d48a'); ball(b, 8, 8, 5, '#c79a45'); ball(b, 36, 8, 5, '#c79a45'); } };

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
/** Which paper is pasted on the boxes; they are painted anew. */
export function pasteOn(ctx: Ctx, n: number): void {
  if (n === paper) return;
  paper = n;
  for (const name of [...ready]) if (name.startsWith('box-')) forget(ctx, name);
}
