// Pull One Nail, every picture of the game. Each has a name, a size on screen and a way to paint it.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting:
// nothing else has to change.
//
// The look: an old flat in the afternoon, ink lines of uneven width over dull warm colours, grain of plaster.

import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { blend, box, Brush, curve, ell, glow, grad, move, poly, type Pt } from './brush';
import { add, ART, bar, bow, CREAM, digit, ENAMEL, INK, lump, MUSTARD, PLUM, SAGE, seg, TEAL, TOMATO } from './art-kit';
import './art-pictures';
import './art-people';
import { FILES } from './files';
import { mustFall, type Task } from './rules';

export { ART, CREAM, ENAMEL, INK, MUSTARD, PLUM, TEAL, TOMATO };

// ── The walls ──
const PAPER: [string, string, string][] = [
  ['#b9c6a4', '#a7b793', '#d8dcc0'], ['#e2c08f', '#d5ad78', '#f0d9b2'], ['#a9bcc0', '#94abb1', '#cfdcdb'],
  ['#d9a48f', '#cc9280', '#efc8b4'], ['#c3b0c4', '#b19cb4', '#dfd1de'], ['#c9bf8e', '#b8ad78', '#e4dcb6'],
];
const MOTIF: ((b: Brush, x: number, y: number, d: string, l: string) => void)[] = [
  (b, x, y, d, l) => { b.fill(move(lump(0, 20, 9, 4, 0, -14, -9, 4), x, y, 1, 24), d); b.fill(move(lump(0, 16, 7, 3, 0, -12, -7, 3), x + 16, y - 6, 1, -40), l); b.line(bow(x - 6, y - 24, x + 4, y - 6, x + 2, y + 16), 1.6, d); },
  (b, x, y, d, l) => { for (let i = 0; i < 5; i++) b.fill(move(ell(0, 12, 6, 9), x, y, 1, i * 72), i % 2 ? d : l); b.fill(ell(x, y, 5), d); },
  (b, x, y, d, l) => { b.line(bow(x - 24, y, x - 12, y + 12, x, y, x + 12, y - 12, x + 24, y), 4, d); b.fill(ell(x, y + 18, 4), l); },
  (b, x, y, d, l) => { for (let i = -2; i <= 2; i++) b.line(seg(x, y - 16, x + i * 11, y + 18 - Math.abs(i) * 5), 3, i % 2 ? d : l); },
  (b, x, y, d, l) => { b.line([...ell(x, y, 15)[0], ell(x, y, 15)[0][0]], 3, d); b.fill(ell(x, y, 6), l); },
  (b, x, y, d, l) => { b.fill(poly([x, y + 22], [x + 14, y], [x, y - 22], [x - 14, y]), d, { alpha: 0.6 }); b.fill(poly([x, y + 11], [x + 7, y], [x, y - 11], [x - 7, y]), l); },
];
export const WALLS = PAPER.length;
PAPER.forEach(([base, dark, light], n) => add('wall-' + n, 760, 1440, (b) => {
  b.fill(box(0, 0, 760, 1440), grad(-300, 700, 300, -500, blend(base, '#ffffff', 0.14), base, blend(base, INK, 0.1)));
  for (let i = -4; i <= 4; i++) b.fill(box(i * 96, 0, 40, 1440), light, { alpha: 0.13 });
  for (let j = -1; j < 14; j++) for (let i = -4; i <= 4; i++) MOTIF[n](b, i * 96 + (j % 2 ? 48 : 0), 690 - j * 88, dark, light);
  // Afternoon light through a window with four panes.
  for (const [x, y] of [[-80, 250], [70, 200], [-80, 60], [70, 10]]) b.fill(poly([x - 66, y + 88], [x + 66, y + 44], [x + 66, y - 88], [x - 66, y - 44]), '#fff3c4', { blur: 26, alpha: 0.34 });
  // Where another picture once hung, and where the damp was.
  b.fill(box(-262, 330, 120, 150, 3), light, { alpha: 0.28, blur: 4 });
  b.fill(lump(240, 640, 330, 560, 300, 430, 380, 700), '#7a6242', { alpha: 0.12, blur: 30 });
  // Panelling, skirting and floor.
  b.fill(box(0, -470, 760, 500), INK, { alpha: 0.28, blur: 16 });
  b.fill(box(0, -480, 760, 480), grad(0, -240, 0, -720, '#a9764a', '#8a5a3a'));
  for (let i = -3; i <= 3; i++) {
    const x = i * 118;
    b.fill(box(x, -430, 92, 260, 6), '#7a4c31'); b.fill(box(x + 2, -433, 86, 254, 5), grad(x - 40, 0, x + 40, 0, '#b58153', '#a06c44'));
    b.pen(seg(x - 40, -306, x + 40, -306), 2, '#d6a878'); b.pen(seg(x + 42, -306, x + 42, -556), 2, '#6a4029');
  }
  b.fill(box(0, -244, 760, 26), grad(0, -230, 0, -258, '#c8955f', '#8f5f3c')); b.pen(seg(-380, -258, 380, -258), 3, INK, false, n);
  b.fill(box(0, -668, 760, 130), grad(0, -600, 0, -720, '#6d4a38', '#57382c'));
  for (let i = -5; i <= 5; i++) b.pen(seg(i * 62, -604, i * 92, -720), 2, '#472c23');
  b.pen(seg(-380, -603, 380, -603), 4, INK);
  b.grain(0.07, 26).grain(0.05, 1.6);
}, 1));

