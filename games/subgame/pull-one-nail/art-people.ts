// Pull One Nail, the people of the house: head and shoulders before a coloured ground, calm and glad.

import { blend, box, Brush, ell, glow, grad, poly } from './brush';
import { add, bar, bow, CREAM, INK, lump, MUSTARD, PLUM, SAGE, seg, TEAL, TOMATO } from './art-kit';

const eyes = (b: Brush, glad: boolean, y = 2, gap = 17): void => {
  for (const s of [-1, 1]) {
    const x = s * gap;
    if (glad) b.line(bow(x - 7, y - 1, x, y + 6, x + 7, y - 1), 3.6, INK);
    else { b.fill(ell(x, y, 4.2, 5.2), INK); b.fill(ell(x - 1.4, y + 1.8, 1.5), '#ffffff'); }
  }
};
const mouth = (b: Brush, glad: boolean, y: number, w: number): void => {
  if (glad) b.shape([bow(-w, y + 3, 0, y + 1, w, y + 3, w * 0.6, y - 8, 0, y - 11, -w * 0.6, y - 8)], '#8a2f2a', INK, 2.4);
  else b.line(bow(-w, y, 0, y - 3, w, y), 3.4, INK);
};
const cheeks = (b: Brush, y = -11): void => { for (const s of [-1, 1]) b.fill(ell(s * 28, y, 8, 5.5), '#e0705a', { alpha: 0.4, blur: 4 }); };
const body = (b: Brush, coat: string): void => { b.shape(lump(-68, -104, -58, -62, -26, -46, 26, -46, 58, -62, 68, -104), grad(0, -46, 0, -100, blend(coat, '#ffffff', 0.15), coat), INK, 4); };
const head = (b: Brush, skin: string, w = 42, h = 46): void => {
  b.shape(box(0, -46, 24, 24, 8), blend(skin, INK, 0.14), INK, 3);
  for (const s of [-1, 1]) b.shape(ell(s * w, -4, 8, 11), skin, INK, 3);
  b.shape(ell(0, 0, w, h), glow(-10, 14, 70, blend(skin, '#ffffff', 0.25), skin, blend(skin, '#b0603a', 0.25)), INK, 4);
};

