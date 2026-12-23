// Cuts finished pictures into the parts that move on their own (legs, arms), and leaves the rest as <name>-body.
// It also puts out the stone lantern. Every part keeps the canvas of the whole picture, so all of them fall into place at the same point.
//   node games/subgame/hyakki/make-parts.mjs
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { blank, readPng, writePng } from '../art-tool/png.mjs';

const dir = new URL('./assets/img/', import.meta.url);
const load = (name) => readPng(readFileSync(new URL(name + '.png', dir)));
const save = (name, img) => writeFileSync(new URL(name + '.png', dir), writePng(img));

/** `parts`: name of the part and a test that says which pixels of the picture belong to it. */
function cut(name, parts) {
  const img = load(name), body = blank(img.w, img.h);
  body.data.set(img.data);
  for (const [part, inside] of parts) {
    const out = blank(img.w, img.h);
    for (let y = 0; y < img.h; y++) for (let x = 0; x < img.w; x++) {
      if (!inside(x, y)) continue;
      const i = (y * img.w + x) * 4;
      out.data.set(img.data.subarray(i, i + 4), i);
      body.data[i + 3] = 0;
    }
    save(part, out);
  }
  save(name + '-body', body);
}

cut('umbrella', [['umbrella-leg', (x, y) => y >= 126 && x > 71 && x < 118]]);
cut('wall', [['wall-left', (x, y) => y >= 229 && x > 44 && x < 88], ['wall-right', (x, y) => y >= 229 && x > 150 && x < 196]]);
cut('ink', [
  ['ink-fan', (x, y) => y > 36 && x >= 113 && y < (x < 118 ? 88 : 104)],
  ['ink-lamp', (x, y) => y > 72 && (y < 98 ? x < 34 : (Math.hypot(x - 22, y - 113) < 18.5 && (y > 106 || x < 32)) || (y > 126 && x < 36))],
]);

// The lantern gone out: whatever the candle colours warm turns into cold, dark stone.
{
  const img = load('stoneLantern'), d = img.data;
  for (let i = 0; i < d.length; i += 4) {
    const x = (i / 4) % img.w, y = Math.floor(i / 4 / img.w), inside = x > 112 && x < 212 && y > 138 && y < 204;
    const [r, g, b] = [d[i], d[i + 1], d[i + 2]], light = Math.min(0.5, (r * 0.3 + g * 0.5 + b * 0.2) / 255);
    // Moss is warm too, but more green than red. The flame itself is almost white.
    const warm = inside && r > 215 ? 1 : g > r ? 0 : Math.min(1, Math.max(0, (r - b - 22) / 60));
    if (!warm) continue;
    if (d[i + 3] < 235 && !inside) d[i + 3] = 0;
    const cold = [16 + 34 * light, 20 + 42 * light, 40 + 56 * light];
    for (let c = 0; c < 3; c++) d[i + c] = Math.round(d[i + c] * (1 - warm) + cold[c] * warm);
  }
  save('lanternOut', img);
}
