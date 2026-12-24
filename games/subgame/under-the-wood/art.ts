// Every picture of the game. Each has a name: if FILES holds a picture of that name it is used, otherwise it is scratched here (scratch.ts):
// dark ground, and everything one sees is scraped out of it in thin lines. The lighter a thing, the wider its lines.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, Pic, poly, type Shape } from './scratch';

/** Finished picture files by name, e.g. { soil: 'pics/soil.jpg' }. Empty for now: everything is painted. */
export const FILES: Record<string, string> = {};

export const GROUND = '#1c110e', OCHRE = '#a8713f', CREAM = '#f3e6c8', BLUE = '#6cc3f0', GOLD = '#ffca4d', LEAF = '#9cbb5c', RUST = '#d0683a', INK = CREAM;
export const W = 720, H = 1280;
/** Where the earth begins, upwards from the middle. */
export const EARTH = 402;

const edge = (c: string, w = 3): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#33211a', color2: '#2a1a14', radius: 16, edge: 0, gloss: 0, highlight: 0, border: edge('#c99a62', 3), text: { size: 30, color: CREAM } },
  buttons: {
    primary: { color: '#ffca4d', color2: '#f0b134', border: edge('#fff0c0', 3), text: { color: '#2a1810' } },
    blue: { color: '#23465c', color2: '#1c394c', border: edge('#6cc3f0', 3), text: { color: '#e4f5ff' } },
    dull: { color: '#241712', color2: '#241712', border: edge('#6a4a34', 2), text: { color: '#a98a6c' } },
  },
  panel: { color: '#241610f4', color2: '#1c110ef4', radius: 18, edge: 0, highlight: 0, border: edge('#8a6240', 2) },
  panels: {
    card: { color: '#271812f8', color2: '#1e120ef8', radius: 18, highlight: 0, edge: 0, border: edge('#c99a62', 3) },
    name: { color: '#1c110ee0', color2: '#1c110ee0', radius: 10, highlight: 0, edge: 0 },
    bar: { color: '#4a3226', color2: '#4a3226', radius: 7, highlight: 0, edge: 0 },
    lit: { color: '#3a2a16f4', color2: '#2e2010f4', radius: 14, highlight: 0, edge: 0, border: edge(GOLD, 4) },
    letter: { color: '#f3e6c8', color2: '#e8d4aa', radius: 8, highlight: 0, edge: 0, border: edge('#8a6240', 3) },
    veil: { color: '#120a08f2', color2: '#1c110ef2', radius: 0, highlight: 0, edge: 0 },
  },
  dialog: { title: { color: CREAM }, text: { color: CREAM } },
};

type Draw = (p: Pic) => void;
const PICS: Record<string, { size: [number, number]; draw: Draw; k: number }> = {};
/** The middle of a picture is 0, 0; y runs down. */
const add = (name: string, w: number, h: number, draw: Draw, k = 2): void => { PICS[name] = { size: [w, h], draw: draw, k: k }; };
const rnd = (seed: number): (() => number) => { let a = seed * 7919 + 13; return () => { a = (a * 48271) % 2147483647; return a / 2147483647; }; };

/** The eight trees stand side by side; every other root reaches deeper. */
export const treeX = (i: number): number => (i - 3.5) * 88;
export const rootEnd = (i: number): number => (i % 2 ? 196 : 292);
/** Where the places lie, y upwards. */
export const SPOTS: [number, number][] = [[-256, -34], [0, -54], [256, -34], [-266, -168], [-90, -184], [92, -184], [266, -168], [-238, -306], [0, -314], [238, -306]];
export const HEART: [number, number] = [0, 66];

// ───────── The wood and the earth ─────────

