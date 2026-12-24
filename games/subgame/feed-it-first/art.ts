// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// Manner: needle felt. Soft wool with fuzzy edges and little threads, sewn on with running stitches; only the horns are
// hard, clear amber beads that shine. Green meadows, warm beasts, a child in indigo.
// Units are screen units, y DOWN, a metre of the clearing is 64.

import { both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, Pic, poly, rgb, ringed, type Shape } from './brush';
import { BAND, BEASTS, BEAST_IDS, CHARMS, H, RICES, SIDE, W, type BeastId } from './rules';

/** Pictures from files, once they exist: name → file. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Pic) => void }
type P2 = [number, number];

export const C = { ink: '#22304f', cream: '#fdf3dc', red: '#e2543f', amber: '#f6a821', honey: '#ffd772', leaf: '#4f9e72', pine: '#1f6b5c', indigo: '#33498f', straw: '#ecc873', skin: '#f7cda4', wood: '#a9683c', plum: '#7d4a86' };
export const STYLE = {
  ink: C.ink, dim: '#1b2a48bb', ring: '#fff6d8', digits: false, least: 24, broad: 0.96,
  buttons: {
    main: { ink: C.cream, font: 'sign', lift: 3 }, quiet: { ink: C.cream, font: 'sign', lift: 3 }, gold: { ink: '#5b2d12', font: 'sign', lift: 3 }, round: { ink: C.cream, font: 'sign', lift: 3 }, card: { ink: C.ink, font: 'sign' }, on: { ink: C.ink, font: 'sign' },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};
export const METRE = 64;

// ───────── Wool ─────────
const cl = (v: number): number => Math.max(0, Math.min(1, v));
const wool = (x: number, y: number): number => noise(x * 1.5 + y * 0.25, y * 0.42 - x * 0.1) * 0.5 + noise(x * 0.36 + 40, y * 1.3 + x * 0.5) * 0.5 - 0.5;
interface Felt { round?: number; shadow?: number; fuzz?: number; dark?: number }
/** A piece of felt: fuzzy at the edge, threads all over, light from the upper left. */
export function felt(s: Pic, f: Shape, c: string, o: Felt = {}): void {
  const round = o.round ?? 12, fuzz = o.fuzz ?? 2, base = rgb(c), dk = o.dark ?? 0.3;
  if (o.shadow) s.shadow(f, o.shadow * 0.25, o.shadow * 0.7, o.shadow, 0.3, '#16243f');
  s.fill(grow(f, fuzz), (x, y, dd) => {
    const d = dd + fuzz, hair = (noise(x * 1.7 + 3, y * 1.7) - 0.5) * fuzz * 2, a = cl(0.5 - (d + hair) * 0.75); if (a <= 0) return [0, 0, 0, 0];
    const t = cl(-d / round), q = (1 - t) * (1 - t), g = q > 0.01 ? f.d(x - 1.6, y - 2.4) - d : 0, w = wool(x, y);
    const m = 1 + q * (g / 2.9) * (g > 0 ? 0.24 : dk) - q * 0.05 + w * 0.2 + (noise(x * 0.05 + 9, y * 0.05) - 0.5) * 0.07;
    const lift = Math.max(0, m - 1) * 90; return [base[0] * Math.min(m, 1.06) + lift, base[1] * Math.min(m, 1.06) + lift, base[2] * Math.min(m, 1.06) + lift * 0.9, a];
  });
}
/** Everything below a line of hills given by points from left to right: much quicker than an outline. */
function land(p: P2[], h = 700): Shape {
  const n = 180, x0 = p[0][0], x1 = p[p.length - 1][0], t: number[] = []; for (let i = 0; i <= n; i++) { const x = x0 + ((x1 - x0) * i) / n; let j = 0; while (j < p.length - 2 && p[j + 1][0] < x) j++; const u = (x - p[j][0]) / (p[j + 1][0] - p[j][0]); t.push(p[j][1] + (p[j + 1][1] - p[j][1]) * (0.5 - Math.cos(Math.PI * u) / 2)); }
  return { d: (x, y) => { const u = Math.max(0, Math.min(n - 1.001, ((x - x0) / (x1 - x0)) * n)), i = Math.floor(u), a = t[i], b = t[i + 1], k = ((b - a) * n) / (x1 - x0); return (a + (b - a) * (u - i) - y) / Math.sqrt(1 + k * k); }, box: [x0, Math.min(...t), x1, h] };
}
/** A long line in short pieces, each only looked at where it is. */
const trail = (s: Pic, p: P2[], r: number, c: string): void => { for (let i = 0; i < p.length - 1; i += 4) s.fill(line(p.slice(i, i + 5), r), c); };
/** Running stitches along points. */
function sew(s: Pic, pts: P2[], c = C.cream, on = 7, off = 6, r = 1.3, alpha = 0.9): void {
  let left = on, pen = true, from = pts[0];
  for (let i = 1; i < pts.length; i++) {
    let [ax, ay] = pts[i - 1]; const [bx, by] = pts[i]; let l = Math.hypot(bx - ax, by - ay);
    while (l > 0.01) { const q = Math.min(l, left), nx = ax + ((bx - ax) / l) * q, ny = ay + ((by - ay) / l) * q; left -= q; l -= q; ax = nx; ay = ny; if (left <= 0.01) { if (pen) { s.fill(line([[from[0], from[1] + 1], [ax, ay + 1]], r), '#14203a', alpha * 0.3); s.fill(line([from, [ax, ay]], r), c, alpha); } pen = !pen; left = pen ? on : off; from = [ax, ay]; } }
  }
}
const ringOf = (x: number, y: number, rx: number, ry: number, n = 44): P2[] => { const l: P2[] = []; for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2; l.push([x + Math.cos(a) * rx, y + Math.sin(a) * ry]); } return l; };
const frame = (w: number, h: number, r: number): P2[] => { const l: P2[] = []; for (const [cx, cy, a0] of [[w / 2 - r, -h / 2 + r, -90], [w / 2 - r, h / 2 - r, 0], [-w / 2 + r, h / 2 - r, 90], [-w / 2 + r, -h / 2 + r, 180]]) for (let i = 0; i <= 5; i++) { const a = ((a0 + i * 18) * Math.PI) / 180; l.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } l.push(l[0]); return l; };
/** A clear bead of amber: the only hard, wet thing here. */
function amber(s: Pic, f: Shape, x: number, y: number, r: number): void {
  s.shadow(f, 1, 2, 3, 0.35, '#5b2d12'); s.fill(grow(f, 1.2), '#a4530f');
  s.fill(f, (px, py, d) => { const t = cl(-d / (r * 0.6)), u = cl(0.5 + ((px - x) * 0.5 + (py - y) * 0.8) / (r * 1.8)); return [255 - 12 * (1 - u), 132 + 96 * u * t + 26 * t, 20 + 96 * u * t]; });
  s.fill(oval(x - r * 0.12, y - r * 0.2, r * 0.17, r * 0.5), '#fffbe6', 0.9, grow(f, -1.6));
}
const horn = (x: number, y: number, l: number, deg: number, bend = 0.3): Shape => { const a = (deg * Math.PI) / 180, u: P2 = [Math.sin(a), -Math.cos(a)], v: P2 = [Math.cos(a), Math.sin(a)]; return line(curve([[x, y], [x + u[0] * l * 0.5 + v[0] * l * bend * 0.35, y + u[1] * l * 0.5 + v[1] * l * bend * 0.35], [x + u[0] * l + v[0] * l * bend * 0, y + u[1] * l]], 5, false), l * 0.24, l * 0.07); };
const bead = (s: Pic, x: number, y: number, r: number): void => { s.fill(circle(x, y, r), '#17141f'); s.fill(circle(x - r * 0.32, y - r * 0.38, r * 0.34), '#ffffff'); };
const thread = (s: Pic, pts: P2[], c = '#3a2030', r = 1.8, steps = 5): void => { s.fill(line(curve(pts, steps, false), r), c); };

