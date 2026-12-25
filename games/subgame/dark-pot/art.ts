// Pot in the Dark, every picture: soft clay with thumb marks, glazed pottery, rough cloth, and one ring of embers in the dark.
// No outlines: forms are told by light from above. A file of the same name in assets/ (listed in files.ts, see files.mjs) replaces the painting.

import type { Ctx } from '../../../engine/api/core';
import { paint, type PixelData } from '../../../engine/api/paint';
import { blend, blob, box, Brush, curve, ell, glow, grad, move, noise, poly, type Path, type Pt } from './brush';
import { FILES } from './files';
import { FOODS } from './pot';

export const INK = '#33241c', CREAM = '#f3e6cd', PAPER = '#e6d2ae', RED = '#b23a26', BLUE = '#3a4c68', EMBER = '#f08a3c', NIGHT = '#150e0c', FAINT = '#7a6350', GREEN = '#4f7a55';
/** Sour, hot, sweet, salty. */
export const TASTE = ['#e3b62f', '#cf3b27', '#e07f9c', '#3d7ea6'];
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 1.7): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const bow = (...p: number[]): Pt[] => curve(seg(...p));
const lump = (...p: number[]): Path => blob(...seg(...p));
const flat = (...p: number[]): Path => poly(...seg(...p));
const both = (f: (s: number) => void): void => { f(-1); f(1); };
/** A piece of clay: light along the upper edge, dark along the lower one, dents of a thumb. */
function clay(b: Brush, p: Path, c: string, d = 6, shadow = 0.3): void {
  if (shadow) b.fill(p, '#1c1008', { alpha: shadow, blur: d, dy: -d * 0.8 });
  b.fill(p, c);
  b.within(p, () => {
    for (const l of p) { b.line(l, d * 2, blend(c, '#2a1420', 0.55), { alpha: 0.5, blur: d, dy: d * 0.7, dx: -d * 0.3 }, true); b.line(l, d * 1.5, blend(c, '#fff6dc', 0.7), { alpha: 0.6, blur: d * 0.8, dy: -d * 0.8, dx: d * 0.3 }, true); }
    const xs = p[0].map((q) => q[0]), ys = p[0].map((q) => q[1]), w = Math.max(...xs) - Math.min(...xs), h = Math.max(...ys) - Math.min(...ys), x = (Math.max(...xs) + Math.min(...xs)) / 2, y = (Math.max(...ys) + Math.min(...ys)) / 2;
    if (w > 26 && h > 26) for (let i = 0; i < 4; i++) b.fill(ell(x + (noise(i * 3.1, w) - 0.5) * w * 0.8, y + (noise(i * 5.7, h) - 0.5) * h * 0.8, w * 0.13, h * 0.09, i * 40), i % 2 ? '#ffffff' : '#2a1420', { alpha: 0.08, blur: d * 0.6 });
  });
}
const shine = (b: Brush, x: number, y: number, r = 5): void => { b.fill(ell(x, y, r, r * 0.62, 30), '#fff8e6', { alpha: 0.75, blur: 1.6 }); };
const roll = (b: Brush, pts: Pt[], w: number, c: string, d = 3): void => clay(b, Brush.band(pts, w, false), c, d, 0.2);
const floor = (b: Brush, y = -40, w = 44): void => { b.fill(ell(0, y, w, 9), '#1c1008', { alpha: 0.28, blur: 6 }); };

