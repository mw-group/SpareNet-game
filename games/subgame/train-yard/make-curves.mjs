// Bends the straight rail pictures into quarter curves: node make-curves.mjs
// wood.png -> wood-curve.png, gold.png -> gold-curve.png. Run it again when one of them was drawn anew.
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { readPng, writePng } from '../art-tool/png.mjs';
import { readFileSync, writeFileSync } from 'node:fs';

const assets = join(dirname(fileURLToPath(import.meta.url)), 'assets');
const SIZE = 98 * 3, HALF = SIZE / 2, WIDE = 46 * 3;
for (const name of ['wood', 'gold']) {
  const from = readPng(readFileSync(join(assets, name + '.png')));
  const data = Buffer.alloc(SIZE * SIZE * 4);
  for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
    // The corner lies at the lower left; four samples a pixel keep the edge smooth.
    const sum = [0, 0, 0, 0];
    for (const [sx, sy] of [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]]) {
      const dx = x + sx, dy = SIZE - y - sy, r = Math.hypot(dx, dy), lane = (HALF + WIDE / 2 - r) / WIDE;
      if (lane < 0 || lane >= 1) continue;
      const u = 1 - Math.atan2(dy, dx) / (Math.PI / 2);
      const i = (Math.min(from.h - 1, Math.floor(lane * from.h)) * from.w + Math.min(from.w - 1, Math.floor(u * from.w))) * 4;
      const a = from.data[i + 3];
      for (let k = 0; k < 3; k++) sum[k] += from.data[i + k] * a;
      sum[3] += a;
    }
    const o = (y * SIZE + x) * 4;
    if (sum[3]) { for (let k = 0; k < 3; k++) data[o + k] = Math.round(sum[k] / sum[3]); data[o + 3] = Math.round(sum[3] / 4); }
  }
  writeFileSync(join(assets, name + '-curve.png'), writePng({ w: SIZE, h: SIZE, data: data }));
  console.log(name + '-curve.png');
}
