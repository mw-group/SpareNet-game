// Every picture of The Moon for a Clock, one name and one function each: a woodcut in night blue, pale lines cut out of the
// dark, one coral colour, and a moon whose lit edge is computed. A picture of the same name in PICTURES (made later by a
// painter) takes the place of the drawn one; never replace moon-*, they must stay exact.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, blob, box, cloud, curve, oval } from './draw';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};
export const C = { ink: '#081022', night: '#10234a', blue: '#254a86', line: '#8db4e3', pale: '#e6eefa', moon: '#fff0bf', coral: '#ff7452', soft: '#a9bfdf' };

type Draw = { width: number; height: number; k?: number; draw: (p: Pic) => void };
const list: Record<string, Draw> = {};
const add = (name: string, width: number, height: number, draw: (p: Pic) => void, k = 2): void => { list[name] = { width, height, draw, k }; };
type P2 = [number, number];
let seed = 5; const rnd = (): number => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };

/** A cut of the knife: a line that runs out at both ends. */
const cut = (p: Pic, d: string, w = 3, c: string = C.line, a = 1): void => { p.line(d, c, w, { thin: 0.4, a }); };
/** A flat shape with a pale contour, as left standing on the block. */
const slab = (p: Pic, d: string, c: string = C.ink, w = 3, l: string = C.line): void => { p.fill(d, c); if (w) p.line(d, l, w); };
/** Many cuts inside a shape. */
const cuts = (p: Pic, d: string, l: [number, number, number, number][], w = 2.4, c: string = C.line): void => { p.within(d, () => { for (const [x, y, x2, y2] of l) cut(p, `M${x} ${y}Q${(x + x2) / 2 + (y2 - y) * 0.08} ${(y + y2) / 2 - (x2 - x) * 0.08} ${x2} ${y2}`, w, c); }); };
const waves = (p: Pic, w: number, y0: number, y1: number, c: string, step = 22, big = 1): void => { for (let y = y0, r = 0; y < y1; y += step + r * 2.4, r++) for (let x = -w / 2 - rnd() * 60; x < w / 2; x += 60 + rnd() * 90 + r * 6) { const l = (26 + rnd() * 34 + r * 5) * big; cut(p, `M${x} ${y}Q${x + l * 0.3} ${y - 6 * big} ${x + l * 0.5} ${y}Q${x + l * 0.75} ${y + 5 * big} ${x + l} ${y - 1}`, 1.8 + r * 0.22, c, 0.75); } };