// ── Twenty-four things to eat ──
const EAT: Record<string, (b: Brush) => void> = {
  tomato: (b) => { clay(b, lump(-36, -4, -26, 26, 0, 28, 26, 26, 36, -4, 22, -34, -22, -34), '#d5452f'); for (let i = 0; i < 5; i++) clay(b, move(lump(-5, 0, 0, 22, 5, 0), 0, 24, 1, 72 * i + 10), '#6d8a3b', 2, 0.1); shine(b, -18, 8, 7); },
  plum: (b) => { both((s) => clay(b, ell(s * 20, -8 + s * 6, 24, 23), '#b8485e')); clay(b, ell(0, 18, 21, 20), '#c85a6a'); [[-26, -6], [14, 4], [-4, 24]].forEach(([x, y]) => b.pen(bow(x, y - 8, x + 5, y, x + 2, y + 9), 2, '#7d2a40a0')); shine(b, -8, 26); },
  lemon: (b) => { clay(b, lump(-46, 0, -30, 24, 0, 30, 30, 24, 47, 2, 30, -26, 0, -32, -30, -24), '#efc53a'); for (let i = 0; i < 12; i++) b.fill(ell(-28 + noise(i, 2) * 60, -18 + noise(i, 9) * 38, 1.8), '#b98518', { alpha: 0.5 }); shine(b, -16, 14, 8); },
  leek: (b) => { [[-14, 8], [0, 0], [14, -8]].forEach(([x, a]) => { clay(b, move(box(0, -20, 13, 44, 6), x, 0, 1, a), '#f3eed8', 3); clay(b, move(flat(-6, 0, -11, 42, -2, 30, 4, 44, 7, 0), x, 0, 1, a), '#6f9a4a', 3); }); roll(b, seg(-24, -14, 24, -14), 7, '#c89b5c', 2); },
  ginger: (b) => { clay(b, lump(-44, -8, -34, 12, -18, 8, -14, 30, 4, 32, 8, 10, 26, 20, 42, 10, 38, -8, 18, -12, 10, -32, -10, -30, -16, -14), '#d9b36c'); [[-8, 16], [22, 4], [-28, 0]].forEach(([x, y]) => b.pen(bow(x - 8, y, x, y + 3, x + 8, y - 1), 2, '#8d6a34a0')); },
  chili: (b) => { [[-16, 12], [0, 0], [16, -12]].forEach(([x, a]) => { clay(b, move(lump(-9, 20, 9, 20, 10, -4, 2, -40, -6, -12), x, 0, 1, a), '#cc2c1f', 4); roll(b, move([seg(0, 20, 2, 34)], x, 0, 1, a)[0], 6, '#5f7f35', 2); }); shine(b, -16, 6, 4); },
  corn: (b) => { clay(b, lump(-14, -36, -18, 0, -10, 34, 0, 42, 10, 34, 18, 0, 14, -36), '#edc044'); for (let y = -24; y < 32; y += 11) for (const x of [-9, 0, 9]) b.fill(ell(x, y, 4.4, 4.6), '#fbe28a', { alpha: 0.8 }); both((s) => clay(b, lump(s * 6, -42, s * 30, -14, s * 26, 16, s * 14, -12), '#7e9c48', 4)); },
  yam: (b) => { clay(b, lump(-46, -12, -28, 14, 6, 26, 36, 22, 46, 6, 26, -14, -8, -26, -34, -26), '#a4476a'); clay(b, ell(34, 10, 13, 17, -20), '#f0b04a', 4, 0.1); b.pen(ell(34, 10, 6, 9, -20)[0], 2, '#c77a22a0', true); },
  honey: (b) => { clay(b, lump(-30, -34, -34, 0, -24, 22, 24, 22, 34, 0, 30, -34), '#e0952a'); clay(b, box(0, 27, 54, 13, 5), '#8a5a34', 4); clay(b, box(0, -8, 40, 24, 5), '#f7e7c0', 3, 0.1); clay(b, ell(0, -8, 9, 8), '#e0952a', 2, 0); roll(b, bow(24, 34, 32, 44, 40, 40), 5, '#b77b3d', 2); shine(b, -22, 10); },
  kelp: (b) => { [[-20, 6], [0, 0], [20, -7]].forEach(([x, a], i) => clay(b, move(lump(-8, -38, -12, -18, -5, 0, -12, 20, -3, 40, 6, 24, 12, 6, 5, -14, 10, -36), x, 0, 1, a), i % 2 ? '#3f5f3c' : '#4c7046', 4)); },
  radish: (b) => { clay(b, lump(-42, -14, -36, 14, 0, 22, 34, 16, 42, -10, 20, -24, -20, -26), '#efc84c'); for (const x of [-20, -2, 16]) { clay(b, ell(x, 0, 13, 20), '#f6dc7a', 3, 0.12); b.pen(ell(x, 0, 7, 13)[0], 1.6, '#cc9c2ea0', true); } },
  fish: (b) => { clay(b, flat(26, 0, 50, 22, 44, 0, 50, -22), '#5f8398', 4); clay(b, lump(-46, 0, -28, 20, 4, 22, 32, 2, 4, -22, -28, -20), '#86a9b8'); b.fill(ell(-28, 5, 4.5), INK); b.pen(bow(-18, 14, -12, 0, -18, -14), 2.4, '#466577b0'); for (let i = 0; i < 6; i++) b.fill(ell(-4 + (i % 3) * 11, (i > 2 ? -7 : 6), 2.4), '#f6f1e0', { alpha: 0.9 }); },
  choco: (b) => { const p = move(box(0, 0, 64, 52, 6), 0, 0, 1, -8); clay(b, p, '#6b3d26'); for (const [x, y] of [[-16, 12], [16, 12], [-16, -12], [16, -12]]) clay(b, move(move(box(0, 0, 25, 18, 4), x, y), 0, 0, 1, -8), '#80492d', 3, 0.1); clay(b, move(flat(-36, -30, 36, -30, 36, -2, 20, -8, 4, 0, -14, -8, -36, 0), 0, 0, 1, -8), '#d9b86a', 3, 0.2); },
  kimchi: (b) => { clay(b, lump(-40, -26, -34, 0, -40, 18, -10, 32, 10, 20, 34, 26, 42, 0, 34, -28, 0, -34), '#dd6a3c'); [[-22, 6, 20], [14, 8, -20], [-2, -14, 0]].forEach(([x, y, a]) => clay(b, move(lump(-16, -6, -10, 8, 6, 10, 18, 2, 8, -8), x, y, 1, a), '#f3d7a4', 3, 0.15)); for (let i = 0; i < 9; i++) b.fill(ell(-28 + noise(i, 4) * 58, -24 + noise(i, 8) * 46, 2.4), '#a51f16'); },
  tofu: (b) => { clay(b, flat(-38, 10, -20, 30, 42, 30, 26, 10), '#fffaf0', 3); clay(b, flat(26, 10, 42, 30, 42, -10, 26, -32), '#e2d8c4', 3, 0.2); clay(b, box(-6, -11, 64, 42, 5), '#f7f0e0'); },
  rice: (b) => { clay(b, lump(-36, -4, -28, 24, 0, 36, 28, 24, 36, -4), '#fbf7ec'); for (let i = 0; i < 16; i++) b.fill(ell(-26 + noise(i, 1) * 54, 0 + noise(i, 6) * 28, 3.6, 2, i * 37), '#d9d0ba', { alpha: 0.9 }); clay(b, lump(-42, -4, 42, -4, 26, -34, -26, -34), '#5a7793'); b.line(seg(-34, -14, 34, -14), 3, '#dfe6e4', { alpha: 0.8 }); },
  soda: (b) => { clay(b, lump(-17, -40, -19, 6, -8, 22, -8, 38, 8, 38, 8, 22, 19, 6, 17, -40), '#8cc7bd'); clay(b, box(0, 40, 20, 9, 3), '#c9552f', 2); clay(b, box(0, -12, 36, 22, 3), '#f6ecd2', 3, 0.1); [[-6, -12, 4], [5, -8, 3], [2, -17, 2.4]].forEach(([x, y, r]) => b.fill(ell(x, y, r), '#5aa79b')); shine(b, -10, 12); },
  ice: (b) => { [[-14, -10, 8], [16, -6, -10], [0, 18, 4]].forEach(([x, y, a]) => { const p = move(box(0, 0, 34, 32, 7), x, y, 1, a); clay(b, p, '#bfe0ea', 5); b.fill(move(box(-6, 5, 12, 9, 3), x, y, 1, a), '#ffffff', { alpha: 0.7, blur: 2 }); }); },
  shroom: (b) => { clay(b, lump(-11, 0, -15, -36, 0, -40, 15, -36, 11, 0), '#efdfc2'); clay(b, lump(-42, -2, -30, 26, 0, 36, 30, 26, 42, -2, 0, -10), '#9a5a3a'); [[-18, 14, 6], [6, 22, 7], [24, 8, 5]].forEach(([x, y, r]) => b.fill(ell(x, y, r, r * 0.8), '#f3e2c0')); },
  duck: (b) => { clay(b, lump(-40, 0, -28, -28, 18, -30, 42, -6, 44, 16, 24, 6, -6, 8), '#f2c230'); clay(b, ell(-14, 18, 20), '#f7cd3e'); clay(b, lump(-32, 14, -46, 14, -44, 6, -30, 8), '#e2762c', 3); b.fill(ell(-20, 22, 3.6), INK); clay(b, lump(-4, -6, 14, 2, 26, -8, 10, -18), '#e3ae1f', 3, 0.15); shine(b, -8, 28); },
  tea: (b) => { roll(b, bow(-2, 14, 12, 36, 32, 30), 3, '#f3e6cd', 1); clay(b, box(34, 26, 18, 16, 3), '#4f7a55', 3); clay(b, flat(-26, -36, -26, 6, -12, 20, 10, 20, 24, 6, 24, -36), '#eadcb8'); b.fill(box(-1, -20, 38, 24, 4), '#7a5a34', { alpha: 0.55, blur: 3 }); },
  jelly: (b) => { clay(b, flat(-38, -16, -28, 20, 40, 14, 30, -24), '#a7a59a'); for (let i = 0; i < 14; i++) b.fill(ell(-26 + noise(i, 3) * 56, -14 + noise(i, 7) * 28, 2), '#56554f', { alpha: 0.8 }); b.line(seg(-24, 12, 30, 7), 5, '#ffffff', { alpha: 0.5, blur: 2 }); },
  pudding: (b) => { clay(b, lump(-38, -28, -26, 18, 26, 18, 38, -28), '#f3cf6d'); clay(b, lump(-28, 14, -22, 26, 0, 30, 22, 26, 28, 14, 18, 4, 8, 12, -8, 2, -18, 10), '#8a4a22', 4, 0.1); clay(b, ell(0, 34, 8), '#c9372a', 3); shine(b, -14, 22); },
  jar: (b) => { clay(b, lump(-34, -34, -40, -4, -22, 22, 22, 22, 40, -4, 34, -34), '#6f8f86'); clay(b, lump(-26, 20, -20, 38, 20, 38, 26, 20), '#b23a26', 4); roll(b, seg(-24, 20, 24, 20), 6, '#d9b86a', 2); clay(b, box(0, -8, 30, 24, 4), '#f3e6cd', 3, 0.1); b.pen(bow(-7, -3, 0, 2, 7, -3, 2, -9, 0, -14), 3, INK); b.fill(ell(0, -18, 1.8), INK); },
};
FOODS.forEach((f) => add('f-' + f.id, 116, 106, (b) => { floor(b); EAT[f.id](b); }));
add('f-hidden', 116, 106, (b) => { floor(b); clay(b, lump(-42, -26, -36, 10, 0, 32, 36, 10, 42, -26), '#8a7a68'); clay(b, ell(0, 34, 9, 7), '#a08e78', 3); b.pen(bow(-9, 8, 0, 17, 9, 8, 3, -1, 0, -8), 5, CREAM); b.fill(ell(0, -16, 3.4), CREAM); });
add('f-knock', 116, 106, (b) => { floor(b); clay(b, lump(-40, 8, 40, 8, 26, -32, -26, -32), '#7da091'); b.fill(ell(0, 8, 40, 9), '#4b655c'); roll(b, seg(8, 6, 46, 40), 7, '#a3683c', 2); [[-46, 26, 130], [-26, 40, 100]].forEach(([x, y, a]) => b.line(move([seg(-7, 0, 7, 0)], x, y, 1, a)[0], 4, '#f7e7c0')); });

