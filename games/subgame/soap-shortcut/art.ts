// Every picture of the game has a name and a function here. When a picture of the same name lies in assets/img, write its
// name into FILES: it is then shown instead of the painted one, and nothing else has to change.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { across, along, ball, blob, box, Brush, cloud, disc, down, flow, hash, line, mix, path, poly, type Ink, type RGBA } from './brush';
import { COLS, ROWS, type Film, type Dot } from './film';

/** Pictures that exist as files (assets/img/<name>.png). */
export const FILES: string[] = [];

export const PAL = { ink: '#2c3844', dim: '#6d7a83', paper: '#f7f5ee', desk: '#d6d7d2', slate: '#1f2d38', coral: '#e8694a', brass: '#dca548', plum: '#7d5a78', mint: '#7fb8a6' };
/** The board on the screen: one hole every CELL points, the frame a little larger. */
export const CELL = 35, BW = (COLS - 1) * CELL, BH = (ROWS - 1) * CELL, FRAME = { w: BW + 78, h: BH + 74 };
/** From the front glass to the back glass a thing is seen this much higher. */
export const DEEP = 11;

/** Six lights. `film` are the colours that run along a film, `sky` the window, `spot` the light on the floor. */
export interface Light { film: string[]; sky: [string, string]; spot: string }
export const LIGHTS: Light[] = [
  { film: ['#ffd7c2', '#ff9fb0', '#c9a7ff', '#8fd4ff', '#c8ffe4'], sky: ['#cfe3ee', '#fbe3cf'], spot: '#ffe9cf' },
  { film: ['#f4fbff', '#9be4ff', '#8fb4ff', '#f7a8dc', '#ffe9a0'], sky: ['#a9d3ee', '#e6f3f5'], spot: '#fffbe6' },
  { film: ['#ffe08a', '#ff9d5c', '#f0688a', '#b06ad0', '#ffd0a0'], sky: ['#e59a78', '#f8d59a'], spot: '#ffc98f' },
  { film: ['#dfeaf0', '#a9c8d8', '#8fa9d6', '#a5d6c8', '#eef6f2'], sky: ['#94a7b2', '#c3ced2'], spot: '#dfe9ec' },
  { film: ['#fff0c0', '#ffc96a', '#e88f5a', '#8fc7a4', '#ffe7a8'], sky: ['#3a3f56', '#6d5a58'], spot: '#ffd98f' },
  { film: ['#eaf2ff', '#a9c0ff', '#8a8cf0', '#7fd6e6', '#dfe6ff'], sky: ['#1f2b4a', '#46568a'], spot: '#c6d5ff' },
];
/** The colour of a film at a place `t` that runs on and on. */
export function shimmer(light: number, t: number): [number, number, number] { const c = RUNS[light], n = c.length / 3, i = ((Math.floor(t * n) % n) + n) % n; return [c[i * 3], c[i * 3 + 1], c[i * 3 + 2]]; }
const RUNS: Uint8Array[] = LIGHTS.map((l) => { const n = 256, out = new Uint8Array(n * 3), q = l.film.map((c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16))); for (let i = 0; i < n; i++) { const p = (i / n) * q.length, a = q[Math.floor(p)], b = q[(Math.floor(p) + 1) % q.length], u = p % 1; for (let j = 0; j < 3; j++) out[i * 3 + j] = a[j] + (b[j] - a[j]) * u; } return out; });

type Picture = { w: number; h: number; k?: number; draw: (b: Brush) => void };

// ───────── The table and the glass ─────────
function wood(b: Brush, a: string, c: string, seed: number, board: number): void {
  b.flood((x, y) => {
    const row = Math.floor(y / board), v = y / board - row, n = cloud(x / 260 + row * 9.1, y / 9 + row * 31, seed, 3), t = Math.max(0, Math.min(1, n * 1.25 - 0.1 + (hash(row, 3, seed) - 0.5) * 0.35)), edge = v < 0.02 || v > 0.985 ? 0.82 : 1;
    const p = parse(a), q = parse(c); return [(p[0] + (q[0] - p[0]) * t) * edge, (p[1] + (q[1] - p[1]) * t) * edge, (p[2] + (q[2] - p[2]) * t) * edge, 1];
  });
}
const seen = new Map<string, number[]>();
function parse(c: string): number[] { let v = seen.get(c); if (!v) seen.set(c, (v = [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)))); return v; }