// ───────── Beasts ─────────
export type Pose = 'a' | 'o' | 'go' | 'sit';
export const POSES: Pose[] = ['a', 'o', 'go', 'sit'];
/** All beasts are painted into the same frame; the ground is at y = 118. */
export const BW = 320, BH = 300, GROUND = 118;
interface Hide { main: string; belly: string; dark: string; head: number }
const HIDES: Record<BeastId, Hide> = {
  lump: { main: '#f08a76', belly: '#ffe3cf', dark: '#c8574c', head: 0 }, goat: { main: '#f6ead0', belly: '#fff8e8', dark: '#b98f63', head: 30 }, hog: { main: '#9a6aa6', belly: '#e6cbe4', dark: '#5b3a6c', head: 31 },
  bear: { main: '#c9933f', belly: '#f3d99c', dark: '#8a5a26', head: 36 }, thief: { main: '#e08a3a', belly: '#ffe2bd', dark: '#a4562a', head: 28 }, king: { main: '#3f6d9c', belly: '#cfe3ee', dark: '#27406b', head: 40 },
};
function beast(s: Pic, id: BeastId, fat: number, pose: Pose): void {
  const h = HIDES[id], R = BEASTS[id].r * (1 + 0.2 * fat) * METRE, sit = pose === 'sit', go = pose === 'go', leg = Math.max(5, 24 - 6 * fat), bw = R * (1.08 + 0.05 * fat), bh = R * (id === 'lump' ? 1.02 : 0.9 + 0.03 * fat), by = GROUND - (sit ? 6 : leg) - bh, hr = h.head || R * 0.6;
  const hy = id === 'lump' ? by - bh * 0.35 : by - bh - hr * (0.42 - 0.1 * fat), F = (f: Shape, c: string, o?: Felt): void => felt(s, f, c, o), lean = go ? 5 : 0;
  // Behind
  if (id === 'thief') { F(line(curve([[bw * 0.7, by + bh * 0.4], [bw + 24, by + 10], [bw + 30, by - 34], [bw + 8, by - 44], [bw + 6, by - 26]], 5, false), 6.5, 5), h.dark, { round: 6 }); }
  if (id === 'hog') for (let i = 0; i < 13; i++) { const a = Math.PI * (1.02 + (i / 12) * 0.96), x = Math.cos(a) * bw * 0.97, y = by + Math.sin(a) * bh * 0.98; F(line([[x, y], [x + Math.cos(a) * (18 + fat * 3), y + Math.sin(a) * (18 + fat * 3)]], 8, 1.6), i % 2 ? h.dark : '#7a4f8a', { round: 5, fuzz: 1.4 }); }
  if (id === 'king') { F(poly(curve([[-bw * 0.9, by - bh * 0.7], [0, by - bh], [bw * 0.9, by - bh * 0.7], [bw * 1.22, by + bh * 0.95], [0, by + bh * 0.8], [-bw * 1.22, by + bh * 0.95]], 6), 2), C.red, { round: 14 }); sew(s, curve([[-bw * 1.1, by + bh * 0.8], [-bw * 0.92, by], [-bw * 0.76, by - bh * 0.6]], 6, false), C.honey); sew(s, curve([[bw * 1.1, by + bh * 0.8], [bw * 0.92, by], [bw * 0.76, by - bh * 0.6]], 6, false), C.honey); }
  if (id === 'goat') F(oval(bw * 0.98, by - bh * 0.1, 12, 9), h.main, { round: 8 });
  // Feet
  if (sit) for (const q of [-1, 1]) { F(oval(q * bw * 0.62, GROUND - 13, 17 + fat * 1.5, 19 + fat), h.dark, { round: 9 }); F(oval(q * bw * 0.62, GROUND - 12, 9 + fat, 10 + fat), h.belly, { round: 5, fuzz: 1 }); }
  else for (const q of [-1, 1]) { const up = go ? 8 : 0; F(join([box(q * bw * 0.45, GROUND - leg * 0.5 - 6 - up, 19 + fat, leg + 16, 8), oval(q * (bw * 0.45 + 2), GROUND - 7 - up, 14 + fat, 8)], 4), h.dark, { round: 7 }); }
  // Body
  const body = id === 'goat' ? join([oval(0, by, bw * 0.92, bh * 0.92), ...[...Array(11).keys()].map((i) => circle(Math.cos(i * 0.571) * bw * 0.86, by + Math.sin(i * 0.571) * bh * 0.84, 13 + fat * 3))], 4) : oval(0, by, bw, bh);
  F(body, h.main, { round: R * 0.75, shadow: 6 });
  const bel = oval(0, by + bh * (id === 'lump' ? 0.36 : 0.16), bw * (id === 'lump' ? 0.62 : 0.68), bh * (id === 'lump' ? 0.52 : 0.68)); F(bel, h.belly, { round: 18, fuzz: 1.4 });
  if (id === 'hog') { sew(s, ringOf(0, by + bh * 0.16, bw * 0.58, bh * 0.57), h.dark, 5, 6, 1.1, 0.6); } else sew(s, ringOf(0, bel.box[1] + (bel.box[3] - bel.box[1]) / 2, (bel.box[2] - bel.box[0]) / 2 - 7, (bel.box[3] - bel.box[1]) / 2 - 7), h.dark, 6, 6, 1.1, 0.55);
  if (fat === 3) { thread(s, [[-4, by + bh * 0.42], [0, by + bh * 0.46], [4, by + bh * 0.42]], h.dark, 1.7); }
  if (fat > 1 && id !== 'goat') for (const q of [-1, 1]) thread(s, [[q * bw * 0.72, by + bh * 0.4], [q * bw * 0.8, by + bh * 0.3], [q * bw * 0.84, by + bh * 0.16]], h.dark, 1.3);
  // Arms
  const paw = id === 'bear' ? 15 : 10.5, arm = (q: number, to: P2): void => { F(line(curve([[q * bw * 0.78, by - bh * 0.42], [(q * bw * 0.78 + to[0]) / 2 + q * 7, (by - bh * 0.42 + to[1]) / 2], to], 5, false), paw * 0.86, paw), h.main, { round: 8, shadow: 4 }); if (id === 'bear') { F(circle(to[0], to[1] + 1, paw * 0.55), h.belly, { round: 4, fuzz: 1 }); } };
  if (sit) { arm(-1, [-bw * 0.34, by + bh * 0.18]); arm(1, [bw * 0.34, by + bh * 0.18]); }
  else if (go) { arm(-1, [-bw - 14, by - bh * 0.95]); arm(1, [bw + 14, by - bh * 0.95]); }
  else if (pose === 'o') { arm(-1, [-bw * 0.95, by - bh * 0.02]); arm(1, [bw * 0.52, by - bh * 0.5]); }
  else { arm(-1, [-bw * 0.98, by + bh * 0.24]); arm(1, [bw * 0.98, by + bh * 0.24]); }
  // Head
  const top = id === 'lump' ? by - bh + 4 : hy - hr;
  if (id === 'lump') for (const q of [-1, 1]) { F(circle(q * bw * 0.62, by - bh * 0.8, 13), h.main, { round: 8 }); F(circle(q * bw * 0.62, by - bh * 0.78, 6.5), h.dark, { round: 4, fuzz: 1 }); }
  if (id === 'bear' || id === 'king') for (const q of [-1, 1]) { F(circle(q * hr * 0.8, hy - hr * 0.72, hr * 0.36), h.main, { round: 8 }); F(circle(q * hr * 0.8, hy - hr * 0.68, hr * 0.18), h.belly, { round: 4, fuzz: 1 }); }
  if (id === 'thief') for (const q of [-1, 1]) { F(circle(q * hr * 1.02, hy, hr * 0.36), h.main, { round: 6 }); F(circle(q * hr * 1.02, hy, hr * 0.19), h.belly, { round: 4, fuzz: 1 }); }
  if (id === 'hog') for (const q of [-1, 1]) F(poly([[q * hr * 0.45, hy - hr * 0.75], [q * hr * 1.1, hy - hr * 1.28], [q * hr * 1, hy - hr * 0.4]], 4), h.main, { round: 6 });
  if (id === 'goat') for (const q of [-1, 1]) F(move(oval(0, 0, 8, 17), q * (hr + 6), hy + 6, q * -38), h.dark, { round: 6 });
  if (id !== 'lump') F(oval(lean * 0, hy, hr * (id === 'goat' ? 0.88 : 1.06), hr * (id === 'goat' ? 1.02 : 0.94)), h.main, { round: 18, shadow: 5 });
  if (id === 'goat') { F(join([0, 1, 2, 3, 4].map((i) => circle(-16 + i * 8, hy - hr * 0.78 + Math.abs(i - 2) * 3, 8)), 3), '#fffaf0', { round: 6 }); F(poly(curve([[-7, hy + hr * 0.8], [7, hy + hr * 0.8], [0, hy + hr * 0.8 + 20]], 5), 2), '#fffaf0', { round: 5 }); }
  if (id === 'thief') { F(join([circle(-10, hy - 2, 12), circle(10, hy - 2, 12), oval(0, hy + 10, 18, 12)], 5), h.belly, { round: 9, fuzz: 1.2 }); F(join([box(0, hy + hr * 0.95, hr * 1.7, 12, 6), poly([[14, hy + hr], [30, hy + hr + 16], [16, hy + hr + 14]], 3)], 3), C.indigo, { round: 6 }); sew(s, [[-hr * 0.7, hy + hr * 0.95], [hr * 0.7, hy + hr * 0.95]], C.cream, 5, 5, 1); }
  // Face
  const fy = id === 'lump' ? by - bh * 0.34 : hy, k = id === 'lump' ? 1.05 : hr / 32, ex = 12.5 * k + (id === 'lump' ? 4 : 0), ink = '#3a2030', ny = fy + 6 * k;
  if (id === 'bear' || id === 'king') F(oval(0, fy + 11 * k, 16 * k, 11.5 * k), h.belly, { round: 8, fuzz: 1.2 });
  if (id === 'hog') { F(oval(0, fy + 8 * k, 13 * k, 9.5 * k), '#e59ab0', { round: 7, fuzz: 1.2 }); for (const q of [-1, 1]) s.fill(oval(q * 4.6 * k, fy + 8 * k, 2 * k, 3 * k), '#8b3a5c'); }
  if (sit) for (const q of [-1, 1]) thread(s, [[q * ex - 6 * k, fy - 1], [q * ex, fy - 7 * k], [q * ex + 6 * k, fy - 1]], ink, 2.1);
  else if (id === 'bear' && pose === 'a') for (const q of [-1, 1]) { bead(s, q * ex, fy - 4 * k, 4 * k); F(both(circle(q * ex, fy - 4 * k, 6.5 * k), box(q * ex, fy - 9 * k, 20 * k, 9 * k)), h.main, { fuzz: 0.6, round: 4 }); }
  else if (pose === 'o') for (const q of [-1, 1]) thread(s, [[q * ex - 5 * k, fy - 6 * k], [q * ex, fy - 2 * k], [q * ex + 5 * k, fy - 6 * k]], ink, 2);
  else for (const q of [-1, 1]) { bead(s, q * ex, fy - 4 * k, (go ? 5 : 4.4) * k); if (go || id === 'king') s.fill(line([[q * (ex + 7 * k), fy - 14 * k], [q * (ex - 5 * k), fy - 9.5 * k]], 2.1), ink); }
  for (const q of [-1, 1]) { const c = rgb('#ff6f6a'), X = q * (ex + 9 * k), Y = fy + 6 * k; s.fill(circle(X, Y, 7 * k), (_, __, d) => [c[0], c[1], c[2], 0.5 * cl(-d / 5)]); }
  if (id !== 'hog') s.fill(oval(0, ny - (id === 'lump' ? 4 : 1), 4.2 * k, 3 * k), id === 'thief' ? '#8a4526' : ink);
  const my = id === 'hog' ? fy + 20 * k : fy + (id === 'bear' || id === 'king' ? 15 : 14) * k;
  if (pose === 'o' || sit) { const big = pose === 'o' ? 1.15 : 0.95, m = pose === 'o' ? oval(0, my + 3, 9.5 * k * big, 9 * k * big) : both(oval(0, my - 2, 12 * k, 13 * k), box(0, my + 7 * k, 40 * k, 18 * k)); s.fill(m, '#7a2438'); s.fill(oval(0, my + 8 * k, 6.5 * k, 4 * k), '#f07a80', 1, m); }
  else if (go) { thread(s, [[-9 * k, my + 3], [-3 * k, my - 2], [3 * k, my + 2], [9 * k, my - 2]], ink, 2); }
  else thread(s, [[-7 * k, my], [0, my + 4 * k], [7 * k, my]], ink, 1.9);
  if (sit) for (const q of [-1, 1]) s.fill(poly(curve([[q * (ex + 13 * k), fy - 4 * k], [q * (ex + 17 * k), fy + 3 * k], [q * (ex + 13 * k), fy + 6 * k], [q * (ex + 10 * k), fy + 2 * k]], 4), 0.6), '#9fe0f2');
  // Horns: the thinner it is, the fewer
  if (!sit) {
    const n = [1, 2, 3, 5][fat], L = (id === 'king' ? 32 : 24) + fat * 3; const at: [number, number][] = n === 1 ? [[0, 0]] : n === 2 ? [[-0.42, -18], [0.42, 18]] : n === 3 ? [[-0.62, -28], [0, 0], [0.62, 28]] : [[-0.86, -44], [-0.45, -20], [0, 0], [0.45, 20], [0.86, 44]];
    const span = id === 'lump' ? bw * 0.55 : hr * 0.82; for (const [u, a] of at) { const x = u * span, y = top + 5 + u * u * span * 0.42, len = id === 'goat' ? L * 1.1 : L; amber(s, horn(x, y, len, a, id === 'goat' ? (u >= 0 ? 0.9 : -0.9) : 0.2), x + Math.sin((a * Math.PI) / 180) * len * 0.4, y - len * 0.42, len * 0.42); }
  } else { F(oval(-hr * 0.1, top + 2, 13, 8), '#f7a7a0', { round: 6 }); F(join([box(0, top - 1, 18, 5, 2), box(0, top - 1, 5, 18, 2)]), C.cream, { round: 3, fuzz: 0.8 }); }
}

