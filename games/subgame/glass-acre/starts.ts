// What a new box can begin with.
import { Box } from './box';
import { EARTH, H, SAND, STONE, W, WATER } from './ground';
import { HOME, PLANT } from './beings';

export type Start = 'bed' | 'meadow' | 'shore' | 'hills' | 'empty';
export const STARTS: Start[] = ['bed', 'meadow', 'shore', 'hills', 'empty'];
const wave = (x: number, a: number, b: number): number => Math.sin(x / a + b);

export function begin(box: Box, start: Start): void {
  const g = box.ground, line = (x: number): number => {
    if (start === 'bed') return 84 + 3 * wave(x, 17, 1) + 34 * Math.exp(-(((x - 168) / 34) ** 2)) - 14 * Math.exp(-(((x - 52) / 40) ** 2)) - 8 * Math.exp(-(((x - 256) / 30) ** 2));
    if (start === 'meadow') return 82 + 5 * wave(x, 26, 0.4) + 2 * wave(x, 9, 0) + 30 * Math.exp(-(((x - 186) / 36) ** 2)) - 10 * Math.exp(-(((x - 80) / 40) ** 2));
    if (start === 'shore') return x < 120 ? 76 + 4 * wave(x, 20, 0) : 76 + Math.min(42, (x - 120) * 0.62);
    if (start === 'hills') return 92 - 44 * Math.exp(-(((x - 66) / 38) ** 2)) - 30 * Math.exp(-(((x - 208) / 44) ** 2)) + 2 * wave(x, 7, 0);
    return H;
  };
  for (let x = 0; x < W; x++) {
    const top = Math.round(line(x));
    for (let y = top; y < H; y++) g.set(x, y, y > H - 7 + wave(x, 11, 2) * 2 ? STONE : start === 'shore' && x > 92 + (y - top) * 0.6 ? SAND : EARTH);
    for (let y = top, n = 0; y < H && n < 40; y++, n++) if (g.mat[y * W + x] === EARTH) g.wet[y * W + x] = start === 'bed' ? 6 : Math.max(0, 16 - (n >> 1));
    if (start === 'bed' || start === 'meadow') g.grass[top * W + x] = 1 + ((g.rnd() * 5) | 0);
    if (start === 'meadow' && top > 90) for (let y = 90; y < top; y++) g.set(x, y, WATER);
    if (start === 'shore' && top > 92) for (let y = 92; y < top; y++) g.set(x, y, WATER);
  }
  if (start === 'meadow') { for (const [x, k] of [[40, PLANT.apple], [84, PLANT.poppy], [92, PLANT.daisy], [99, PLANT.cornflower], [108, PLANT.poppy], [70, PLANT.buttercup]]) { const q = box.plant(x, g.top(x), k >= PLANT.apple, k); if (q) q.g = 0.7; } }
  if (start === 'hills') { const q = box.plant(60, g.top(60), true, PLANT.pine); if (q) q.g = 0.6; }
  for (let i = 0; i < 300 && g.busy; i++) g.step();
  g.wakeAll(); box.take(); box.look();
}
/** The box behind the title: everything at once. */
export function showpiece(box: Box): void {
  begin(box, 'meadow'); const g = box.ground;
  box.build(HOME.cottage, 128, 0); box.build(HOME.lantern, 150, 0); box.build(HOME.bench, 106, 0);
  for (const [x, k] of [[20, PLANT.oak], [256, PLANT.cherry], [236, PLANT.willow], [222, PLANT.cattail], [152, PLANT.iris], [217, PLANT.cattail], [186, PLANT.lily], [176, PLANT.weed], [196, PLANT.weed], [62, PLANT.clover], [54, PLANT.poppy], [30, PLANT.fern], [246, PLANT.daisy], [266, PLANT.cornflower], [10, PLANT.mushroom], [272, PLANT.poppy], [116, PLANT.buttercup]]) { const q = box.plant(x, g.top(x), k >= PLANT.apple, k); if (q) q.g = 0.98; }
  for (const q of box.plants) q.g = 1;
  for (let i = 0; i < W; i++) { const y = g.top(i); if (y < H && g.mat[y * W + i] === EARTH && !(y > 0 && g.mat[(y - 1) * W + i] === WATER)) g.grass[y * W + i] = 5 + (i % 4); }
  box.look();
}