function desk(b: Brush): void {
  wood(b, '#dedfda', '#cfd0cb', 4, 121);
  // Afternoon light falls over it from the upper right, broken by the bars of the window.
  for (const [x, w] of [[900, 170], [1100, 170], [1300, 170]]) b.shade(poly(x, -20, x + w, -20, x + w - 420, 990, x - 420, 990), '#fff6dd4c', 30);
  b.fill(box(0, 0, b.w, b.h), { at: [b.w / 2, b.h / 2], r: 1000, stops: [[0, '#2c384400'], [0.55, '#2c384400'], [1, '#2c384455']] });
}
function board(b: Brush): void {
  const m = 24, { w, h } = FRAME, x = m, y = m;
  b.shade(box(x, y, w, h, 20), '#1a242c99', 20, 0, 13);
  // The lower plate, then the slate cloth under it.
  b.fill(box(x, y + 6, w, h, 20), down(y, y + h + 6, '#7f9aa0', '#5c767e'));
  b.fill(box(x, y, w, h, 20), along(x, y, x + w, y + h, '#c4dbd9', '#8fb0b3', '#b4cfce'));
  const inner = box(x + 11, y + 11, w - 22, h - 22, 12);
  b.fill(inner, (px, py) => { const n = cloud(px / 90, py / 70, 8, 3), g = 1 - Math.hypot(px - b.w / 2, (py - b.h * 0.42) * 1.2) / 620, q = 0.72 + g * 0.5 + (n - 0.5) * 0.12; return [35 * q, 52 * q, 65 * q, 1]; });
  b.rim(inner, '#0d151cb0', 14, 0, 7);
  b.stroke(inner, 1.4, '#dff2ee66');
  // Holes: a dark well with a lit lower lip.
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const X = b.w / 2 + (c - (COLS - 1) / 2) * CELL, Y = b.h / 2 + (r - (ROWS - 1) / 2) * CELL;
    b.fill(disc(X, Y + 0.9, 3.5), '#6f8b9870'); b.fill(disc(X, Y, 3.1), '#0e171e');
  }
  // Light lies on the glass in two slanting bands.
  b.inside(inner, () => { b.fill(poly(x + 60, y, x + 170, y, x + 20, y + h, x - 90, y + h), across(x, x + 170, '#ffffff10', '#ffffff06')); b.fill(poly(x + w - 230, y, x + w - 190, y, x + w - 340, y + h, x + w - 380, y + h), '#ffffff0c'); });
  for (const [sx, sy] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) { const X = b.w / 2 + sx * (w / 2 - 17), Y = b.h / 2 + sy * (h / 2 - 17); b.shade(disc(X, Y, 8), '#0008', 4, 0, 2); b.fill(disc(X, Y, 8), ball(X - 3, Y - 3, 12, '#fff2cf', '#dca548', '#8a5f22')); b.stroke(line(X - 4, Y - 3, X + 4, Y + 3), 1.8, '#6e4a18aa'); }
}
/** A peg seen a little from below: the cap in front, the stem going back to the other glass. */
const peg = (light: string, main: string, dark: string, own: boolean) => (b: Brush): void => {
  const x = 22, y = 32, r = own ? 11 : 9.5;
  b.shade(disc(x + 2, y + 5, r), '#050a0eaa', 6);
  b.fill(path().move(x - r * 0.62, y).line(x - r * 0.62, y - DEEP, x + r * 0.62, y - DEEP, x + r * 0.62, y).close(), across(x - r, x + r, dark, main, dark));
  b.fill(disc(x, y - DEEP, r * 0.62, r * 0.5), dark);
  b.fill(disc(x, y, r), ball(x - r * 0.35, y - r * 0.45, r * 1.6, light, main, dark));
  b.rim(disc(x, y, r), '#ffffff70', 2, 1, 1.6);
  b.stroke(disc(x, y, r * 0.55), 1.1, mix(main, dark, 0.7) + '');
  b.fill(disc(x - r * 0.34, y - r * 0.42, r * 0.28, r * 0.18, -30), '#ffffffb0');
};
const bell = (lit: boolean) => (b: Brush): void => {
  const x = 27, y = 25;
  if (lit) b.shade(disc(x, y, 13), '#ffdf8ad0', 14);
  const body = path().move(x - 12, y + 8).curve(x - 9, y + 4, x - 9, y - 4, x - 7, y - 8).curve(x - 4, y - 14, x + 4, y - 14, x + 7, y - 8).curve(x + 9, y - 4, x + 9, y + 4, x + 12, y + 8).close();
  b.shade(body, '#05090dcc', 5, 1, 3);
  b.fill(disc(x, y + 11, 3.6), lit ? '#fff0b8' : '#a87a34');
  b.stroke(path().arc(x, y - 13.5, 3, 3.2, 180, 360), 2, lit ? '#ffeeb0' : '#a9813f');
  b.fill(body, across(x - 12, x + 12, lit ? '#f8cf72' : '#8d6930', lit ? '#fff6d0' : '#dcb469', lit ? '#eeb24a' : '#8a642b'));
  b.stroke(line(x - 11.5, y + 7.4, x + 11.5, y + 7.4), 2.6, lit ? '#fff2bd' : '#c79a4c');
  b.stroke(line(x - 8, y - 3, x + 8, y - 3), 1, lit ? '#c98f2c' : '#6e4d1c');
};
function basin(b: Brush): void {
  const x = b.w / 2, y = 62;
  b.shade(disc(x, y + 34, 62, 20), '#2c384480', 12);
  b.fill(path().move(x - 66, y).curve(x - 62, y + 36, x - 40, y + 48, x, y + 48).curve(x + 40, y + 48, x + 62, y + 36, x + 66, y).close(), across(x - 66, x + 66, '#f7f4ea', '#ffffff', '#cfd6d4', '#aab8ba'));
  b.stroke(path().move(x - 58, y + 26).curve(x - 34, y + 42, x + 34, y + 42, x + 58, y + 26), 3, '#4d7fa0');
  b.fill(disc(x, y, 68, 25), '#4d7fa0'); b.fill(disc(x, y - 1, 65, 23), '#fbfaf4');
  const water = disc(x, y + 1, 58, 19);
  b.fill(water, along(x - 58, y - 18, x + 58, y + 18, '#b9dfe0', '#8cc4d0', '#c9d8ee', '#f0d6e2')); b.rim(water, '#2f5a6e90', 6, 0, 5);
  for (let i = 0; i < 15; i++) { const a = hash(i, 1, 2) * 6.28, d = Math.sqrt(hash(i, 2, 2)), X = x + Math.cos(a) * d * 46, Y = y - 2 + Math.sin(a) * d * 12, r = 4 + hash(i, 3, 2) * 8; bubble(b, X, Y - r * 0.4, r); }
}
function bubble(b: Brush, x: number, y: number, r: number): void {
  b.fill(disc(x, y, r), { at: [x, y], r, stops: [[0, '#ffffff18'], [0.7, '#d9efff30'], [0.88, '#f3c9e690'], [1, '#bfe9ffd0']] });
  b.stroke(path().arc(x, y, r * 0.72, r * 0.72, 200, 265), Math.max(0.8, r * 0.13), '#ffffffe0');
}
/** The strip of cork the loose pegs stand in. */
function tray(b: Brush): void {
  const s = box(12, 10, b.w - 24, b.h - 28, 14);
  b.shade(s, '#2c384466', 9, 0, 5); b.fill(box(12, 14, b.w - 24, b.h - 28, 14), '#8c6a48'); b.fill(s, down(10, b.h - 18, '#d3ae82', '#bd9366'));
  for (let i = 0; i < 90; i++) b.fill(disc(20 + hash(i, 1, 9) * (b.w - 40), 16 + hash(i, 2, 9) * (b.h - 42), 0.8 + hash(i, 3, 9) * 1.4), hash(i, 4, 9) > 0.5 ? '#9a744ca0' : '#e8cba6b0');
  b.rim(s, '#fff1d8a0', 2, 0, 1.6);
}

