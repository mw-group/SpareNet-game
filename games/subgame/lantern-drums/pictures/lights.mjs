// Makes the evening lane in its two states from the one painted picture assets/img/lane.png:
//   node games/subgame/lantern-drums/pictures/lights.mjs
// dark.png   the same lane before anybody has lit a lamp
// glow-N.png the painted light of one house, a stall or the river, with soft edges, laid over dark.png in the game
// halo-l.png, halo-r.png  a thin even ring in the colour of each hand
// ../lights.ts says where each light belongs.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { blank, readPng, resample, writePng } from '../../art-tool/png.mjs';

const here = dirname(fileURLToPath(import.meta.url)), img = join(here, '../assets/img');
const lane = readPng(readFileSync(join(img, 'lane.png'))), { w, h } = lane, clamp = (v) => Math.max(0, Math.min(1, v));

// Warm colours are lamp light: take them out, keep the drawing.
const dark = blank(w, h);
for (let i = 0; i < w * h * 4; i += 4) {
  const r = lane.data[i], g = lane.data[i + 1], b = lane.data[i + 2], l = (0.3 * r + 0.59 * g + 0.11 * b) / 255, warm = clamp((r - b + 12) / 60);
  // Bright paper windows end up hardly brighter than the wood round them.
  const deep = 0.07 + 0.36 * l * (1 - 0.45 * l), to = [deep * 150, deep * 185, deep * 330], keep = 0.62;
  [r, g, b].forEach((c, k) => { dark.data[i + k] = Math.round(c * keep * (1 - warm) + to[k] * warm); });
  dark.data[i + 3] = 255;
}
writeFileSync(join(img, 'dark.png'), writePng(dark, true));

/** Middle and half size in pixels of the painting. The order is the order in which the lights come on. */
const LIGHTS = [
  [385, 590, 105, 85], [1112, 768, 105, 70], [690, 700, 115, 85], [1262, 826, 150, 110], [145, 505, 215, 175], [795, 742, 100, 85],
  [935, 672, 190, 95], [1570, 640, 215, 180], [850, 600, 200, 55], [1290, 590, 210, 110], [960, 850, 400, 130], [300, 790, 380, 190],
];
const at = [];
LIGHTS.forEach(([cx, cy, rx, ry], n) => {
  const x0 = Math.max(0, cx - rx), y0 = Math.max(0, cy - ry), x1 = Math.min(w, cx + rx), y1 = Math.min(h, cy + ry), out = blank(x1 - x0, y1 - y0);
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    const from = (y * w + x) * 4, to = ((y - y0) * out.w + x - x0) * 4, far = Math.hypot((x - cx) / rx, (y - cy) / ry), a = clamp((1 - far) / 0.38);
    for (let k = 0; k < 3; k++) out.data[to + k] = lane.data[from + k];
    out.data[to + 3] = Math.round(255 * a * a * (3 - 2 * a));
  }
  const big = 1080 / w * 2 / 2;
  writeFileSync(join(img, `glow-${n}.png`), writePng(out));
  at.push([((x0 + x1) / 2 - w / 2) * big, (h / 2 - (y0 + y1) / 2) * big, out.w * big, out.h * big].map((v) => Math.round(v * 10) / 10));
});
writeFileSync(join(here, '../lights.ts'), `// Written by pictures/lights.mjs: middle, width and height of each light of the lane, in the order they come on.\nexport const LIGHTS: [x: number, y: number, width: number, height: number][] = [\n${at.map((a) => `  [${a.join(', ')}],`).join('\n')}\n];\n`);

const n = 720;
for (const [name, color] of [['l', [255, 190, 130]], ['r', [175, 244, 255]]]) {
  const big = blank(n, n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const r = Math.hypot(x - n / 2 + 0.5, y - n / 2 + 0.5), i = (y * n + x) * 4; big.data.set(color, i); big.data[i + 3] = Math.abs(r - 338) < 11 ? 255 : 0; }
  writeFileSync(join(img, `halo-${name}.png`), writePng(resample(big, { x: 0, y: 0, w: n, h: n }, 360, 360)));
}
console.log('dark, ' + LIGHTS.length + ' lights, halo');
