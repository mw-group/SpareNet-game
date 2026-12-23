// Makes the pictures of the ground out of the painted ones in ground/ (drawn by Codex, see ../art-tool/manifests/bramblepost.json):
//   node make-ground.mjs
// Each becomes grey in the middle (128 in every colour) with its own hues kept a little: the ground's corners bring the
// colour, the picture only the painter's strokes. So one meadow picture serves all lands, and far away nothing changes tone.
// Uses the picture library that comes with the Cocos CLI, nothing else.
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { statSync } from 'node:fs';
const here = import.meta.dirname, sharp = createRequire(join(resolve(process.env.COCOS_CLI ?? join(here, '../../../.tools/cocos-cli')), 'package.json'))('sharp');
/** How strong the strokes are (spread of the light over the picture), how much of the picture's own hue stays, and how broad
 *  a patch may be before it is evened out (the rock shows itself in two sizes at once, so that no row of stones comes back): the meadow lives from its cushions, so there only what is wider than they are goes. */
const LOOK = { 'g-grass': [9, 0.5, 60], 'g-earth': [17, 0.6], 'g-rock': [19, 0.5], 'g-sand': [13, 0.6], 'g-snow': [10, 0.7] };
for (const [name, [spread, hue, broadest = 12]] of Object.entries(LOOK)) {
  const { data, info } = await sharp(join(here, 'ground', name + '.png')).removeAlpha().resize(1024, 1024).raw().toBuffer({ resolveWithObject: true });
  const n = info.width * info.height, S = info.width, light = new Float32Array(n), mean = [0, 0, 0];
  for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) mean[c] += data[i * 3 + c] / n;
  for (let i = 0; i < n; i++) light[i] = 0.3 * data[i * 3] + 0.59 * data[i * 3 + 1] + 0.11 * data[i * 3 + 2];
  // Broad patches that are lighter or darker than the rest would show as a pattern when the picture repeats: they are evened out.
  const B = 32, cell = S / B, broad = new Float32Array(B * B);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) broad[Math.floor(y / cell) * B + Math.floor(x / cell)] += light[y * S + x] / (cell * cell);
  const smooth = new Float32Array(B * B);
  for (let y = 0; y < B; y++) for (let x = 0; x < B; x++) {
    let sum = 0, k = 0; const R = Math.ceil(Math.sqrt(broadest * 2));
    for (let v = -R; v <= R; v++) for (let u = -R; u <= R; u++) { const w = Math.exp(-(u * u + v * v) / broadest); sum += w * broad[((y + v + B) % B) * B + ((x + u + B) % B)]; k += w; }
    smooth[y * B + x] = sum / k;
  }
  const at = (x, y) => {
    const u = x / cell - 0.5 + B, v = y / cell - 0.5 + B, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, q = (p, r) => smooth[(r % B) * B + (p % B)];
    return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b;
  };
  const flat = new Float32Array(n);
  let dev = 0;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const i = y * S + x; flat[i] = light[i] - at(x, y); }
  if (name === 'g-rock') {
    // Large soft shapes with the same painting at half its size over them; the dark joints between the stones are eased.
    const calm = Float32Array.from(flat, (v) => (v < 0 ? v * 0.62 : v));
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) flat[y * S + x] = calm[y * S + x] + 0.5 * calm[((2 * y + 300) % S) * S + ((2 * x + 170) % S)];
  }
  const even = flat.reduce((q, v) => q + v / n, 0); for (let i = 0; i < n; i++) { flat[i] -= even; dev += flat[i] ** 2 / n; }
  const k = spread / Math.sqrt(dev), all = 0.3 * mean[0] + 0.59 * mean[1] + 0.11 * mean[2], out = Buffer.alloc(n * 3), sum = [0, 0, 0], own = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { own[i * 3 + c] = 128 + flat[i] * k + (data[i * 3 + c] / (light[i] || 1) - mean[c] / all) * 128 * hue; sum[c] += own[i * 3 + c] / n; }
  for (let i = 0; i < n * 3; i++) out[i] = Math.max(0, Math.min(255, Math.round(own[i] + 128 - sum[i % 3])));
  const file = join(here, 'assets', name + '.jpg');
  await sharp(out, { raw: { width: S, height: S, channels: 3 } }).jpeg({ quality: 80, mozjpeg: true }).toFile(file);
  console.log(`${name}.jpg ${(statSync(file).size / 1024).toFixed(0)} KB`);
}