// ───────── Sky, sea, land ─────────
const sky = (p: Pic, w: number, top: number, low: number): void => {
  const bands = ['#0a1733', '#0d1d40', '#11264f', '#163060', '#1c3c74', '#254a86']; const h = low - top;
  bands.forEach((c, i) => { const y = top + h * (i ? 0.16 + 0.15 * i : 0), pts: P2[] = []; for (let x = -w / 2 - 20; x <= w / 2 + 20; x += 60) pts.push([x, y + (i ? Math.sin(x * 0.012 + i * 1.7) * 9 : 0)]); p.fill(`${curve(pts)}L${w / 2 + 20} ${low + 4}L${-w / 2 - 20} ${low + 4}Z`, c); });
  for (let i = 0; i < 90; i++) { const t = Math.pow(rnd(), 0.6), y = top + h * (0.3 + 0.7 * t), x = (rnd() - 0.5) * w * 1.1, l = 40 + rnd() * 120; cut(p, `M${x} ${y}Q${x + l / 2} ${y - 3 + rnd() * 6} ${x + l} ${y}`, 1.2 + t * 1.5, '#5d8cc6', 0.16 + 0.3 * t); }
  for (let i = 0; i < 46; i++) { const x = (rnd() - 0.5) * w, y = top + rnd() * h * 0.72, r = 1.6 + rnd() * 2.6; p.fill(`M${x} ${y - r * 2}L${x + r * 0.5} ${y - r * 0.5}L${x + r * 2} ${y}L${x + r * 0.5} ${y + r * 0.5}L${x} ${y + r * 2}L${x - r * 0.5} ${y + r * 0.5}L${x - r * 2} ${y}L${x - r * 0.5} ${y - r * 0.5}Z`, C.pale, { a: 0.35 + rnd() * 0.4 }); }
};
/** Sky down to 70 below the middle, then the sea. */
add('night', 760, 1000, (p) => { seed = 5; sky(p, 760, -500, 70); p.fill(box(0, 290, 760, 440), '#0a1530'); waves(p, 760, 92, 500, '#4d7bb6'); }, 1.6);
add('land', 760, 130, (p) => {
  const d = 'M-390 70L-390 -8C-330 -30 -300 -14 -262 -26C-220 -52 -190 -44 -160 -22C-110 -8 -60 -18 0 -20C60 -20 96 -10 140 -22C190 -58 236 -56 270 -30C310 -16 350 -26 390 -14L390 70C300 52 200 62 100 54C0 50 -100 62 -200 54C-280 48 -340 60 -390 70Z';
  slab(p, d, C.ink, 3); cuts(p, d, [[-250, -34, -200, 0], [-232, -40, -180, -4], [-210, -42, -164, -10], [178, -40, 226, 0], [200, -48, 250, -4], [222, -50, 276, -8], [-120, 6, -40, 8], [30, 8, 130, 10], [-330, 10, -270, 8], [290, 6, 360, 4], [-60, 26, 50, 28], [150, 28, 240, 26], [-240, 30, -140, 32]], 2.6);
  for (const [x, y, k] of [[-318, -18, 1], [-292, -20, 0.8], [116, -16, 0.9], [340, -20, 1.1], [-128, -14, 0.8]] as [number, number, number][]) { slab(p, `M${x - 13 * k} ${y}L${x} ${y - 36 * k}L${x + 13 * k} ${y}Z`, C.ink, 2.4); for (let i = 1; i < 4; i++) cut(p, `M${x} ${y - 34 * k + i * 8 * k}L${x + 9 * k} ${y - 26 * k + i * 8 * k}`, 1.8); }
}, 1.6);
add('tower', 70, 130, (p) => { p.fill(oval(0, -44, 26, 22), C.moon, { a: 0.35, blur: 10 }); slab(p, 'M-13 62L-9 -28L9 -28L13 62Z', C.ink, 3); cuts(p, 'M-13 62L-9 -28L9 -28L13 62Z', [[-14, 0, 14, -10], [-14, 8, 14, -2], [-14, 38, 14, 28], [-14, 46, 14, 36]], 4, C.coral); slab(p, box(0, -31, 26, 6), C.ink, 2.4); slab(p, box(0, -44, 14, 20), C.moon, 2.4); slab(p, 'M-13 -54L0 -64L13 -54Z', C.coral, 2.4); });
add('post', 110, 170, (p) => { slab(p, box(0, 26, 11, 112), C.ink, 3); cut(p, 'M-1 -20L-1 74', 2); slab(p, 'M-38 -62L38 -62L38 -26L-38 -26Z', C.coral, 3.4, C.pale); p.fill('M-11 -66L0 -80L11 -66Z', C.coral); p.line('M-11 -66L0 -80L11 -66', C.pale, 3); });
add('cloud', 520, 230, (p) => { const d = blob([[-240, 30], [-190, -30], [-130, -40], [-90, -88], [-10, -96], [40, -58], [110, -76], [170, -30], [236, -6], [226, 50], [120, 74], [0, 66], [-110, 80], [-210, 66]]); p.fill(d, '#16305c'); p.line(d, C.line, 3.4); p.within(d, () => { for (let i = 0; i < 9; i++) cut(p, `M${-230 + i * 12} ${50 - i * 14}Q${-40 + i * 10} ${30 - i * 16} ${190 - i * 12} ${46 - i * 13}`, 2.6, C.line, 0.7); }); }, 1.4);

