// Makes assets/halo.png, the soft light behind a stone that is part of a coming bridge: node make-halo.mjs
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { writePng } from '../art-tool/png.mjs';

const SIZE = 192, data = Buffer.alloc(SIZE * SIZE * 4);
for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
  const r = Math.hypot(x + 0.5 - SIZE / 2, y + 0.5 - SIZE / 2) / (SIZE / 2), k = Math.max(0, Math.min(1, (1 - r) / 0.42));
  data.set([255, 244, 200, Math.round(255 * k * k * (3 - 2 * k))], (y * SIZE + x) * 4);
}
writeFileSync(join(dirname(fileURLToPath(import.meta.url)), 'assets', 'halo.png'), writePng({ w: SIZE, h: SIZE, data: data }));
