// Makes two pictures out of numbers: node make-glow.mjs
//   assets/glow.png      the soft light round every flame
//   assets/vignette.png  the red edge of the screen after a blow
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { writePng } from '../art-tool/png.mjs';

const here = dirname(fileURLToPath(import.meta.url));
function make(name, w, h, color, alpha) {
  const data = Buffer.alloc(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const r = Math.hypot((x + 0.5) / w - 0.5, (y + 0.5) / h - 0.5) * 2;
    data.set([...color, Math.round(255 * Math.max(0, Math.min(1, alpha(r))))], (y * w + x) * 4);
  }
  writeFileSync(join(here, 'assets', name + '.png'), writePng({ w: w, h: h, data: data }));
}
make('glow', 128, 128, [255, 255, 255], (r) => Math.max(0, 1 - r) ** 2.2 * 0.85);
make('vignette', 480, 270, [150, 16, 18], (r) => Math.max(0, Math.min(1, (r - 0.62) / 0.75)) ** 1.6 * 0.92);