// ───────── The moon: exact ─────────
/** The dark seas of the full moon, seen from the north: x to the right, y down, on a disc of radius 1. */
const SEAS: [number, number, number, number, number][] = [[-0.32, -0.42, 0.27, 0.24, 1], [0.2, -0.36, 0.19, 0.17, 1], [0.4, -0.1, 0.22, 0.16, 1], [0.74, -0.28, 0.1, 0.14, 1], [0.64, 0.12, 0.14, 0.2, 0.9], [0.42, 0.26, 0.11, 0.11, 0.8], [-0.56, 0.02, 0.24, 0.42, 0.8], [-0.24, 0.36, 0.2, 0.16, 0.8], [-0.52, 0.42, 0.12, 0.12, 0.8], [0.02, -0.76, 0.36, 0.05, 0.6], [-0.12, -0.02, 0.16, 0.12, 0.45]];
function moon(p: Pic, light: number): void {
  const { d, w, h, k } = p, R = 100, a = (light * Math.PI) / 180, side = light <= 180 ? 1 : -1, cos = Math.cos(a);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const x = (i + 0.5 - w / 2) / k / R, y = (j + 0.5 - h / 2) / k / R, r = Math.hypot(x, y); if (r > 1.35) continue; const o = (j * w + i) * 4, in1 = Math.max(0, Math.min(1, (1 - r) * R * k + 0.5));
    // The edge between light and dark is half an ellipse: x = ±cos(light)·√(1−y²).
    const e = Math.sqrt(Math.max(0, 1 - y * y)), on = Math.max(0, Math.min(1, (x * side - cos * e) * R * k * 0.55 + 0.5)) * in1; let sea = 0; for (const [sx, sy, rx, ry, q] of SEAS) { const t = Math.hypot((x - sx) / rx, (y - sy) / ry); sea = Math.max(sea, q * Math.max(0, Math.min(1, (1.12 + (cloud(x * 5 + 9, y * 5 + 4) - 0.5) * 0.9 - t) * 4))); }
    const ray = Math.hypot(x + 0.12, y - 0.68), t1 = 1 - sea * 0.27 + (ray < 0.09 ? 0.05 : 0), g = 1 - 0.1 * r * r, L = [1 * t1 * g, 0.95 * t1 * g, (0.77 + sea * 0.06) * t1 * g], D = [0.115 - sea * 0.02, 0.2 - sea * 0.03, 0.37 - sea * 0.04];
    const lite = Math.max(0, 1 - Math.max(0, r - 1) / 0.33) ** 2 * 0.3 * ((1 - cos) / 2) * (1 - in1), c = in1 + lite;
    for (let n = 0; n < 3; n++) d[o + n] = (L[n] * on + D[n] * (1 - on)) * in1 + [1, 0.9, 0.66][n] * lite; d[o + 3] = c;
  }
  p.line(oval(0, 0, 99.4), '#5d8cc6', 1.6, { a: 0.7 });
}
/** Pictures of the moon exist for every five degrees. */
export const moonName = (light: number): string => 'moon-' + (((Math.round(light / 5) * 5) % 360) + 360) % 360;
for (let l = 0; l < 360; l += 5) add('moon-' + l, 270, 270, (p) => moon(p, l), 1.3);
add('ghost', 130, 130, (p) => { for (let i = 0; i < 12; i++) p.at(0, 0, i * 30, 1, 1, () => p.line('M-10 -52Q0 -54 10 -52', C.coral, 5)); });
add('fist', 60, 60, (p) => { const d = 'M-18 -14C-18 -24 -8 -24 -7 -17C-6 -25 4 -25 5 -17C6 -24 15 -23 16 -15C22 -14 23 -6 21 0C24 12 16 22 2 23C-14 24 -22 14 -21 0C-23 -6 -22 -12 -18 -14Z'; slab(p, d, C.pale, 3.4, C.ink); for (const x of [-7, 5, 16]) p.line(`M${x} -15L${x - 1} -4`, C.ink, 2.4); p.line('M-19 4C-8 -2 6 0 9 7C10 13 0 14 -6 11', C.ink, 2.8); });
add('dot', 16, 16, (p) => { p.fill(oval(0, 0, 5), C.line); }); add('tick', 20, 20, (p) => { p.fill('M0 -9L9 0L0 9L-9 0Z', C.pale); });

// ───────── The clock without a clock ─────────
add('dial', 300, 300, (p) => { p.fill(oval(5, 7, 139), C.ink, { a: 0.6 }); p.fill(oval(0, 0, 139), C.pale); p.line(oval(0, 0, 137), C.ink, 6); p.line(oval(0, 0, 126), C.blue, 2.4); for (let i = 0; i < 72; i++) p.at(0, 0, i * 5, 1, 1, () => { const b = i % 6 === 0; p.line(`M0 ${b ? -124 : -122}L0 ${b ? -109 : -116}`, C.ink, b ? 5 : 1.8); }); for (let i = 0; i < 24; i++) p.at(0, 0, i * 15 + 7, 1, 1, () => cut(p, 'M0 -66L0 -36', 2, C.line, 0.55)); });
add('needle', 44, 280, (p) => { p.fill('M-6 16L-8 -76L-15 -76L0 -108L15 -76L8 -76L6 16Z', C.ink); p.fill('M-3.4 14L-5 -80L-9 -80L0 -100L9 -80L5 -80L3.4 14Z', C.coral); p.fill(oval(0, 0, 15), C.ink); p.fill(oval(0, 0, 8), C.coral); });
add('needle-true', 44, 280, (p) => { p.fill('M-5 0L-7 -76L-14 -76L0 -106L14 -76L7 -76L5 0Z', C.ink); p.fill('M-2.6 0L-4 -80L-8 -80L0 -98L8 -80L4 -80L2.6 0Z', C.moon); });