const BARK = ['#f0ead8', '#b08a5c', '#c4946a', '#a88a68', '#b6a07a', '#a9a698', '#a86e50', '#c0a27c'], WIDE = [15, 11, 18, 22, 19, 24, 20, 32];
function trunk(p: Pic, i: number, y0: number, y1: number, k = 1): void {
  const x = treeX(i) * k, w = WIDE[i] * k, s = poly([[x - w, y1], [x - w * 0.8, y0], [x + w * 0.8, y0], [x + w, y1]], 2);
  p.fill(s, '#120b09');
  if (i === 0) { p.engrave(s, BARK[0], { angle: 0, gap: 5 * k, tone: (a) => 0.85 - Math.abs(a - x + w * 0.3) / w * 0.6 }); const r = rnd(4); for (let q = 0; q < 14; q++) p.fill(both(oval(x + (r() - 0.5) * w * 1.6, y0 + r() * (y1 - y0), (3 + r() * 7) * k, 2.4 * k), s), '#1c110e'); }
  else p.engrave(s, BARK[i], { angle: i === 2 ? 74 : 88, gap: (i > 4 ? 6.5 : 5) * k, wob: 2.4, tone: (a) => 0.72 - Math.abs(a - x + w * 0.35) / w * 0.62 });
}
/** Leaves as small scratches in clouds. */
function crown(p: Pic, x: number, y: number, rx: number, ry: number, c: string, seed: number, light = 0.5): void {
  const r = rnd(seed), s = join(Array.from({ length: 7 }, (_v, q) => { const a = q * 0.9; return oval(x + Math.cos(a) * rx * 0.55, y + Math.sin(a) * ry * 0.45, rx * (0.45 + r() * 0.2), ry * (0.5 + r() * 0.2)); }), 10);
  p.fill(s, '#130e0a', 0.94); p.engrave(s, c, { angle: 30 + seed * 23, gap: 7, wob: 5, chop: 9, tone: (a, b) => light * (0.9 - (b - y + ry) / (ry * 2.4)) + 0.12 * noise(a * 0.05, b * 0.05) });
}
function wood(p: Pic, w: number, h: number, top: number, k = 1): void {
  p.fill(box(0, (top - h / 2) / 2, w + 20, top + h / 2 + 8), '#0f1410'); p.engrave(box(0, (top - h / 2) / 2, w + 20, top + h / 2 + 8), '#3f5a44', { angle: 90, gap: 9, wob: 4, tone: (_x, y) => 0.1 + 0.3 * Math.max(0, 1 - (y + h / 2) / (top + h / 2)) });
  for (let i = 0; i < 8; i++) trunk(p, i, -h / 2, top + 10, k);
  for (let i = 0; i < 9; i++) crown(p, (i - 4) * 92 * k, -h / 2 + 26 * k + (i % 2) * 14, 78 * k, 46 * k, ['#6f8f52', '#8aa85a', '#5c7f58', '#a4a85a'][i % 4], i + 2);
}
function earth(p: Pic, w: number, h: number, top: number): void {
  const s: Shape = { d: (x, y) => top + Math.sin(x * 0.021) * 5 + Math.sin(x * 0.057) * 3 - y, box: [-w / 2, top - 10, w / 2, h / 2] };
  p.fill(s, GROUND);
  // Layers lie in long bent lines; the deeper, the darker and the wider apart.
  p.engrave(s, OCHRE, { angle: 0, gap: 13, wob: 13, chop: 60, tone: (x, y, d) => { const q = (y - top) / (h / 2 - top), band = 0.5 + 0.5 * Math.sin(y * 0.024 + Math.sin(x * 0.007) * 1.8 + 1); return d > -26 ? 0.5 : (0.09 + 0.2 * band * band) * (1 - q * 0.5); } });
  p.engrave(s, '#7a9a52', { angle: 82, gap: 7, wob: 3, chop: 16, tone: (_x, _y, d) => (d > -20 ? 0.75 + d / 40 : 0) });
}
const stone = (p: Pic, x: number, y: number, rx: number, ry: number, c = '#8d8478', turn = 0): void => { const s = move(oval(0, 0, rx, ry), x, y, turn); p.fill(grow(s, 2), '#120b09').engrave(s, c, { angle: 28 + turn, gap: 6, wob: 2, tone: (a, b) => 0.66 - ((a - x) / rx + (b - y) / ry) * 0.42 }); };
add('soil', W, H, (p) => {
  wood(p, W, H, -EARTH); earth(p, W, H, -EARTH); const r = rnd(21);
  for (let i = 0; i < 46; i++) { const x = (r() - 0.5) * 740, y = -330 + r() * 960; if (SPOTS.some(([a, b]) => Math.abs(a - x) < 92 && Math.abs(-b - y) < 66)) continue; stone(p, x, y, 7 + r() * 13, 5 + r() * 8, ['#7d6a58', '#6a5a50', '#8a7660'][i % 3], r() * 60 - 30); }
  for (let i = 0; i < 24; i++) { const x = (r() - 0.5) * 700, y = -380 + r() * 60, l = 30 + r() * 60; p.stroke(curve([[x, y], [x + (r() - 0.5) * 30, y + l * 0.5], [x + (r() - 0.5) * 40, y + l]], 5, false), 1.6, 0.6, '#8a6a4a'); }
}, 1);
// Light that falls in where a small tree lives.
add('ray', 130, 260, (p) => { p.fill(poly([[-20, -130], [26, -130], [62, 128], [-62, 128]]), (x, y) => [255, 226, 140, Math.max(0, (0.34 - Math.abs(x) / 230) * (0.5 + 0.5 * Math.sin(x * 0.5 + y * 0.03) ** 2) * Math.min(1, (128 - y) / 90))]); }, 1);