// ───────── The child with the mallet ─────────
export type Step = 'a' | 'b' | 'up' | 'eat' | 'sit' | 'glad';
export const STEPS: Step[] = ['a', 'b', 'up', 'eat', 'sit', 'glad'];
/** Seen from behind while walking, turned to us while eating, sitting, cheering. Feet at y = 46. */
function child(s: Pic, p: Step): void {
  const F = (f: Shape, c: string, o?: Felt): void => felt(s, f, c, { round: 9, fuzz: 1.4, ...o }), back = p === 'a' || p === 'b' || p === 'up', sit = p === 'sit', dy = sit ? 12 : 0;
  if (sit) for (const q of [-1, 1]) { F(line([[q * 9, 34], [q * 25, 41]], 7.5), '#2a3560'); F(oval(q * 29, 40, 7, 8.5), C.straw, { round: 5 }); }
  else for (const q of [-1, 1]) { const up = (p === 'a' && q < 0) || (p === 'b' && q > 0) ? 7 : 0; F(line([[q * 9, 22], [q * 10, 39 - up]], 7), '#2a3560'); F(oval(q * 10, 43 - up, 9.5, 5.5), C.straw, { round: 5 }); }
  F(poly(curve([[-15, -12 + dy], [15, -12 + dy], [22, 25 + dy * 0.7], [0, 30 + dy * 0.7], [-22, 25 + dy * 0.7]], 5), 3), C.indigo, { round: 14, shadow: 4 }); F(box(0, 15 + dy * 0.8, 40, 7.5, 3), C.red, { round: 4 }); sew(s, [[-16, 24 + dy * 0.7], [16, 24 + dy * 0.7]], C.cream, 5, 5, 1);
  const arm = (q: number, to: P2): void => { F(line(curve([[q * 15, -6 + dy], [(q * 20 + to[0]) / 2 + q * 3, (to[1] - 2 + dy) / 2 + 3], to], 5, false), 6.5, 5.6), C.indigo); F(circle(to[0], to[1], 5.6), C.skin, { round: 4 }); };
  if (p === 'a' || p === 'b') { arm(-1, [-25, p === 'a' ? 9 : 14]); arm(1, [25, p === 'a' ? 14 : 9]); } else if (p === 'up') { arm(-1, [-19, -34]); arm(1, [19, -34]); } else if (p === 'glad') { arm(-1, [-30, -38]); arm(1, [30, -38]); } else if (sit) { arm(-1, [-28, 30]); arm(1, [28, 30]); }
  if (back) { F(poly(curve([[-13, -4], [13, -4], [15, 13], [-15, 13]], 4), 3), '#f4e3bd', { round: 6 }); F(join([circle(-4, -6, 6), circle(4, -6, 6)], 2), C.red, { round: 4 }); } // the lunch cloth on the back
  const hy = -25 + dy; F(circle(0, hy, 18), C.skin, { round: 12 });
  if (back) F(both(circle(0, hy, 18.6), box(0, hy - 2, 50, 30)), '#3b2a35', { round: 8 });
  else {
    F(cut(both(circle(0, hy, 18.8), box(0, hy - 10, 50, 18)), oval(0, hy + 2, 13, 9)), '#3b2a35', { round: 6 });
    if (p === 'sit') { for (const q of [-1, 1]) { s.fill(line([[q * 7 - 3, hy - 1], [q * 7 + 3, hy + 5]], 1.3), C.ink); s.fill(line([[q * 7 + 3, hy - 1], [q * 7 - 3, hy + 5]], 1.3), C.ink); } } else for (const q of [-1, 1]) if (p === 'glad') thread(s, [[q * 7 - 3.6, hy + 3], [q * 7, hy - 1], [q * 7 + 3.6, hy + 3]], C.ink, 1.5); else bead(s, q * 7, hy + 2, 2.8);
    for (const q of [-1, 1]) s.fill(circle(q * 11.5, hy + 8, 4), '#ff8a7a', 0.45); s.fill(p === 'eat' ? oval(0, hy + 11, 4, 3.6) : both(circle(0, hy + 8, 5), box(0, hy + 12, 20, 8)), '#8a2c3c');
  }
  // The hat: straw, a wide flat cone
  const tilt = p === 'sit' ? 12 : 0, T = (f: Shape): Shape => move(f, 0, hy - 10, tilt); F(T(poly(curve([[-36, 3], [-14, -12], [0, -22], [14, -12], [36, 3], [0, 10]], 6), 1)), C.straw, { round: 12, shadow: 4 }); for (const r of [0.4, 0.72]) sew(s, curve([[-36 * r, 3 * r - 6 * (1 - r)], [0, 10 * r - 4 * (1 - r)], [36 * r, 3 * r - 6 * (1 - r)]], 6, false).map(([x, y]) => { const c = Math.cos((tilt * Math.PI) / 180), n = Math.sin((tilt * Math.PI) / 180); return [x * c - y * n, hy - 10 + x * n + y * c] as P2; }), '#a9762c', 5, 4, 1.1, 0.8);
  if (p === 'eat') { arm(-1, [-9, hy + 18]); arm(1, [9, hy + 18]); rice(s, 0, hy + 17, 0.42, 'plum'); }
}
/** The old monk, half length behind his counting box. */
function monk(s: Pic, mood: number): void {
  const F = (f: Shape, c: string, o?: Felt): void => felt(s, f, c, { round: 16, ...o });
  F(poly(curve([[-92, 130], [-74, 26], [-30, -2], [30, -2], [74, 26], [92, 130]], 6), 2), '#6d5a86', { shadow: 6, round: 26 }); F(poly(curve([[-32, -2], [6, 40], [70, 130], [20, 130], [-22, 60], [-50, 14]], 6), 2), '#f0b64c', { round: 12 }); sew(s, curve([[-34, 14], [-6, 56], [40, 126]], 6, false), C.red);
  for (const q of [-1, 1]) F(oval(q * 47, -44, 11, 18), '#eebd90', { round: 8 }); F(oval(0, -50, 47, 50), '#f6cfa4', { round: 26, shadow: 5 });
  for (const q of [-1, 1]) { F(line(curve([[q * 9, -62], [q * 22, -70], [q * 38, -58]], 5, false), 5, 3), '#ffffff', { round: 4 }); if (mood === 2) bead(s, q * 18, -50, 4); else thread(s, mood ? [[q * 18 - 8, -47], [q * 18, -54], [q * 18 + 8, -47]] : [[q * 18 - 8, -51], [q * 18, -47], [q * 18 + 8, -51]], C.ink, 2.1); s.fill(circle(q * 29, -34, 9), '#ff8a7a', 0.4); }
  F(oval(0, -40, 8, 6.5), '#eeb283', { round: 5 }); F(poly(curve([[-24, -27], [0, -31], [24, -27], [15, 8], [0, 30], [-15, 8]], 6), 2), '#ffffff', { round: 10 }); s.fill(mood === 1 ? both(oval(0, -24, 10, 9), box(0, -18, 40, 11)) : oval(0, -21, 6, mood === 2 ? 5 : 2.4), '#8a2c3c');
  for (const x of [-12, 0, 12]) s.fill(circle(x, -88 + Math.abs(x) * 0.14, 2.2), '#c98f5e');
}

