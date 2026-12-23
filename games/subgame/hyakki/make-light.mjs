// Writes the soft light pictures of the game, and coloured copies of the white brush pictures.
//   node games/subgame/hyakki/make-light.mjs
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { blank, readPng, writePng } from '../art-tool/png.mjs';

const out = new URL('./assets/img/', import.meta.url);
function paint(name, w, h, rgb, alpha) {
  const img = blank(w, h);
  let q = 7;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    q = (q * 48271) % 2147483647;
    // A little noise keeps the soft steps from showing as rings.
    const a = alpha((x + 0.5) / w * 2 - 1, (y + 0.5) / h * 2 - 1) * 255 + q / 2147483647 - 0.5;
    img.data.set([...rgb, Math.max(0, Math.min(255, Math.round(a)))], (y * w + x) * 4);
  }
  writeFileSync(new URL(name + '.png', out), writePng(img));
}
const ease = (v) => { const t = Math.max(0, Math.min(1, v)); return t * t * (3 - 2 * t); };
paint('light', 192, 192, [255, 186, 96], (x, y) => 0.62 * ease(1 - Math.hypot(x, y)) ** 1.5);
// Warm and jade light for the things in the yard and for the hand, and the shade under every figure.
paint('fire', 128, 128, [255, 178, 84], (x, y) => 0.9 * ease(1 - Math.hypot(x, y)) ** 1.4);
paint('jade', 128, 128, [150, 250, 222], (x, y) => 0.7 * ease(1 - Math.hypot(x, y)) ** 1.4);
paint('shadow', 96, 40, [6, 9, 22], (x, y) => 0.55 * ease((1 - Math.hypot(x, y)) * 1.7));
paint('dark', 192, 320, [6, 9, 24], (x, y) => 0.8 * ease((Math.hypot(x * 0.92, y) - 0.42) / 0.85));
paint('red', 192, 320, [214, 40, 30], (x, y) => 0.75 * ease((Math.hypot(x, y) - 0.62) / 0.7));

// An ordinary actor shows its picture as it is, so the white pictures used that way get their colour here.
function tint(from, name, rgb, strength = 1) {
  const file = new URL(from + '.png', out);
  if (!existsSync(file)) return console.log('not drawn yet:', from);
  const img = readPng(readFileSync(file));
  for (let i = 0; i < img.data.length; i += 4) {
    for (let c = 0; c < 3; c++) img.data[i + c] = Math.round(img.data[i + c] * rgb[c] / 255);
    img.data[i + 3] = Math.round(img.data[i + 3] * strength);
  }
  writeFileSync(new URL(name + '.png', out), writePng(img));
}
tint('w-sigil', 'sigil', [140, 245, 220]);
tint('w-sigil', 'sigil-fire', [255, 176, 84]);
tint('w-stroke', 'stroke-ink', [13, 16, 32]);
tint('w-stroke', 'stroke-red', [226, 60, 70]);