// ── The guests. Mood: 0 waits, 1 glad, 2 shocked, 3 knows something ──
export const MOODS = 4;
interface Look { fur: string; dark: string; cloth: string; belly: string }
const LOOK: Record<string, Look> = {
  you: { fur: '#e8b48c', dark: '#4a3026', cloth: '#b23a26', belly: '#f3e6cd' }, cat: { fur: '#e59a45', dark: '#b86a24', cloth: '#4f7a55', belly: '#fbeed3' }, owl: { fur: '#8b6a4c', dark: '#5e432e', cloth: '#3a4c68', belly: '#ecd9b4' }, rabbit: { fur: '#efe6da', dark: '#d99a96', cloth: '#d98aa0', belly: '#ffffff' }, bear: { fur: '#7a4f34', dark: '#573420', cloth: '#d9a53a', belly: '#c99a6c' },
  magpie: { fur: '#2f3440', dark: '#1f222b', cloth: '#5b86b4', belly: '#f4f1ea' }, pie: { fur: '#2f3440', dark: '#1f222b', cloth: '#c9573f', belly: '#f4f1ea' }, turtle: { fur: '#8fa35c', dark: '#66793c', cloth: '#8a5a3c', belly: '#dfd59a' }, fox: { fur: '#d2602f', dark: '#6a3322', cloth: '#6b5b8a', belly: '#fbeed8' }, granny: { fur: '#a99c92', dark: '#7d7068', cloth: '#7b5a7a', belly: '#efe5da' },
};
function face(b: Brush, mood: number, y: number, gap: number, r: number, light = false): void {
  const ink = light ? '#fff4dc' : INK;
  both((s) => {
    if (mood === 1) b.pen(bow(s * gap - r * 1.3, y - r * 0.4, s * gap, y + r, s * gap + r * 1.3, y - r * 0.4), 4.4, ink);
    else if (mood === 3) { b.fill(ell(s * gap, y, r * 1.05, r * 0.62), INK); b.pen(seg(s * gap - r * 1.5, y + r * (0.9 - s * 0.35), s * gap + r * 1.5, y + r * (0.9 + s * 0.35)), 4.4, light ? ink : INK); b.fill(ell(s * gap + 3, y + 1, 2.4), '#ffffff'); }
    else { const k = mood === 2 ? 1.55 : 1; b.fill(ell(s * gap, y, r * k + 2.5, r * k * 1.1 + 2.5), '#fffaf0'); b.fill(ell(s * gap, y, mood === 2 ? r * 0.62 : r * 0.9, mood === 2 ? r * 0.62 : r), INK); b.fill(ell(s * gap - r * 0.25, y + r * 0.35, r * 0.28), '#ffffff'); }
  });
}
function mouth(b: Brush, mood: number, y: number, w = 13): void {
  if (mood === 0) b.pen(bow(-w, y + 2, -w / 2, y - 3, 0, y + 1, w / 2, y - 3, w, y + 2), 3.4, INK);
  else if (mood === 1) { const p = [bow(-w * 1.2, y + 4, -w * 0.7, y - 11, w * 0.7, y - 11, w * 1.2, y + 4)] as Path; b.fill(p, '#6b1f22'); b.within(p, () => b.fill(ell(0, y - 11, w * 0.7, 6), '#e0726c')); }
  else if (mood === 2) { b.fill(ell(0, y - 5, w * 0.6, 10), '#6b1f22'); }
  else b.pen(bow(-w, y, 0, y - 3, w * 1.1, y + 7), 3.6, INK);
}
const cheeks = (b: Brush, x: number, y: number, c = '#e4685a'): void => both((s) => b.fill(ell(s * x, y, 11, 7), c, { alpha: 0.38, blur: 4 }));
const HEAD: Record<string, (b: Brush, m: number, k: Look) => void> = {
  cat: (b, m, k) => { both((s) => { clay(b, flat(s * 26, 74, s * 60, 108, s * 70, 52), k.fur, 6); b.fill(flat(s * 38, 76, s * 56, 96, s * 60, 64), '#e4a08c', { alpha: 0.9, blur: 2 }); }); clay(b, lump(-82, 24, -66, 72, 0, 88, 66, 72, 82, 24, 54, -14, 0, -22, -54, -14), k.fur, 9); for (const x of [-16, 0, 16]) b.line(seg(x, 84, x * 0.8, 64), 7, k.dark, { alpha: 0.85 }); both((s) => { b.line(seg(s * 78, 34, s * 58, 32), 6, k.dark, { alpha: 0.7 }); b.line(seg(s * 78, 18, s * 60, 19), 6, k.dark, { alpha: 0.7 }); }); clay(b, lump(-32, 10, -18, 24, 0, 20, 18, 24, 32, 10, 20, -10, 0, -14, -20, -10), k.belly, 4, 0); face(b, m, 42, 32, 9); b.fill(flat(-7, 24, 7, 24, 0, 16), '#b0483e'); mouth(b, m, 8, 12); cheeks(b, 52, 16); both((s) => { b.line(seg(s * 38, 10, s * 74, 14), 2, CREAM, { alpha: 0.9 }); b.line(seg(s * 38, 3, s * 72, -2), 2, CREAM, { alpha: 0.9 }); }); },
  owl: (b, m, k) => { both((s) => clay(b, lump(s * 30, 70, s * 62, 112, s * 66, 60), k.dark, 5)); clay(b, lump(-70, 10, -66, 66, 0, 88, 66, 66, 70, 10, 44, -20, -44, -20), k.fur, 9); both((s) => clay(b, ell(s * 28, 36, 31), k.belly, 5, 0.15)); face(b, m, 36, 28, 12); clay(b, lump(-9, 24, 9, 24, 0, 4), '#e3a02f', 3); both((s) => b.pen(bow(s * 8, 62, s * 34, 74, s * 60, 72), 6, k.dark)); for (let i = 0; i < 3; i++) b.pen(bow(-14 + i * 14 - 6, -6, -14 + i * 14, -12, -14 + i * 14 + 6, -6), 3, k.dark); },
  rabbit: (b, m, k) => { both((s) => { clay(b, move(lump(-13, -8, -17, 34, 0, 60, 17, 34, 13, -8), s * 28, 62, 1, m === 2 ? 0 : -s * 12), k.fur, 6); b.fill(move(lump(-6, 0, -8, 32, 0, 48, 8, 32, 6, 0), s * 28, 62, 1, m === 2 ? 0 : -s * 12), k.dark, { alpha: 0.7, blur: 2 }); }); clay(b, lump(-62, 20, -54, 62, 0, 78, 54, 62, 62, 20, 40, -14, 0, -20, -40, -14), k.fur, 8); face(b, m, 36, 27, 9); b.fill(ell(0, 20, 7, 5), k.dark); mouth(b, m, 10, 10); if (m !== 1) both((s) => b.fill(box(s * 4.5, -2, 8, 11, 2), '#ffffff')); cheeks(b, 40, 14, k.dark); },
  bear: (b, m, k) => { both((s) => { clay(b, ell(s * 52, 74, 23), k.fur, 6); b.fill(ell(s * 52, 72, 12), k.belly, { alpha: 0.8, blur: 2 }); }); clay(b, lump(-78, 22, -64, 72, 0, 88, 64, 72, 78, 22, 48, -18, 0, -24, -48, -18), k.fur, 9); clay(b, lump(-34, 6, -20, 28, 20, 28, 34, 6, 18, -14, -18, -14), k.belly, 5, 0.1); face(b, m, 46, 32, 8, true); b.fill(ell(0, 22, 11, 8), INK); shine(b, -3, 25, 3); mouth(b, m, 6, 11); cheeks(b, 54, 20); },
  bird: (b, m, k) => { clay(b, lump(-58, 8, -56, 56, 0, 84, 56, 56, 58, 8, 36, -20, -36, -20), k.fur, 8); b.pen(bow(-6, 82, 0, 100, 14, 104), 7, k.fur); clay(b, lump(-46, 16, -36, 46, -8, 36, 0, 28, 8, 36, 36, 46, 46, 16, 28, -14, -28, -14), k.belly, 4, 0); face(b, m, 30, 25, 9); if (m === 1 || m === 2) { clay(b, lump(-14, 16, 14, 16, 0, -14), '#5b5f6c', 4); b.fill(flat(-8, 10, 8, 10, 0, -4), '#8b2f2c'); } else clay(b, lump(-13, 18, 13, 18, 0, -6), '#5b5f6c', 4); cheeks(b, 40, 10); },
  turtle: (b, m, k) => { clay(b, lump(-54, 16, -48, 62, 0, 82, 48, 62, 54, 16, 32, -14, -32, -14), k.fur, 8); [[-30, 66, 8], [0, 74, 9], [28, 66, 7]].forEach(([x, y, r]) => b.fill(ell(x, y, r, r * 0.7), k.dark, { alpha: 0.6 })); face(b, m, 42, 28, 9); both((s) => b.pen(bow(s * 16, 58, s * 30, 60, s * 44, 54), 5, k.dark)); b.pen(ell(-4, 24, 1.6)[0], 2, k.dark, true); b.pen(ell(5, 24, 1.6)[0], 2, k.dark, true); mouth(b, m, 8, 20); both((s) => b.pen(bow(s * 42, 22, s * 38, 14, s * 40, 6), 3, k.dark + 'a0')); },
  fox: (b, m, k) => { both((s) => { clay(b, flat(s * 14, 66, s * 58, 118, s * 64, 44), k.fur, 6); b.fill(flat(s * 34, 70, s * 54, 102, s * 56, 58), k.dark, { alpha: 0.9, blur: 2 }); }); clay(b, lump(-74, 30, -50, 70, 0, 80, 50, 70, 74, 30, 34, -6, 0, -26, -34, -6), k.fur, 8); both((s) => clay(b, lump(s * 70, 28, s * 40, 30, s * 16, 14, s * 3, -20, s * 36, -4), k.belly, 4, 0)); face(b, m, 42, 28, 8); b.fill(ell(0, -8, 9, 7), INK); shine(b, -2, -6, 2.6); if (m === 1 || m === 2) b.fill(ell(0, -22, 8, 7), '#6b1f22'); else b.pen(bow(-12, -20, 0, -22, 14, -15), 3.4, INK); },
  granny: (b, m, k) => { clay(b, lump(-56, 10, -50, 56, 0, 74, 50, 56, 56, 10, 30, -18, -30, -18), k.fur, 8); both((s) => { clay(b, ell(s * 54, 58, 21), k.fur, 6); b.fill(ell(s * 54, 57, 11), '#d9a49a', { alpha: 0.8, blur: 2 }); }); clay(b, ell(0, 88, 22, 19), '#efe5da', 5); clay(b, lump(-42, 54, -20, 76, 20, 76, 42, 54, 0, 62), '#efe5da', 4, 0.1); roll(b, seg(-26, 92, 26, 84), 5, RED, 2); face(b, m, 34, 24, 7); both((s) => b.line(ell(s * 24, 34, 18)[0], 3.6, '#d9a53a', {}, true)); b.line(seg(-6, 35, 6, 35), 3.6, '#d9a53a'); b.fill(ell(0, 14, 8, 6), '#c96a62'); mouth(b, m, 3, 10); cheeks(b, 40, 10); },
  you: (b, m, k) => { clay(b, lump(-54, 14, -52, 58, 0, 80, 52, 58, 54, 14, 32, -20, -32, -20), k.fur, 8); clay(b, lump(-60, 34, -54, 74, 0, 96, 54, 74, 60, 34, 46, 46, 24, 58, -10, 52, -34, 58, -48, 44), k.dark, 6, 0.1); face(b, m, 30, 23, 8); mouth(b, m, 2, 11); cheeks(b, 36, 8); },
};
HEAD.magpie = HEAD.pie = HEAD.bird;
function guest(b: Brush, kind: string, mood: number): void {
  const k = LOOK[kind], dy = mood === 2 ? 6 : 0;
  if (kind === 'turtle') clay(b, lump(-96, -120, -88, -50, -40, -8, 40, -8, 88, -50, 96, -120), '#6d4a34', 9);
  clay(b, lump(-82, -124, -76, -62, -44, -28, 0, -22, 44, -28, 76, -62, 82, -124), k.cloth, 9);
  b.fill(lump(-34, -124, -30, -56, 0, -36, 30, -56, 34, -124), blend(k.cloth, '#fff0d0', 0.18), { alpha: 0.8, blur: 3 });
  clay(b, lump(-40, -30, 0, -44, 40, -30, 30, -18, 0, -28, -30, -18), blend(k.cloth, '#fff0d0', 0.55), 4);
  const q = b as unknown as { oy?: number }; void q; void dy;
  HEAD[kind](b, mood, k);
}
Object.keys(LOOK).forEach((kind) => { for (let m = 0; m < MOODS; m++) add(`g-${kind}-${m}`, 220, 260, (b) => guest(b, kind, m)); });
add('eyes', 100, 40, (b) => both((s) => { b.fill(ell(s * 26, 0, 13, 13), '#ffcf86', { alpha: 0.35, blur: 7 }); b.fill(ell(s * 26, 0, 9, 10), '#ffe7b8'); b.fill(ell(s * 26, 0, 4.5, 6), '#1c1008'); }));