// ───────── The room with the great window ─────────
export const PANE = { w: 64, h: 84 };
/** The middle of pane i on the screen, y upward: four windows in a row, two rows, three panes to a window. */
export function paneAt(i: number): { x: number; y: number } { const g = Math.floor(i / 3), c = i % 3; return { x: ((g % 4) - 1.5) * 226 + (c - 1) * 68, y: g < 4 ? 172 : 60 }; }
const room = (light: number) => (b: Brush): void => {
  const { sky, spot } = LIGHTS[light], cx = b.w / 2, cy = b.h / 2, night = light > 3, wall = night ? ['#4c4a58', '#3d3b48'] : ['#e9e4d8', '#d7cfc0'];
  b.flood(down(0, cy + 60, ...wall));
  b.grain(0.05, 7, 3);
  // The floor: long boards running away, and a light that lies on them.
  const y0 = cy + 48;
  b.fill(box(0, y0, b.w, b.h - y0), (x, y) => {
    const z = 90 / (y - y0 + 70), u = ((x - cx) * z) / 34, n = Math.floor(u), v = u - n, g = cloud(u * 2.4 + n * 5, 30 / z / 10 + n * 3, 12, 3), q = (v < 0.035 ? 0.78 : 1) * (0.9 + g * 0.22) * (night ? 0.52 : 1) * (0.86 + (y - y0) / 2600);
    return [172 * q, 139 * q, 108 * q, 1];
  });
  b.fill(box(0, y0 - 10, b.w, 14), night ? '#2f2c38' : '#f6f2e8'); b.shade(line(0, y0 + 6, b.w, y0 + 6), '#2a1d1470', 5, 0, 2, 4);
  for (let w = 0; w < 4; w++) {
    const x = cx + (w - 1.5) * 226;
    b.shade(poly(x - 104, y0 + 34, x + 104, y0 + 34, x + 104 + (x - cx) * 0.35 + 60, y0 + 235, x - 104 + (x - cx) * 0.35 + 20, y0 + 235), spot + (night ? '38' : '70'), 12);
  }
  // One frame round four windows of two rows; the sky stands behind the panes.
  const X = cx - 466, Y = cy - 232, W = 932, H = 248;
  b.shade(box(X, Y, W, H, 10), '#2c241c66', 12, 0, 6);
  b.fill(box(X, Y, W, H, 10), down(Y, Y + H, night ? '#77705f' : '#fbf8ef', night ? '#59543f' : '#e4dcc8'));
  for (let i = 0; i < 24; i++) { const p = paneAt(i), q = box(cx + p.x - PANE.w / 2 - 0.5, cy - p.y - PANE.h / 2 - 8, PANE.w + 1, PANE.h + 16, 4); b.fill(q, down(Y, Y + H, sky[0], sky[1])); b.rim(q, '#20283070', 6, 0, 4); }
  for (let w = 1; w < 4; w++) { const x = cx + (w - 2) * 226; b.fill(box(x - 5, Y - 4, 10, H + 8, 4), across(x - 5, x + 5, night ? '#8a8270' : '#ffffff', night ? '#4f4a3c' : '#cfc5ae')); }
  b.fill(box(X - 12, Y + H - 6, W + 24, 17, 5), down(Y + H - 6, Y + H + 11, night ? '#8a8270' : '#fffdf5', night ? '#514b3c' : '#cdc3ac'));
  if (light === 4) b.shade(disc(cx + 640, cy - 100, 90), '#ffc97a90', 90);
  b.fill(box(0, 0, b.w, b.h), { at: [cx, cy], r: 1050, stops: [[0, '#1c141000'], [0.5, '#1c141000'], [1, night ? '#0b0a14c0' : '#3a2c2060']] });
};
/** A pane nobody has worked at yet: clouded glass, or wooden slats while the group is closed. */
const pane = (kind: 'open' | 'shut') => (b: Brush): void => {
  const { w, h } = b, q = box(1, 1, w - 2, h - 2, 4);
  if (kind === 'open') { b.fill(q, along(0, 0, w, h, '#ffffffc8', '#eef3f2a0', '#ffffffd0')); b.fill(poly(8, h - 8, 34, 8, 46, 8, 20, h - 8), '#ffffff70'); b.rim(q, '#ffffffc0', 3, 1, 2); return; }
  b.fill(q, '#8f7a60');
  for (let i = 0; i < 8; i++) { const y = 4 + i * ((h - 8) / 8), s = box(4, y, w - 8, (h - 8) / 8 - 1.6, 2); b.shade(s, '#3a2a1a90', 2.4, 0, 2); b.fill(s, down(y, y + 11, '#cbb491', '#a88d69')); }
};