const PEOPLE: Record<string, [ground: string, draw: (b: Brush, glad: boolean) => void]> = {
  landlady: ['#e6cf9a', (b, g) => {
    const hair = '#8a4a34';
    b.shape(ell(0, 66, 20, 16), hair, INK, 3.6); b.shape(lump(-50, 4, -46, 44, 0, 62, 46, 44, 50, 4, 0, 20), hair, INK, 3.6); body(b, PLUM); head(b, '#f0c6a0');
    b.shape(lump(-42, 12, -30, 42, 0, 46, 30, 42, 42, 12, 20, 28, -20, 30), hair, INK, 3);
    for (const s of [-1, 1]) { b.line(bow(s * 9, 13, s * 18, 17, s * 27, 11), 4, INK); b.shape(ell(s * 44, -20, 5, 7), MUSTARD, INK, 2.2); }
    eyes(b, g); mouth(b, g, -21, 9); cheeks(b);
    for (let i = -3; i <= 3; i++) b.shape(ell(i * 10, -58 - (3 - Math.abs(i)) * 3, 5.6), CREAM, INK, 2);
  }],
  girl: ['#a9cfc6', (b, g) => {
    const hair = '#3f2c2c';
    for (const s of [-1, 1]) { b.shape(lump(s * 44, 24, s * 70, 30, s * 72, -8, s * 58, -34, s * 46, -6), hair, INK, 3.6); b.shape(ell(s * 48, 22, 6), TOMATO, INK, 2.6); }
    body(b, MUSTARD); head(b, '#f6cfa9', 42, 42); b.shape(lump(-44, 6, -36, 40, 0, 50, 36, 40, 44, 6, 30, 20, 8, 14, -14, 20, -30, 16), hair, INK, 3);
    eyes(b, g, -4, 18); mouth(b, g, -22, 8); cheeks(b, -16); b.pen(bow(-4, -11, 0, -14, 4, -11), 2.4, INK);
  }],
  pianist: ['#d8b0a0', (b, g) => {
    const hair = '#3a343c';
    b.shape(lump(-52, -30, -54, 26, -26, 58, 26, 58, 54, 26, 52, -30, 0, -20), hair, INK, 3.6); body(b, '#4a5a78'); head(b, '#e8b892', 38, 46);
    b.shape(lump(-40, 8, -34, 42, 6, 52, 36, 40, 40, 6, 18, 32, -10, 22), hair, INK, 3); eyes(b, g, 1, 16);
    for (const s of [-1, 1]) b.pen(ell(s * 16, 1, 13, 12)[0], 2.8, INK, true);
    b.pen(seg(-3, 2, 3, 2), 2.8, INK); mouth(b, g, -24, 7); bar(b, bow(-20, -50, 0, -66, 20, -50, 26, -78), 5, TOMATO);
  }],
  grandpa: ['#c9b6d0', (b, g) => {
    const white = '#efe9df', felt = '#4a4543';
    body(b, '#3f5c58'); head(b, '#edbf98', 40, 44);
    for (const s of [-1, 1]) b.shape(lump(s * 34, 18, s * 50, 20, s * 54, 0, s * 42, -8), white, INK, 3);
    b.shape(box(0, 58, 58, 44, 4), felt, INK, 3.6); b.fill(box(0, 44, 57, 9), TOMATO); b.shape(ell(0, 37, 50, 7), felt, INK, 3.6);
    eyes(b, g, 4); for (const s of [-1, 1]) b.line(bow(s * 8, 16, s * 17, 21, s * 27, 15), 5, white);
    if (g) mouth(b, g, -27, 9);
    b.shape(lump(0, -10, 24, -14, 38, -4, 26, -24, 0, -20, -26, -24, -38, -4, -24, -14), white, INK, 3); b.shape(ell(0, -6, 7, 6), '#e2a07c', INK, 2.4);
    for (const s of [-1, 1]) b.shape(poly([s * 16, -50], [s * 2, -58], [s * 16, -68]), TOMATO, INK, 2.8);
  }],
  carpenter: ['#a8bfa0', (b, g) => {
    body(b, '#b5653a'); for (const s of [-1, 1]) b.line(seg(s * 30, -54, s * 32, -100), 9, '#5a6f80'); head(b, '#d9a273', 44, 46);
    b.shape(lump(-42, -6, -34, -40, 0, -56, 34, -40, 42, -6, 22, -16, 0, -10, -22, -16), '#6a4028', INK, 3.2);
    b.shape(lump(-46, 14, -40, 46, 0, 58, 40, 46, 46, 14, 0, 24), '#4f6f86', INK, 3.6); b.shape(lump(-50, 16, 0, 28, 58, 14, 60, 8, 0, 14, -50, 8), '#3f5a70', INK, 3.2);
    eyes(b, g, 0, 17); mouth(b, g, -26, 9); bar(b, seg(38, 24, 66, 44), 5, MUSTARD, 3);
  }],
  grandma: ['#b9c99c', (b, g) => {
    const hair = '#d9d4d0';
    b.shape(ell(0, 56, 24, 18), hair, INK, 3.6); body(b, '#b8493a'); head(b, '#f3cdb0', 42, 42);
    b.shape(lump(-44, 2, -40, 36, 0, 50, 40, 36, 44, 2, 26, 22, 0, 30, -26, 22), hair, INK, 3.2); eyes(b, g, -2, 16);
    for (const s of [-1, 1]) { b.pen(ell(s * 16, -3, 12, 10)[0], 2.4, '#7a5a2c', true); b.pen(bow(s * 30, -14, s * 34, -20, s * 31, -27), 2, '#b9866a'); }
    mouth(b, g, -22, 9); cheeks(b, -16); b.shape(lump(-44, -58, 0, -50, 44, -58, 30, -84, 0, -100, -30, -84), CREAM, INK, 3);
    for (let i = -2; i <= 2; i++) b.fill(ell(i * 13, -70 - (i % 2 ? 6 : 0), 3.4), TEAL);
  }],
  neighbour: ['#e8c4a0', (b, g) => {
    const fur = '#f0e6d6';
    body(b, SAGE); head(b, '#eebf94', 40, 44); b.shape(lump(-44, 4, -46, 34, -16, 56, 22, 54, 46, 32, 44, 4, 28, 28, 0, 20, -24, 30), '#c2743a', INK, 3.4);
    eyes(b, g, 0, 16); mouth(b, g, -21, 8); cheeks(b, -13);
    b.shape(poly([20, -62], [18, -42], [34, -56]), fur, INK, 2.8); b.shape(poly([58, -62], [62, -42], [46, -56]), '#d99a5a', INK, 2.8); b.shape(lump(16, -60, 20, -92, 58, -98, 62, -62, 40, -54), fur, INK, 3.2);
    b.fill(ell(32, -72, 2.8), INK); b.fill(ell(47, -72, 2.8), INK); b.pen(bow(35, -80, 39.5, -83, 44, -80), 2, INK);
  }],
};
for (const [id, [ground, draw]] of Object.entries(PEOPLE)) for (const glad of [false, true]) add(`guest-${id}${glad ? '-glad' : ''}`, 160, 184, (b) => {
  const c = box(0, 0, 150, 174, 26);
  b.fill(c, INK, { alpha: 0.35, blur: 8, dy: -4 }); b.fill(c, grad(0, 80, 0, -80, blend(ground, '#ffffff', 0.25), ground));
  b.within(c, () => { b.fill(ell(0, 10, 78), '#fffbe8', { alpha: 0.35, blur: 20 }); draw(b, glad); b.grain(0.05, 4); });
  b.pen(c[0], 4, INK, true, 3);
});