// ── Room, table, pot ──
export const POT = { x: 0, y: 66, rx: 292, ry: 62, foot: -168 };
const cloths = [['#3a4c68', '#5b7192'], ['#8c3a2c', '#b8604a'], ['#55704e', '#82996f'], ['#c49a4a', '#e2c584']];
cloths.forEach(([a, c], n) => add('room-' + n, 1700, 1000, (b) => {
  b.fill(box(0, 0, 1700, 1000), grad(0, 500, 0, 0, '#3a261d', '#6b4630'));
  for (let x = -840; x < 860; x += 84) { b.line(seg(x, 500, x, 60), 5, '#2a1912', { alpha: 0.5, blur: 2 }); b.line(seg(x + 5, 500, x + 5, 60), 2, '#a8774e', { alpha: 0.3 }); }
  // A curtain over the door, a shelf, lanterns
  for (let i = 0; i < 5; i++) { const x = (i - 2) * 96; clay(b, flat(x - 47, 420, x + 47, 420, x + 44, 292 - (i % 2) * 6, x - 44, 292 + (i % 2) * 6), '#8c3a2c', 7); } b.line(seg(-262, 424, 262, 424), 10, '#2a1912'); [-1, 0, 1].forEach((i) => b.fill(ell(i * 192, 350, 24), '#f3e6cd', { alpha: 0.85 }));
  both((s) => { clay(b, box(s * 610, 250, 330, 16, 4), '#8a5a3c', 5); [[-120, 34, '#7da091'], [-60, 28, '#c98a4e'], [0, 40, '#e6d2ae'], [66, 30, '#8a5148'], [122, 36, '#6f8f86']].forEach(([x, r, q], i) => { const X = s * 610 + (x as number), R = r as number; clay(b, i % 2 ? lump(X - R * 0.7, 260, X - R, 282, X - R * 0.5, 306, X + R * 0.5, 306, X + R, 282, X + R * 0.7, 260) : lump(X - R * 0.5, 259, X - R, 290, X + R, 290, X + R * 0.5, 259), q as string, 5); }); b.fill(ell(s * 370, 380, 120), glow(s * 370, 380, 120, '#ffc56e90', '#ffc56e00')); clay(b, ell(s * 370, 380, 40, 48), '#e8a24c', 7); b.line(seg(s * 370, 500, s * 370, 428), 4, '#2a1912'); clay(b, box(s * 370, 428, 34, 9, 3), '#4a2e22', 2); clay(b, box(s * 370, 332, 34, 9, 3), '#4a2e22', 2); });
  b.fill(box(0, 60, 1700, 160), '#1c1008', { alpha: 0.35, blur: 60 });
  // The round table with a cloth woven of two threads
  clay(b, ell(0, -240, 900, 330), '#7a4c30', 16); const p = ell(0, -236, 840, 298); b.fill(p, a);
  b.within(p, () => { for (let i = -20; i < 21; i++) { b.line(seg(i * 74 + i * 2, 80, i * 104, -560), 20 + Math.abs(i % 2) * 8, c, { alpha: 0.32 }); } for (let i = 0; i < 9; i++) b.line(seg(-900, 40 - i * (44 + i * 5), 900, 40 - i * (44 + i * 5)), 14 + i * 2, c, { alpha: 0.32 }); b.line(p[0], 60, '#1c1008', { alpha: 0.4, blur: 34 }, true); }); b.line(p[0], 7, c, { alpha: 0.9 }, true);
  b.fill(ell(0, -196, 400, 90), '#1c1008', { alpha: 0.45, blur: 30 }); b.grain(0.07, 2.2);
}, 1));
add('pot', 760, 420, (b) => {
  const { y, rx, ry, foot } = POT, o = -20; // the picture's middle lies at -20
  const Y = (v: number): number => v - o;
  // The little stove with embers
  clay(b, lump(-190, Y(foot - 6), -160, Y(foot + 26), 160, Y(foot + 26), 190, Y(foot - 6), 150, Y(foot - 30), -150, Y(foot - 30)), '#4a3a34', 9); for (let i = -4; i < 5; i++) { b.fill(ell(i * 32, Y(foot - 6), 11, 8), '#ffb44c'); b.fill(ell(i * 32, Y(foot - 6), 20, 16), '#ff7a2c', { alpha: 0.5, blur: 8 }); }
  both((s) => clay(b, lump(s * (rx - 4), Y(y - 44), s * (rx + 58), Y(y - 26), s * (rx + 62), Y(y - 66), s * (rx - 6), Y(y - 84)), '#80523a', 7));
  const side: Pt[] = [...bow(-rx - 12, Y(y), -rx + 4, Y(y - 90), -rx + 70, Y(foot + 34), -170, Y(foot + 6)), ...bow(170, Y(foot + 6), rx - 70, Y(foot + 34), rx - 4, Y(y - 90), rx + 12, Y(y))];
  clay(b, [side], '#94603f', 14); b.within([side], () => { b.fill(lump(-rx - 30, Y(y + 10), -rx - 10, Y(y - 60), -120, Y(y - 118), 90, Y(y - 104), rx + 20, Y(y - 86), rx + 30, Y(y + 20)), '#7da091', { alpha: 0.95, blur: 1.5 }); [[-210, 118, 13], [-90, 130, 10], [30, 126, 12], [170, 112, 11]].forEach(([x, d, r]) => b.fill(ell(x, Y(y - d), r, r * 1.7), '#7da091')); b.fill(lump(-rx, Y(y - 10), -rx + 24, Y(y - 90), -rx + 50, Y(y - 80), -rx + 36, Y(y - 10)), '#ffffff', { alpha: 0.22, blur: 8 }); });
  clay(b, ell(0, Y(y), rx + 18, ry + 16), '#a3704c', 8); b.fill(ell(0, Y(y), rx, ry), '#2a1a14'); b.grain(0.05, 2);
}, 1.3);
const soups = ['#c79a62', '#dcb63c', '#c8412a', '#d98a5a', '#6f9a98'];
soups.forEach((c, n) => add('soup-' + n, 620, 150, (b) => { const p = ell(0, 0, POT.rx, POT.ry); b.fill(p, c); b.within(p, () => { b.fill(ell(0, 26, POT.rx * 0.9, 30), blend(c, '#fff4d0', 0.5), { alpha: 0.4, blur: 16 }); for (let i = 0; i < 16; i++) { const x = (noise(i, 3) - 0.5) * 500, y = (noise(i, 8) - 0.5) * 90, r = 5 + noise(i, 5) * 10; b.line(ell(x, y, r, r * 0.45)[0], 2, blend(c, '#fff4d0', 0.65), { alpha: 0.7 }, true); } b.line(p[0], 16, '#2a1a14', { alpha: 0.5, blur: 8 }, true); }); }, 1.2));
add('split', 60, 150, (b) => { const p = [curve(seg(-9, 62, 9, 24, -9, -24, 9, -62))][0]; b.line(p, 16, '#5a3a28'); b.line(p, 9, '#a3704c', { dy: 2 }); });
add('lid', 700, 240, (b) => { clay(b, lump(-POT.rx - 14, -62, -230, 12, -90, 52, 90, 52, 230, 12, POT.rx + 14, -62, 150, -92, -150, -92), '#94603f', 14); b.within(lump(-POT.rx - 14, -62, -230, 12, -90, 52, 90, 52, 230, 12, POT.rx + 14, -62, 150, -92, -150, -92), () => b.fill(ell(0, 40, 220, 44), '#7da091', { alpha: 0.95, blur: 2 })); clay(b, lump(-40, 46, -46, 78, 0, 92, 46, 78, 40, 46), '#80523a', 7); b.fill(ell(-120, 26, 44, 9, 16), '#ffffff', { alpha: 0.3, blur: 5 }); }, 1.3);
add('night', 1700, 1000, (b) => { b.fill(box(0, 0, 1700, 1000), (x, y) => { const d = Math.hypot(x / 1.5, y + 150) / 250, k = Math.max(0, 1 - d), g = k * k; return [(21 + 175 * g) / 255, (14 + 66 * g) / 255, (12 + 14 * g) / 255, 0.955 - 0.42 * g]; }); }, 0.5);
add('ember', 520, 90, (b) => { b.fill(ell(0, 0, 250, 40), '#ff7a2c', { alpha: 0.5, blur: 18 }); for (let i = -5; i < 6; i++) b.fill(ell(i * 32, 0, 10, 6), '#ffd07a', { blur: 2 }); }, 1);
add('hand', 130, 260, (b) => { const p = lump(-24, 126, -20, 20, -30, -20, -30, -60, -20, -70, -14, -40, -10, -84, 0, -88, 4, -46, 12, -82, 22, -78, 18, -34, 30, -56, 38, -48, 26, -6, 20, 24, 24, 126); b.fill(p, '#ff9a4c', { alpha: 0.4, blur: 5, dy: -3 }); b.fill(p, '#0d0807'); });
add('lump', 70, 60, (b) => { const p = lump(-24, -4, -14, 18, 12, 20, 26, 0, 12, -20, -14, -18); b.fill(p, '#ff9a4c', { alpha: 0.5, blur: 4, dy: -3 }); b.fill(p, '#0d0807'); });
add('ring', 200, 60, (b) => { b.line(ell(0, 0, 88, 22)[0], 5, '#ffe2a8', { alpha: 0.9 }, true); b.line(ell(0, 0, 60, 14)[0], 3, '#ffe2a8', { alpha: 0.6 }, true); });
add('steam', 120, 160, (b) => { b.fill(lump(-20, -60, -36, -20, -18, 10, -30, 50, 0, 66, 24, 40, 14, 4, 34, -26, 16, -62), '#fff6e6', { alpha: 0.5, blur: 16 }); }, 0.8);
add('puff', 620, 460, (b) => { const p = lump(-150, -190, -190, -110, -280, -60, -260, 50, -180, 80, -160, 180, -40, 200, 40, 170, 130, 205, 200, 130, 270, 90, 280, -30, 210, -90, 160, -190, 0, -160); clay(b, p, '#8f8378', 20); clay(b, move(p, 0, 4, 0.8), '#b3a698', 16, 0.1); both((s) => { b.line(move([seg(-26, 26, 26, -26)], s * 74, 40)[0], 15, INK); b.line(move([seg(-26, -26, 26, 26)], s * 74, 40)[0], 15, INK); }); b.pen(bow(-60, -60, -30, -40, 0, -62, 30, -40, 60, -60), 13, INK); }, 1.2);
add('bowl', 150, 110, (b) => { b.fill(ell(0, -38, 52, 9), '#1c1008', { alpha: 0.35, blur: 6 }); clay(b, lump(-62, 16, 62, 16, 38, -38, -38, -38), '#7da091', 7); clay(b, ell(0, 16, 63, 16), '#5c7d70', 4, 0); });
soups.forEach((c, n) => add('fill-' + n, 130, 40, (b) => { b.fill(ell(0, 0, 54, 12), c); b.fill(ell(-10, 3, 24, 4), '#fff4d0', { alpha: 0.45, blur: 3 }); }));
add('dish', 150, 90, (b) => { b.fill(ell(0, -14, 66, 20), '#1c1008', { alpha: 0.4, blur: 7 }); clay(b, ell(0, 0, 68, 27), '#d9c39a', 6); b.fill(ell(0, 2, 52, 18), '#b99e74', { alpha: 0.7, blur: 2 }); });
add('spoon', 90, 170, (b) => { roll(b, seg(0, 76, 0, -10), 10, '#a3683c', 3); clay(b, ell(0, -42, 26, 32), '#a3683c', 6); b.fill(ell(0, -40, 17, 22), '#6b3d26', { alpha: 0.8, blur: 3 }); });