// ───────── People and a gecko ─────────
const SKIN = '#f2cfae', ROSE = '#e59a80';
const granny = (mood: 'calm' | 'glad') => (b: Brush): void => {
  const x = 84;
  // Cardigan and apron.
  const body = path().move(x - 74, 200).curve(x - 72, 150, x - 48, 130, x - 20, 126).line(x + 20, 126).curve(x + 48, 130, x + 72, 150, x + 74, 200).close();
  b.shade(body, '#1a202850', 8, 0, 4); b.fill(body, along(x - 60, 120, x + 70, 210, '#9a7296', '#6a4a66'));
  b.inside(body, () => { for (let i = -6; i < 12; i++) b.stroke(line(x - 80 + i * 14, 200, x - 60 + i * 14, 120), 1.4, '#5a3c5630'); b.fill(poly(x - 20, 124, x + 20, 124, x, 158), '#f7f1e2'); b.stroke(flow([x - 22, 124, x - 6, 158, x - 2, 204]), 5, '#835e7e'); b.stroke(flow([x + 22, 124, x + 6, 158, x + 2, 204]), 5, '#75526f'); });
  b.fill(disc(x + 9, 172, 3.4), PAL.brass);
  b.fill(box(x - 13, 108, 26, 24, 10), mix(SKIN, ROSE, 0.35));
  // Hair behind, bun with a peg stuck through it.
  b.shade(disc(x, 72, 48, 50), '#1a202840', 5, 0, 3);
  b.fill(disc(x + 4, 20, 22, 19), ball(x - 4, 12, 34, '#ffffff', '#d5d9de', '#a4acb6')); b.stroke(line(x - 24, 24, x + 34, 8), 4.4, across(x - 24, x + 34, '#f0855f', PAL.coral, '#b9482f')); b.fill(disc(x - 25, 24.5, 5), PAL.coral);
  b.fill(disc(x, 70, 49, 50), ball(x - 16, 40, 90, '#fbfcfd', '#dde1e6', '#a9b1bb'));
  const face = path().move(x - 38, 66).curve(x - 40, 100, x - 22, 120, x, 120).curve(x + 22, 120, x + 40, 100, x + 38, 66).curve(x + 30, 44, x + 12, 42, x - 4, 48).curve(x - 18, 42, x - 32, 48, x - 38, 66).close();
  b.fill(face, ball(x - 8, 74, 60, '#fbe0c6', SKIN, '#dfae8a'));
  for (const s of [-1, 1]) {
    b.shade(disc(x + s * 23, 95, 9, 6), '#ee8f7a88', 6);
    b.fill(disc(x + s * 17, 78, 13, 12), '#ffffff66'); b.stroke(disc(x + s * 17, 78, 13, 12), 2.2, '#6d5a4a');
    if (mood === 'calm') { b.fill(disc(x + s * 16, 79, 3.4, 4.2), PAL.ink); b.fill(disc(x + s * 16 - 1.2, 77.4, 1.2), '#ffffff'); } else b.stroke(path().arc(x + s * 17, 82, 6.4, 6, 200, 340), 2.6, PAL.ink);
    b.stroke(path().arc(x + s * 17, 67, 11, 6, 215, 325), 2.4, '#b9bfc7'); b.stroke(path().arc(x + s * 32, 82, 5, 5, s > 0 ? -40 : 140, s > 0 ? 40 : 220), 1, '#c48f6e');
  }
  b.stroke(line(x - 4, 77, x + 4, 77), 2.2, '#6d5a4a');
  b.stroke(flow([x - 1, 84, x + 4, 92, x - 2, 94]), 2, '#cf9874');
  if (mood === 'calm') b.stroke(path().arc(x, 98, 11, 7, 25, 155), 2.6, '#a8553f'); else { b.fill(path().arc(x, 101, 11, 9, 0, 180).close(), '#8f3b34'); b.fill(path().arc(x, 101, 9, 3, 0, 180).close(), '#fffaf0'); }
};
const kid = (mood: 'calm' | 'glad') => (b: Brush): void => {
  const x = 76;
  const body = path().move(x - 56, 176).curve(x - 54, 140, x - 36, 126, x - 14, 122).line(x + 14, 122).curve(x + 36, 126, x + 54, 140, x + 56, 176).close();
  b.shade(body, '#1a202850', 8, 0, 4); b.fill(body, along(x - 50, 120, x + 50, 180, '#f3c662', '#dd9b36'));
  b.inside(body, () => { for (const y of [140, 156, 172]) b.stroke(line(x - 60, y, x + 60, y), 5, '#fff3d0c0'); }); b.fill(box(x - 10, 104, 20, 22, 8), mix(SKIN, ROSE, 0.3));
  if (mood === 'glad') { b.stroke(flow([x + 40, 158, x + 60, 126, x + 54, 90]), 14, '#e8ae48'); b.fill(disc(x + 53, 82, 9), SKIN); bubble(b, x + 52, 52, 17); }
  b.fill(disc(x - 41, 74, 8, 10), SKIN); b.fill(disc(x + 41, 74, 8, 10), mix(SKIN, ROSE, 0.2));
  b.fill(disc(x, 66, 43, 42), ball(x - 14, 40, 80, '#5b4438', '#3f2e28', '#2a1f1c'));
  const face = blob(x - 36, 66, x - 30, 96, x, 112, x + 30, 96, x + 36, 66, x + 24, 50, x + 6, 56, x - 12, 48, x - 28, 52);
  b.fill(face, ball(x - 8, 72, 54, '#ffe3ca', SKIN, '#e2b08c'));
  b.stroke(flow([x + 2, 26, x + 6, 12, x + 16, 10]), 5, '#3f2e28');
  for (const s of [-1, 1]) {
    b.shade(disc(x + s * 24, 88, 8, 6), '#f0806c90', 5);
    b.fill(disc(x + s * 14.5, 77, mood === 'glad' ? 6 : 5, mood === 'glad' ? 7.4 : 6), PAL.ink); b.fill(disc(x + s * 14.5 - 1.8, 74, 2), '#ffffff'); b.fill(disc(x + s * 14.5 + 1.6, 80, 1), '#ffffffa0');
    b.stroke(path().arc(x + s * 15, 65, 7, 4, 210, 330), 2.6, '#4a362d');
  }
  b.stroke(path().arc(x, 85, 3, 2, 30, 150), 1.8, '#cf9070');
  if (mood === 'calm') b.stroke(path().arc(x, 92, 7, 5, 20, 160), 2.4, '#a8553f'); else { const m = path().arc(x, 92, 10, 11, 0, 180).close(); b.fill(m, '#8f3b34'); b.inside(m, () => b.fill(disc(x, 103, 7, 5), '#ef8d80')); }
};
/** It sits behind the glass, so we see its pale belly and its toes. */
const gecko = (asleep: boolean) => (b: Brush): void => {
  const c = '#e9dfae', d = '#b9b27a', leg = (pts: number[], tx: number, ty: number): void => { b.stroke(flow(pts), 7, c); for (const a of [-60, -30, 0, 30, 60]) { const r = ((a + (tx > 48 ? 0 : 180)) * Math.PI) / 180; b.stroke(line(tx, ty, tx + Math.cos(r) * 7, ty + Math.sin(r) * 7), 2.2, c); b.fill(disc(tx + Math.cos(r) * 7.6, ty + Math.sin(r) * 7.6, 2.2), '#f5eec9'); } };
  b.shade(flow([48, 30, 50, 60, 46, 86, 60, 104]), '#0a121888', 8, 2, 4, 16);
  b.stroke(flow([48, 78, 44, 96, 56, 110, asleep ? 74 : 70, asleep ? 104 : 116]), (t) => 13 * (1 - t) + 2, c);
  leg([44, 44, 30, 44, 22, 34], 22, 34); leg([54, 46, 66, 50, 76, 42], 76, 42); leg([44, 74, 32, 76, 24, 88], 24, 88); leg([54, 74, 66, 72, 76, 82], 76, 82);
  b.fill(blob(48, 32, 57, 42, 58, 62, 54, 82, 48, 88, 42, 82, 38, 62, 39, 42), down(30, 90, '#f3ebc0', c, d));
  b.fill(blob(48, 6, 60, 16, 60, 28, 48, 36, 36, 28, 36, 16), ball(46, 18, 24, '#f8f1cc', c, d));
  for (const s of [-1, 1]) if (asleep) b.stroke(path().arc(48 + s * 7.5, 20, 3.6, 3, 10, 170), 1.8, '#5a5636'); else { b.fill(disc(48 + s * 8, 19, 4.6), '#fffbe2'); b.fill(disc(48 + s * 8, 18, 2.6, 3), PAL.ink); b.fill(disc(48 + s * 8 - 1, 16.8, 0.9), '#ffffff'); }
  b.stroke(path().arc(48, 27, 5, 3, 20, 160), 1.4, '#8f8a58');
};
/** A straw for blowing, a hand's shade under a carried peg, a sheet of light. */
function straw(b: Brush): void { const p = line(14, 50, 40, 22, 50, 20); b.shade(p, '#0006', 4, 1, 3, 8); b.stroke(p, 8, '#fdfaf0'); for (let i = 0; i < 6; i++) b.stroke(line(14 + i * 5, 52 - i * 5.4 - 6, 19 + i * 5, 52 - i * 5.4), 2.6, PAL.coral); b.stroke(p, 1, '#ffffff80'); bubble(b, 20, 20, 11); }
function glow(b: Brush): void { b.fill(disc(b.w / 2, b.h / 2, b.w / 2), ball(b.w / 2, b.h / 2, b.w / 2, '#ffffffd0', '#ffffff50', '#ffffff00')); }
/** What the keys point at. */
function cursor(b: Brush): void { const x = b.w / 2; for (let i = 0; i < 4; i++) b.stroke(path().arc(x, x, 15, 15, i * 90 + 18, i * 90 + 72), 3, '#ffe2a8'); }
function ripple(b: Brush): void { b.stroke(disc(b.w / 2, b.h / 2, b.w / 2 - 4, b.h / 2 - 4), 3, '#ffffff'); }
/** Where the gecko lies there is a peg to be placed: a soft square of light, four holes wide. */
function patch(b: Brush): void { b.shade(box(24, 24, b.w - 48, b.h - 48, 18), '#f3ebb670', 14); b.stroke(box(18, 18, b.w - 36, b.h - 36, 22), 1.6, '#f3ebb6a0'); }