// ───────── Roots: one for each tree ─────────

const ROOTC = ['#e8dcc0', '#c49a68', '#d8a070', '#b8956c', '#cbb288', '#b4b0a0', '#c0805a', '#d2b080'];
for (let i = 0; i < 8; i++) {
  const len = EARTH - rootEnd(i);
  add('root' + i, 150, len + 60, (p) => {
    const y0 = -(len + 60) / 2 + 4, y1 = y0 + len, r = rnd(i + 31), w = WIDE[i] * 0.62 + 5, c = ROOTC[i];
    const twig = (pts: [number, number][], a: number, b: number): void => { const s = line(curve(pts, 5, false), a, b); p.fill(grow(s, 2.4), '#120b09'); p.engrave(s, c, { angle: 84, gap: 5, wob: 2, tone: (_x, _y, d) => 0.4 + Math.min(0.5, -d / 14) }); };
    for (const a of [-1, 1]) { twig([[a * w * 0.4, y0], [a * 26, y0 + len * 0.3], [a * (40 + r() * 20), y0 + len * (0.5 + r() * 0.2)]], w * 0.34, 2); twig([[a * 6, y0 + len * 0.36], [a * 22, y0 + len * 0.62], [a * (24 + r() * 14), y0 + len * 0.9]], w * 0.26, 1.6); }
    twig([[0, y0 - 10], [4, y0 + len * 0.45], [0, y1 - 6]], w, 5);
    // The end is a brush of fine hairs, spread wide for whatever comes.
    for (let q = 0; q < 15; q++) { const a = 0.25 + (q / 14) * 2.64, l = 26 + r() * 17, sx = Math.cos(a), sy = Math.sin(a); p.stroke(curve([[sx * 3, y1 - 12], [sx * l * 0.6 + (r() - 0.5) * 8, y1 - 10 + sy * l * 0.5], [sx * l, y1 - 12 + sy * l]], 4, false), 4.4, 1.2, c); }
    p.fill(circle(0, y1 - 10, 9), c);
  }, 1.6);
}

// ───────── Places ─────────