// ── Signs of the four tastes: colour and form together ──
const SIGN = [(r: number): Path => ell(0, 0, r), (r: number): Path => flat(-r * 1.08, -r * 0.84, 0, r * 1.05, r * 1.08, -r * 0.84), (r: number): Path => box(0, 0, r * 1.75, r * 1.75, r * 0.3), (r: number): Path => box(0, 0, r * 2.2, r * 1.05, r * 0.3)];
SIGN.forEach((f, t) => { add('t-' + t, 64, 64, (b) => { b.fill(f(26), CREAM); clay(b, f(20), TASTE[t], 4, 0); }, 2); });
add('t-4', 64, 64, (b) => { b.fill(ell(0, 0, 28), CREAM); [0, 1, 2, 3].forEach((t) => b.fill(move(SIGN[t](8), [-10, 10, -10, 10][t], [10, 10, -10, -10][t]), TASTE[t])); }, 2);

// ── Small things ──
add('ticket', 76, 60, (b) => { const p = move(box(0, 0, 60, 38, 5), 0, 0, 1, -8); clay(b, p, '#e8b64e', 4); b.line(move([seg(12, -17, 12, 17)], 0, 0, 1, -8)[0], 2.4, '#9a6a1e', { alpha: 0.8 }); b.fill(ell(-8, 1, 9), RED); }, 2);
add('tick', 56, 56, (b) => { b.fill(ell(0, 0, 25), GREEN); b.line(seg(-11, 0, -3, -9, 13, 10), 7, CREAM); }, 2);
add('cross', 56, 56, (b) => { b.fill(ell(0, 0, 25), RED); b.line(seg(-9, -9, 9, 9), 7, CREAM); b.line(seg(-9, 9, 9, -9), 7, CREAM); }, 2);
add('finger', 76, 90, (b) => { const p = lump(-9, 40, 4, 40, 6, 8, 24, 6, 28, -20, 14, -40, -14, -38, -28, -14, -20, -4, -9, 0); b.fill(p, '#1c1008', { alpha: 0.5, blur: 5, dy: -3 }); clay(b, p, '#f3d2a8', 4, 0); }, 2);
add('select', 156, 156, (b) => b.line(ell(0, 0, 68)[0], 8, '#ffd98a', {}, true), 1.4);
add('lock', 60, 70, (b) => { b.line([...bow(-14, 4, -14, 24, 0, 30, 14, 24, 14, 4)], 7, '#c9b48c'); clay(b, box(0, -10, 44, 34, 6), '#8a6f52', 4); });
add('ladle', 120, 120, (b) => { roll(b, seg(-4, -14, 40, 48), 10, '#a3683c', 3); clay(b, lump(-46, -10, 8, -10, 0, -42, -36, -42), '#7d8a92', 5); b.fill(ell(-19, -10, 26, 7), '#c8412a'); });
add('memo', 120, 120, (b) => { clay(b, move(box(0, 0, 66, 84, 5), 0, 0, 1, 6), CREAM, 5); for (let i = 0; i < 4; i++) b.line(move([seg(-22, 24 - i * 16, 22 - (i % 2) * 12, 24 - i * 16)], 0, 0, 1, 6)[0], 4, i % 2 ? RED : FAINT); });
add('cup', 120, 120, (b) => { clay(b, box(0, 0, 92, 84, 6), '#8a5a3c', 6); b.fill(box(0, 18, 76, 30, 3), '#4a2e22'); b.fill(box(0, -20, 76, 30, 3), '#4a2e22'); [[-22, 14, '#7da091'], [16, 14, '#e6d2ae'], [-14, -24, '#c9573f'], [22, -24, '#e8b64e']].forEach(([x, y, c]) => clay(b, lump((x as number) - 8, (y as number) - 9, (x as number) - 14, (y as number) + 10, (x as number) + 14, (y as number) + 10, (x as number) + 8, (y as number) - 9), c as string, 3)); });
add('mat', 120, 120, (b) => { clay(b, ell(0, -4, 52, 34), '#b98a4e', 6); for (const r of [40, 28, 16, 5]) b.line(ell(0, -4, r, r * 0.65)[0], 4, '#8a5f2e', { alpha: 0.7 }, true); });
cloths.forEach(([a, c], n) => add('cloth-' + n, 120, 120, (b) => { const p = move(box(0, 0, 84, 84, 6), 0, 0, 1, 8); clay(b, p, a, 5); b.within(p, () => { for (let i = -3; i < 4; i++) { b.line(seg(-60, i * 22, 60, i * 22 + 16), 7, c, { alpha: 0.55 }); b.line(seg(i * 22, 60, i * 22 - 16, -60), 7, c, { alpha: 0.55 }); } }); }));
add('i-pause', 44, 44, (b) => both((s) => b.fill(box(s * 9, 0, 10, 32, 3), CREAM)), 2);
add('i-back', 44, 44, (b) => b.fill(flat(-16, 0, 12, 18, 12, -18), CREAM), 2);
add('i-next', 44, 44, (b) => b.fill(flat(16, 0, -12, 18, -12, -18), CREAM), 2);
add('spark', 24, 24, (b) => b.fill(ell(0, 0, 10), glow(0, 0, 10, '#ffd98a', '#ff7a2c00')), 1.5);