export const ART: Record<string, Picture> = {
  desk: { w: 1720, h: 968, k: 0.75, draw: desk },
  board: { w: FRAME.w + 48, h: FRAME.h + 60, draw: board },
  'peg-nailed': { w: 44, h: 48, k: 3, draw: peg('#e6edf0', '#93a3ac', '#4c5b66', false) },
  'peg-own': { w: 44, h: 48, k: 3, draw: peg('#ffc1a2', '#ee7450', '#a63c26', true) },
  bell: { w: 54, h: 52, k: 3, draw: bell(false) }, 'bell-lit': { w: 54, h: 52, k: 3, draw: bell(true) },
  basin: { w: 160, h: 130, draw: basin }, tray: { w: 150, h: 84, draw: tray },
  'pane-open': { ...PANE, draw: pane('open') }, 'pane-shut': { ...PANE, draw: pane('shut') },
  ...Object.fromEntries(LIGHTS.map((_, i) => [`room${i}`, { w: 1720, h: 968, k: 0.75, draw: room(i) }])),
  'granny-calm': { w: 168, h: 200, draw: granny('calm') }, 'granny-glad': { w: 168, h: 200, draw: granny('glad') },
  'kid-calm': { w: 152, h: 176, draw: kid('calm') }, 'kid-glad': { w: 152, h: 176, draw: kid('glad') },
  gecko: { w: 96, h: 124, draw: gecko(false) }, 'gecko-asleep': { w: 96, h: 124, draw: gecko(true) },
  straw: { w: 64, h: 64, draw: straw }, glow: { w: 64, h: 64, draw: glow }, cursor: { w: 40, h: 40, k: 3, draw: cursor }, ripple: { w: 200, h: 70, draw: ripple }, patch: { w: CELL * 4 + 30, h: CELL * 4 + 30, draw: patch },
};
const ready = new Set<string>();
/** Paints the named pictures that are not there yet. */
export function prepare(ctx: Ctx, names: string[]): void { for (const n of names) if (!ready.has(n) && !FILES.includes(n)) { const p = ART[n], b = new Brush(p.w, p.h, p.k ?? 2); p.draw(b); paint(ctx).write(n, b.done(), { width: p.w, height: p.h }); ready.add(n); } }