// ── Rope, nails, bead ──
export const ROPES: [string, string, string][] = [['#f4ead0', '#cdb98f', '#6d5636'], ['#d8b06c', '#a77a3b', '#55391b'], ['#d8604a', '#a43a2e', '#541c18'], ['#5d86a6', '#38607f', '#1c3346'], ['#c7e6dc', '#86b9ad', '#2f5c57']];
const rope = (b: Brush, light: string, dark: string, edge: string): void => {
  b.fill(box(0, 0, 14, 9.6), edge);
  b.fill(box(0, 0, 14, 6.6), light);
  b.within(box(0, 0, 14, 6.6), () => { for (let i = -2; i <= 2; i++) b.line(seg(i * 5 - 3, -4, i * 5 + 2, 4), 2, dark); });
};
const faded = '#8f897f';
ROPES.forEach(([light, dark, edge], n) => {
  add('rope-' + n, 10, 10, (b) => rope(b, light, dark, edge), 3);
  add(`rope-${n}-begun`, 10, 10, (b) => rope(b, blend(light, faded, 0.6), blend(dark, faded, 0.6), blend(edge, faded, 0.3)), 3);
  add(`rope-${n}-lit`, 10, 10, (b) => rope(b, '#fff2a0', '#f0b52e', '#7a4a10'), 3);
});
ENAMEL.forEach((c, n) => add('nail-' + n, 50, 50, (b) => {
  b.fill(ell(3, -5, 19), INK, { alpha: 0.4, blur: 5 });
  b.shape(ell(0, 0, 19), glow(-6, 7, 28, blend(c, '#ffffff', 0.45), c, blend(c, INK, 0.35)), INK, 3, n);
  b.line(bow(-11, 7, -6, 12, 1, 13.5), 2.6, '#ffffffc8');
  digit(b, n, 0, -0.5, 0.86, INK); digit(b, n, 0, 0.6, 0.86, '#fffaf0');
}, 3));
add('hole', 36, 36, (b) => { b.fill(ell(0, 0, 9), '#fff8e8', { alpha: 0.5, blur: 3 }); b.shape(lump(-6, 0, -2, 6, 5, 4, 6, -3, 0, -6), '#4a342c', INK, 2); b.pen(seg(6, 3, 13, 7), 1.6, INK); b.pen(seg(-5, -4, -12, -9), 1.4, INK); }, 3);
add('halo', 96, 96, (b) => { b.fill(ell(0, 0, 46), glow(0, 0, 46, '#ffe98acc', '#ffe98a66', '#ffe98a00')); });
add('bead', 58, 58, (b) => {
  b.fill(ell(2, -5, 20), INK, { alpha: 0.4, blur: 5 });
  b.shape(ell(0, 0, 21), glow(-7, 8, 32, '#ffd98c', '#e08a3a', '#a5531f'), INK, 3);
  b.fill(ell(0, 0, 6), INK); b.line(bow(-13, 6, -8, 13, 0, 15), 3, '#fff4d8d0');
}, 3);
add('ring', 20, 20, (b) => bar(b, [...ell(0, 0, 6)[0], ell(0, 0, 6)[0][0]], 1.6, '#d9b25c', 2), 3);

// ── The picture frames ──
const frame = (b: Brush, light: string, mid: string, dark: string): void => {
  b.fill(box(6, -10, 256, 192, 4), INK, { alpha: 0.42, blur: 14 });
  b.shape(box(0, 0, 256, 196, 5), grad(-120, 90, 120, -90, light, mid, dark), INK, 4);
  for (const [x, y] of [[-128, 98], [128, 98], [128, -98], [-128, -98]]) b.pen(seg(x, y, x * 0.8, y * 0.74), 2.4, dark);
  b.pen(box(0, 0, 232, 172, 4)[0], 2, light, true, 3); b.shape(box(0, 0, 208, 148, 2), CREAM, INK, 3, 5);
  b.grain(0.08, 3, 6);
};
add('frame', 280, 226, (b) => frame(b, '#c98d5a', '#a3683f', '#7c4a2e'));
add('frame-gold', 280, 226, (b) => { frame(b, '#ffe89a', '#e2ac3a', '#b0781d'); for (const [x, y] of [[-116, 86], [116, 86], [116, -86], [-116, -86]]) b.shape(ell(x, y, 9), glow(x - 2, y + 3, 10, '#fff3b8', '#dfa22e'), INK, 2); });

