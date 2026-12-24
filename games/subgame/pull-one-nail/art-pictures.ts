// Pull One Nail, the 23 pictures that are hung.

import { blend, box, Brush, ell, grad, poly, type Pt } from './brush';
import { add, bar, bow, CREAM, INK, lump, MUSTARD, PLUM, seg, TEAL, TOMATO } from './art-kit';

const FOUR = [TOMATO, MUSTARD, TEAL, PLUM];
const pic = (id: string, top: string, low: string, draw: (b: Brush) => void): void => add('pic-' + id, 206, 146, (b) => b.within(box(0, 0, 206, 146, 2), () => {
  b.fill(box(0, 0, 206, 146, 2), grad(0, 73, 0, -73, top, low));
  draw(b);
  b.grain(0.07, 5);
}));

pic('key', '#7fb0aa', '#5e938f', (b) => {
  b.fill(ell(4, -40, 74, 9), INK, { alpha: 0.2, blur: 6 });
  const ring = [...ell(-46, 4, 24)[0], ell(-46, 4, 24)[0][0]], all = [ring, seg(-20, 4, 72, 4), seg(52, 4, 52, -20), seg(70, 4, 70, -26)];
  for (const l of all) b.line(l, 17, INK);
  for (const l of all) b.line(l, 10, MUSTARD);
  b.line(seg(-14, 7, 66, 7), 2.4, '#fff0b8');
});
pic('leaf', '#f3dfae', '#e6c98e', (b) => {
  b.shape(lump(-66, -30, -40, 22, 14, 42, 74, 40, 52, -8, 6, -38), grad(-60, -30, 70, 40, '#5f8a4c', '#a8b552'), INK, 4);
  b.pen(bow(-86, -50, -40, -14, 16, 6, 70, 38), 3.4, INK);
  for (const [x, y, u, v] of [[-34, -10, -28, 22], [-4, 0, 6, 34], [24, 10, 42, 36], [-20, -6, 2, -30], [12, 4, 38, -14]]) b.pen(seg(x, y, u, v), 2.2, INK);
});
pic('stamp', '#d6c3a0', '#c2ab84', (b) => {
  const s: Pt[] = [];
  for (const [x0, y0, x1, y1] of [[-60, 56, 60, 56], [60, 56, 60, -56], [60, -56, -60, -56], [-60, -56, -60, 56]]) for (let i = 0; i < 9; i++) for (const k of [0, 0.25, 0.5, 0.75]) {
    const t = (i + k) / 9, d = k === 0.25 || k === 0.5 ? -5 : 1;
    s.push([x0 + (x1 - x0) * t + Math.sign(y0 - y1) * d, y0 + (y1 - y0) * t + Math.sign(x1 - x0) * d]);
  }
  b.fill([s], INK, { alpha: 0.3, blur: 8, dy: -5 });
  b.shape([s], CREAM, INK, 2.4);
  b.shape(box(0, 0, 92, 84), grad(0, 40, 0, -40, '#8fc1cf', '#e9d9a6'), INK, 2.4);
  b.shape(poly([-22, -8], [-42, 6], [-40, -18]), TOMATO, INK, 3);
  b.shape(lump(-26, -8, -6, 8, 22, 6, 34, -6, 10, -20, -14, -20), TOMATO, INK, 3);
  b.fill(ell(22, -4, 3), INK);
});
pic('bowls', '#e8b9a0', '#d79b81', (b) => {
  b.fill(box(0, -56, 206, 40), '#8a5a3a');
  ([[-62, TEAL, 1], [0, CREAM, 1.12], [64, MUSTARD, 0.94]] as const).forEach(([x, c, k], i) => {
    const at = (p: Pt[]): Pt[] => p.map(([u, v]): Pt => [x + u * k, v * k]);
    b.fill(ell(x, -40, 32 * k, 6), INK, { alpha: 0.3, blur: 5 });
    b.shape([at(bow(-34, 14, -26, -22, -12, -36, 12, -36, 26, -22, 34, 14))], c, INK, 3.4, i);
    b.shape(ell(x, 14 * k, 34 * k, 9 * k), blend(c, INK, 0.3), INK, 3, i);
    b.pen(bow(x - 6, 34, x + 2, 44, x - 4, 54, x + 4, 64), 2.6, '#fff8e8');
  });
});
pic('sweets', '#c9dccb', '#a9c4b0', (b) => FOUR.forEach((c, i) => {
  const x = -72 + i * 48, y = i % 2 ? 10 : -10, wrap = blend(c, '#ffffff', 0.35);
  b.fill(ell(x, y - 26, 22, 5), INK, { alpha: 0.22, blur: 5 });
  b.shape(poly([x - 14, y], [x - 26, y + 16], [x - 28, y - 12]), wrap, INK, 2.6);
  b.shape(poly([x + 14, y], [x + 26, y + 16], [x + 28, y - 12]), wrap, INK, 2.6);
  b.shape(ell(x, y, 17), c, INK, 3.2);
  b.pen(bow(x - 9, y - 9, x - 2, y + 2, x - 4, y + 13), 3, '#fff6e2');
  b.pen(bow(x + 4, y - 12, x + 10, y, x + 6, y + 11), 3, '#fff6e2');
}));
pic('frog', '#a4d0d6', '#79b0b8', (b) => {
  b.shape(ell(66, -48, 46, 14), '#6f9a52', INK, 3); b.shape(ell(-70, -50, 30, 11), '#6f9a52', INK, 3);
  b.pen(bow(-60, -36, -40, 34, 0, 56), 2, '#f8f0da'); b.pen(bow(22, 38, 40, 6, 46, -26), 2, '#f8f0da');
  bar(b, bow(-4, 24, -28, 12, -40, -8), 6, '#7fae4a', 5); bar(b, bow(20, 22, 40, 14, 50, 0), 5, '#7fae4a', 5);
  b.shape(lump(-18, 26, 6, 44, 34, 36, 36, 20, 6, 12), '#8fbf52', INK, 3.4);
  for (const [x, y] of [[14, 46], [30, 42]]) { b.shape(ell(x, y, 8), CREAM, INK, 2.6); b.fill(ell(x + 2, y, 3), INK); }
  b.pen(bow(16, 28, 26, 25, 34, 29), 2.4, INK);
});
pic('cat', '#eccb7c', '#d9a958', (b) => {
  b.fill(box(0, -62, 206, 26), TEAL);
  b.shape(lump(-30, -50, -36, -10, -18, 14, 18, 14, 36, -10, 30, -50), '#4a3c40', INK, 3);
  b.shape([[...seg(-24, 14, -26, 52, -8, 36, 8, 36, 26, 52, 24, 14), ...bow(24, 14, 16, 0, -16, 0, -24, 14)]], '#4a3c40', INK, 3);
  bar(b, bow(26, -42, 62, -44, 74, -20, 60, -6), 9, '#4a3c40');
  b.pen(bow(-12, -40, -16, -16, -8, 4), 2, '#7a6a6c');
});
pic('trees', '#f2d7b4', '#e9bd8a', (b) => {
  b.fill(lump(-120, -44, -40, -34, 40, -42, 120, -34, 120, -90, -120, -90), '#8aa05c');
  for (const [x, c, k] of [[-42, '#5c8152', 1], [44, '#c9803a', 0.9]] as const) {
    bar(b, seg(x, -48, x, 0), 8, '#8a5a3a', 5);
    b.shape(lump(x - 38 * k, 4, x - 30 * k, 36, x, 58 * k, x + 30 * k, 38, x + 38 * k, 6, x, -10), c, INK, 3.4, x);
    b.pen(bow(x - 20, 20, x - 8, 30, x + 2, 26), 2.4, blend(c, '#ffffff', 0.4));
  }
});
pic('umbrella', '#8c9fb0', '#6f8598', (b) => {
  for (let i = 0; i < 16; i++) { const x = -98 + (i * 53) % 200, y = 60 - (i * 37) % 120; b.line(seg(x, y, x - 5, y - 15), 2, '#dfe8ea'); }
  bar(b, bow(6, 44, 0, -20, -2, -46, -14, -56, -24, -44), 3, MUSTARD);
  b.shape([[...bow(-68, -2, -56, 34, 6, 54, 62, 34, 70, 0), ...bow(70, 0, 48, 10, 24, 0, 2, 10, -22, -2, -46, 8, -68, -2)]], TOMATO, INK, 4);
  b.pen(bow(6, 54, -20, 34, -22, -1), 2.6, INK); b.pen(bow(6, 54, 22, 34, 24, 1), 2.6, INK);
});
pic('lighthouse', '#f5c98f', '#e79a7c', (b) => {
  const tower = poly([-16, -38], [-9, 24], [17, 24], [24, -38]);
  b.fill(box(0, -56, 206, 40), '#3f7f88'); b.fill(poly([4, 36], [-110, 64], [-110, 12]), '#fff4bd', { alpha: 0.5 });
  b.shape(tower, CREAM, INK, 3.4); b.within(tower, () => { b.fill(box(4, 8, 60, 13), TOMATO); b.fill(box(4, -20, 60, 14), TOMATO); });
  b.shape(box(4, 34, 22, 18, 2), '#ffe27a', INK, 3); b.shape(poly([-12, 42], [4, 58], [20, 42]), TOMATO, INK, 3);
  b.shape(lump(-40, -44, -10, -32, 30, -34, 56, -48, 10, -58), '#6d5a52', INK, 3);
  b.pen(bow(-90, -56, -74, -51, -58, -56), 2, '#d8ecec'); b.pen(bow(64, -60, 78, -55, 94, -60), 2, '#d8ecec');
});
pic('chairs', '#d8ccb6', '#c2b194', (b) => {
  b.fill(box(0, -62, 206, 26), '#8d6b52');
  ([[-62, TOMATO], [0, MUSTARD], [62, TEAL]] as const).forEach(([x, c], i) => {
    for (const p of [seg(x - 19, -52, x - 19, 46), seg(x + 19, -52, x + 17, -10), seg(x - 19, 40, x + 3, 40), seg(x - 19, 22, x + 3, 22), seg(x + 3, 46, x + 3, -10)]) bar(b, p, 5, c);
    b.shape(poly([x - 24, -8], [x + 10, -2], [x + 26, -10], [x - 18, -16]), c, INK, 3, i);
  });
});
pic('boat', '#bfe0df', '#8fc3c8', (b) => {
  b.fill(lump(-120, -30, -50, -24, 20, -32, 120, -24, 120, -100, -120, -100), '#3b7a8c');
  b.line(seg(0, -30, 2, 56), 6, INK);
  b.shape(poly([7, 54], [58, -14], [7, -14]), CREAM, INK, 3.2); b.shape(poly([-5, 40], [-40, -14], [-5, -14]), TOMATO, INK, 3.2);
  b.shape([bow(-56, -20, -40, -46, 0, -50, 46, -44, 62, -20)], '#9c6038', INK, 3.6);
  b.pen(bow(-90, -44, -76, -39, -62, -45), 2.4, '#d8f0f0'); b.pen(bow(58, -56, 74, -51, 90, -57), 2.4, '#d8f0f0');
});
pic('kite', '#a9cfe2', '#d5e6da', (b) => {
  b.fill(ell(-62, 34, 26, 10), '#ffffff', { alpha: 0.8, blur: 5 });
  b.shape(poly([22, 62], [62, 28], [30, -18], [-10, 24]), TOMATO, INK, 3.6); b.fill(poly([22, 60], [24, 24], [-8, 24]), MUSTARD);
  b.pen(seg(22, 62, 30, -18), 2.4, INK); b.pen(seg(-10, 24, 62, 28), 2.4, INK);
  b.pen(bow(30, -18, 10, -36, 20, -52, -20, -60, -60, -74), 2.4, INK);
  for (const [x, y] of [[13, -32], [16, -48], [-10, -57]]) { b.shape(poly([x, y], [x - 9, y + 7], [x - 9, y - 5]), TEAL, INK, 2); b.shape(poly([x, y], [x + 9, y + 5], [x + 9, y - 7]), TEAL, INK, 2); }
});
pic('table', '#e9d0a4', '#d3ae78', (b) => {
  ([[-62, 16, TOMATO], [-22, 34, TEAL], [22, 34, PLUM], [62, 16, '#6f9a52']] as const).forEach(([x, y, c], i) => {
    b.shape(lump(x - 18, y - 12, x, y + 4, x + 18, y - 12, x, y - 22), c, INK, 3, i); b.shape(ell(x, y + 12, 12), '#f0c49c', INK, 2.8, i);
    b.fill(lump(x - 12, y + 14, x, y + 27, x + 12, y + 14, x, y + 18), i % 2 ? '#5a3a2c' : INK);
  });
  b.shape(ell(0, -24, 84, 30), '#a4663c', INK, 3.6); b.fill(ell(0, -20, 74, 23), '#c08450');
  for (const [x, y] of [[-38, -18], [0, -10], [38, -18], [0, -34]]) b.shape(ell(x, y, 11, 5), CREAM, INK, 2);
});
pic('fishbowl', '#d9b7c4', '#c596aa', (b) => {
  b.fill(box(0, -62, 206, 26), '#7a4f5f'); b.shape(ell(0, 0, 54, 50), '#e8f6f4', INK, 3.6);
  b.within(ell(0, 0, 51, 47), () => { b.fill(box(0, -26, 120, 74), grad(0, 10, 0, -50, '#8fcad0', '#4f98a6')); b.pen(bow(-20, -46, -26, -26, -16, -10), 4, '#4f8a55'); b.pen(bow(-28, -46, -36, -30, -30, -18), 4, '#6fa85a'); });
  b.shape(poly([-8, -14], [-24, -4], [-22, -24]), '#ef8a3c', INK, 3); b.shape(lump(-10, -14, 6, -4, 24, -12, 10, -24), '#ef8a3c', INK, 3);
  b.fill(ell(15, -12, 2.6), INK); b.shape(ell(0, 42, 32, 7), '#cfe9e6', INK, 3); b.line(bow(-38, 18, -44, 2, -40, -16), 4, '#ffffffc0');
  for (const [x, y, r] of [[30, 0, 3], [34, 10, 2.4], [28, 2, 2]]) b.fill(ell(x, y, r), '#ffffff');
});
pic('stairs', '#b9a7c9', '#9486ae', (b) => {
  for (let i = 0; i < 6; i++) { const x = -78 + i * 30, y = -52 + i * 18; b.shape(poly([x - 15, -76], [x - 15, y], [x + 15, y], [x + 15, -76]), i % 2 ? '#d7a870' : '#c79358', INK, 3, i); b.line(seg(x - 13, y - 3, x + 13, y - 3), 3, '#f1d3a2'); }
  b.pen(seg(-90, -14, 78, 86), 5, INK);
  for (let i = 0; i < 5; i++) b.pen(seg(-70 + i * 30, -44 + i * 18, -70 + i * 30, -2 + i * 18), 3, INK);
  b.shape(ell(20, 21, 9), TOMATO, INK, 2.8);
});
pic('mittens', '#dfe7e2', '#c2d2cc', (b) => ([[-66, 10, TOMATO], [-24, -8, TOMATO], [22, 10, TEAL], [64, -8, TEAL]] as const).forEach(([x, y, c], i) => {
  const m = i % 2 ? -1 : 1;
  b.shape(lump(x + m * 10, y - 8, x + m * 25, y + 6, x + m * 22, y + 14, x + m * 9, y + 6), c, INK, 3, i);
  b.shape(lump(x - 15, y - 18, x - 16, y + 18, x, y + 32, x + 15, y + 18, x + 14, y - 18), c, INK, 3.2, i);
  b.shape(box(x, y - 24, 32, 13, 5), CREAM, INK, 3, i); b.fill(ell(x, y + 8, 5), CREAM);
}));
pic('train', '#f0c796', '#dfa67e', (b) => {
  b.fill(box(0, -60, 206, 32), '#7d9360'); b.pen(seg(-103, -47, 103, -47), 4, INK);
  for (const [x, c] of [[-66, TEAL], [-14, MUSTARD]] as const) { b.shape(box(x, -16, 46, 38, 4), c, INK, 3.2, x); for (const d of [-10, 10]) b.shape(box(x + d, -8, 13, 13, 2), CREAM, INK, 2.2); }
  b.shape(poly([62, -2], [58, 18], [76, 18], [72, -2]), INK, INK, 2); b.shape(box(50, -18, 66, 32, 5), TOMATO, INK, 3.4);
  b.shape(box(34, 6, 28, 26, 3), TOMATO, INK, 3.2); b.shape(box(34, 7, 14, 12, 2), CREAM, INK, 2.2);
  for (const x of [-80, -54, -28, -2, 30, 52, 74]) b.shape(ell(x, -38, 9), '#5a4640', INK, 3);
  for (const [x, y, r] of [[62, 32, 9], [46, 46, 13], [18, 56, 16]]) b.fill(ell(x, y, r), '#fff6e6', { blur: 3 });
});
pic('dinner', '#a7b98e', '#889d70', (b) => {
  b.shape(ell(0, 0, 92, 62), '#c78a52', INK, 3.6); b.pen(ell(0, 0, 82, 53)[0], 1.8, '#e3b27c', true);
  [[-50, 0], [50, 0], [0, 34], [0, -34]].forEach(([x, y], i) => { b.shape(ell(x, y, 22, 17), CREAM, INK, 3, i); b.shape(ell(x, y, 12, 9), [TOMATO, MUSTARD, '#6f9a52', PLUM][i], INK, 2.2, i); });
  for (const p of [[-80, -12, -80, 12], [80, -12, 80, 12], [30, 34, 50, 34], [-30, -34, -50, -34]]) b.pen(seg(...p), 3, CREAM);
});
pic('crossroads', '#9fb57c', '#87a064', (b) => {
  b.line(seg(-120, -50, 120, 50), 44, '#d9c7a4'); b.line(seg(-90, 90, 90, -90), 44, '#d9c7a4');
  for (let i = -5; i <= 5; i++) if (Math.abs(i) > 1) { b.line(seg(i * 20 - 6, i * 8.4 - 2.6, i * 20 + 6, i * 8.4 + 2.6), 3, '#fff8e4'); b.line(seg(i * 15 - 4, -i * 15 + 4, i * 15 + 4, -i * 15 - 4), 3, '#fff8e4'); }
  for (const [x, y, c] of [[-6, 56, '#5c8152'], [-82, 4, '#c9803a'], [80, -8, '#5c8152'], [6, -58, '#c9803a']] as const) b.shape(lump(x - 15, y, x, y + 14, x + 15, y, x, y - 14), c, INK, 3, x);
  bar(b, seg(0, -8, 0, 42), 4, '#a9764a');
  b.shape(poly([-4, 40], [36, 40], [46, 32], [36, 24], [-4, 24]), MUSTARD, INK, 3); b.shape(poly([4, 20], [-34, 20], [-44, 12], [-34, 4], [4, 4]), TOMATO, INK, 3);
});
pic('washing', '#bcd9e6', '#e9e2c4', (b) => {
  b.pen(bow(-104, 50, -40, 34, 30, 34, 104, 52), 3, INK);
  b.shape(poly([-84, 42], [-46, 36], [-40, 14], [-50, 12], [-52, -30], [-80, -28], [-80, 18], [-90, 20]), TOMATO, INK, 3.2);
  b.shape(poly([-26, 34], [16, 33], [18, -44], [0, -44], [-4, 6], [-10, -44], [-28, -43]), TEAL, INK, 3.2);
  b.shape(poly([34, 34], [80, 42], [78, -22], [36, -28]), CREAM, INK, 3.2); b.pen(seg(36, -10, 78, -5), 3, TOMATO); b.pen(seg(36, -17, 78, -12), 3, TOMATO);
  for (const [x, y] of [[-78, 44], [-50, 39], [-22, 36], [12, 35], [40, 38], [74, 43]]) b.line(seg(x, y - 5, x, y + 7), 5, '#a4663c');
});
pic('door', '#cfd3b2', '#b4ba92', (b) => {
  b.fill(box(0, -64, 206, 22), '#8d6b52'); b.fill(box(6, -6, 88, 116, 3), INK, { alpha: 0.3, blur: 8 });
  b.shape([[...seg(-40, -56, -40, 26), ...bow(-40, 26, -28, 58, 28, 58, 40, 26), ...seg(40, 26, 40, -56)]], '#3f7f78', INK, 4);
  for (const [x, y] of [[-18, 14], [18, 14], [-18, -30], [18, -30]]) b.shape(box(x, y, 24, 32, 3), '#58998f', INK, 2.4, x + y);
  b.shape(ell(30, -8, 4.5), MUSTARD, INK, 2); b.shape(box(0, -56, 60, 7, 3), '#a4663c', INK, 2.4);
  b.shape(lump(-84, -34, -70, -4, -62, -34), '#6f9a52', INK, 2.6); b.shape(lump(-68, -34, -56, 4, -48, -34), '#6f9a52', INK, 2.6); b.shape(box(-66, -46, 26, 20, 3), '#c0673f', INK, 3);
});
pic('family', '#f0d9a8', '#ddb97e', (b) => ([[-70, 0, 1, TEAL, '#8a8480'], [-24, 6, 1.08, PLUM, '#5a3a2c'], [26, 6, 1.08, TOMATO, INK], [70, -14, 0.8, MUSTARD, '#8a5a3a']] as const).forEach(([x, y, k, c, h], i) => {
  b.shape(lump(x - 26 * k, y - 90, x - 24 * k, y - 24, x, y - 12, x + 24 * k, y - 24, x + 26 * k, y - 90), c, INK, 3.2, i);
  b.shape(ell(x, y + 12 * k, 19 * k, 21 * k), '#f3cba2', INK, 3, i);
  b.shape(lump(x - 20 * k, y + 14 * k, x - 12 * k, y + 34 * k, x + 12 * k, y + 34 * k, x + 20 * k, y + 14 * k, x, y + 24 * k), h, INK, 2, i);
  for (const s of [-7, 7]) b.fill(ell(x + s * k, y + 9 * k, 2.2), INK);
  b.pen(bow(x - 7 * k, y + 1 * k, x, y - 3 * k, x + 7 * k, y + 1 * k), 2.4, INK);
}));
pic('blank', '#e9dcc0', '#d8c6a2', (b) => { b.line(bow(-20, 14, -10, 34, 12, 26, 6, 4, 0, -10), 9, '#a08c6c'); b.fill(ell(0, -32, 6), '#a08c6c'); });
