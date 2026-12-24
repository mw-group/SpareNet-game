// Every picture of the game. Each name has one function that paints it. A file of the same name in assets/ (listed in
// pictures.ts by art-tool/pictures: `node pictures.mjs`) takes its place, and no other code has to change.

import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Brush, circle, fbm, hex, join, lit, melt, mix, noise, oval, poly, rect, rough, step, stick, turn, type RGB, type Shape } from './brush';
import { FILES } from './pictures';

export type Season = 'summer' | 'maple' | 'snow';
const BAMBOO = hex('#a7ab55'), DRY = hex('#c9b170'), STONE = hex('#868c84'), WATER = hex('#cfe9e6'), MOSS = hex('#5c7a35'), DARK = hex('#1d2a22'), GRAVEL = hex('#b9b7a6');

interface Pic { size: [number, number]; sharp?: number; draw: (b: Brush) => void }

/** A length of bamboo with its knots, from a to b. */
function cane(b: Brush, ax: number, ay: number, bx: number, by: number, r: number, base: RGB = BAMBOO, knots: number[] = [0.18, 0.62]): void {
  const len = Math.hypot(bx - ax, by - ay), ux = (bx - ax) / len, uy = (by - ay) / len, box: [number, number, number, number] = [Math.min(ax, bx) - r - 6, Math.min(ay, by) - r - 6, Math.max(ax, bx) + r + 6, Math.max(ay, by) + r + 6];
  b.fill(stick(ax, ay, bx, by, r), (x, y) => {
    const along = (x - ax) * ux + (y - ay) * uy, side = ((x - ax) * -uy + (y - ay) * ux) / r, up = side * (ux >= 0 ? 1 : -1);
    let c = lit(mix(base, DRY, fbm(along / 40, side * 0.8, 5) * 0.7), -0.55 * step(-0.1, -1, up) + 0.34 * Math.exp(-((up - 0.5) ** 2) * 22) + (noise(along / 26, up * 9, 3) - 0.5) * 0.13);
    for (const k of knots) { const d = along - k * len; c = lit(c, -0.45 * Math.exp(-(d * d) / 3) + 0.3 * Math.exp(-((d - 4) ** 2) / 5)); }
    return c;
  }, { box: box });
}
function rock(b: Brush, cx: number, cy: number, rx: number, ry: number, seed: number, moss = 0.4, base: RGB = STONE): void {
  const s = rough(oval(cx, cy, rx, ry), Math.max(rx, ry) * 0.55, Math.min(rx, ry) * 0.16, seed);
  b.body(s, (x, y) => mix(mix(base, lit(base, -0.35), fbm(x / 9, y / 9, seed + 4)), MOSS, moss * step(0.45, 0.62, fbm(x / 14, y / 10, seed + 9)) * step(cy - ry * 0.6, cy + ry * 0.5, y)), Math.min(rx, ry) * 0.75, { light: 0.62, grain: 0.32, seed: seed });
}
const LONG: Record<number, number> = { 2: 74, 3: 84, 4: 94, 5: 104, 6: 116, 8: 134 }, FAT: Record<number, number> = { 2: 13, 3: 14.5, 4: 16, 5: 17.5, 6: 19, 8: 22 };
/** Distance from the pivot of a tube to its mouth, and how thick it is. */
export const tubeSize = (c: number): { long: number; fat: number } => ({ long: LONG[c], fat: FAT[c] });