/** A finished film as it hangs in the window, standing upright, with the light coming through. */
export function small(ctx: Ctx, name: string, film: Film, light: number): void {
  if (ready.has(name)) return;
  const b = new Brush(PANE.w, PANE.h, 2), at = (d: Dot): [number, number] => [8 + (d.y / (ROWS - 1)) * (PANE.w - 16), 9 + (d.x / (COLS - 1)) * (PANE.h - 18)];
  const ink: Ink = (x, y): RGBA => { const c = shimmer(light, x / 60 + y / 90); return [c[0], c[1], c[2], 0.9]; };
  b.fill(box(1, 1, PANE.w - 2, PANE.h - 2, 4), (x, y): RGBA => { const c = shimmer(light, x / 170 + y / 130 + cloud(x / 20, y / 20, 3, 2) * 0.4); return [c[0], c[1], c[2], light > 3 ? 0.35 : 0.5]; });
  for (const s of film.strips) { const l = line(...at(s.a), ...at(s.b)); b.shade(l, light > 3 ? '#0008' : '#2c384499', 2, 0.6, 1, 3); b.stroke(l, 3.4, '#2c3844c0'); b.stroke(l, 2.1, ink); }
  for (const p of film.pegs) { const [x, y] = at(p); b.fill(disc(x, y, 3.2), p.own ? PAL.coral : '#5d6d78'); }
  b.rim(box(1, 1, PANE.w - 2, PANE.h - 2, 4), '#ffffffb0', 2.4, 1, 1.5);
  paint(ctx).write(name, b.done(), { width: PANE.w, height: PANE.h }); ready.add(name);
}