// ───────── Things ─────────
export function rice(s: Pic, x: number, y: number, k: number, kind: string): void {
  const T = (f: Shape): Shape => ({ d: (a, b) => f.d((a - x) / k, (b - y) / k) * k, box: [x + f.box[0] * k, y + f.box[1] * k, x + f.box[2] * k, y + f.box[3] * k] });
  felt(s, T(poly(curve([[0, -31], [16, -20], [33, 15], [24, 27], [0, 29], [-24, 27], [-33, 15], [-16, -20]], 6), 1)), '#fffdf4', { round: 12 * k, shadow: 5 * k, fuzz: 1.6 * k + 0.4, dark: 0.2 });
  felt(s, T(poly([[-13, 6], [13, 6], [14, 28], [-14, 28]], 2)), '#21433f', { round: 5 * k, fuzz: 1 }); const c: Record<string, string> = { plum: '#d83a52', salmon: '#ff9468', kelp: '#4c6b3c', chili: '#e8391d' };
  if (kind === 'salmon') { felt(s, T(oval(0, -10, 13, 7)), c[kind], { round: 5 * k, fuzz: 0.8 }); for (const q of [-5, 1, 7]) s.fill(T(line([[q - 2, -15], [q + 1, -5]], 1)), '#ffe3d2', 0.9); }
  else if (kind === 'kelp') { felt(s, T(line(curve([[-11, -7], [-4, -13], [3, -6], [11, -12]], 5, false), 3.6)), c[kind], { round: 3 * k, fuzz: 0.8 }); }
  else if (kind === 'chili') { felt(s, T(line(curve([[-10, -14], [0, -6], [11, -12]], 5, false), 4.6, 1.4)), c[kind], { round: 3 * k, fuzz: 0.6 }); s.fill(T(line([[-10, -14], [-14, -18]], 1.6)), C.leaf); }
  else felt(s, T(circle(0, -8, 8)), c.plum, { round: 5 * k, fuzz: 0.8 });
}
const heart = (x: number, y: number, r: number): Shape => ({ d: (a, b) => { const X = Math.abs(a - x) / r, Y = -(b - y) / r + 0.35; const q = Y + X > 1 ? Math.hypot(X - 0.25, Y - 0.75) - Math.SQRT2 / 4 : Math.min(Math.hypot(X, Y - 1), Math.hypot(X - 0.5 * Math.max(X + Y, 0), Y - 0.5 * Math.max(X + Y, 0))) * Math.sign(X - Y); return q * r; }, box: [x - r * 0.75, y - r * 0.85, x + r * 0.75, y + r * 0.45] });
const FIELD: [string, string, string][] = [['#7dbb7b', '#6aa96c', '#4c8a5c'], ['#a9b98a', '#98a97c', '#7b8a63'], ['#8fc46a', '#7bb259', '#4f8f4a'], ['#83c3b4', '#6eb1a4', '#3f8a86'], ['#a8cdbb', '#97bfb0', '#6f9c92'], ['#b8b4d8', '#a7a2cc', '#7d78ab']];
export const FW = 720, FH = 800;
/** One clearing's cloth: a sewn meadow inside a darker wood. */
function field(s: Pic, n: number): void {
  const [a, b, d] = FIELD[n], w = W * METRE, h = H * METRE, A = rgb(a), B = rgb(b), D = rgb(mix(d, C.ink, 0.22)), edge = box(0, 6, w + 26, h + 8, 46);
  s.fill(box(0, 0, FW, FH), (x, y) => { const e = edge.d(x, y) + (noise(x * 0.12, y * 0.12) - 0.5) * 9, q = cl(0.5 - e * 0.5), t = cl(noise(x * 0.012 + n * 7, y * 0.014) * 1.7 - 0.4), m = 1 + wool(x * 0.7, y * 0.7) * 0.2 - (e < 0 ? 0.16 * cl(1 + e / 22) : 0.12 * cl(1 - e / 14)); return [0, 1, 2].map((i) => ((A[i] * t + B[i] * (1 - t)) * q + D[i] * (1 - q)) * m) as [number, number, number]; });
  sew(s, frame(w + 2, h - 16, 36).map(([x, y]) => [x, y + 6] as P2), '#fff6dc', 11, 9, 1.7, 0.75);
  // Bushes all round, a gap at the top for the way on
  for (let i = 0; i < 46; i++) { const t = i / 46, per = (w + h) * 2, p = t * per; let x = 0, y = 0; if (p < w) { x = -w / 2 + p; y = -h / 2 - 4; } else if (p < w + h) { x = w / 2 + 12; y = -h / 2 + (p - w); } else if (p < 2 * w + h) { x = w / 2 - (p - w - h); y = h / 2 + 22; } else { x = -w / 2 - 12; y = h / 2 - (p - 2 * w - h); } if (Math.abs(x) < 74 && y < 0) continue; const r = 17 + noise(i * 3.1, 2) * 13; felt(s, oval(x + (noise(i, 9) - 0.5) * 14, y, r * 1.2, r), mix(d, i % 3 ? C.pine : '#ffffff', i % 3 ? 0.35 : 0.1), { round: 14, shadow: 6, fuzz: 2.6 }); }
  // Small things sewn on
  for (let i = 0; i < 26; i++) { const x = (noise(i * 5.3, 1 + n) - 0.5) * w * 1.15, y = (noise(i * 2.9, 11 + n) - 0.5) * h * 1.2; if (Math.abs(x) > w / 2 - 20 || Math.abs(y) > h / 2 - 30) continue; if (i % 3) for (const q of [-1, 0, 1]) s.fill(line([[x + q * 3, y], [x + q * 6, y - 9 + Math.abs(q) * 2]], 1.4), d, 0.8); else { const c = ['#fff6dc', '#ffd772', '#f3a7a0', '#dfeef6', '#fff6dc', '#c9e2ff'][n]; for (let q = 0; q < 5; q++) s.fill(circle(x + Math.cos(q * 1.257) * 4, y + Math.sin(q * 1.257) * 4, 2.9), c, 0.95); s.fill(circle(x, y, 2.2), '#e79a2f'); } }
}
/** What lies on the ground of some clearings, laid over the field. */
const GROUND_ART: Record<string, (s: Pic) => void> = {
  brook: (s) => { const [a, b] = BAND.brook!, h = (b - a) * METRE, f = both(box(0, 0, W * METRE + 26, h + 40), { d: (x, y) => Math.abs(y + Math.sin(x * 0.014) * 9) - h / 2, box: [-400, -h, 400, h] }); felt(s, f, '#6fb7dc', { round: 12, dark: 0.35 }); for (let i = 0; i < 12; i++) { const x = -300 + ((i * 137) % 600), y = -h / 2 + 18 + ((i * 53) % (h - 36)); sew(s, curve([[x - 26, y], [x - 9, y - 5], [x + 9, y + 3], [x + 26, y - 2]], 5, false), '#eaf8ff', 12, 5, 1.6, 0.85); } },
  mud: (s) => { const [a, b] = BAND.mud!, h = (b - a) * METRE; felt(s, join([oval(0, 0, W * 27, h * 0.48), oval(-120, 30, 170, h * 0.36), oval(130, -30, 160, h * 0.36)], 20), '#a97f5a', { round: 16, dark: 0.35 }); for (let i = 0; i < 9; i++) { const x = -210 + ((i * 149) % 420), y = -h * 0.3 + ((i * 83) % (h * 0.6)); felt(s, oval(x, y, 24, 8), '#916a48', { round: 6, fuzz: 1.4 }); s.fill(oval(x - 5, y - 2, 10, 2), '#d8b48c', 0.6); } },
  slope: (s) => { for (let i = 0; i < 4; i++) { const y = -210 + i * 140; for (const q of [-1, 0, 1]) { const x = q * 190; sew(s, [[x - 34, y - 14], [x, y + 14], [x + 34, y - 14]], '#fff6dc', 10, 6, 2.2, 0.6); } } },
  bridge: (s) => { const w = (W - 2 * SIDE) * METRE, h = H * METRE; for (const q of [-1, 1]) felt(s, box(q * (w / 2 + SIDE * 32), 4, SIDE * METRE + 6, h - 14, 30), '#3d6f8f', { round: 26, dark: 0.45 }); for (const q of [-1, 1]) for (let i = 0; i < 5; i++) felt(s, oval(q * (w / 2 + 70 + (i % 2) * 12), -300 + i * 150, 40, 14), '#5f93b0', { round: 10, fuzz: 3 }); for (let i = 0; i < 13; i++) felt(s, box(0, -h / 2 + 34 + i * 54, w + 14, 48, 8), i % 2 ? '#c98f58' : '#bd8350', { round: 7, shadow: 4 }); for (const q of [-1, 1]) { felt(s, line([[q * (w / 2 + 6), -h / 2 + 10], [q * (w / 2 + 6), h / 2 - 6]], 5), '#f0dcae', { round: 4 }); sew(s, [[q * (w / 2 + 6), -h / 2 + 10], [q * (w / 2 + 6), h / 2]], '#a9762c', 6, 6, 1.4); } },
  ring: (s) => { felt(s, oval(0, 0, 300, 300), '#efd9a4', { round: 20, dark: 0.16 }); sew(s, ringOf(0, 0, 272, 272, 90), '#c0813f', 16, 10, 2.4); sew(s, ringOf(0, 0, 90, 90, 50), '#c0813f', 12, 9, 2, 0.6); },
};
const THING: Record<string, Art> = {
  tree: { w: 170, h: 210, draw: (s) => { felt(s, box(0, 72, 26, 46, 8), C.wood, { round: 9 }); for (const [y, w, c] of [[44, 74, '#2a7a62'], [4, 62, '#348a6c'], [-36, 46, '#43a07c']] as [number, number, string][]) { felt(s, poly(curve([[0, y - 56], [w * 0.55, y - 8], [w, y + 24], [0, y + 34], [-w, y + 24], [-w * 0.55, y - 8]], 5), 2), c, { round: 20, shadow: 6 }); sew(s, curve([[-w * 0.7, y + 18], [0, y + 24], [w * 0.7, y + 18]], 6, false), '#dff2d8', 7, 7, 1.3, 0.7); } } },
  hay: { w: 160, h: 130, draw: (s) => { felt(s, poly(curve([[-58, 48], [-52, -6], [0, -50], [52, -6], [58, 48], [0, 56]], 6), 2), '#e9bf5a', { round: 26, shadow: 7 }); for (const y of [4, 28]) felt(s, line(curve([[-55, y], [0, y + 8], [55, y]], 5, false), 3.4), '#b9803a', { round: 3 }); for (let i = 0; i < 16; i++) { const x = -44 + i * 6, y = -14 + ((i * 29) % 56); s.fill(line([[x, y], [x + 5, y + 11]], 1.1), i % 2 ? '#fff0b8' : '#c9923c', 0.8); } } },
  lamp: { w: 90, h: 140, draw: (s) => lamp(s, false) }, 'lamp-on': { w: 90, h: 140, draw: (s) => lamp(s, true) },
  bamboo: { w: 150, h: 200, draw: (s) => { felt(s, oval(0, 74, 56, 15), '#3f7f4a', { round: 10 }); for (const [x, t, c] of [[-28, -4, '#6fae4e'], [26, 5, '#7fbd58'], [-2, 0, '#93cf68']] as [number, number, string][]) { felt(s, line([[x, 76], [x + t, -80]], 8.5), c, { round: 7, shadow: 4 }); for (let i = 0; i < 4; i++) s.fill(line([[x - 8 + t * i * 0.25, 44 - i * 36], [x + 8 + t * i * 0.25, 44 - i * 36]], 1.6), '#fff6dc', 0.85); for (const q of [-1, 1]) felt(s, move(oval(0, 0, 20, 6), x + t + q * 18, -56 + q * 14 + x * 0.3, q * 30), '#4f9e52', { round: 4 }); } } },
  stump: { w: 90, h: 80, draw: (s) => { felt(s, box(0, 12, 58, 36, 14), C.wood, { round: 10, shadow: 6 }); felt(s, oval(0, -6, 31, 15), '#f0d3a0', { round: 8 }); sew(s, ringOf(0, -6, 18, 8, 20), C.wood, 5, 4, 1.2); } },
};
function lamp(s: Pic, on: boolean): void { const g = '#b7bcc9'; if (on) { const c = rgb('#ffe08a'); s.fill(circle(0, -18, 44), (_, __, d) => [c[0], c[1], c[2], 0.55 * cl(-d / 40)]); } felt(s, box(0, 52, 52, 16, 5), g, { round: 6, shadow: 5 }); felt(s, box(0, 24, 20, 48, 6), '#a3a9b9', { round: 7 }); felt(s, box(0, -14, 40, 34, 7), g, { round: 8 }); felt(s, box(0, -14, 24, 21, 4), on ? '#ffd25a' : '#4b5674', { round: 5, fuzz: 1 }); felt(s, poly(curve([[-34, -28], [-16, -44], [0, -56], [16, -44], [34, -28], [0, -24]], 5), 1), '#c6cbd6', { round: 9, shadow: 4 }); sew(s, [[-22, -31], [22, -31]], '#7d859b', 5, 5, 1.1); }
const icon = (draw: (s: Pic) => void): Art => ({ w: 72, h: 72, k: 2.4, draw });
const F0 = (s: Pic, f: Shape, c: string, r = 7): void => felt(s, f, c, { round: r, fuzz: 1.2 });
const mallet = (s: Pic, x: number, y: number, k: number, deg: number): void => { const a = (deg * Math.PI) / 180, T = (f: Shape): Shape => move(f, x, y, deg); void a; F0(s, T(line([[0, 34 * k], [0, -14 * k]], 5 * k, 4 * k)), '#d49a5c', 4); felt(s, T(box(0, -20 * k, 46 * k, 27 * k, 8 * k)), C.wood, { round: 9 * k, shadow: 4, fuzz: 1.2 }); for (const q of [-1, 1]) F0(s, T(box(q * 18 * k, -20 * k, 5 * k, 28 * k, 2)), C.red, 3); };
export const ICONS: Record<string, (s: Pic) => void> = {
  pause: (s) => { for (const q of [-1, 1]) F0(s, box(q * 11, 0, 13, 40, 6), C.cream); }, back: (s) => F0(s, line([[10, -18], [-10, 0], [10, 18]], 6), C.cream), next: (s) => F0(s, line([[-14, 8], [0, -10], [14, 8]], 6.5), C.cream), lock: (s) => { F0(s, ringed(circle(0, -10, 13), 4), C.cream); F0(s, box(0, 12, 40, 30, 9), C.honey); s.fill(circle(0, 11, 4.4), C.ink); },
  horn: (s) => { amber(s, horn(-12, 24, 54, 26, 0.9), 0, -2, 20); }, horns: (s) => { amber(s, horn(-20, 24, 44, -6, 0.3), -20, 4, 15); amber(s, horn(14, 26, 44, 30, 0.3), 24, 6, 15); amber(s, horn(-4, 28, 52, 12, 0.3), 2, 4, 18); }, heart: (s) => { felt(s, heart(0, 6, 34), C.red, { round: 12, shadow: 3 }); s.fill(oval(-13, -9, 5, 3.4), '#ffd2c4', 0.9); sew(s, curve([[-18, 4], [0, 22], [18, 4]], 5, false), '#ffd9c8', 5, 4, 1.2, 0.8); }, 'heart-off': (s) => { felt(s, heart(0, 6, 34), '#3a4c74', { round: 12 }); },
  hit: (s) => mallet(s, 0, 0, 0.92, 32), roll: (s) => { F0(s, line(curve([[-22, 8], [-14, -18], [12, -22], [24, 0], [10, 22], [-6, 18]], 6, false), 5.6), C.cream); F0(s, poly([[-14, 8], [2, 26], [-16, 32]], 3), C.cream, 4); },
  tea: (s) => { F0(s, poly(curve([[-22, -8], [22, -8], [17, 24], [-17, 24]], 5), 2), '#5fa9a0'); s.fill(oval(0, -8, 20, 6), '#8fc46a'); for (const q of [-8, 6]) s.fill(line(curve([[q, -18], [q + 5, -24], [q, -31]], 4, false), 1.8), C.cream, 0.9); }, gate: (s) => { for (const q of [-1, 1]) F0(s, box(q * 17, 8, 8, 44, 3), C.red, 4); F0(s, box(0, -20, 60, 9, 4), C.red, 4); F0(s, box(0, -5, 44, 6, 3), C.red, 3); }, crown: (s) => { for (const [x, a] of [[-16, -18], [0, 0], [16, 18]]) amber(s, horn(x, 14, 34, a, 0.1), x, -2, 12); F0(s, box(0, 20, 46, 12, 5), C.ink, 5); },
  book: (s) => { F0(s, box(0, 0, 46, 54, 6), C.plum); F0(s, box(4, 0, 36, 46, 4), C.cream, 5); F0(s, circle(4, -4, 10), '#f08a76', 5); }, cup: (s) => { F0(s, poly(curve([[-18, -18], [18, -18], [14, 20], [-14, 20]], 4), 2), '#8fd0c4', 8); s.fill(oval(0, -18, 16, 4), '#fff6dc', 0.7); sew(s, [[-14, 2], [14, 2]], C.indigo, 5, 4, 1.6); }, hungry: (s) => { F0(s, circle(0, 0, 27), C.straw, 10); thread(s, [[-13, 6], [-5, 0], [4, 8], [13, 2]], C.ink, 2.2); for (const q of [-1, 1]) bead(s, q * 9, -8, 3.4); }, dot: (s) => F0(s, circle(0, 0, 20), C.cream), here: (s) => { F0(s, circle(0, 0, 27), C.red, 10); F0(s, circle(0, 0, 13), C.cream, 6); }, done: (s) => F0(s, circle(0, 0, 20), C.honey),
};
const CHARM: Record<string, (s: Pic) => void> = {
  pestle: (s) => { F0(s, move(join([box(0, -24, 24, 34, 11), box(0, 6, 12, 34, 5), box(0, 28, 20, 18, 8)], 5), 0, 0, 28), '#a9b1c2', 9); }, gulp: (s) => { F0(s, oval(0, 0, 30, 27), '#f08a76', 14); s.fill(oval(0, 6, 17, 14), '#7a2438'); rice(s, 0, 4, 0.34, 'plum'); for (const q of [-1, 1]) bead(s, q * 12, -14, 3.4); }, coat: (s) => { F0(s, join([poly(curve([[-17, -26], [17, -26], [22, 28], [-22, 28]], 4), 2), line([[-18, -18], [-31, 10]], 8), line([[18, -18], [31, 10]], 8)], 4), C.indigo, 12); for (const y of [-12, 2, 16]) sew(s, [[-17, y], [17, y]], C.cream, 5, 5, 1.2); F0(s, box(0, 0, 7, 54, 3), C.red, 4); },
  stuffed: (s) => { F0(s, oval(0, 4, 31, 27), '#ffe3cf', 16); thread(s, [[-5, 10], [0, 14], [5, 10]], '#c8574c', 2.4); sew(s, ringOf(0, 4, 23, 19, 24), '#c8574c', 5, 5, 1.2); }, clogs: (s) => { for (const q of [-1, 1]) { F0(s, move(box(0, 0, 21, 52, 9), q * 15, 0, q * 5), '#c98f58', 7); F0(s, line([[q * 15 - 7, -2], [q * 15, -13], [q * 15 + 7, -2]], 3), C.red, 3); } }, tea: (s) => ICONS.tea(s), lunch: (s) => { F0(s, box(0, 6, 56, 38, 9), C.red, 10); F0(s, box(0, -14, 60, 13, 6), '#ef7a5e', 6); F0(s, join([oval(-10, -26, 11, 6), oval(10, -26, 11, 6)], 3), C.cream, 5); }, back: (s) => { rice(s, 4, 4, 0.62, 'plum'); F0(s, line(curve([[-28, 4], [-22, -22], [2, -30]], 5, false), 4.4), C.leaf, 4); F0(s, poly([[-36, 0], [-20, 0], [-28, 14]], 2), C.leaf, 4); },
  abacus: (s) => { F0(s, box(0, 0, 60, 44, 6), C.wood, 6); s.fill(box(0, 0, 48, 32, 2), '#f0dcae'); for (const x of [-16, 0, 16]) { s.fill(line([[x, -16], [x, 16]], 1.2), C.wood); for (const y of x ? [-9, 3, 11] : [-11, -2, 10]) F0(s, oval(x, y, 6.4, 4), C.red, 3); } }, grind: (s) => { for (const x of [-17, 0, 17]) F0(s, poly(curve([[x - 8, -14], [x + 8, -14], [x + 6, 12], [x, 24], [x - 6, 12]], 4), 1), '#fffdf4', 6); F0(s, box(0, -18, 58, 13, 6), '#f07a80', 6); },
};