/** A tube lies level, its pivot in the middle of the picture, its mouth to the right, cut slantwise. */
function tube(c: number): Pic {
  const l = LONG[c], r = FAT[c];
  return { size: [l * 1.5, r * 2 + 14], draw: (b) => {
    const a = -l * 0.62, e = l * 0.6;
    cane(b, a + r, 0, e - r, 0, r, BAMBOO, [0.34, 0.03]);
    // The mouth: cut away above, dark inside.
    const cut = poly([e - r * 2.7, r + 3, e + 9, r + 3, e + 9, -r * 0.45]);
    b.fill(both2(stick(a + r, 0, e - r, 0, r), cut), (x, y) => lit(mix(DARK, BAMBOO, 0.25 + 0.3 * step(0, -r, y)), -0.1));
    b.fill(stick(e - r * 2.6, r * 0.96, e - 1, -r * 0.42, 1.5), '#e3dba0');
    b.fill(rect(0, 0, 9, r * 2 + 7, 3), (x) => lit(hex('#5b4a33'), 0.3 - Math.abs(x + 1.5) * 0.12));
  } };
}
const both2 = (a: Shape, b: Shape): Shape => (x, y) => Math.max(a(x, y), b(x, y));
/** The swing: half a cane with a wall in the middle, balanced on its pivot. */
function swing(c: number): Pic {
  const l = 46 + c * 5.5, r = 13 + c * 1.6;
  return { size: [l * 2 + 16, r * 2 + 22], draw: (b) => {
    const hull = both2(stick(-l + r, 0, l - r, 0, r), (_x, y) => y - r * 0.3);
    b.fill(oval(0, r * 0.3, l - 3, r * 0.34), (x) => lit(mix(DARK, BAMBOO, 0.28), -0.25 + Math.abs(x) / l * 0.3));
    b.fill(hull, (x, y) => { let q = lit(mix(BAMBOO, DRY, 0.35 + fbm(x / 30, y / 6, 8) * 0.5), 0.26 * Math.exp(-((y + r * 0.05) ** 2) / 14) - 0.6 * step(-r * 0.2, -r, y)); for (const k of [-0.55, 0.55]) q = lit(q, -0.4 * Math.exp(-((x - k * l) ** 2) / 4)); return q; });
    b.fill(both2(stick(-l + r, 0, l - r, 0, r + 1), (_x, y) => Math.abs(y - r * 0.3) - 1.3), '#e6dda6');
    b.body(poly([-6, -r * 0.2, 6, -r * 0.2, 3.5, r + 6, -3.5, r + 6]), '#8c7a4a', 4);
    b.body(circle(0, -r * 0.35, 5), '#4c3e2c', 4);
  } };
}
function ground(b: Brush, season: Season, seed: number, from: number): void {
  const snow = season === 'snow', leaf: RGB = season === 'maple' ? hex('#b9542f') : hex('#7d9a48');
  b.wash((x, y) => {
    const deep = step(from + 60, from - 700, y), g = fbm(x / 5, y / 3, seed, 2), wide = fbm(x / 150, y / 60, seed + 3);
    const moss = step(0.5, 0.6, wide + deep * 0.08 + (Math.abs(x) / 360 - 0.62) * 0.6);
    let c = lit(mix(GRAVEL, hex('#8f9285'), deep * 0.5), (g - 0.5) * 0.36 + 0.05 * Math.sin((y + Math.sin(x / 90) * 14) / 5.5) * (1 - moss));
    c = mix(c, lit(mix(MOSS, hex('#39512a'), fbm(x / 40, y / 24, seed + 6)), (fbm(x / 3, y / 3, seed + 1, 2) - 0.45) * 0.5), moss * 0.95);
    if (snow) c = mix(c, lit(hex('#dfe7ea'), (fbm(x / 60, y / 26, seed + 2) - 0.6) * 0.35), 0.35 + 0.65 * step(0.4, 0.56, fbm(x / 120, y / 50, seed + 5) + 0.06));
    const bit = noise(x / 7, y / 5, seed + 11); if (bit > 0.86 && !snow) c = mix(c, leaf, (bit - 0.86) * (season === 'maple' ? 7 : 2.6) * step(0.5, 0.7, noise(x / 70, y / 50, seed + 12)));
    return c;
  });
}
function leaves(b: Brush, cx: number, cy: number, w: number, h: number, base: RGB, seed: number, snow: boolean, n = 60): void {
  for (let i = 0; i < n; i++) {
    const a = noise(i * 1.7, seed) * 6.283, k = Math.sqrt(noise(i * 2.3, seed + 5)), x = cx + Math.cos(a) * w * k, y = cy + Math.sin(a) * h * k, r = 15 + noise(i, seed + 8) * 26, up = (y - cy) / h, c = lit(mix(base, hex('#24381f'), 0.5 - up * 0.45 + (noise(i * 3.1, seed + 2) - 0.5) * 0.4), up * 0.12);
    b.fill(rough(oval(x, y, r * 1.25, r * 0.8), 12, 7, seed + i), (px, py) => { const q = lit(c, (fbm(px / 6, py / 5, seed + i, 2) - 0.45) * 0.5); return snow ? mix(q, [232, 238, 240], step(y, y + r * 0.6, py) * 0.85) : q; }, { soft: 5, box: [x - r * 1.6, y - r * 1.2, x + r * 1.6, y + r * 1.2] });
  }
}
/** The place behind a corner: `kind` 0 a dry stone wall, 1 a bamboo fence, 2 the veranda with paper doors. */
function place(kind: number, season: Season): Pic {
  return { size: [900, 1600], sharp: 0.5, draw: (b) => {
    const foot = 330, snow = season === 'snow', green: RGB = season === 'maple' ? hex('#c0562c') : snow ? hex('#6f7f6a') : hex('#6f9440');
    ground(b, season, 20 + kind * 9, foot);
    if (kind === 0) {
      b.fill(rect(0, foot + 260, 1000, 520), '#3a4139');
      for (let r = 0; r < 7; r++) for (let i = -4; i < 5; i++) { const s = r * 13 + i + 5; rock(b, i * 118 + (r % 2) * 58 + (noise(s, 1) - 0.5) * 30, foot + 24 + r * 62, 62 + noise(s, 2) * 14, 33 + noise(s, 3) * 6, s, 0.75); }
      leaves(b, -290, foot + 400, 270, 160, green, 3, snow); leaves(b, 320, foot + 330, 200, 210, green, 8, snow, 50);
    } else if (kind === 1) {
      b.fill(rect(0, foot + 260, 1000, 520), (x, y) => mix(hex('#26352a'), hex('#4c6340'), fbm(x / 60, y / 90, 4)));
      leaves(b, 0, foot + 470, 460, 170, green, 5, snow, 90);
      for (let i = -17; i <= 17; i++) cane(b, i * 27 + (noise(i, 4) - 0.5) * 5, foot - 6, i * 27, foot + 300 + noise(i, 7) * 16, 12, mix(DRY, BAMBOO, noise(i, 9)), [0.2 + noise(i, 3) * 0.1, 0.55, 0.85]);
      for (const y of [foot + 70, foot + 230]) { cane(b, -470, y, 470, y, 13, DRY, [0.1, 0.32, 0.55, 0.8]); for (let i = -6; i <= 6; i++) b.fill(rect(i * 74, y, 9, 34, 4), '#3b3127'); }
    } else {
      b.fill(rect(0, foot + 280, 1000, 560), '#4a3a2b');
      for (let i = -2; i <= 2; i++) {
        b.fill(rect(i * 196, foot + 300, 178, 420), (x, y) => lit(hex(season === 'maple' ? '#efdcb4' : '#e6e3d0'), (fbm(x / 80, y / 80, 6) - 0.6) * 0.2 - step(foot + 420, foot + 120, y) * 0.12));
        for (let k = -1; k <= 1; k++) b.fill(rect(i * 196 + k * 52, foot + 300, 4, 420), '#6b523a'); for (let k = -3; k <= 3; k++) b.fill(rect(i * 196, foot + 300 + k * 60, 178, 4), '#6b523a');
      }
      b.fill(rect(0, foot + 44, 1000, 74), (x, y) => lit(hex('#8a6a48'), (fbm(x / 160, y / 5, 2) - 0.5) * 0.45 + 0.2 * step(foot + 70, foot + 82, y)));
      b.shade(rect(0, foot - 10, 1000, 50), 40, 0.55);
      leaves(b, 390, foot + 330, 130, 260, green, 9, snow, 46);
    }
    b.shade(rect(0, foot - 6, 1000, 26), 46, 0.45);
    // Stones at both edges frame the place where the water works.
    for (let i = 0; i < 9; i++) { const y = foot - 60 - i * 118, side = i % 2 ? 1 : -1; b.shade(oval(side * (398 + noise(i, 5) * 24), y - 26, 92, 30), 26, 0.4); rock(b, side * (402 + noise(i, 5) * 24), y, 76 + noise(i, 8) * 26, 46 + noise(i, 3) * 14, 40 + i + kind * 7, snow ? 0.1 : 0.9, snow ? hex('#aab3b4') : STONE); }
    b.blur(2.2);
    // Light falls in from the upper left, the lower edge lies in the shade.
    b.fill(() => -1e6, '#fff0c4', { alpha: 0.05 });
    b.fill((x, y) => 0.92 - Math.hypot(x / 520, (y - 60) / 900), '#101a14', { soft: 0.9, alpha: 0.75 });
  } };
}
/** The whole garden from above: moss, raked gravel and one stream that winds past all corners. */
export const SPOT = (i: number): { x: number; y: number } => { const r = Math.floor(i / 4), c = i % 4; return { x: (r % 2 ? 3 - c : c) * 164 - 246 + Math.sin(i * 2.4) * 12, y: 400 - r * 146 + Math.sin(i * 1.9) * 22 }; };
/** The bed of the stream as a row of points: a round curve through all corners. */
export const COURSE: { x: number; y: number }[] = ((): { x: number; y: number }[] => {
  const p = [{ x: -560, y: 470 }, ...Array.from({ length: 24 }, (_, i) => SPOT(i)), { x: 60, y: -560 }, { x: 40, y: -900 }], out: { x: number; y: number }[] = [];
  // At the end of a row the water swings out before it turns back.
  for (let r = 4; r >= 0; r--) { const i = 1 + r * 4 + 3, a = p[i], b = p[i + 1]; p.splice(i + 1, 0, { x: (a.x + b.x) / 2 + (r % 2 ? -78 : 78), y: (a.y + b.y) / 2 }); }
  const at = (i: number): { x: number; y: number } => p[Math.max(0, Math.min(p.length - 1, i))];
  for (let i = 0; i < p.length - 1; i++) for (let k = 0; k < 6; k++) { const t = k / 6, a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2), f = (q: 'x' | 'y'): number => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t * t * t); out.push({ x: f('x'), y: f('y') }); }
  return out;
})();
function map(season: Season): Pic {
  return { size: [900, 1600], sharp: 0.5, draw: (b) => {
    const snow = season === 'snow';
    b.wash((x, y) => {
      const wide = fbm(x / 130, y / 110, 31), fine = fbm(x / 5, y / 4, 7, 2), gravel = step(0.55, 0.6, wide);
      let c = lit(mix(hex('#41592c'), hex('#6d8a3d'), fbm(x / 50, y / 40, 9)), (fine - 0.5) * 0.55);
      c = mix(c, lit(GRAVEL, (fine - 0.5) * 0.25 - 0.1 + 0.07 * Math.sin((Math.hypot(x - 60, y - 40) + fbm(x / 60, y / 60, 2) * 30) / 5)), gravel);
      if (season === 'maple') { const n = noise(x / 6, y / 6, 14); if (n > 0.72) c = mix(c, mix(hex('#c4502a'), hex('#d98d3a'), noise(x / 9, y / 9, 3)), (n - 0.72) * 6 * step(0.35, 0.6, noise(x / 90, y / 90, 5))); }
      if (snow) c = mix(c, lit(hex('#dde6ea'), (fbm(x / 40, y / 34, 12) - 0.6) * 0.4), 0.25 + 0.75 * step(0.36, 0.52, fbm(x / 90, y / 70, 8) + 0.08));
      return c;
    });
    const bed = (more: number, ink: (x: number, y: number) => RGB, soft: number, alpha = 1): void => COURSE.forEach((p, i) => { const q = COURSE[i + 1]; if (!q) return; const w = (k: number): number => 15 + 5 * Math.sin(k * 0.31) + more; b.fill(rough(stick(p.x, p.y, q.x, q.y, w(i), w(i + 1)), 26, 6, 3), ink, { soft: soft, alpha: alpha, box: [Math.min(p.x, q.x) - 40, Math.min(p.y, q.y) - 40, Math.max(p.x, q.x) + 40, Math.max(p.y, q.y) + 40] }); });
    bed(10, (x, y) => lit(mix(STONE, MOSS, 0.6 * step(0.45, 0.62, fbm(x / 20, y / 20, 5))), (fbm(x / 9, y / 9, 6) - 0.5) * 0.8), 5);
    bed(1, () => hex('#1f3a38'), 5);
    bed(-4, (x, y) => lit(mix(hex('#34595a'), hex('#86aaa3'), step(0.42, 0.75, fbm(x / 20, y / 9, 5))), (noise(x / 16, y / 4, 8) - 0.42) * 0.35), 5);
    const leaf: RGB = season === 'maple' ? hex('#bf5429') : snow ? hex('#7b8b78') : hex('#587a36');
    for (const [x, y, w, h] of [[-420, 700, 150, 100], [410, 690, 170, 110], [-430, -640, 150, 130], [430, -600, 140, 150], [430, 60, 70, 110], [-440, 120, 66, 110]]) { b.shade(oval(x + 12, y - 18, w, h), 40, 0.4); leaves(b, x, y, w, h, leaf, Math.round(x + y), snow, 44); }
    b.blur(1.6);
    b.fill((x, y) => 0.95 - Math.hypot(x / 560, y / 900), '#101a14', { soft: 0.9, alpha: 0.6 });
  } };
}