const TINT: Record<string, string> = { red: '#ab3524', wood: '#6b4a36', blue: '#33475f', green: '#446a4c', off: '#6f665e', night: '#2b1d18' };
export class Art {
  private tool: { write(name: string, p: PixelData, size?: { width: number; height: number }): string }; private made = new Set<string>();
  constructor(ctx: Ctx) { this.tool = paint(ctx) as unknown as Art['tool']; for (const f of FILES) this.made.add(f); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string { if (!this.made.has(name)) { const b = new Brush(w, h, k); draw(b); this.tool.write(name, b.pixels(), { width: w, height: h }); this.made.add(name); } return name; }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  /** A slab of clay or paper pressed flat, with a pinched rim. */
  sheet(w: number, h: number, color = PAPER): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 24, h + 24, w * h > 200000 ? 1 : 1.4, (b) => { const p = box(0, 0, w, h, Math.min(18, h / 3)); b.fill(p, '#120a07', { alpha: 0.45, blur: 8, dy: -5 }); b.fill(p, color); b.within(p, () => { b.line(p[0], 7, '#ffffff', { alpha: 0.45, blur: 3, dy: -3 }, true); b.line(p[0], 8, '#4a2e1c', { alpha: 0.35, blur: 4, dy: 3 }, true); }); b.grain(0.05, 2.2); }); }
  /** A sign board over a shop: lacquer, a thin golden frame, two nails. */
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 16, h + 18, 1.4, (b) => { const c = TINT[kind], p = box(0, 0, w, h, 10), q = box(0, 0, w - 16, h - 16, 6); b.fill(p, '#120a07', { alpha: 0.5, blur: 6, dy: -5 }); b.fill(p, grad(0, h / 2, 0, -h / 2, blend(c, '#ffe0b0', 0.16), blend(c, '#160c08', 0.18))); b.within(p, () => { for (let i = 0; i < 5; i++) b.line(seg(-w / 2, h * (0.4 - i * 0.2), w / 2, h * (0.4 - i * 0.2) + (noise(i, w) - 0.5) * 10), 2, '#160c08', { alpha: 0.18, blur: 1 }); b.line(p[0], 5, '#fff0d0', { alpha: 0.35, blur: 2, dy: -2 }, true); }); b.line(q[0], 2.6, kind === 'off' ? '#a59a8c' : '#d9a953', { alpha: 0.95 }, true); }); }
}
export const FACES0 = ['cat', 'owl', 'rabbit', 'bear', 'fox', 'turtle'] as const;