// ───────── People ─────────
interface Folk { hair: (p: Pic) => void; coat: string; more?: (p: Pic) => void; back?: (p: Pic) => void; brow?: boolean }
const F = C.pale, K = C.ink;
const head = 'M-33 -30C-34 -62 34 -62 33 -30C33 -4 20 14 0 14C-20 14 -33 -4 -33 -30Z';
const FOLK: Record<string, Folk> = {
  xi: { coat: C.blue, back: (p) => slab(p, 'M20 -46C44 -44 52 -26 44 -8C40 -20 32 -26 22 -28Z', K, 3), hair: (p) => { slab(p, 'M-36 -34C-36 -74 36 -74 36 -34C20 -44 -20 -44 -36 -34Z', C.coral, 3); p.fill('M-40 -34C-16 -48 16 -48 40 -34L40 -27C16 -40 -16 -40 -40 -27Z', K); p.fill(oval(0, -52, 7), C.moon); }, more: (p) => { p.line('M-34 28L22 70', C.coral, 7); } },
  sailor: { coat: '#1a3768', hair: (p) => { p.fill('M-36 -36C-36 -74 36 -74 36 -36Z', K); for (let i = -3; i < 4; i++) cut(p, `M${i * 9} -40L${i * 7} -62`, 2.6); p.fill(box(0, -37, 76, 9, 4), K); }, more: (p) => { p.fill('M-32 -10C-34 24 34 24 32 -10C22 2 14 -4 0 -4C-14 -4 -22 2 -32 -10Z', K); for (let i = -3; i < 4; i++) cut(p, `M${i * 8} -6L${i * 7} 13`, 2.2); p.line('M-7 4Q0 8 7 4', F, 3); } },
  keepers: { coat: C.blue, hair: () => {} },
  baker: { coat: '#c7d6ec', hair: (p) => { slab(p, 'M-30 -40C-48 -56 -36 -80 -18 -74C-10 -88 12 -88 18 -74C38 -80 48 -56 30 -40Z', F, 3, K); for (const x of [-14, 0, 14]) p.line(`M${x} -44L${x * 1.2} -60`, K, 2); }, more: (p) => { p.line('M-16 -7Q-6 -13 0 -7Q6 -13 16 -7', K, 4.5); } },
  fisher: { coat: '#1a3768', hair: (p) => { slab(p, 'M-40 -14C-46 -74 46 -74 40 -14C30 -30 24 -42 0 -42C-24 -42 -30 -30 -40 -14Z', C.coral, 3); slab(p, 'M-8 14L8 14L18 28L0 22L-18 28Z', C.coral, 2.6); cuts(p, 'M-40 -14C-46 -74 46 -74 40 -14C30 -30 24 -42 0 -42C-24 -42 -30 -30 -40 -14Z', [[-30, -24, -20, -60], [30, -24, 20, -60]], 2.4, F); } },
  painter: { coat: C.coral, hair: (p) => { p.fill('M-37 -18C-42 -66 40 -70 37 -18C30 -34 22 -44 -4 -42C-24 -42 -32 -32 -37 -18Z', K); slab(p, 'M-42 -46C-36 -76 30 -80 44 -52C20 -46 -20 -42 -42 -46Z', C.blue, 3); p.line('M4 -74L8 -82', C.line, 4); }, more: (p) => { p.line('M34 44L52 6', C.moon, 5); p.fill('M48 10L56 14L57 -4Z', C.coral); } },
  teacher: { coat: '#1a3768', brow: true, hair: (p) => { p.fill('M-37 -20C-40 -70 40 -70 37 -20C30 -40 10 -46 -6 -46C-22 -44 -32 -34 -37 -20Z', K); p.fill(oval(0, -66, 14, 11), K); for (const x of [-20, -8, 8, 20]) cut(p, `M${x} -46L${x * 0.5} -62`, 2.2); }, more: (p) => { for (const s of [-1, 1]) p.line(oval(s * 13, -24, 10), K, 2.6); p.line('M-3 -24L3 -24', K, 2.4); } },
  bees: { coat: '#c7d6ec', back: (p) => slab(p, 'M-46 24L-38 -50L38 -50L46 24Z', '#1a3768', 2.6), hair: (p) => { slab(p, 'M-56 -44Q0 -58 56 -44Q0 -32 -56 -44Z', C.moon, 3, K); slab(p, 'M-30 -46C-28 -74 28 -74 30 -46Z', C.moon, 3, K); }, more: (p) => { for (let i = -4; i < 5; i++) { cut(p, `M${i * 10} -44L${i * 11} 20`, 1.2, K, 0.5); } } },
  maker: { coat: K, hair: (p) => { for (const s of [-1, 1]) { slab(p, blob([[s * 30, -48], [s * 44, -36], [s * 42, -14], [s * 31, -14]]), F, 2.6, K); } }, more: (p) => { p.line(oval(13, -24, 11), C.coral, 4); p.line('M24 -20C34 0 32 20 28 36', C.coral, 2.4); p.line('M-14 -4Q0 -12 14 -4', K, 6); p.line('M-14 -4Q0 -12 14 -4', F, 2.4); } },
  old: { coat: C.blue, brow: true, hair: (p) => { slab(p, 'M-36 -36C-36 -72 36 -72 36 -36C20 -44 -20 -44 -36 -36Z', '#1a3768', 3); p.fill('M-40 -36C-16 -48 16 -48 40 -36L38 -29C16 -40 -16 -40 -38 -29Z', K); p.fill(oval(0, -54, 6), C.coral); }, more: (p) => { slab(p, 'M-28 -14C-30 6 -18 40 0 44C18 40 30 6 28 -14C16 -8 8 -12 0 -10C-8 -12 -16 -8 -28 -14Z', F, 2.8, K); for (let i = -2; i < 3; i++) cut(p, `M${i * 9} 0L${i * 6} 30`, 2, K); p.line('M-6 -4Q0 0 6 -4', K, 2.6); } },
};
const kid = (p: Pic, girl: boolean, glad: boolean): void => { slab(p, 'M-32 66C-32 30 -20 20 0 20C20 20 32 30 32 66Z', girl ? C.coral : C.blue, 3); face(p, glad); p.fill(girl ? 'M-36 -6C-42 -66 42 -66 36 -6C32 -30 20 -42 0 -40C-20 -42 -32 -30 -36 -6Z' : 'M-35 -30C-36 -68 36 -68 35 -30C24 -44 10 -38 0 -44C-12 -36 -24 -42 -35 -30Z', K); for (const x of [-18, -6, 6, 18]) cut(p, `M${x * 1.2} -44L${x * 0.7} -58`, 2); };
function face(p: Pic, glad: boolean, brow = false): void {
  slab(p, head, F, 3, K); for (const s of [-1, 1]) { if (glad) p.line(`M${s * 13 - 7} -22Q${s * 13} -32 ${s * 13 + 7} -22`, K, 4); else p.fill(oval(s * 13, -24, 4.4, 5), K); if (brow) p.line(`M${s * 6} -38L${s * 20} -36`, K, 3.4); p.fill(oval(s * 21, -12, 6, 4), C.coral, { a: 0.55 }); }
  if (glad) { p.fill('M-10 -8Q0 -6 10 -8Q8 6 0 6Q-8 6 -10 -8Z', K); } else p.line('M-7 -5Q0 0 7 -5', K, 3.2);
}
function bust(p: Pic, n: string, glad: boolean): void {
  if (n === 'keepers') { p.at(-32, 6, -3, 0.84, 0.84, () => kid(p, true, glad)); p.at(34, 12, 4, 0.8, 0.8, () => kid(p, false, glad)); return; }
  const f = FOLK[n]; f.back?.(p); const d = 'M-54 72C-54 34 -34 20 0 20C34 20 54 34 54 72Z'; slab(p, d, f.coat, 3); cuts(p, d, [[-46, 70, -30, 30], [-34, 72, -22, 28], [46, 70, 30, 30], [34, 72, 22, 28], [-8, 72, -4, 34], [8, 72, 4, 34]], 2.6, f.coat === '#c7d6ec' ? C.blue : C.line); face(p, glad, f.brow); f.hair(p); f.more?.(p);
}
for (const n of Object.keys(FOLK)) { add('who-' + n, 130, 164, (p) => bust(p, n, false)); add('who-' + n + '-glad', 130, 164, (p) => bust(p, n, true)); }
for (const s of [0, 1]) add('walk-' + s, 70, 96, (p) => { const a = s ? 9 : -2; p.line(`M-5 18L${-5 - a} 42`, K, 9); p.line(`M5 18L${5 + a} 42`, K, 9); p.line(`M${-5 - a} 43L${1 - a} 43`, C.line, 4); p.line(`M${5 + a} 43L${11 + a} 43`, C.line, 4); slab(p, 'M-16 24C-17 -2 -10 -10 0 -10C10 -10 17 -2 16 24Z', C.blue, 2.6); slab(p, box(-13, 12, 20, 15, 2), C.coral, 2.4, F); p.line('M8 -6L-14 6', C.coral, 3); slab(p, oval(2, -24, 13), F, 2.4, K); p.fill(oval(8, -24, 2), K); p.fill('M-13 -27C-13 -44 17 -44 17 -27L23 -26L-13 -26Z', C.coral); p.line('M-12 -26L22 -26', K, 3); });