export const PICS: Record<string, Pic> = {
  pipe: { size: [150, 70], draw: (b) => { cane(b, -96, 14, 34, -2, 15, BAMBOO, [0.3, 0.72]); b.fill(turn(oval(38, -3, 7, 14.5), -7), '#1c241b'); b.fill(turn(oval(38, -3, 7, 14.5), -7), '#dcd59a', { alpha: 0 }); } },
  legs: { size: [70, 74], draw: (b) => { b.shade(oval(2, -28, 30, 7), 8, 0.4); cane(b, -15, -28, -11, 26, 5, DRY, [0.5]); cane(b, 15, -28, 11, 26, 5, DRY, [0.42]); b.fill(rect(0, 12, 32, 5, 2), '#5b4a33'); } },
  knock: { size: [64, 44], draw: (b) => { b.shade(oval(2, -13, 27, 7), 8, 0.45); rock(b, 0, -1, 26, 14, 12, 0.5); } },
  split: { size: [124, 88], draw: (b) => {
    b.shade(oval(0, -32, 54, 9), 10, 0.45);
    const s = rough(poly([-52, -34, -44, -6, -10, 26, 8, 28, 46, 0, 52, -34]), 26, 4, 6);
    b.body(s, (x, y) => mix(STONE, MOSS, 0.6 * step(0.5, 0.66, fbm(x / 12, y / 10, 3)) * step(6, -22, y)), 18, { light: 0.7, grain: 0.35, seed: 4 });
    // Two runnels; the left one lies a little lower, so an odd spoon goes there.
    b.fill(stick(-3, 25, -41, -11, 5.5, 6.5), (x, y) => lit(WATER, -0.45 + noise(x / 7, y / 4) * 0.3), { soft: 2 }); b.fill(stick(3, 27, 42, -3, 4.5, 5), (x, y) => lit(WATER, -0.5 + noise(x / 7, y / 4) * 0.3), { soft: 2 });
  } },
  bowl: { size: [116, 70], draw: (b) => {
    b.shade(oval(3, -22, 52, 11), 12, 0.5);
    b.body(rough(melt(10, oval(0, -2, 48, 24), oval(0, 8, 50, 17)), 24, 2.4, 5), (x, y) => mix(STONE, MOSS, 0.7 * step(0.5, 0.64, fbm(x / 13, y / 9, 8)) * step(4, -16, y)), 15, { light: 0.62, grain: 0.34, seed: 6 });
    b.fill(oval(0, 10, 39, 11.5), '#242e2a'); b.fill(oval(0, 9, 36, 9.6), (x, y) => lit(mix(hex('#33605f'), WATER, step(-4, 16, y + x * 0.1) * 0.55), 0.35 * Math.exp(-((x + 14) ** 2) / 60 - ((y - 12) ** 2) / 5)));
  } },
  glow: { size: [170, 110], sharp: 1, draw: (b) => { b.fill((x, y) => Math.hypot(x / 80, y / 48) - 0.55, '#fff3c0', { soft: 0.85, alpha: 0.75 }); } },
  ring: { size: [100, 34], draw: (b) => { b.fill((x, y) => Math.abs(oval(0, 0, 44, 12)(x, y)) - 1.1, '#f2fffb', { soft: 2 }); } },
  gutter: { size: [120, 20], draw: (b) => { const h = both2(stick(-54, 3, 54, 3, 8), (_x, y) => y - 3); b.fill(h, (x, y) => lit(mix(BAMBOO, DRY, 0.5), 0.2 * Math.exp(-((y + 1) ** 2) / 5) - 0.5 * step(-1, -7, y) - 0.35 * Math.exp(-((x - 20) ** 2) / 3))); b.fill(rect(0, 3, 112, 2.4, 1), '#e6dda6'); } },
  stream: { size: [20, 80], draw: (b) => { b.fill(rect(0, 0, 13, 78, 5), (x, y) => lit(WATER, 0.5 * Math.exp(-((x + 2.5) ** 2) / 4) - 0.25 * step(2, 6, x) + (noise(x / 3, y / 16) - 0.5) * 0.3), { soft: 3, alpha: 0.9 }); } },
  drop: { size: [16, 22], draw: (b) => { b.body(melt(4, circle(0, -3, 5), stick(0, -2, 0, 8, 3.4, 0.4)), '#d6f0ec', 5, { light: 0.8 }); } },
  hole: { size: [84, 84], draw: (b) => { b.fill(circle(0, 0, 38), '#0f1a14', { alpha: 0.42, soft: 6 }); b.fill((x, y) => Math.max(Math.abs(Math.hypot(x, y) - 34) - 1.6, Math.sin(Math.atan2(y, x) * 9) * 9 - 4), '#f1ecd2'); b.fill(join(rect(0, 0, 24, 4, 2), rect(0, 0, 4, 24, 2)), '#f1ecd2'); } },
  'spot-shut': { size: [96, 70], draw: (b) => { b.shade(oval(2, -12, 34, 12), 10, 0.35); rock(b, 0, 0, 32, 17, 61, 0.6, hex('#6d746c')); } },
  'spot-open': { size: [110, 100], draw: (b) => { b.fill((x, y) => Math.hypot(x / 52, y / 44) - 0.5, '#ffe9a8', { soft: 0.9, alpha: 0.7 }); b.shade(oval(2, -14, 38, 12), 10, 0.45); rock(b, 0, 0, 36, 20, 62, 0.2, hex('#a5aa9d')); b.fill(oval(0, 5, 22, 9), '#38534c'); } },
  'spot-done': { size: [116, 100], draw: (b) => {
    b.shade(oval(4, -16, 48, 16), 12, 0.5); b.body(rough(oval(0, -6, 48, 25), 12, 5, 9), (x, y) => mix(MOSS, hex('#9bb657'), fbm(x / 6, y / 5, 4)), 14, { light: 0.5, grain: 0.5, seed: 3 });
    b.body(oval(6, 0, 25, 14), STONE, 8, { grain: 0.3 }); b.fill(oval(6, 4, 19, 8), (x, y) => lit(mix(hex('#33605f'), WATER, step(-2, 12, y)), 0));
    cane(b, -34, 8, 0, 20, 5.5, BAMBOO, [0.4]); cane(b, -22, -6, -20, 12, 2.6, DRY, []);
  } },
  koi: { size: [70, 34], draw: (b) => { b.fill(melt(6, oval(6, 0, 22, 8), stick(-12, 0, -28, 7, 4, 1), stick(-12, 0, -28, -7, 4, 1), stick(8, 0, 2, 13, 3, 1), stick(8, 0, 2, -13, 3, 1)), (x, y) => mix(hex('#f4efe4'), hex('#e0662f'), step(0.48, 0.56, noise(x / 11, y / 9, 4) + 0.06)), { soft: 2 }); b.fill(join(circle(21, 3.5, 1.3), circle(21, -3.5, 1.3)), '#1c1c1c'); } },
  lantern: { size: [90, 130], draw: (b) => { b.shade(oval(2, -56, 34, 9), 10, 0.45); const g = hex('#9a9f95'); b.body(rect(0, -46, 48, 16, 3), g, 6, { grain: 0.4 }); b.body(rect(0, -18, 18, 48, 3), g, 7, { grain: 0.4 }); b.body(rect(0, 10, 46, 12, 3), g, 6, { grain: 0.4 }); b.body(rect(0, 28, 34, 26, 2), g, 6, { grain: 0.4 }); b.fill(rect(0, 28, 20, 17, 3), '#ffe3a0'); b.body(poly([-42, 40, 42, 40, 14, 58, -14, 58]), g, 7, { grain: 0.4 }); b.body(circle(0, 60, 5), g, 4); } },
  guest0: { size: [120, 150], draw: (b) => { b.body(melt(22, oval(0, -28, 40, 42), oval(0, 10, 30, 22)), (x, y) => mix(hex('#e9e2d2'), hex('#c9c0ae'), fbm(x / 14, y / 20, 2)), 24, { light: 0.4 }); b.body(oval(2, 42, 19, 22), '#4b382c', 14, { light: 0.35 }); b.body(melt(8, oval(1, 64, 23, 13), oval(1, 54, 20, 6)), '#f5f0e4', 9, { light: 0.4 }); b.fill(rect(0, 0, 62, 5, 2), '#b9ae98', { alpha: 0.8, over: true }); } },
  guest1: { size: [100, 130], draw: (b) => { b.body(melt(18, oval(0, -26, 31, 34), oval(0, 4, 23, 16)), (x, y) => (Math.abs(((y + 100) % 16) - 8) < 3 ? hex('#e6dcc2') : hex('#3c6a86')), 20, { light: 0.4 }); b.body(oval(0, 32, 19, 21), '#2b2422', 13, { light: 0.4, grain: 0.25 }); cane(b, 20, -16, 41, 22, 3, DRY, []); cane(b, -20, -16, -39, 24, 3, DRY, []); } },
  guest2: { size: [130, 140], draw: (b) => { b.body(melt(24, oval(0, -26, 42, 38), oval(-3, 8, 32, 20)), (x, y) => mix(hex('#4c5a4a'), hex('#36423a'), fbm(x / 10, y / 24, 2)), 24, { light: 0.4 }); b.body(oval(-4, 36, 18, 19), '#d9d6cb', 12, { light: 0.4 }); b.body(melt(6, oval(-4, 47, 44, 8), poly([-34, 48, 26, 48, -2, 68, -8, 68])), (x, y) => lit(hex('#cdb171'), 0.12 * Math.sin(x / 2.2)), 9, { light: 0.4 }); } },
  chair: { size: [100, 90], draw: (b) => { b.shade(oval(0, -34, 40, 8), 10, 0.4); for (const x of [-30, 30]) cane(b, x, -34, x * 0.9, 0, 4, DRY, [0.5]); b.fill(rect(0, 2, 84, 13, 4), (x, y) => lit(hex('#a5794c'), (fbm(x / 40, y / 3, 3) - 0.4) * 0.5)); } },
};
for (const c of [2, 3, 4, 5, 6, 8]) { PICS['tube' + c] = tube(c); PICS['swing' + c] = swing(c); }
export const SEASONS: Season[] = ['summer', 'maple', 'snow'];
for (const s of SEASONS) { for (let k = 0; k < 3; k++) PICS[`place${k}-${s}`] = place(k, s); PICS['map-' + s] = map(s); }
PICS.tea = { size: [900, 1600], sharp: 0.5, draw: (b) => {
  // From inside the dark room: the open paper doors and the garden at dusk behind them.
  const g = new Brush(900, 1600, 0.5); map('summer').draw(g); b.lay(g, 0, 70, 1);
  b.wash('#1a2430', 0.35);
  for (const s of [-1, 1]) {
    b.fill(rect(s * 385, 60, 210, 1000), (x, y) => lit(hex('#e9ddbd'), (fbm(x / 90, y / 90, 6) - 0.75) * 0.3 - step(0, -500, y) * 0.3));
    for (let k = 0; k < 4; k++) b.fill(rect(s * (300 + k * 58), 60, 5, 1000), '#4d3a29'); for (let k = -5; k <= 5; k++) b.fill(rect(s * 385, 60 + k * 92, 210, 5), '#4d3a29');
  }
  b.fill(rect(0, 640, 900, 170), (x, y) => lit(hex('#3a2b20'), (fbm(x / 160, y / 6, 2) - 0.5) * 0.4)); b.shade(rect(0, 545, 900, 20), 40, 0.6);
  b.fill(rect(0, -640, 900, 420), (x, y) => lit(mix(hex('#a89a5e'), hex('#6d6440'), step(-430, -800, y)), (noise(x / 60, y / 1.6, 3) - 0.5) * 0.3 - (Math.abs(x) % 300 < 5 ? 0.5 : 0)));
  b.fill(rect(0, -432, 900, 14), '#35271c'); b.blur(1.5); b.fill((x, y) => 0.8 - Math.hypot(x / 500, (y - 60) / 900), '#0c0f12', { soft: 1, alpha: 0.8 });
} };

/** File names for assets.images; empty as long as no picture has been drawn. */
export const IMAGES = FILES;
const made: Record<string, boolean> = {};
/** Makes a picture ready to be used by its name. */
export function ready(ctx: Ctx, name: string): string {
  if (FILES[name] || made[name]) return name;
  const p = PICS[name], b = new Brush(p.size[0], p.size[1], p.sharp ?? 2);
  p.draw(b);
  paint(ctx).write(name, b.done(), { width: p.size[0], height: p.size[1] });
  made[name] = true;
  return name;
}
/** Large pictures are given back when another one takes their place. */
export function forget(ctx: Ctx, name: string): void { if (made[name]) { paint(ctx).drop(name); made[name] = false; } }
export function pic(ctx: Ctx, name: string, x: number, y: number, layer: number, scale = 1): Actor { const s = PICS[name].size; return ctx.world.spawn({ x: x, y: y, image: ready(ctx, name), size: { width: s[0] * scale, height: s[1] * scale }, layer: layer }); }