// ── Pillows and feathers ──
const cushion = (b: Brush, x: number, y: number, w: number, h: number, c: string, turn: number, trim: string): void => {
  const p = move(lump(-w / 2, -h / 2, -w * 0.46, 0, -w / 2, h / 2, 0, h * 0.58, w / 2, h / 2, w * 0.47, 0, w / 2, -h / 2, 0, -h * 0.54), x, y, 1, turn), crease = blend(c, INK, 0.45);
  b.fill(p, INK, { alpha: 0.35, blur: 12, dy: -6 });
  b.shape(p, glow(x - w * 0.2, y + h * 0.4, w * 0.8, blend(c, '#ffffff', 0.4), c, blend(c, INK, 0.28)), INK, 3.6, x);
  const at = (...q: number[]): Pt[] => curve(move([seg(...q)], x, y, 1, turn)[0]);
  b.pen(at(-w * 0.44, h * 0.38, -w * 0.2, h * 0.16, -w * 0.08, h * 0.12), 2.2, crease);
  b.pen(at(w * 0.44, -h * 0.36, w * 0.22, -h * 0.16, w * 0.1, -h * 0.14), 2.2, crease);
  b.shape(ell(x, y, 7), trim, INK, 2.4);
};
add('pillows-back', 620, 190, (b) => { cushion(b, -190, 6, 200, 118, TEAL, 8, MUSTARD); cushion(b, 190, 2, 210, 120, PLUM, -7, CREAM); cushion(b, 0, 14, 230, 126, MUSTARD, 2, TOMATO); });
add('pillows-front', 680, 170, (b) => { cushion(b, -232, -8, 190, 104, '#d98a72', -6, CREAM); cushion(b, 236, -10, 190, 104, SAGE, 7, TOMATO); cushion(b, 0, -14, 300, 110, CREAM, 0, TEAL); });
add('feather', 34, 16, (b) => { b.shape(lump(-13, 0, -2, 6, 12, 3, 14, 0, 4, -5), '#fffaf0', '#a8957c', 1.6); b.pen(seg(-16, -1, 10, 1), 1.4, '#a8957c'); });