/** Lays another picture of the list down on this one, larger and turned. */
function stamp(s: Pic, name: string, x: number, y: number, z: number, deg = 0): void {
  const a = ART[name], t = new Pic(a.w, a.h, z); a.draw(t); const c = Math.cos((deg * Math.PI) / 180), n = Math.sin((deg * Math.PI) / 180);
  for (let j = 0; j < s.height; j++) for (let i = 0; i < s.width; i++) { const X = i - s.width / 2 - x, Y = j - s.height / 2 - y, u = Math.floor(X * c + Y * n + t.width / 2), v = Math.floor(Y * c - X * n + t.height / 2); if (u < 0 || v < 0 || u >= t.width || v >= t.height) continue; const q = (v * t.width + u) * 4, al = t.px[q + 3]; if (al > 0) s.put((j * s.width + i) * 4, t.px[q] / al, t.px[q + 1] / al, t.px[q + 2] / al, al); }
}
export const ART: Record<string, Art> = {
  shade: { w: 110, h: 50, k: 1, draw: (s) => { s.fill(oval(0, 0, 54, 24), (x, y) => [20, 34, 60, 0.42 * cl(1.5 - 1.5 * Math.hypot(x / 54, y / 24))]); } },
  // Where it will come down: a circle and a lane, both sewn in red. Stretched to the size that counts.
  spot: { w: 256, h: 256, k: 1.2, draw: (s) => { s.fill(circle(0, 0, 124), (x, y) => { const n = wool(x, y) * 26; return [236 + n, 72 + n, 56 + n, 0.74]; }); sew(s, ringOf(0, 0, 119, 119, 80), '#fff6dc', 15, 9, 3); } },
  lane: { w: 256, h: 128, k: 1.2, draw: (s) => { s.fill(box(0, 0, 252, 122, 34), (x, y) => { const n = wool(x, y) * 26; return [236 + n, 72 + n, 56 + n, 0.42 + 0.34 * cl(0.5 + x / 250)]; }); sew(s, frame(242, 112, 30), '#fff6dc', 13, 9, 3); for (const x of [-50, 20, 90]) s.fill(line([[x - 12, -24], [x + 12, 0], [x - 12, 24]], 5), '#fff6dc', 0.85); } },
  mallet: { w: 100, h: 130, draw: (s) => mallet(s, 0, 4, 1.35, 0) }, ball: { w: 84, h: 84, draw: (s) => { felt(s, circle(0, 0, 34), C.indigo, { round: 18, shadow: 4 }); felt(s, both(circle(0, 0, 34), box(0, -24, 80, 30)), C.straw, { round: 12 }); felt(s, both(circle(0, 0, 34), box(0, 10, 80, 9)), C.red, { round: 4 }); } },
  bang: { w: 130, h: 130, draw: (s) => { const f: Shape = { d: (x, y) => { const a = Math.atan2(y, x), r = Math.hypot(x, y), k = Math.abs((((a / Math.PI) * 5 + 10) % 1) * 2 - 1); return (r - (34 + 26 * k)) * 0.7; }, box: [-62, -62, 62, 62] }; felt(s, f, C.honey, { round: 10 }); felt(s, grow(f, -13), C.cream, { round: 8 }); } },
  star: { w: 34, h: 34, draw: (s) => { const p: P2[] = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, r = i % 2 ? 6 : 14; p.push([Math.cos(a) * r, Math.sin(a) * r]); } felt(s, poly(p, 1.5), C.honey, { round: 5, fuzz: 1 }); } },
  puff: { w: 80, h: 80, k: 1.4, draw: (s) => felt(s, join([circle(-14, 6, 18), circle(12, 8, 20), circle(0, -10, 19)], 5), '#fffaf0', { round: 16, fuzz: 4, dark: 0.14 }) }, note: { w: 44, h: 50, draw: (s) => { felt(s, oval(-7, 13, 8, 6), C.cream, { round: 4 }); felt(s, line([[0, 12], [2, -16], [14, -10]], 2.8), C.cream, { round: 3 }); } },
  hand: { w: 90, h: 110, draw: (s) => { felt(s, join([line([[-6, 12], [-6, -36]], 9), oval(4, 22, 25, 22)], 6), '#fffdf4', { round: 12, shadow: 6 }); for (const x of [6, 17]) s.fill(line([[x, 6], [x, 20]], 1.2), '#c9b79a'); felt(s, box(4, 45, 40, 14, 5), C.red, { round: 5 }); } },
  shine: { w: 220, h: 220, k: 1, draw: (s) => { s.fill(circle(0, 0, 108), (_, __, d) => [255, 246, 214, 0.75 * cl(-d / 100) ** 1.4]); } },
  // The mountain of the front page and the map
  hill: { w: 720, h: 1280, k: 1, draw: (s) => {
    const top = rgb('#8fd0d6'), low = rgb('#f9e3b4'); s.fill(box(0, 0, 720, 1280), (x, y) => { const t = cl((y + 640) / 760), m = 1 + wool(x * 0.6, y * 0.6) * 0.12; return [0, 1, 2].map((i) => (top[i] * (1 - t) + low[i] * t) * m) as [number, number, number]; });
    felt(s, circle(214, -390, 74), '#fff1c4', { round: 40 }); sew(s, ringOf(214, -390, 88, 88), '#fff1c4', 12, 10, 2.2); for (const [x, y, r] of [[-220, -420, 40], [40, -512, 30], [-60, -300, 26]]) felt(s, join([circle(x - r, y + 6, r * 0.7), circle(x, y, r), circle(x + r, y + 6, r * 0.75)], 6), '#fffaf0', { round: 22, fuzz: 4, dark: 0.12 });
    for (const [pts, c] of [[[[-420, 10], [-240, -190], [-90, 0], [60, -290], [225, -50], [420, -150]], '#6aa7a0'], [[[-420, 180], [-230, 40], [-30, 160], [150, 0], [420, 130]], '#4f9580'], [[[-420, 360], [-180, 270], [60, 350], [250, 260], [420, 330]], '#5fa869']] as [P2[], string][]) felt(s, land(pts), c, { round: 40, shadow: 10, fuzz: 3 });
    sew(s, curve([[-360, 60], [-240, -160], [-90, 10], [60, -260], [225, -34], [360, -110]], 8, false), '#e8f6ec', 14, 11, 2, 0.6); sew(s, curve([[-360, 200], [-230, 66], [-30, 176], [150, 26], [360, 126]], 8, false), '#e8f6ec', 14, 11, 2, 0.6); for (let i = 0; i < 16; i++) { const x = -330 + i * 44 + ((i * 37) % 30), y = 250 + ((i * 97) % 90) - Math.sin(i) * 24; felt(s, poly(curve([[x, y - 46], [x + 19, y + 6], [x, y + 12], [x - 19, y + 6]], 4), 2), i % 2 ? '#2f7d63' : '#3b8f6c', { round: 12, shadow: 5 }); }
  } },
  path: { w: 720, h: 1280, k: 1, draw: (s) => {
    const cc = ['#9fc98a', '#bccb95', '#a4d07c', '#97cfc0', '#b9d8c8', '#c6c2e2']; 
    for (let i = 5; i >= 0; i--) { const y = 640 - i * 192, f = land([[-420, y - 176 + (i % 2) * 30], [-120, y - 200 + ((i * 41) % 40)], [140, y - 172 - ((i * 29) % 34)], [420, y - 200 + (i % 3) * 20]], y + 60); if (i === 5) s.fill(box(0, 0, 720, 1280), (x, yy) => { const m = 1 + wool(x * 0.6, yy * 0.6) * 0.12; return [143 * m, 208 * m, 214 * m]; }); felt(s, f, cc[i], { round: 34, shadow: 12, fuzz: 3 }); }
    const way = curve([[-40, 640], [-190, 500], [-150, 420], [120, 340], [190, 240], [60, 150], [-170, 60], [-160, -50], [80, -120], [190, -210], [60, -300], [-120, -370], [-60, -460], [20, -500]], 8, false); trail(s, way, 17, '#f1ead0'); sew(s, way, '#c0813f', 12, 9, 2.4); for (let i = 0; i < 22; i++) { const x = (i % 2 ? 1 : -1) * (250 + ((i * 53) % 80)), y = 560 - i * 48; felt(s, poly(curve([[x, y - 42], [x + 17, y + 6], [x, y + 11], [x - 17, y + 6]], 4), 2), i % 3 ? '#2f7d63' : '#4b9a70', { round: 11, shadow: 5 }); }
  } },
  torii: { w: 190, h: 170, draw: (s) => { for (const q of [-1, 1]) felt(s, line([[q * 52, 78], [q * 44, -40]], 10, 8), C.red, { round: 9, shadow: 5 }); felt(s, box(0, -26, 122, 13, 5), C.red, { round: 7 }); felt(s, poly(curve([[-88, -66], [0, -54], [88, -66], [80, -42], [0, -36], [-80, -42]], 6), 1), '#c43f33', { round: 9, shadow: 5 }); sew(s, curve([[-74, -54], [0, -46], [74, -54]], 6, false), C.honey, 8, 6, 1.6); } },
  house: { w: 300, h: 210, draw: (s) => { felt(s, box(0, 46, 220, 96, 8), '#f4e3bd', { round: 14, shadow: 8 }); for (const x of [-104, 104]) felt(s, box(x, 46, 13, 100, 4), C.wood, { round: 5 }); felt(s, box(0, 52, 150, 80, 5), C.indigo, { round: 8 }); for (const x of [-37, 0, 37]) sew(s, [[x, 16], [x, 88]], C.cream, 6, 5, 1.4); felt(s, circle(0, 50, 19), C.cream, { round: 8 }); felt(s, poly(curve([[-142, 8], [-92, -50], [0, -84], [92, -50], [142, 8], [0, 2]], 6), 2), '#c98f58', { round: 22, shadow: 8 }); for (const y of [-20, -42]) sew(s, curve([[-110 - y * 0.6, y + 14], [0, y], [110 + y * 0.6, y + 14]], 6, false), '#8a5a2c', 9, 7, 1.7, 0.8); felt(s, oval(86, 34, 13, 17), C.red, { round: 9 }); } },
  box: { w: 260, h: 120, draw: (s) => { felt(s, box(0, 14, 236, 84, 12), C.wood, { round: 14, shadow: 8 }); felt(s, box(0, -18, 212, 24, 8), '#4a2a1c', { round: 8 }); felt(s, box(0, 36, 60, 34, 8), C.cream, { round: 6 }); amber(s, horn(-6, 46, 24, 20, 0.8), 0, 36, 9); } },
  bell: { w: 220, h: 260, draw: (s) => { felt(s, ringed(circle(0, -104, 13), 5), '#8a5a2c', { round: 5 }); felt(s, join([poly(curve([[-60, 86], [-58, -20], [-36, -84], [36, -84], [58, -20], [60, 86]], 6), 2), box(0, 92, 148, 22, 10)], 8), '#5f8f7e', { round: 34, shadow: 8 }); for (const y of [-34, 34]) sew(s, curve([[-56, y], [0, y + 9], [56, y]], 6, false), C.honey, 9, 7, 2); felt(s, circle(0, 62, 15), '#7fb09c', { round: 8 }); } },
  fail: { w: 200, h: 120, draw: (s) => { felt(s, box(0, 24, 180, 54, 22), '#f4e3bd', { round: 16, shadow: 6 }); felt(s, box(26, 18, 128, 44, 18), C.indigo, { round: 14 }); sew(s, [[-30, 8], [82, 8]], C.cream, 6, 5, 1.4); felt(s, circle(-66, -2, 21), C.skin, { round: 12 }); felt(s, both(circle(-66, -3, 22), box(-72, -14, 50, 20)), '#3b2a35', { round: 6 }); thread(s, [[-72, 2], [-68, 5], [-64, 2]], C.ink, 1.5); thread(s, [[-58, 2], [-54, 5], [-50, 2]], C.ink, 1.5); } },
  cover: { w: 1024, h: 1024, k: 1, draw: (s) => {
    stamp(s, 'hill', 0, -40, 1.43); s.shadow(oval(190, 372, 250, 40), 0, 0, 20, 0.4, '#14203a'); stamp(s, 'bear-3-o', 190, 130, 2.3); s.shadow(oval(-316, 384, 90, 20), 0, 0, 12, 0.4, '#14203a');
    stamp(s, 'mallet', -420, 250, 1.9, -48); stamp(s, 'child-up', -316, 262, 2.1); stamp(s, 'rice-plum', -110, -40, 1.9, -20); for (const [x, y, a] of [[-130, 420, 60], [-40, 450, -40], [30, 440, 110]]) stamp(s, 'i-horn', x, y, 1.1, a);
  } },
};
for (const id of BEAST_IDS) for (let f = 0; f < 4; f++) for (const p of POSES) ART[`${id}-${f}-${p}`] = { w: BW, h: BH, k: 1.5, draw: (s) => beast(s, id, f, p) };
for (const p of STEPS) ART['child-' + p] = { w: 110, h: 130, draw: (s) => child(s, p) };
for (let i = 0; i < 3; i++) ART['monk-' + i] = { w: 240, h: 260, draw: (s) => monk(s, i) };
for (let i = 0; i < 6; i++) ART['field-' + i] = { w: FW, h: FH, k: 1, draw: (s) => field(s, i) };
for (const g in GROUND_ART) ART['g-' + g] = { w: 720, h: g === 'brook' ? 190 : g === 'mud' ? 340 : 760, k: 1, draw: GROUND_ART[g] };
Object.assign(ART, THING); for (const n in ICONS) ART['i-' + n] = icon(ICONS[n]); for (const c of CHARMS) ART['c-' + c] = icon(CHARM[c]); for (const r of RICES) ART['rice-' + r] = icon((s) => rice(s, 0, 2, 0.98, r));
const CUPS = ['#33498f', '#e2543f', '#4f9e72', '#f6a821', '#7d4a86', '#5fa9a0', '#f08a76', '#8a5a2c', '#6fb7dc', '#d8a3c4', '#22304f', '#9ab85a'];
CUPS.forEach((c, i) => { ART['cup-' + i] = icon((s) => { const w = i % 3 === 1 ? 26 : 20, h = i % 3 === 2 ? 30 : 22; F0(s, poly(curve([[-w, -h], [w, -h], [w * 0.74, 22], [-w * 0.74, 22]], 4), 2), c, 12); s.fill(oval(0, -h, w - 3, 4.4), '#fff6dc', 0.55); if (i % 4 === 0) sew(s, [[-w + 5, -2], [w - 5, -2]], C.cream, 5, 4, 1.6); else if (i % 4 === 1) for (const q of [-10, 0, 10]) s.fill(circle(q, 0, 3.4), C.cream); else if (i % 4 === 2) sew(s, ringOf(0, -2, 10, 8, 16), C.cream, 4, 4, 1.4); else for (const y of [-8, 4]) sew(s, [[-w + 6, y], [w - 6, y]], C.honey, 4, 4, 1.4); }); });