/** Where the blue grains sit in a place, from the first to go to the last. */
export const GRAINS: [number, number][] = [[-42, -14], [38, 16], [-18, 20], [46, -14], [8, -20], [-34, 12], [20, 4], [-12, -4], [30, -22], [-52, 4], [2, 16], [-26, -22]];
const hole = (p: Pic, s: Shape, c: string, tone = 0.4): void => { p.fill(grow(s, 3), '#0f0807').fill(s, '#160d0b').engrave(s, c, { angle: 12, gap: 7, wob: 5, tone: (_x, y, d) => (d > -9 ? tone + 0.25 : tone * 0.45 + y / 400) }); };
const PLACES: Draw[] = [
  (p) => { hole(p, poly(curve([[-66, 4], [-40, -30], [10, -34], [62, -12], [58, 24], [6, 36], [-48, 30]], 5)), '#b07a48', 0.6); for (const [x, y] of [[-20, 6], [26, -10], [0, 22]]) stone(p, x, y, 6, 5, '#7a5a40'); },
  (p) => { hole(p, oval(0, 2, 62, 32), '#a86f42', 0.42); for (const a of [-1, 1]) p.stroke(curve([[a * 66, -30], [a * 40, -8], [a * 52, 22]], 5, false), 6, 2.5, '#c49a68'); },
  (p) => { hole(p, oval(0, 8, 66, 28), '#8a6a54', 0.35); for (const [x, y, k] of [[-34, 0, 1], [6, -6, 1.2], [42, 6, 0.95], [-8, 18, 0.8]]) { const s = circle(x, y, 17 * k); p.fill(grow(s, 2), '#120b09').engrave(s, '#ecd2a8', { angle: 40, gap: 5, tone: (a, b) => 0.7 - ((a - x) + (b - y)) / 50 }); const pts: [number, number][] = []; for (let q = 0; q < 26; q++) { const a = q * 0.42, r = 15 * k * (1 - q / 28); pts.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); } p.stroke(pts, 1.8, 1.8, '#5a3626'); } },
  (p) => { const s = box(0, 4, 136, 50, 18); p.fill(grow(s, 3), '#0f0807').fill(s, '#2a170f').engrave(s, '#c08a52', { angle: 3, gap: 6, wob: 4, tone: (_x, y) => 0.62 - (y + 20) / 70 }); const e = oval(60, 4, 15, 24); p.fill(e, '#2a170f').engrave(e, '#e6bd84', { angle: 60, gap: 4, tone: () => 0.5 }); for (const r of [6, 12]) p.fill(cut(oval(60, 4, r, r * 1.6), oval(60, 4, r - 1.6, r * 1.6 - 2)), '#2a170f'); for (const x of [-30, 0]) { p.stroke([[x, -20], [x, -32]], 4, 3, '#e8d8b8'); p.fill(both(oval(x, -32, 13, 10), box(x, -38, 30, 14)), RUST); } },
  (p) => { hole(p, oval(0, 10, 66, 28), '#8a6a4a', 0.3); const c = '#efe0c0'; p.stroke(curve([[-50, 28], [-26, 12], [4, 8], [36, -6], [52, -34]], 5, false), 8, 3, c); for (const [a, b, q, z] of [[-24, 12, -30, -24], [6, 8, 6, -34], [32, -4, 26, -36]]) p.stroke(curve([[a, b], [(a + q) / 2 - 5, (b + z) / 2], [q, z]], 4, false), 6, 2, c); },
  (p) => { const s = poly(curve([[-68, -10], [-20, -26], [30, -18], [68, -24], [66, 18], [10, 30], [-60, 24]], 5)); p.fill(grow(s, 3), '#0f0807').fill(s, '#20160f').engrave(s, '#dcc48c', { angle: 4, gap: 7, wob: 7, chop: 8, tone: () => 0.5 }); for (let i = 0; i < 3; i++) p.stroke(curve([[-60, -8 + i * 13], [-20, -14 + i * 13], [20, -6 + i * 13], [62, -14 + i * 13]], 6, false), 2.2, 1.4, '#7fb4c8'); },
  (p) => rock(p, 1), (p) => { for (let i = 0; i < 15; i++) { const r = rnd(i + 3), x = (r() - 0.5) * 112, y = (r() - 0.5) * 44 + 4, s = move(poly(curve([[-17, 0], [0, -9], [18, 0], [0, 9]], 4)), x, y, r() * 180); p.fill(grow(s, 1.6), '#120b09').engrave(s, ['#c4823c', '#a85a30', '#8a7a3c', '#d8a450'][i % 4], { angle: r() * 90, gap: 4.4, tone: () => 0.62 }); } },
  (p) => rock(p, 2), (p) => { hole(p, poly(curve([[-68, 30], [-60, -24], [0, -40], [60, -24], [68, 30]], 6)), '#6f6a74', 0.5); for (const x of [-46, 46]) p.stroke([[x, 32], [x * 0.96, -22]], 7, 6, '#a87444'); p.stroke([[-54, -20], [54, -20]], 7, 7, '#c08a52'); for (const a of [-14, 14]) p.stroke([[a, 34], [a * 0.5, 4]], 2, 1.4, '#a8a4a0'); },
];
function rock(p: Pic, n: number): void { for (const [x, y, rx, ry, t] of n === 1 ? [[-34, 0, 36, 32, 10], [36, 2, 34, 30, -14]] : [[-44, -4, 28, 36, 8], [2, 10, 22, 30, -4], [46, -2, 28, 36, -12]]) stone(p, x, y, rx, ry, n === 1 ? '#9a948c' : '#7f7c88', t); for (const x of n === 1 ? [1] : [-20, 24]) p.stroke(curve([[x - 4, -36], [x + 5, -10], [x - 5, 12], [x + 3, 38]], 5, false), 5, 3, '#0a0605'); }
PLACES.forEach((d, i) => add('place' + i, 156, 96, d, 1.8));