// ── Paper, buttons, small signs ──
const sheet = (b: Brush, w: number, h: number, c: string, r: number): void => {
  const p = box(0, 3, w, h, r);
  b.fill(p, INK, { alpha: 0.4, blur: 14, dy: -7 }); b.fill(p, grad(0, h / 2, 0, -h / 2, blend(c, '#ffffff', 0.35), c)); b.grain(0.045, 9).grain(0.03, 1.4); b.pen(p[0], 3.6, INK, true, w);
};
const button = (b: Brush, w: number, h: number, c: string): void => {
  const a = w - 12, t = h - 16, r = Math.min(26, t * 0.42), top = box(0, 4, a, t - 4, r);
  b.fill(box(0, 0, a, t, r), INK, { alpha: 0.4, blur: 9, dy: -8 });
  b.fill(box(0, -3, a, t, r), blend(c, INK, 0.45)); b.fill(top, grad(0, t / 2, 0, -t / 2, blend(c, '#ffffff', 0.26), c, blend(c, INK, 0.12)));
  b.within(top, () => { b.grain(0.06, 3, 7); b.line(bow(-a / 2 + r, t / 2 - 4, 0, t / 2 - 3, a / 2 - r, t / 2 - 5), 3, '#ffffff', { alpha: 0.35 }); });
  b.pen(box(0, 1, a, t + 3, r)[0], 3.4, INK, true, w + h);
};
export const BUTTONS: Record<string, string> = { red: TOMATO, teal: TEAL, gold: MUSTARD, wood: '#a4663c', plum: PLUM };
add('i-pause', 44, 44, (b) => { b.line(seg(-8, -12, -8, 12), 8, CREAM); b.line(seg(8, -12, 8, 12), 8, CREAM); });
add('spool', 54, 60, (b) => { b.shape(box(0, 0, 30, 34, 3), grad(-14, 0, 14, 0, '#fff4d6', '#d8c296'), INK, 3); for (let i = -2; i <= 2; i++) b.pen(seg(-14, i * 6 - 2, 14, i * 6 + 2), 1.8, '#a98f5e'); for (const y of [20, -20]) b.shape(box(0, y, 42, 9, 4), '#a4663c', INK, 3); });
add('hat', 60, 60, (b) => { b.shape(ell(0, -13, 26, 6), '#33302f', INK, 3); b.shape(box(0, 6, 32, 34, 3), '#4a4543', INK, 3); b.fill(box(0, -5, 31, 8), TOMATO); b.line(bow(-10, 16, -10, 10, -9, 4), 2.6, '#ffffff70'); });
add('tick', 34, 34, (b) => { b.shape(ell(0, 0, 14), '#5a9a5c', INK, 2.4); b.line(seg(-6, 0, -1.5, -5.5, 7, 6), 4, '#fffdf4'); }, 3);
add('cross', 34, 34, (b) => { b.shape(ell(0, 0, 14), '#c04436', INK, 2.4); b.line(seg(-5, -5, 5, 5), 4, '#fffdf4'); b.line(seg(-5, 5, 5, -5), 4, '#fffdf4'); }, 3);
add('lock', 50, 56, (b) => { bar(b, bow(-11, 4, -11, 18, 0, 23, 11, 18, 11, 4), 4.4, '#c9c0b4'); b.shape(box(0, -8, 36, 28, 6), MUSTARD, INK, 3); b.fill(ell(0, -5, 4), INK); b.line(seg(0, -6, 0, -14), 3.4, INK); });
add('hand', 60, 60, (b) => { b.shape(lump(-6, 24, 0, 28, 6, 22, 6, 4, 18, 2, 22, -6, 16, -24, -6, -26, -18, -10, -20, 0, -12, 0, -6, -4), CREAM, INK, 3); });
for (const [n, c] of ENAMEL.entries()) for (const d of ['r', 'l']) add(`step-${n}${d}`, 40, 46, (b) => {
  b.shape(box(0, 0, 34, 40, 8), blend(c, '#ffffff', 0.12), INK, 2.6, n); digit(b, n, 0, 7, 0.74, '#fffaf0');
  const s = d === 'r' ? 1 : -1; b.line(seg(-9 * s, -11, 7 * s, -11), 3.2, '#fffaf0'); b.line(seg(3 * s, -6.5, 9 * s, -11, 3 * s, -15.5), 3.2, '#fffaf0');
}, 3);
/** One way of pulling and what must come of it. */
const card = (b: Brush, t: Task, gone: number): void => {
  const fall = mustFall(t, gone), c = fall ? '#f0a58c' : '#dfe3c4';
  b.fill(box(0, 1, 82, 78, 9), INK, { alpha: 0.35, blur: 6, dy: -3 }); b.shape(box(0, 1, 82, 78, 9), grad(0, 40, 0, -40, blend(c, '#ffffff', 0.45), c), INK, 2.6, gone);
  for (let i = 0; i < t.nails; i++) {
    const x = (i - (t.nails - 1) / 2) * 18.5;
    if (gone >> i & 1) { b.pen(ell(x, 25, 6)[0], 1.8, '#8a7a6c', true); b.line(seg(x - 6, 19, x + 6, 31), 2.8, INK); b.line(seg(x - 6, 31, x + 6, 19), 2.8, INK); } else b.shape(ell(x, 25, 7), ENAMEL[i], INK, 2, i);
  }
  if (fall) {
    b.shape(move(box(0, 0, 32, 23, 2), 6, -10, 1, -22), '#c98d5a', INK, 2.4); b.fill(move(box(0, 0, 21, 12, 1), 6, -10, 1, -22), CREAM);
    b.line(seg(-22, 9, -22, -18), 3.6, TOMATO); b.line(seg(-29, -11, -22, -20, -15, -11), 3.6, TOMATO); b.pen(bow(-22, -31, 0, -28, 22, -31), 3, INK);
  } else { b.pen(seg(-13, -5, 0, 11, 13, -5), 2, INK); b.shape(box(0, -14, 34, 24, 2), '#c98d5a', INK, 2.4); b.fill(box(0, -14, 23, 13, 1), CREAM); }
};

/** Paints what is needed when it is needed; a painting stays until the game ends. */
const made = new Set<string>();
export class Art {
  private tool;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  private make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string {
    if (FILES.includes(name) || made.has(name)) return name;
    const b = new Brush(w, h, k);
    draw(b);
    this.tool.write(name, b.pixels(), { width: w, height: h });
    made.add(name);
    return name;
  }
  need(name: string): string { const a = ART[name]; return this.make(name, a.w, a.h, a.k, a.draw); }
  sheet(w: number, h: number, color = '#f3e2be', r = 22): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 40, h + 40, w * h > 200000 ? 1.25 : 2, (b) => sheet(b, w, h, color, r)); }
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 12, h + 12, 2, (b) => button(b, w, h, BUTTONS[kind])); }
  card(t: Task, gone: number): string { return this.make(`card-${t.nails}-${gone}-${mustFall(t, gone) ? 'fall' : 'hold'}`, 92, 90, 2.5, (b) => card(b, t, gone)); }
}
