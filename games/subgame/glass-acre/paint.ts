// Paints the ground into a picture of two by two points a cell. Corners are rounded by looking at the neighbours, so that slopes
// look poured and not built of bricks. Only tiles that changed are painted.
import { AIR, BUILT, EARTH, Ground, H, SAND, SNOW, SOLID, STONE, W, WATER } from './ground';

export const PW = W * 2, PH = H * 2;
type RGB = [number, number, number];
const BASE: Record<number, [RGB, RGB]> = {
  // Dark and light grain of each material.
  [EARTH]: [[112, 74, 50], [140, 96, 64]], [SAND]: [[226, 190, 128], [244, 216, 160]], [STONE]: [[128, 134, 140], [168, 174, 176]],
  [WATER]: [[64, 150, 184], [70, 158, 190]], [SNOW]: [[226, 236, 246], [250, 252, 255]], [SOLID]: [[120, 86, 60], [130, 94, 66]],
};
const GRASS: [RGB, RGB] = [[92, 158, 70], [150, 204, 92]];
const TOTAL = PW * PH;

export function paint(g: Ground, out: Uint8Array): boolean {
  const { size: T, across, down } = Ground.tiles; let any = false, water = false;
  // How dark water is depends on what lies above it, also in other tiles: after a change every tile with water is painted once more, some at a time.
  for (let n = 0; n < 24 && g.again > 0; n++) { const t = --g.again, x0 = (t % across) * T, y0 = ((t / across) | 0) * T; if (wetTile(g, x0, y0, T)) g.dirty[t] |= 2; }
  for (let ty = 0; ty < down; ty++) for (let tx = 0; tx < across; tx++) {
    if (!g.dirty[ty * across + tx]) continue;
    if (g.dirty[ty * across + tx] !== 2 && !water) water = wetTile(g, tx * T, ty * T, T);
    g.dirty[ty * across + tx] = 0; any = true;
    for (let y = ty * T; y < Math.min(H, ty * T + T); y++) for (let x = tx * T; x < Math.min(W, tx * T + T); x++) cell(g, out, x, y);
  }
  if (water) g.again = across * down;
  return any;
}
function wetTile(g: Ground, x0: number, y0: number, T: number): boolean {
  for (let y = y0; y < Math.min(H, y0 + T); y++) for (let x = x0; x < Math.min(W, x0 + T); x++) if (g.mat[y * W + x] === WATER) return true;
  return false;
}

function cell(g: Ground, out: Uint8Array, x: number, y: number): void {
  const { mat } = g, i = y * W + x, m = mat[i];
  const up = y > 0 ? mat[i - W] : AIR, dn = y < H - 1 ? mat[i + W] : m, le = x > 0 ? mat[i - 1] : m, ri = x < W - 1 ? mat[i + 1] : m;
  const p = (y * 2 * PW + x * 2) * 4, q = p + PW * 4;
  // The four quarters: each takes over the corner neighbour's material where the two sides next to it agree.
  const a = le === up && le !== dn && up !== ri, b = up === ri && up !== le && ri !== dn, c = dn === le && dn !== ri && le !== up, d = ri === dn && ri !== up && dn !== le;
  dot(g, out, p, a ? i - W : i, x, a ? y - 1 : y, 0, 0);
  dot(g, out, p + 4, b ? i - W : i, x, b ? y - 1 : y, 1, 0);
  dot(g, out, q, c ? i + W : i, x, c ? y + 1 : y, 0, 1);
  dot(g, out, q + 4, d ? i + W : i, x, d ? y + 1 : y, 1, 1);
}

function dot(g: Ground, out: Uint8Array, at: number, i: number, x: number, y: number, sx: number, sy: number): void {
  if (at < 0 || at >= TOTAL * 4) return;
  const { mat, tone, wet, grass } = g, n = i >= 0 && i < W * H ? mat[i] : AIR, m = n === BUILT ? AIR : n;
  if (m === AIR) {
    // Blades of grass reach up into the air above the earth.
    for (let k = 1; k <= 3; k++) {
      const j = i + k * W; if (j >= W * H) break;
      if (mat[j] === EARTH && grass[j]) {
        const high = (grass[j] * (((tone[j] * 7 + sx * 53) & 63) + 40)) / 104, here = k * 2 - 1 - sy;
        if (here <= high * 0.75) { const t = Math.min(1, here / 6 + (tone[j] & 31) / 90); mix(out, at, GRASS, t, 1); return; }
        break;
      }
      if (mat[j] !== AIR) break;
    }
    out[at] = 200; out[at + 1] = 220; out[at + 2] = 220; out[at + 3] = 0; return;
  }
  const t = (tone[i] ^ (sx * 90 + sy * 37)) & 255, above = y > 0 ? mat[i - W] : AIR;
  if (m === WATER) {
    let deep = 0; while (deep < 40 && y - deep > 0 && (mat[i - deep * W] === WATER || mat[i - deep * W] === BUILT)) deep++; // a bridge does not change the water
    const f = Math.sqrt(deep / 40), top = above === AIR && sy === 0;
    out[at] = top ? 206 : 92 - 50 * f; out[at + 1] = top ? 240 : 186 - 66 * f; out[at + 2] = top ? 244 : 208 - 48 * f; out[at + 3] = top ? 220 : 120 + 66 * f;
    return;
  }
  // Light falls from above and fades within the first cells; the front is a little darker towards the bottom of the box.
  let deep = 0; while (deep < 10 && y - deep > 0 && mat[i - deep * W] !== AIR && mat[i - deep * W] !== WATER) deep++;
  let light = 1.1 - deep * 0.018 - (y / H) * 0.1;
  if (above === AIR && sy === 0) light += 0.12;
  if (y < H - 1 && mat[i + W] === AIR) light -= 0.16;
  if (m === EARTH || m === SAND) light *= 1 - Math.min(24, wet[i]) * (m === EARTH ? 0.0135 : 0.009);
  if (m === EARTH && grass[i] && (above === AIR || above === WATER)) { mix(out, at, GRASS, 0.12 + t / 1000, light); return; }
  // Grains lie in soft patches: the own shade counts little for earth, more for pebbles.
  const patch = (Math.sin(x * 0.21 + Math.sin(y * 0.17) * 2) + Math.sin(y * 0.31 + x * 0.07)) * 0.18 + 0.4;
  mix(out, at, BASE[m], m === STONE ? t / 255 : m === SNOW ? 0.4 + t / 500 : patch + (t - 128) / (m === SAND ? 420 : 520), light);
}
function mix(out: Uint8Array, at: number, [a, b]: [RGB, RGB], t: number, light: number): void {
  t = t < 0 ? 0 : t > 1 ? 1 : t;
  for (let k = 0; k < 3; k++) { const v = (a[k] + (b[k] - a[k]) * t) * light; out[at + k] = v > 255 ? 255 : v; }
  out[at + 3] = 255;
}