// ───────── Buttons and sheets, cut to size ─────────
const FACE: Record<string, [string, string, number]> = { main: [C.red, '#ffd9c8', 24], quiet: ['#3a5a8c', '#cfe0f2', 24], gold: ['#f6b53c', '#8a4a12', 24], round: ['#3a5a8c', '#cfe0f2', 30], card: ['#fdf3dc', '#c9a86a', 20], on: ['#ffd772', '#a4530f', 20], tag: [C.ink, '#8fa3cc', 18], sheet: ['#f9ecca', '#c0813f', 34], bar: ['#27406b', '#7f97c4', 26] };
export function plate(kind: string, w: number, h: number): Art {
  const [c, t, r] = FACE[kind] ?? FACE.card, flat = kind === 'card' || kind === 'tag' || kind === 'sheet' || kind === 'bar', big = w * h > 160000;
  return { w: w + 12, h: h + 16, k: big ? 1 : 2, draw: (s) => {
    const q = Math.min(r, h / 2 - 2), f = box(0, -2, w - 4, h - 6, q); if (!flat) felt(s, box(0, 4, w - 4, h - 6, q), mix(c, C.ink, 0.42), { round: 8, fuzz: 1.8 }); else s.shadow(f, 1, 5, 7, 0.32, '#14203a');
    felt(s, f, c, { round: flat ? 9 : 15, fuzz: 1.8, dark: flat ? 0.14 : 0.24 }); if (h > 44) sew(s, frame(w - 20, h - 22, Math.max(4, q - 8)).map(([x, y]) => [x, y - 2] as P2), t, big ? 12 : 8, big ? 9 : 6, big ? 1.8 : 1.4, kind === 'tag' ? 0.6 : 0.85);
  } };
}