// ───────── The net and what runs in it ─────────

add('heart', 130, 110, (p) => { const r = rnd(8); for (let i = 0; i < 22; i++) { const a = i * 0.286, q = 34 + r() * 20; p.stroke(curve([[0, 0], [Math.cos(a) * q * 0.5 + (r() - 0.5) * 12, Math.sin(a) * q * 0.45], [Math.cos(a) * q, Math.sin(a) * q * 0.8]], 4, false), 2.6, 0.8, CREAM); } const s = oval(0, 0, 23, 19); p.fill(grow(s, 3), '#1c110e').engrave(s, CREAM, { angle: 35, gap: 4.4, wob: 2, tone: (x, y) => 0.78 - (x + y) / 80 }); });
add('thread', 30, 12, (p) => { p.stroke([[-15, 0.6], [0, -0.8], [15, 0.6]], 2.6, 2.6, CREAM); p.stroke([[-3, 0], [3, -5]], 1, 0.4, CREAM); });
add('sprout', 30, 12, (p) => { for (const x of [-10, 0, 10]) p.stroke([[x - 2.6, 0], [x + 2.6, 0]], 1.8, 1.8, '#b89a74'); });
add('tip', 90, 90, (p) => { p.fill(circle(0, 0, 42), (x, y) => [255, 232, 150, 0.5 * Math.max(0, 1 - Math.hypot(x, y) / 42) ** 1.6]); p.fill(circle(0, 0, 11), '#fff6d8'); });
add('bit', 16, 16, (p) => { p.fill(circle(0, 0, 7), '#143848').engrave(circle(0, 0, 6), BLUE, { angle: 40, gap: 3.4, tone: (x, y) => 0.8 - (x + y) / 26 }); }, 3);
add('drop', 22, 26, (p) => { const s = join([circle(0, 4, 7.4), poly([[-6, 1], [6, 1], [0, -11]], 1)], 3); p.fill(grow(s, 1.6), '#4a2c0c').fill(s, GOLD).fill(oval(-2.4, 3, 2, 3.4), '#fff4cc'); }, 3);
const icon = (name: string, draw: Draw): void => add(name, 64, 64, draw, 2);
icon('sugar', (p) => { const s = join([circle(0, 8, 19), poly([[-15, 0], [15, 0], [0, -28]], 2)], 6); p.fill(grow(s, 3), '#4a2c0c').fill(s, '#e09a26').engrave(s, '#ffdf86', { angle: 40, gap: 4.6, tone: (x, y) => 0.85 - (x + y) / 60 }); });
icon('phos', (p) => { for (const [x, y, r] of [[-11, 6, 14], [12, 9, 12], [2, -13, 12]]) p.fill(circle(x, y, r + 2), '#0f2430').engrave(circle(x, y, r), BLUE, { angle: 40, gap: 4, tone: (a, b) => 0.8 - ((a - x) + (b - y)) / 40 }); });
icon('net', (p) => { for (const [x, y] of [[-26, -18], [26, -20], [-24, 22], [26, 20], [0, -28]]) p.stroke([[0, 0], [x * 0.5 + 3, y * 0.6], [x, y]], 3, 1.6, CREAM); p.fill(circle(0, 0, 8), CREAM); });
icon('menu', (p) => { for (const y of [-15, 0, 15]) p.stroke([[-19, y + 1], [19, y - 1]], 4.4, 4, CREAM); });
icon('back', (p) => { p.stroke([[9, -20], [-11, 0], [9, 20]], 5, 5, CREAM); });
icon('eye', (p) => { const s = both(circle(0, 22, 36), circle(0, -22, 36)); p.fill(s, CREAM).fill(circle(0, 0, 11), '#1c110e').fill(circle(0, 0, 5), GOLD); });
icon('leaf', (p) => { const s = move(poly(curve([[-24, 0], [0, -13], [26, 0], [0, 13]], 5)), 0, 0, -36); p.fill(grow(s, 2), '#3a2408').engrave(s, '#f4c43c', { angle: 54, gap: 4.4, tone: () => 0.75 }); p.stroke([[-24, 18], [18, -13]], 2, 1.4, '#7a4a10'); });
icon('moon', (p) => { p.fill(cut(circle(0, 0, 23), circle(11, -7, 20)), '#f0dca0'); });
icon('letter', (p) => { p.fill(box(0, 0, 48, 34, 3), CREAM).stroke([[-22, -14], [0, 4], [22, -14]], 2, 2, '#7a5236'); });
icon('house', (p) => { p.stroke([[-22, 0], [0, -20], [22, 0]], 4, 4, CREAM).fill(box(0, 10, 30, 22, 2), CREAM).fill(box(0, 13, 8, 16), '#1c110e'); });
add('sapling', 50, 74, (p) => { p.stroke(curve([[0, 36], [2, 10], [-1, -20]], 5, false), 3, 1.8, '#c9a878'); for (const [x, y, a] of [[-11, 6, 200], [12, -2, -24], [-11, -14, 208], [11, -20, -34], [0, -30, -90]]) { const s = move(poly(curve([[-10, 0], [0, -5], [11, 0], [0, 5]], 4)), x, y, a); p.fill(grow(s, 1.4), '#0f1410').engrave(s, '#b4dc6a', { angle: 40, gap: 3.4, tone: () => 0.8 }); } });
add('shoot', 50, 74, (p) => { p.stroke(curve([[0, 36], [3, 22], [-2, 8]], 4, false), 2.4, 1.4, '#8a7a5c'); for (const a of [-1, 1]) p.stroke([[0, 10], [a * 9, 13]], 3, 0.8, '#8a9a62'); });
add('finger', 84, 100, (p) => { const s = join([line([[-4, -38], [-2, 10]], 10), oval(8, 24, 28, 24), line([[-26, 6], [-10, 30]], 9)], 10); p.fill(grow(s, 3), '#1c110e').fill(s, CREAM).engrave(s, '#c9a878', { angle: 50, gap: 6, tone: (x) => 0.1 + x / 90 }); }, 1.5);
add('drops', 200, 300, (p) => { const r = rnd(5); for (let i = 0; i < 26; i++) { const x = (r() - 0.5) * 190, y = (r() - 0.5) * 280; p.stroke([[x, y], [x - 2, y + 14 + r() * 10]], 0.8, 1.6, '#9fc4d0', 0.7); } }, 1);