// ───────── Things ─────────
add('envelope', 460, 290, (p) => { p.fill(box(7, 9, 420, 250), C.ink, { a: 0.6 }); slab(p, box(0, 0, 420, 250), C.pale, 4, C.ink); p.line('M-208 -122L0 10L208 -122', '#b4c6e2', 3.4); for (const s of [-1, 1]) for (let i = 0; i < 9; i++) p.fill(`M${-206 + i * 48} ${s * 124}l20 0l${-8} ${-s * 10}l-20 0Z`, i % 2 ? C.blue : C.coral); }, 1.6);
add('stamp', 48, 56, (p) => { slab(p, box(0, 0, 38, 46), C.pale, 0); for (let i = 0; i < 6; i++) for (const s of [-1, 1]) { p.fill(oval(s * 19, -20 + i * 8, 2.4), C.ink, { rub: true }); if (i < 5) p.fill(oval(-16 + i * 8, s * 23, 2.4), C.ink, { rub: true }); } p.fill(box(0, 0, 29, 36), C.blue); p.fill(oval(3, -5, 8), C.moon); p.fill('M-14 10Q0 2 14 10L14 18L-14 18Z', C.ink); });
const post = (c: string, inner: (p: Pic) => void) => (p: Pic): void => { p.line(oval(0, 0, 25), c, 4); p.line(oval(0, 0, 18), c, 2); inner(p); };
add('mark', 60, 60, post(C.pale, (p) => { p.line('M-9 0L-2 8L10 -8', C.pale, 4.6); })); add('mark-gold', 60, 60, (p) => { p.fill(oval(0, 0, 25), C.moon); p.line(oval(0, 0, 19), C.ink, 2.4); p.line('M-9 0L-2 8L10 -8', C.ink, 4.8); });
add('mark-bare', 60, 60, post(C.coral, (p) => { p.at(0, 1, 0, 0.6, 0.6, () => list.fist.draw(p)); }));
add('house', 64, 64, (p) => { slab(p, box(0, 12, 34, 28), C.ink, 3); slab(p, 'M-24 0L0 -22L24 0Z', C.ink, 3); slab(p, box(0, 13, 12, 12), C.night, 2); }); add('house-lit', 64, 64, (p) => { p.fill(oval(0, 10, 28), C.moon, { a: 0.4, blur: 10 }); slab(p, box(0, 12, 34, 28), C.ink, 3, C.pale); slab(p, 'M-24 0L0 -22L24 0Z', C.coral, 3, C.pale); p.fill(box(0, 13, 15, 15), C.moon); p.line('M0 5L0 21M-8 13L8 13', C.ink, 2); });
add('here', 92, 92, (p) => { p.line(oval(0, 0, 40), C.coral, 6); }); add('foot', 40, 40, (p) => { p.fill('M-9 -14C-1 -20 4 -8 0 2C-3 8 -11 6 -11 -2Z', C.pale); p.fill(oval(-5, 12, 5), C.pale); });
/** Where the eighteen houses stand on the island, y down. */
export const HOUSES: P2[] = [[-150, 330], [-60, 300], [40, 322], [138, 284], [176, 196], [92, 170], [-10, 196], [-112, 206], [-180, 130], [-108, 66], [-8, 84], [92, 58], [172, -10], [92, -62], [-6, -36], [-104, -68], [-60, -160], [48, -190]];
add('island', 760, 1000, (p) => {
  seed = 9; p.fill(box(0, 0, 760, 1000), '#0c1a3a'); waves(p, 760, -480, 500, '#33609c', 19); const d = blob([[-190, 392], [-60, 356], [60, 382], [190, 344], [246, 230], [214, 120], [246, -10], [190, -118], [128, -236], [10, -286], [-110, -236], [-176, -120], [-206, -10], [-250, 110], [-246, 280]]);
  p.fill(d, C.line, { blur: 12, a: 0.35 }); slab(p, d, '#142c58', 5); p.within(d, () => { for (let i = 0; i < 120; i++) { const x = -260 + rnd() * 520, y = -290 + rnd() * 690, l = 16 + rnd() * 34; cut(p, `M${x} ${y}Q${x + l * 0.5} ${y - 9} ${x + l} ${y}`, 2, '#3c69a6', 0.6); } });
  p.line(curve(HOUSES.map(([x, y]) => [x, y + 24] as P2)), C.ink, 13); p.line(curve(HOUSES.map(([x, y]) => [x, y + 24] as P2)), C.soft, 5); for (const [x, y, k] of [[-200, 40, 1], [200, 100, 1], [140, -140, 1.2], [-140, -130, 1], [30, 250, 0.9], [-200, 230, 1.1], [110, 236, 0.9], [-40, 20, 0.9], [40, 120, 0.8], [130, -88, 0.8]] as [number, number, number][]) { slab(p, `M${x - 15 * k} ${y + 18 * k}L${x} ${y - 24 * k}L${x + 15 * k} ${y + 18 * k}Z`, C.ink, 2.6); for (let i = 1; i < 5; i++) cut(p, `M${x} ${y - 22 * k + i * 8 * k}L${x + 10 * k} ${y - 14 * k + i * 8 * k}`, 1.8); }
  p.at(20, -322, 0, 1.1, 1.1, () => list.tower.draw(p)); p.at(-216, 420, 0, 0.8, 0.8, () => list.boat.draw(p));
}, 1.5);
add('boat', 150, 110, (p) => { slab(p, 'M-56 20L56 20C50 42 36 48 0 48C-36 48 -50 42 -56 20Z', C.ink, 3.4); cut(p, 'M-40 32L36 32', 2.6); p.line('M0 20L0 -48', C.line, 4); slab(p, 'M6 -44C30 -30 40 -8 42 12L6 12Z', C.pale, 2.6, K); slab(p, 'M-6 -36C-22 -22 -30 -4 -32 12L-6 12Z', C.coral, 2.6, K); p.fill(oval(0, -50, 6), C.moon); });
add('door', 560, 300, (p) => { p.fill(box(0, 0, 560, 300), '#0c1a3a'); p.fill('M-280 150L-280 60L-160 -120L160 -120L280 60L280 150Z', C.ink); for (let i = 0; i < 12; i++) { cut(p, `M-270 ${-20 + i * 15}L-108 ${-24 + i * 15}`, 2.4, '#4d7bb6'); cut(p, `M108 ${-24 + i * 15}L270 ${-20 + i * 15}`, 2.4, '#4d7bb6'); } p.fill(box(0, 30, 190, 250), C.moon, { a: 0.5, blur: 26 }); slab(p, box(0, 30, 176, 246), '#ffd98a', 7, C.pale); p.fill('M-88 150L88 150L88 118L-88 118Z', '#e8a85a'); for (const s of [-1, 1]) slab(p, box(s * 186, 10, 74, 74), C.moon, 5, C.pale); for (const s of [-1, 1]) p.line(`M${s * 186} -27L${s * 186} 47M${s * 186 - 37} 10L${s * 186 + 37} 10`, C.ink, 5); }, 1.4);
add('away', 560, 300, (p) => { seed = 3; p.fill(box(0, 0, 560, 300), '#11264f'); p.fill(box(0, 90, 560, 130), '#0a1530'); waves(p, 560, 44, 150, C.line, 16); p.at(110, -10, 0, 0.9, 0.9, () => list.boat.draw(p)); slab(p, 'M-280 150L-280 60L-90 60L-90 78L-110 80L-110 150Z', C.ink, 4); for (const x of [-250, -190, -130]) cut(p, `M${x} 66L${x} 140`, 4); p.at(-150, 16, 0, 1, 1, () => list['walk-0'].draw(p)); }, 1.4);
add('t-fists', 90, 90, (p) => { for (const [x, y] of [[-20, 10], [20, 10], [0, -18]] as P2[]) p.at(x, y, 0, 0.8, 0.8, () => list.fist.draw(p)); p.line('M-40 36L40 36', C.moon, 4); for (let i = 0; i < 5; i++) p.line(`M${-36 + i * 18} 36L${-36 + i * 18} 28`, C.moon, 3); });
const mini = (p: Pic, x: number, y: number, r: number, s: number): void => { p.fill(oval(x, y, r), C.blue); p.within(oval(x, y, r), () => { if (s === 2) p.fill(oval(x, y, r), C.moon); else p.fill(box(x + (s ? -r / 2 : r / 2), y, r, r * 2), C.moon); }); };
add('t-card', 90, 90, (p) => { slab(p, box(0, 0, 68, 76, 3), C.pale, 3, K); mini(p, -15, -18, 12, 0); mini(p, 15, -18, 12, 2); mini(p, 0, 16, 12, 1); }); add('t-fine', 90, 90, (p) => { slab(p, box(0, 0, 76, 76, 3), C.pale, 3, K); for (let i = 0; i < 9; i++) mini(p, -23 + (i % 3) * 23, -23 + Math.floor(i / 3) * 23, 8.6, i < 4 ? 0 : i < 6 ? 2 : 1); });
add('t-book', 90, 90, (p) => { p.at(0, 0, -8, 1, 1, () => { slab(p, box(4, 2, 58, 74, 3), C.pale, 2.6, K); slab(p, box(0, 0, 58, 74, 3), C.coral, 3, K); p.line('M-18 -36L-18 36', K, 3); mini(p, 7, -8, 13, 0); p.line('M-6 18L20 18M-6 26L12 26', C.pale, 3); }); });
add('news', 80, 64, (p) => { slab(p, box(0, 0, 68, 48), C.pale, 3, K); p.line('M-33 -23L0 6L33 -23', K, 2.6); p.fill(oval(0, 4, 8), C.coral); });
const round = (p: Pic): void => { p.fill(oval(2, 3, 27), C.ink, { a: 0.7 }); slab(p, oval(0, 0, 26), '#1a3768', 3.4, C.pale); };
add('b-pause', 64, 64, (p) => { round(p); p.fill(box(-7, 0, 6, 20), C.pale); p.fill(box(7, 0, 6, 20), C.pale); }); add('b-back', 64, 64, (p) => { round(p); p.line('M6 -11L-7 0L6 11', C.pale, 6); });
add('finger', 84, 96, (p) => { slab(p, 'M-10 -40C-10 -48 4 -48 4 -40L5 -10C9 -14 17 -12 17 -5C22 -7 28 -3 27 3C32 3 34 8 33 14L29 32C26 40 20 43 10 43L-2 43C-10 43 -14 38 -19 30L-31 12C-35 4 -26 -2 -20 4L-10 14Z', C.pale, 4, K); });
add('cover', 836, 470.5, (p) => {
  seed = 21; sky(p, 836, -236, 70); p.fill(box(0, 160, 836, 190), '#0a1530'); waves(p, 836, 84, 236, C.line, 18, 1.3); p.fill(oval(60, -40, 210), C.moon, { a: 0.28, blur: 40 }); { const m = new Pic(270, 270, p.k); moon(m, 135); const W = p.w, ox = Math.round((60 + 418) * p.k), oy = Math.round((-44 + 235) * p.k), z = 1.32; for (let y = 0; y < m.h * z; y++) for (let x = 0; x < m.w * z; x++) { const s = (Math.min(m.h - 1, Math.floor(y / z)) * m.w + Math.min(m.w - 1, Math.floor(x / z))) * 4, a = m.d[s + 3]; if (!a) continue; const q = (oy + Math.round(y - (m.h * z) / 2)) * W + ox + Math.round(x - (m.w * z) / 2); if (q < 0 || q >= W * p.h) continue; for (let n = 0; n < 4; n++) p.d[q * 4 + n] = p.d[q * 4 + n] * (1 - a) + m.d[s + n]; } }
  p.at(0, 116, 0, 1.2, 1.1, () => list.land.draw(p)); p.at(-300, 26, 0, 1.7, 1.7, () => list.tower.draw(p)); p.at(-120, 96, 0, 2.1, 2.1, () => bust(p, 'xi', true)); p.at(300, 130, 0, 1.3, 1.3, () => list.boat.draw(p));
}, 2);

export const PICTURE_NAMES = Object.keys(list);
export function drawing(name: string): Pic { const l = list[name], p = new Pic(l.width, l.height, l.k); l.draw(p); return p; }
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].width, height: list[name].height });
const made = new Set<string>();
/** Makes sure that these pictures exist; draws the ones that no painter has made. */
export function need(ctx: Ctx, names: string[]): void { const tool = paint(ctx); for (const n of names) if (!PICTURES[n] && !made.has(n)) { tool.write(n, drawing(n).bytes(), sizeOf(n)); made.add(n); } }