// ───────── Pages ─────────

add('title', W, H, (p) => {
  // The wood small above, and below it the net, wide as the page.
  wood(p, W, H, -330); earth(p, W, H, -330); const r = rnd(15);
  for (let i = 0; i < 30; i++) stone(p, (r() - 0.5) * 720, 380 + r() * 260, 10 + r() * 22, 7 + r() * 13, ['#7d6a58', '#6a5a50', '#8a7660'][i % 3], r() * 60 - 30);
  const web = (x: number, y: number, a: number, len: number, w: number, deep: number): void => { const pts: [number, number][] = [[x, y]]; for (let q = 0; q < 6; q++) { a += (r() - 0.5) * 0.5; x += Math.cos(a) * len / 6; y += Math.sin(a) * len / 6; pts.push([x, y]); } p.stroke(curve(pts, 4, false), w, w * 0.55, mix(CREAM, '#a8845c', deep * 0.2)); if (deep < 4) for (const s of [-1, 1]) if (r() < 0.86) web(x, y, a + s * (0.35 + r() * 0.4), len * 0.72, w * 0.62, deep + 1); };
  for (let i = 0; i < 9; i++) web(0, 210, (i / 9) * Math.PI * 2 + 0.2, 130, 5, 0);
  p.fill(circle(0, 210, 60), (x, y) => [255, 222, 130, 0.5 * Math.max(0, 1 - Math.hypot(x, y - 210) / 60)]); p.fill(oval(0, 210, 20, 17), '#fff2cc');
  for (let i = 0; i < 40; i++) { const x = (r() - 0.5) * 640, y = 20 + r() * 440; if (i % 3) p.fill(circle(x, y, 7), '#143848').engrave(circle(x, y, 6), BLUE, { angle: 40, gap: 3.4, tone: () => 0.7 }); else p.fill(circle(x, y, 7), GOLD); }
}, 1);
add('cover', 1260, 1000, (p) => {
  const w = 1260, h = 1000; wood(p, w, h, -130, 1.75); earth(p, w, h, -130); const r = rnd(9);
  for (let i = 0; i < 30; i++) stone(p, (r() - 0.5) * 1260, 60 + r() * 440, 12 + r() * 30, 9 + r() * 18, ['#7d6a58', '#6a5a50', '#8a7660'][i % 3], r() * 60 - 30);
  const web = (x: number, y: number, a: number, len: number, t: number, deep: number): void => { const pts: [number, number][] = [[x, y]]; for (let q = 0; q < 6; q++) { a += (r() - 0.5) * 0.5; x += Math.cos(a) * len / 6; y += Math.sin(a) * len / 9; pts.push([x, y]); } p.stroke(curve(pts, 4, false), t, t * 0.55, mix(CREAM, '#a8845c', deep * 0.2)); if (deep < 4) for (const s of [-1, 1]) if (r() < 0.9) web(x, y, a + s * (0.35 + r() * 0.4), len * 0.74, t * 0.62, deep + 1); };
  for (let i = 0; i < 9; i++) web(0, 150, (i / 9) * Math.PI * 2 + 0.2, 210, 9, 0);
  p.fill(circle(0, 150, 110), (x, y) => [255, 222, 130, 0.55 * Math.max(0, 1 - Math.hypot(x, y - 150) / 110)]); p.fill(oval(0, 150, 34, 28), '#fff2cc');
  for (let i = 0; i < 46; i++) { const x = (r() - 0.5) * 1160, y = -60 + r() * 500; if (i % 3) p.fill(circle(x, y, 12), '#143848').engrave(circle(x, y, 10), BLUE, { angle: 40, gap: 5, tone: () => 0.7 }); else p.fill(join([circle(x, y + 5, 11), poly([[x - 9, y], [x + 9, y], [x, y - 17]], 1)], 3), GOLD); }
}, 1);

// ─────────

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
/** For the cover and the contact sheets. */
export function drawn(name: string): Pic { const q = PICS[name], p = new Pic(q.size[0], q.size[1], q.k); q.draw(p); return p; }

const ready = new Set<string>();
/** Makes sure a picture can be shown, and gives its size. */
export function picture(ctx: Ctx, name: string): [number, number] {
  const size = SIZES[name];
  if (!size) throw new Error('no picture named ' + name);
  if (!FILES[name] && !ready.has(name)) { paint(ctx).write(name, drawn(name).done(), { width: size[0], height: size[1] }); ready.add(name); }
  return size;
}
/** Gives the memory of large pictures back, all but those named. */
export function clear(ctx: Ctx, ...keep: string[]): void { for (const n of [...ready]) if (SIZES[n][0] * SIZES[n][1] > 200000 && !keep.includes(n)) { ready.delete(n); paint(ctx).drop(n); } }
