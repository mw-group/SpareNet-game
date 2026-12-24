// Every picture of the game has a name and a function here. When a picture of the same name lies in assets/img, write its
// name into FILES: it is then shown instead of the painted one, and nothing else has to change.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { across, along, ball, blob, box, Brush, cloud, disc, down, flow, hash, line, mix, path, poly, rgba, type RGBA } from './brush';

/** Pictures that exist as files (assets/img/<name>.png). */
export const FILES: string[] = [];
export const PAL = { night: '#0e1d3a', deep: '#17325c', sea: '#234d80', foam: '#a9cbe6', cream: '#fff2d2', amber: '#ffbf49', coral: '#ef6a4c', moss: '#7d9f8c', wood: '#b87545', ink: '#1b2a47' };
type Draw = (b: Brush) => void;
interface Picture { w: number; h: number; k?: number; draw: Draw }
const TAU = Math.PI * 2;

/** The same thing in the dark: only its form, a little lighter where the light things are. */
const dark = (draw: Draw, lamp?: [number, number]): Draw => (b) => {
  draw(b); const p = b.px, lo = rgba('#13294f'), hi = rgba('#7fa6d6'), own = new Float32Array(b.pw * b.ph); for (let i = 0; i < own.length; i++) own[i] = p[i * 4 + 3];
  for (let i = 0; i < p.length; i += 4) { const a = p[i + 3]; if (a <= 0) continue; const l = (p[i] * 0.3 + p[i + 1] * 0.55 + p[i + 2] * 0.15) / 255 / a, t = l * l * 0.62 + 0.08; for (let q = 0; q < 3; q++) p[i + q] = (lo[q] + (hi[q] - lo[q]) * t) * a; }
  // Moonlight along the upper edges, so that the form stands out from the water.
  const up = Math.round(1.6 * b.k); for (let y = b.ph - 1; y >= 0; y--) for (let x = 0; x < b.pw; x++) { const i = y * b.pw + x, v = own[i] * (1 - (y >= up ? own[i - up * b.pw] : 0)) * 0.75; if (v > 0.02) { p[i * 4] += (169 * own[i] - p[i * 4]) * v; p[i * 4 + 1] += (203 * own[i] - p[i * 4 + 1]) * v; p[i * 4 + 2] += (236 * own[i] - p[i * 4 + 2]) * v; } }
  if (lamp) { b.fill(disc(lamp[0], lamp[1], 26), ball(lamp[0], lamp[1], 26, '#ffe09ad0', '#ffb84a60', '#ffb84a00')); b.fill(disc(lamp[0], lamp[1], 5.5), '#fff2c4'); }
};
const water = (b: Brush, x: number, y: number, w: number): void => { b.fill(disc(x, y, w, w * 0.2), '#06122a66'); b.stroke(path().arc(x, y, w * 1.02, w * 0.2, 12, 168), 2.2, '#d9ecf8a0'); };

// ───────── Boats ─────────
function hull(b: Brush, x: number, y: number, w: number, h: number, c: string, band: string): void {
  const p = path().move(x - w, y - h * 0.45).bend(x, y + h * 0.1, x + w, y - h * 0.45).bend(x + w * 0.84, y + h * 0.75, x + w * 0.45, y + h * 0.8).line(x - w * 0.45, y + h * 0.8).bend(x - w * 0.84, y + h * 0.75, x - w, y - h * 0.45).close();
  b.fill(p, down(y - h * 0.5, y + h, mix(c, '#ffffff', 0.22), c, mix(c, '#20101a', 0.4)));
  b.inside(p, () => { b.stroke(path().move(x - w, y - h * 0.4).bend(x, y + h * 0.16, x + w, y - h * 0.4), h * 0.34, band); b.stroke(path().move(x - w, y + h * 0.05).bend(x, y + h * 0.62, x + w, y + h * 0.05), 1.4, '#00000030'); });
  b.rim(p, '#ffffff90', 3, 1, 3); b.stroke(p, 1.8, '#2a1c2480');
}
function face(b: Brush, x: number, y: number, r: number, skin = '#ffd9b5', glad = true): void {
  b.fill(disc(x, y, r, r * 0.95), ball(x - r * 0.3, y - r * 0.4, r * 1.8, '#ffe9cf', skin, '#d9a27c'));
  for (const s of [-1, 1]) { b.fill(disc(x + s * r * 0.38, y + r * 0.05, r * 0.11, r * 0.16), PAL.ink); b.fill(disc(x + s * r * 0.62, y + r * 0.36, r * 0.2, r * 0.13), '#f0806070'); }
  b.stroke(path().arc(x, y + r * 0.28, r * 0.26, glad ? r * 0.24 : r * 0.1, 15, 165), 1.6, '#8a4a3a');
}
const COATS: [string, string, string][] = [['#f2b63c', '#d8892a', '#e85f45'], ['#7cc0a8', '#3f8a78', '#f6e3b8'], ['#ee7f6a', '#b94a45', '#31518a']];
const rower = (who: number, back: boolean): Draw => (b) => {
  const [c, d, hat] = COATS[who], x = 48;
  water(b, x, 74, 38);
  for (const s of [-1, 1]) { const ex = x + s * (back ? 44 : 36), ey = back ? 70 : 80; b.stroke(line(x + s * 12, 52, ex, ey), 3, '#8a5733'); b.fill(disc(ex, ey, 7, 3.6, s * (back ? 24 : 50)), '#e6b780'); }
  b.fill(blob(x, 30, x + 14, 40, x + 17, 62, x, 68, x - 17, 62, x - 14, 40), down(30, 66, c, c, d));
  b.stroke(line(x, 40, x, 60), 1.6, '#ffffff70');
  for (const s of [-1, 1]) b.stroke(flow([x + s * 11, 42, x + s * 17, 50, x + s * 13, 55]), 6.5, d);
  face(b, x, 25, 13);
  if (who === 1) { b.fill(path().arc(x, 21, 14, 13, 180, 360).close(), down(6, 22, hat, mix(hat, '#8a6a40', 0.4))); b.fill(disc(x, 21, 20, 4), '#e8cf98'); b.stroke(line(x - 13, 18, x + 13, 18), 3, PAL.coral); }
  else { b.fill(path().arc(x, 20, 14, 14, 180, 360).close(), down(6, 20, mix(hat, '#ffffff', 0.25), hat)); b.stroke(line(x - 13.5, 20, x + 13.5, 20), 5, mix(hat, '#ffffff', 0.45)); b.fill(disc(x, 6, 4), '#fff4dc'); }
  hull(b, x, 66, 33, 20, PAL.wood, '#f7e3bd');
  b.stroke(line(x + 27, 58, x + 31, 41), 2, '#5a4030'); b.fill(box(x + 27, 38, 8, 10, 2), '#ffe08a'); b.stroke(box(x + 27, 38, 8, 10, 2), 1.4, '#5a4030');
};
const dinghy = (who: number): Draw => (b) => {
  const c = ['#f2b63c', '#ee7f6a', '#7cc0a8'][who], x = 36; water(b, x, 58, 26);
  b.fill(blob(x, 24, x + 10, 32, x + 12, 50, x, 54, x - 12, 50, x - 10, 32), down(26, 52, c, mix(c, '#5a2a20', 0.3)));
  face(b, x, 20, 10.5); b.fill(path().arc(x, 17, 11, 11, 180, 360).close(), mix(c, '#ffffff', 0.35)); b.fill(poly(x - 2, 7, x + 9, 1, x + 6, 11), c);
  for (const s of [-1, 1]) { b.stroke(line(x + s * 8, 42, x + s * 27, 56), 2.4, '#8a5733'); b.fill(disc(x + s * 27, 57, 5, 2.6, s * 30), '#e6b780'); }
  hull(b, x, 50, 23, 16, '#d8e6ec', c);
};
const ferry: Draw = (b) => {
  water(b, 74, 88, 62); b.fill(box(56, 6, 15, 26, 3), across(56, 71, '#f58a66', PAL.coral, '#a63c2a')); b.fill(box(55, 10, 17, 6, 1), '#fff2d2');
  b.fill(box(24, 28, 98, 20, 6), down(28, 48, '#ffffff', '#dfe6e6')); b.fill(box(16, 46, 116, 26, 6), down(46, 72, '#fff6e2', '#d9cdb4'));
  for (let i = 0; i < 5; i++) { b.fill(box(23 + i * 21.5, 51, 15, 13, 3), down(51, 64, '#fff0b8', '#ffb640')); b.stroke(box(23 + i * 21.5, 51, 15, 13, 3), 1.6, '#8a5a34'); }
  for (let i = 0; i < 4; i++) b.fill(box(33 + i * 21, 33, 13, 8, 2), '#8ec3d6'); b.stroke(line(16, 46, 132, 46), 3, PAL.coral);
  hull(b, 74, 76, 62, 24, '#2f6d8c', '#fff2d2');
};
const ship: Draw = (b) => {
  water(b, 105, 142, 90);
  for (const x of [70, 108]) { b.fill(poly(x, 16, x + 24, 16, x + 27, 66, x - 3, 66), across(x - 2, x + 26, '#ffc765', '#ee8f3c', '#a8522a')); b.fill(box(x - 1, 14, 26, 9, 2), PAL.ink); b.fill(box(x - 1.6, 34, 27, 7, 0), '#fff2d2'); }
  b.fill(box(48, 58, 118, 26, 8), down(58, 84, '#ffffff', '#d5dde0')); b.fill(box(30, 80, 152, 28, 8), down(80, 108, '#fff8e8', '#dccfb4'));
  for (let i = 0; i < 7; i++) { b.fill(disc(46 + i * 20, 94, 6.4), ball(45 + i * 20, 92, 8, '#fff6c8', '#ffb640')); b.stroke(disc(46 + i * 20, 94, 6.4), 1.8, '#8a5a34'); }
  for (let i = 0; i < 6; i++) b.fill(box(57 + i * 17.5, 64, 11, 9, 2), '#7eb5cc');
  hull(b, 105, 118, 92, 38, '#c94f3e', '#fff2d2'); b.stroke(path().arc(105, 60, 88, 52, 200, 340), 1.2, '#fff2d2a0'); for (let i = 0; i < 9; i++) { const a = ((200 + i * 17.5) / 180) * Math.PI; b.fill(disc(105 + Math.cos(a) * 88, 60 + Math.sin(a) * 52, 2.4), '#ffd98a'); }
};

// ───────── Those who sleep ─────────
/** `eye` 0 shut, 1 a slit, 2 half, 3 wide open; also yawning, cross, and belly up in the morning. */
type Mood = 0 | 1 | 2 | 3 | 'yawn' | 'cross' | 'calm';
const HUES: Record<string, [string, string, string]> = { stone: ['#a9c3a8', '#6f917f', '#3f5f5c'], twin: ['#d3b8a6', '#a37f78', '#614853'], shy: ['#a9bfe0', '#7488bd', '#434f86'] };
const rock = (kind: keyof typeof HUES, mood: Mood): Draw => (b) => {
  const [l, m, d] = HUES[kind], x = 62, y = 58;
  water(b, x, 92, 48);
  const p = kind === 'twin' ? blob(x, 14, x + 30, 24, x + 40, 56, x + 44, 88, x, 95, x - 44, 88, x - 40, 56, x - 30, 24) : kind === 'shy' ? blob(x, 18, x + 24, 24, x + 34, 50, x + 38, 86, x, 94, x - 38, 86, x - 34, 50, x - 24, 24) : blob(x - 4, 20, x + 30, 26, x + 46, 58, x + 48, 88, x, 95, x - 48, 88, x - 44, 54, x - 30, 30);
  b.fill(p, ball(x - 14, 28, 86, mix(l, '#ffffff', 0.25), l, m, d));
  b.inside(p, () => {
    for (let i = 0; i < 9; i++) { const u = hash(i, 3, kind.length), v = hash(i, 7, kind.length); b.fill(disc(x - 40 + u * 80, 26 + v * 58, 3 + u * 5, 2.4 + v * 3), i % 2 ? '#ffffff22' : '#0d1c3a1c'); }
    b.fill(blob(x - 50, 80, x - 20, 76, x, 82, x + 24, 76, x + 50, 82, x + 50, 100, x - 50, 100), '#1c3b5a50');
    if (kind === 'stone') b.fill(blob(x - 40, 30, x - 20, 14, x + 6, 16, x + 24, 24, x + 8, 30, x - 6, 26, x - 20, 36, x - 34, 44), down(14, 42, '#a6cf7c', '#5d9360'));
  });
  b.rim(p, '#ffffff80', 4, 3, 4); b.stroke(p, 2, mix(d, '#0d1c3a', 0.4));
  if (kind === 'twin') { b.stroke(flow([x - 4, 16, x - 10, 6, x - 2, 2]), 4, m); b.fill(disc(x, 3, 4.4), '#ef8a6a'); }
  if (kind === 'shy') { for (const s of [-1, 1]) b.stroke(flow([x + s * 18, 24, x + s * 26, 10, x + s * 22, 4]), (t) => 6 - t * 3, m); }
  if (kind === 'stone') { b.fill(blob(x + 24, 20, x + 34, 16, x + 38, 26, x + 28, 30), '#f4d7b0'); b.stroke(path().arc(x + 31, 23, 3, 3, 0, 300), 1.4, '#a5765a'); }
  const eye = typeof mood === 'number' ? mood : mood === 'cross' ? 3 : 0, gap = 16;
  for (const s of [-1, 1]) {
    const ex = x + s * gap, r = 10.5;
    if (!eye) { b.stroke(path().arc(ex, y - 4, 8.5, 6.5, 10, 170), 3, d); for (const q of [-5, 0, 5]) b.stroke(line(ex + q, y + 2, ex + q * 1.4, y + 6), 1.6, d); continue; }
    b.fill(disc(ex, y, r), '#fff9e8'); b.fill(disc(ex + (eye === 3 ? 0 : 1), y + 1, eye === 3 ? 4.6 : 5.4), PAL.ink); b.fill(disc(ex - 2, y - 1.5, 1.8), '#ffffff');
    const lid = eye === 1 ? 14 : eye === 2 ? 9 : mood === 'cross' ? 6 : 0;
    if (lid) b.inside(disc(ex, y, r + 0.8), () => { b.at(ex, y, 1, mood === 'cross' ? s * 20 : 0, () => { b.fill(box(-14, -14, 28, lid + 3), m); b.stroke(line(-14, lid - 11, 14, lid - 11), 2.4, d); }); });
    b.stroke(disc(ex, y, r), 1.8, d);
  }
  if (mood === 'yawn') { b.fill(disc(x, y + 20, 10, 12), '#5a2a3a'); b.fill(disc(x, y + 27, 7, 5), '#ee8a80'); b.fill(box(x - 4, y + 8, 8, 4, 1), '#fff9e8'); }
  else if (mood === 'cross') b.stroke(flow([x - 9, y + 21, x - 4, y + 17, x + 1, y + 21, x + 7, y + 17]), 3, d);
  else if (mood === 'calm') b.stroke(path().arc(x, y + 13, 9, 7, 15, 165), 3, d);
  else if (kind === 'shy') b.stroke(line(x - 3, y + 17, x + 3, y + 17), 3, d); else b.stroke(path().arc(x + 1, y + 17, 5, 3.4, 0, 180), 2.6, d);
  for (const s of [-1, 1]) b.fill(disc(x + s * 29, y + 13, 6.5, 4), kind === 'shy' ? '#f28f9c90' : '#ef9a8060');
};
/** Morning: it has turned over and floats on its back. */
const belly = (kind: keyof typeof HUES): Draw => (b) => {
  const [l, m, d] = HUES[kind], x = 62; water(b, x, 92, 50);
  const p = blob(x - 46, 70, x - 30, 46, x, 40, x + 30, 46, x + 46, 70, x + 34, 90, x, 95, x - 34, 90); b.fill(p, ball(x - 12, 48, 70, l, m, d)); b.fill(blob(x - 28, 68, x, 48, x + 28, 68, x + 20, 84, x, 88, x - 20, 84), ball(x - 6, 58, 40, '#fff6e0', '#f2dcb8', '#d3b48c'));
  for (const s of [-1, 1]) { b.stroke(flow([x + s * 34, 58, x + s * 46, 44, x + s * 42, 36]), 9, m); b.stroke(path().arc(x + s * 12, 62, 6, 5, 190, 350), 2.6, d); b.fill(disc(x + s * 22, 70, 5, 3.4), '#ef8a7090'); }
  b.stroke(path().arc(x, 68, 7, 7, 15, 165), 2.6, d); b.stroke(disc(x, 82, 1.4), 2, '#c08a66'); b.rim(p, '#ffffff90', 3, 2, 3); b.stroke(p, 2, mix(d, '#0d1c3a', 0.3));
};

// ───────── Tower, sea, light ─────────
/** The lamp is 78 points below the picture's upper edge, in the middle. */
export const TOWER = { w: 260, h: 330, lamp: 78 };
const tower: Draw = (b) => {
  const x = 130, y = 78;
  // The island, the pier and the keeper's house.
  b.fill(disc(x, 272, 122, 40), '#06122a60'); b.stroke(path().arc(x, 268, 118, 40, 0, 360), 3, '#cfe5f470');
  const isle = blob(x - 104, 268, x - 84, 240, x - 40, 228, x, 224, x + 46, 228, x + 88, 242, x + 106, 268, x + 70, 292, x, 300, x - 72, 292); b.fill(isle, ball(x - 30, 232, 130, '#b9cf95', '#7fa777', '#55786c', '#34545c')); b.rim(isle, '#ffffff60', 4, 1, 3);
  b.inside(isle, () => { for (let i = 0; i < 26; i++) { const u = hash(i, 1, 4) * 200 - 100, v = hash(i, 2, 4) * 66; b.stroke(line(x + u, 232 + v, x + u + 2, 226 + v), 1.6, i % 2 ? '#dcebb060' : '#24464e50'); } b.fill(blob(x - 14, 252, x + 12, 252, x + 18, 276, x + 26, 302, x - 26, 302, x - 16, 276), '#ecd9aa'); });
  b.fill(box(x - 13, 286, 26, 40, 3), across(x - 13, x + 13, '#d39a62', '#a56a3e')); for (let i = 0; i < 6; i++) b.stroke(line(x - 13, 291 + i * 6.4, x + 13, 291 + i * 6.4), 1.2, '#5a381f80');
  b.shade(poly(x + 34, 222, x + 84, 222, x + 84, 262, x + 34, 262), '#1e3a4080', 6, 3, 5); b.fill(box(x + 36, 228, 46, 34, 3), down(228, 262, '#fff6e2', '#dcc9a6')); b.fill(poly(x + 30, 232, x + 59, 208, x + 88, 232), down(208, 232, '#f58a66', '#c84a35')); b.fill(box(x + 44, 238, 12, 12, 2), '#ffcf6a'); b.fill(box(x + 63, 240, 11, 22, 2), '#3f6b8c');
  // The tower itself.
  const t = poly(x - 24, y + 22, x + 24, y + 22, x + 36, 256, x - 36, 256); b.shade(t, '#12303a90', 10, 6, 4); b.fill(t, across(x - 34, x + 36, '#fffaf0', '#fff2dc', '#e0cfb2', '#a99a8c'));
  b.inside(t, () => { for (const [a, h] of [[118, 26], [178, 30]]) b.fill(box(x - 40, a, 80, h), across(x - 34, x + 36, '#ff8f70', PAL.coral, '#a83f33')); b.fill(box(x - 7, 236, 14, 22, 6), '#4a5f80'); b.fill(box(x - 5, 156, 9, 13, 4), '#ffd37a'); b.fill(box(x - 6, 214, 9, 12, 4), '#ffd37a'); }); b.rim(t, '#ffffffa0', 3, 3, 0);
  b.fill(box(x - 32, y + 16, 64, 9, 4), across(x - 32, x + 32, '#7d92ac', '#3f5676', '#23364f')); for (let i = 0; i < 8; i++) b.stroke(line(x - 29 + i * 8.3, y + 4, x - 29 + i * 8.3, y + 17), 1.8, '#3f5676'); b.stroke(line(x - 30, y + 4, x + 30, y + 4), 2.6, '#4d6789');
  b.fill(box(x - 19, y - 18, 38, 36, 5), ball(x, y, 26, '#fffdf0', '#ffe9a8', '#ffb84a')); for (const q of [-19, -7, 7, 19]) b.stroke(line(x + q, y - 18, x + q, y + 17), 2, '#3f5676'); b.fill(path().move(x - 26, y - 17).bend(x - 20, y - 42, x, y - 44).bend(x + 20, y - 42, x + 26, y - 17).close(), down(y - 44, y - 17, '#ff9a78', PAL.coral, '#a83f33')); b.fill(disc(x, y - 47, 5), '#ffd98a');
};
export const FAR = 720;
const beam = (half: number, c: string, power: number): Draw => (b) => { const y = b.h / 2, t = Math.tan((half * Math.PI) / 180);
  b.fill(poly(0, y, b.w, y - b.w * t, b.w, y + b.w * t), (px, py): RGBA => { const q = rgba(c), e = Math.abs(py - y) / Math.max(1, px * t), a = power * (1 - (px / b.w) * 0.35) * (0.72 + 0.28 * e * e) * Math.min(1, px / 30 + 0.4); return [q[0], q[1], q[2], a]; });
  // A clear edge: the player lives by it.
  for (const s of [-1, 1]) b.stroke(line(20, y + s * 20 * t, b.w, y + s * b.w * t), 3, (px): RGBA => [255, 240, 196, power * 1.5 * (1 - px / b.w / 2)]);
};
const SKY = 150;
const seaPicture = (day: boolean): Draw => (b) => {
  const top = day ? ['#f7c9a0', '#ffe9c4'] : ['#0a1630', '#27497c'], a = rgba(top[0]), c = rgba(top[1]), near = rgba(day ? '#7cc4c4' : '#285a90'), far = rgba(day ? '#3f8fa6' : '#0e2246'), cy = 620;
  b.flood((x, y): RGBA => {
    if (y < SKY) { const t = y / SKY, q = day ? 0 : cloud(x / 160, y / 40, 3, 3) * 0.1; return [a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t, a[2] + (c[2] - a[2]) * (t + q), 1]; }
    const d = Math.min(1, Math.hypot((x - 360) / 430, (y - cy) / 620)), n = (cloud(x / 130, y / 46, 9, 4) - 0.5) * 0.36, t = Math.max(0, Math.min(1, d + n)), h = Math.max(0, 1 - (y - SKY) / 70) * (day ? 0.5 : 0.35);
    return [0, 1, 2].map((q) => (near[q] + (far[q] - near[q]) * t) * (1 - h) + c[q] * h).concat(1) as RGBA;
  });
  if (!day) for (let i = 0; i < 46; i++) b.fill(disc(hash(i, 1, 2) * 720, hash(i, 2, 2) * 96, 0.8 + hash(i, 3, 2) * 1.3), '#e6efff', 0.35 + hash(i, 4, 2) * 0.5);
  else for (const [x, y, s] of [[120, 50, 1], [600, 74, 0.8], [380, 34, 0.6]]) b.fill(blob(x - 60 * s, y, x - 30 * s, y - 14 * s, x + 10 * s, y - 18 * s, x + 56 * s, y - 4 * s, x + 40 * s, y + 9 * s, x - 40 * s, y + 9 * s), '#fff8e8a0');
  // The far shore, with a few windows of people who wait.
  b.fill(flow([0, SKY + 3, 0, SKY - 14, 60, SKY - 26, 130, SKY - 12, 210, SKY - 8, 300, SKY - 3, 300, SKY + 3]).close(), day ? '#7ea59a' : '#0c1a35'); b.fill(flow([720, SKY + 3, 720, SKY - 20, 650, SKY - 34, 570, SKY - 14, 480, SKY - 9, 420, SKY - 2, 420, SKY + 3]).close(), day ? '#8fb1a0' : '#0f2040');
  for (const [x, y] of [[44, 14], [70, 17], [96, 11], [600, 14], [628, 20], [664, 22], [690, 12]]) b.fill(box(x, SKY - y, 5, 6, 1), day ? '#fff6e0' : '#ffd37a');
  for (let i = 0; i < 230; i++) { const x = hash(i, 5, 8) * 720, y = SKY + 14 + hash(i, 6, 8) * (1280 - SKY - 20), s = 9 + hash(i, 7, 8) * 17 * (0.5 + (y / 1280)); b.stroke(path().arc(x, y, s, s * 0.28, 200, 340), 2.2, day ? '#ffffff' : '#9cc4ea', day ? 0.32 : 0.17); if (i % 3 === 0) b.stroke(path().arc(x + s * 1.7, y + 1, s * 0.8, s * 0.22, 205, 335), 2, day ? '#ffffff' : '#9cc4ea', day ? 0.26 : 0.13); }
};
const mirror: Draw = (b) => { const x = 46; water(b, x, 92, 30); b.fill(poly(x - 26, 88, x + 26, 88, x + 16, 62, x - 16, 62), across(20, 72, '#ff9a78', PAL.coral, '#99392e')); b.fill(box(x - 22, 72, 44, 7), '#fff2d2'); b.stroke(line(x, 64, x, 46), 5, '#4d6789'); b.shade(disc(x, 28, 24), '#06122a70', 4, 1, 3); b.fill(disc(x, 28, 24), across(22, 70, '#ffd98a', '#c98a34')); b.fill(disc(x, 28, 19), along(30, 12, 62, 46, '#f4fdff', '#a9d6ea', '#5f9cc4', '#d9f1f8')); b.stroke(line(x - 9, 34, x + 7, 16), 4, '#ffffffc0'); b.stroke(line(x - 2, 38, x + 12, 22), 2, '#ffffffa0'); };
const gull: Draw = (b) => { water(b, 40, 70, 22); b.fill(poly(22, 68, 58, 68, 52, 52, 28, 52), across(22, 58, '#ffd37a', '#d8892a')); b.fill(blob(20, 44, 24, 30, 40, 26, 58, 34, 70, 42, 52, 50, 32, 52), down(26, 52, '#ffffff', '#d5e0ea')); b.fill(blob(38, 34, 56, 36, 70, 42, 52, 46, 40, 44), '#8fa6bd'); b.fill(disc(27, 24, 11), ball(24, 20, 16, '#ffffff', '#dfe8ef')); b.fill(disc(24, 22, 1.9), PAL.ink); b.fill(poly(17, 24, 6, 28, 18, 30), '#ffb23e'); };
const moon: Draw = (b) => { const r = b.w / 2; b.fill(disc(r, r, r), ball(r, r, r, '#fff6d880', '#fff2c030', '#fff2c000')); b.fill(disc(r, r, r * 0.52), ball(r * 0.85, r * 0.8, r * 0.8, '#fffdf2', '#fff0c4', '#e6c98a')); for (const [x, y, s] of [[0.86, 0.9, 0.1], [1.2, 1.12, 0.14], [1.06, 0.72, 0.07]]) b.fill(disc(r * x, r * y, r * s), '#d9bb7a70'); };
const sun: Draw = (b) => { const r = b.w / 2; b.fill(disc(r, r, r), ball(r, r, r, '#fff0b8d0', '#ffd98a50', '#ffd98a00')); b.fill(disc(r, r, r * 0.5), ball(r * 0.9, r * 0.85, r * 0.8, '#fffdf0', '#ffe08a', '#ffae4a')); };

// ───────── Signs ─────────
const ring = (n: number): Draw => (b) => { const x = b.w / 2; b.stroke(path().arc(x, x, 15, 15, 0, 360), 8, '#0b1932b0'); if (n) b.stroke(path().arc(x, x, 15, 15, -90, -90 + n * 30), 5, n === 12 ? '#fff6c8' : '#ffc857'); };
const oar: Draw = (b) => { b.at(24, 26, 0.55, 0, () => { b.at(-48, -46, 1, 0, () => rower(0, true)(b)); }); };
const can: Draw = (b) => { b.fill(poly(9, 18, 33, 18, 38, 42, 4, 42), across(4, 38, '#ffd98a', '#e79a35', '#9c5a22')); b.fill(box(13, 11, 16, 8, 2), '#c97a2c'); b.stroke(flow([34, 24, 43, 18, 46, 8]), 4, '#c97a2c'); b.stroke(path().arc(8, 28, 8, 8, 90, 270), 3, '#9c5a22'); b.fill(blob(21, 24, 27, 33, 21, 38, 15, 33), '#fff6dc'); };
const shell = (on: boolean): Draw => (b) => { const x = b.w / 2, y = b.h * 0.82, r = b.w * 0.42, p = path().move(x - r * 0.24, y).line(x - r, y - r * 0.8).bend(x - r * 0.96, y - r * 1.7, x, y - r * 1.82).bend(x + r * 0.96, y - r * 1.7, x + r, y - r * 0.8).line(x + r * 0.24, y).close(); if (!on) { b.fill(p, '#1b2a4766'); b.stroke(p, 2, '#fff2d255'); return; } b.shade(p, '#06122a80', 3, 0, 2); b.fill(p, ball(x, y, r * 2, '#fff6e6', '#ffc3a0', PAL.coral)); for (const a of [-52, -26, 0, 26, 52]) b.stroke(line(x, y - 2, x + Math.sin((a * Math.PI) / 180) * r * 1.7, y - Math.cos((a * Math.PI) / 180) * r * 1.7), 1.8, '#c9543f90'); b.stroke(p, 2, '#a83f33'); b.rim(p, '#ffffffb0', 3, 1, 2); };
const horn = (b: Brush): void => { b.fill(path().move(20, 60).bend(50, 58, 72, 34).line(92, 64).bend(62, 84, 24, 78).close(), along(40, 40, 60, 84, '#ffe2a0', '#eaa23e', '#94541f')); b.fill(disc(82, 49, 20, 9, 57), '#5a331a'); b.stroke(disc(82, 49, 20, 9, 57), 4, '#ffd98a'); b.stroke(line(20, 60, 24, 78), 6, '#94541f'); b.fill(disc(17, 71, 6, 8), '#b06a2a'); };
const wind: Draw = (b) => { for (const r of [24, 40, 56]) b.stroke(path().arc(10, b.h / 2, r, r, -38, 38), 5 - r / 24, '#dff0fa', 0.9 - r / 90); };
const itemTurn: Draw = (b) => { b.fill(disc(55, 74, 44, 17), across(10, 100, '#8ba0b8', '#4d6789', '#23364f')); b.fill(disc(55, 66, 44, 17), across(10, 100, '#dfe8ef', '#93a8c0', '#4d6789')); for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU; b.fill(disc(55 + Math.cos(a) * 36, 66 + Math.sin(a) * 13, 3), '#ffd98a'); } b.fill(disc(55, 60, 14, 6), PAL.coral); b.fill(box(48, 26, 14, 34, 4), across(48, 62, '#ffd98a', '#c98a34')); b.stroke(path().arc(55, 66, 50, 24, 200, 330), 4, '#ffbf49'); b.fill(poly(102, 48, 94, 62, 108, 62), '#ffbf49'); };
const itemWick: Draw = (b) => { b.fill(poly(28, 92, 82, 92, 74, 66, 36, 66), across(28, 82, '#ffd98a', '#d8892a', '#8a4e1e')); b.fill(disc(55, 40, 40), ball(55, 40, 40, '#fff2b090', '#ffd98a30', '#ffd98a00')); b.fill(path().move(38, 66).bend(26, 34, 44, 10).line(66, 10).bend(84, 34, 72, 66).close(), '#e6f4fa50'); b.fill(blob(55, 18, 66, 42, 62, 60, 48, 60, 44, 42), ball(55, 54, 34, '#ffffff', '#ffe08a', '#ff9a3c')); b.stroke(path().move(38, 66).bend(26, 34, 44, 10), 2.4, '#ffffffc0'); b.stroke(path().move(72, 66).bend(84, 34, 66, 10), 2.4, '#a9c6d8c0'); };
const itemHorn: Draw = (b) => b.at(-2, -6, 1.06, 0, () => horn(b));
const hand: Draw = (b) => { const p = blob(38, 30, 46, 30, 48, 52, 62, 50, 78, 58, 80, 78, 66, 98, 44, 98, 28, 80, 20, 66, 28, 62, 37, 68); b.shade(p, '#06122a90', 6, 2, 4); b.fill(p, down(30, 98, '#fffaf0', '#f4dcc0')); b.stroke(p, 2.6, PAL.ink); };
const glow: Draw = (b) => { const r = b.w / 2; b.fill(disc(r, r, r), ball(r, r, r, '#fff6d0e0', '#ffd98a60', '#ffd98a00')); };
const zed: Draw = (b) => b.stroke(line(6, 7, 22, 7, 7, 25, 23, 25), 4, '#e6f2fa');
const bang: Draw = (b) => { b.fill(blob(16, 3, 24, 8, 19, 30, 13, 30, 8, 8), '#ffe08a'); b.fill(disc(16, 39, 5), '#ffe08a'); };
const pauseSign: Draw = (b) => { for (const x of [16, 32]) b.fill(box(x - 4, 11, 9, 26, 3), '#fff2d2'); };

// ───────── People ─────────
/** Granny Mai, who keeps the tower. */
const mai = (glad: boolean): Draw => (b) => {
  const x = 80; b.fill(blob(x, 92, x + 46, 104, x + 62, 160, x - 62, 160, x - 46, 104), down(92, 160, '#ffc65a', '#e79a35')); b.fill(blob(x - 24, 98, x, 108, x + 24, 98, x + 18, 122, x, 126, x - 18, 122), PAL.coral); b.stroke(line(x, 126, x, 160), 2, '#9c5a22'); for (const y of [136, 150]) b.fill(disc(x + 7, y, 3), '#fff2d2');
  b.fill(blob(x, 26, x + 38, 40, x + 42, 76, x + 30, 96, x - 30, 96, x - 42, 76, x - 38, 40), ball(x - 10, 40, 70, '#ffffff', '#dfe6ec', '#a9b8c6')); face(b, x, 68, 31, '#f7cda8', glad);
  for (const s of [-1, 1]) { b.stroke(path().arc(x + s * 12, 58, 6, 3, 200, 340), 2, '#a9b8c6'); if (glad) { b.fill(disc(x + s * 12, 69.5, 5, 6.4), '#fbd9b8'); b.stroke(path().arc(x + s * 12, 72, 5, 4, 195, 345), 2.4, PAL.ink); } }
  b.stroke(flow([x - 6, 84, x, 86, x + 6, 84]), 1.2, '#c08a6680'); const hat = path().move(x - 42, 50).bend(x - 36, 8, x, 6).bend(x + 36, 8, x + 42, 50).close(); b.fill(hat, across(x - 40, x + 40, '#ffd37a', '#f2ac38', '#c9792a')); b.fill(blob(x - 56, 54, x - 30, 44, x, 41, x + 30, 44, x + 56, 54, x + 30, 55, x, 51, x - 30, 55), '#e79a35'); b.rim(hat, '#ffffff80', 4, 3, 4);
};

// ───────── The harbour wall and its twelve small paintings ─────────
export const CARD = { w: 196, h: 150 };
const at = (b: Brush, x: number, y: number, s: number, d: Draw, turn = 0): void => { b.at(x, y, s, turn, () => d(b)); };
const SCENES: Draw[] = [
  (b) => at(b, 52, 38, 1.05, rower(0, true)),
  (b) => at(b, 38, 26, 1, rock('stone', 0)),
  (b) => at(b, 22, 40, 1, ferry),
  (b) => { at(b, 8, 34, 0.82, rock('stone', 0)); at(b, 86, 30, 0.86, rock('stone', 'yawn')); },
  (b) => { at(b, 6, 40, 0.8, horn); at(b, 104, 46, 0.7, rock('twin', 0)); at(b, 84, 40, 0.6, wind); },
  (b) => { at(b, 10, 62, 0.84, dinghy(0)); at(b, 68, 44, 0.84, dinghy(1)); at(b, 126, 62, 0.84, dinghy(2)); },
  (b) => { for (const r of [30, 48, 66]) b.stroke(path().arc(98, 96, r * 1.2, r * 0.55, 160, 350), 3.4, '#ffffff80'); at(b, 50, 26, 0.95, rower(1, false), 10); },
  (b) => { b.fill(poly(94, 58, 196, 26, 196, 96), '#ffe9a880'); at(b, 40, 32, 1.05, mirror); },
  (b) => at(b, 40, 26, 1, rock('shy', 1)),
  (b) => { at(b, 96, -10, 1, (q) => { q.fill(disc(48, 48, 40), ball(40, 38, 60, '#fffdf2', '#fff0c4', '#e6c98a')); }); at(b, 14, 60, 0.9, dinghy(1)); b.fill(poly(118, 90, 160, 90, 190, 150, 90, 150), '#fff6d840'); },
  (b) => at(b, 10, 12, 0.88, ship),
  (b) => { at(b, 56, -4, 0.44, tower); at(b, 2, 74, 0.6, rock('stone', 'calm')); at(b, 126, 74, 0.6, rock('twin', 'calm')); at(b, 66, 96, 0.6, rower(2, true)); },
];
const SKIES: [string, string, string][] = [['#2a4a7c', '#4f7fae', '#2d6190'], ['#33517e', '#7a94b4', '#34678c'], ['#3a4a80', '#d99a80', '#3c6f94'], ['#24406e', '#5a7fa6', '#2c5c86'], ['#4a5f86', '#a9b8c6', '#5e88a0'], ['#3f7a9c', '#bfe0dc', '#4a9aac'], ['#2d5578', '#7ab0b8', '#2f7f96'], ['#1d2f58', '#4a6a9c', '#254f80'], ['#3a3f70', '#8a80b0', '#42609a'], ['#101f40', '#2f4f80', '#1d3f70'], ['#4a5a8c', '#f0b080', '#3f7696'], ['#f2a878', '#ffe6b0', '#5fb0b4']];
const scene = (i: number, plain: boolean): Draw => (b) => {
  const { w, h } = CARD, [c, d, e] = SKIES[i], p = box(9, 9, w - 18, h - 18, 3);
  b.shade(box(4, 4, w - 8, h - 8, 5), '#5a463060', 6, 1, 4); b.fill(box(3, 3, w - 6, h - 6, 5), along(0, 0, w, h, '#d9a066', '#a86c3c')); b.fill(p, down(9, 78, c, d));
  b.inside(p, () => { b.fill(box(9, 78, w, h), down(78, h, d, e)); for (let k = 0; k < 14; k++) b.stroke(path().arc(hash(k, i, 1) * w, 84 + hash(k, i, 2) * 60, 9, 3, 200, 340), 1.8, '#ffffff50'); SCENES[i](b); });
  if (plain) { const q = b.px, k = b.k; for (let y = 9 * k; y < (h - 9) * k; y++) for (let x = 9 * k; x < (w - 9) * k; x++) { const o = (y * b.pw + x) * 4, l = (q[o] * 0.3 + q[o + 1] * 0.55 + q[o + 2] * 0.15) / 255; q[o] = 178 + l * 66; q[o + 1] = 174 + l * 64; q[o + 2] = 164 + l * 58; } }
  b.rim(p, '#3a251440', 5, 0, 3);
};
const shut: Draw = (b) => { const { w, h } = CARD; b.shade(box(4, 4, w - 8, h - 8, 5), '#5a463050', 6, 1, 4); b.fill(box(3, 3, w - 6, h - 6, 5), along(0, 0, w, h, '#c9ab86', '#a58a68')); b.fill(box(9, 9, w - 18, h - 18, 3), '#b8b2a2'); b.at(w / 2, h / 2 + 6, 1, 0, () => { b.stroke(path().arc(0, -8, 11, 12, 180, 360), 5, '#8d8676'); b.fill(box(-17, -8, 34, 27, 5), '#8d8676'); b.fill(disc(0, 4, 4), '#b8b2a2'); }); };
/** Plaster above, a workbench below. */
const wall: Draw = (b) => {
  const p = rgba('#f3e4c6'), q = rgba('#dcc7a0'), y1 = 905;
  b.flood((x, y): RGBA => { if (y > y1) { const n = cloud(x / 200, y / 7 + Math.floor((y - y1) / 60) * 9, 5, 3), e = (y - y1) % 60 < 2 ? 0.8 : 1; return [(150 + n * 46) * e, (98 + n * 34) * e, (62 + n * 24) * e, 1]; } const n = cloud(x / 180, y / 180, 2, 4) * 0.7 + (cloud(x / 7, y / 7, 6, 2) - 0.5) * 0.25, t = Math.max(0, Math.min(1, n + (y / y1) * 0.25)); return [0, 1, 2].map((k) => p[k] + (q[k] - p[k]) * t).concat(1) as RGBA; });
  b.fill(poly(420, 0, 720, 0, 720, 300, 200, 905, 0, 905, 0, 760), '#fffbe8', 0.16); b.shade(box(-20, y1 - 8, 760, 18), '#3a2514a0', 14, 0, 10); b.fill(box(-10, y1 - 10, 740, 20, 4), down(y1 - 10, y1 + 10, '#d39a62', '#99633a'));
};

export const BEAMS = { w: FAR, h: (deg: number): number => Math.ceil(2 * FAR * Math.tan((deg * Math.PI) / 180)) + 8 };
const light = (deg: number, c: string, power: number): Picture => ({ w: BEAMS.w, h: BEAMS.h(deg), k: 1, draw: beam(deg, c, power) });
export const ART: Record<string, Picture> = {
  'sea-night': { w: 720, h: 1280, k: 1, draw: seaPicture(false) }, 'sea-day': { w: 720, h: 1280, k: 1, draw: seaPicture(true) }, wall: { w: 720, h: 1280, k: 1, draw: wall },
  tower: { ...TOWER, draw: tower }, beam12: light(12, '#ffd061', 0.56), beam8: light(8, '#ffd061', 0.58), beam6: light(6.5, '#ffd061', 0.58), beam7: light(7, '#fff0c0', 0.4), beam10: light(10, '#cfe2ff', 0.2),
  ...Object.fromEntries([0, 1, 2].flatMap((i) => [[`row${i}a`, { w: 96, h: 90, draw: rower(i, false) }], [`row${i}b`, { w: 96, h: 90, draw: rower(i, true) }], [`dinghy${i}`, { w: 72, h: 70, draw: dinghy(i) }]])),
  'row-dark': { w: 96, h: 90, draw: dark(rower(0, false), [79, 43]) }, 'dinghy-dark': { w: 72, h: 70, draw: dark(dinghy(0), [45, 4]) }, ferry: { w: 148, h: 104, draw: ferry }, 'ferry-dark': { w: 148, h: 104, draw: dark(ferry, [30, 57]) }, ship: { w: 210, h: 160, draw: ship }, 'ship-dark': { w: 210, h: 160, draw: dark(ship, [46, 94]) },
  ...Object.fromEntries(['stone', 'twin', 'shy'].flatMap((k) => [...([0, 1, 2, 3, 'yawn', 'cross', 'calm'] as Mood[]).map((m) => [`${k}-${m}`, { w: 124, h: 106, draw: rock(k, m) }]), [`${k}-dark`, { w: 124, h: 106, draw: dark(rock(k, 0)) }], [`${k}-belly`, { w: 124, h: 106, draw: belly(k) }]])),
  mirror: { w: 92, h: 104, draw: mirror }, 'mirror-dark': { w: 92, h: 104, draw: dark(mirror) }, gull: { w: 80, h: 78, draw: gull }, moon: { w: 110, h: 110, draw: moon }, sun: { w: 130, h: 130, draw: sun },
  ...Object.fromEntries(Array.from({ length: 13 }, (_, i) => [`ring${i}`, { w: 42, h: 42, k: 3, draw: ring(i) }])),
  oar: { w: 48, h: 50, k: 3, draw: oar }, can: { w: 48, h: 48, k: 3, draw: can }, 'shell-on': { w: 56, h: 52, k: 3, draw: shell(true) }, 'shell-off': { w: 56, h: 52, k: 3, draw: shell(false) }, horn: { w: 108, h: 100, draw: horn }, wind: { w: 76, h: 90, draw: wind },
  'item-turn': { w: 112, h: 100, draw: itemTurn }, 'item-wick': { w: 112, h: 100, draw: itemWick }, 'item-horn': { w: 112, h: 100, draw: itemHorn }, hand: { w: 100, h: 104, draw: hand }, glow: { w: 128, h: 128, draw: glow }, zed: { w: 30, h: 32, draw: zed }, bang: { w: 32, h: 48, draw: bang }, pause: { w: 48, h: 48, draw: pauseSign },
  'mai-calm': { w: 160, h: 160, draw: mai(false) }, 'mai-glad': { w: 160, h: 160, draw: mai(true) },
  ...Object.fromEntries(SCENES.flatMap((_, i) => [[`scene${i}`, { ...CARD, draw: scene(i, false) }], [`scene${i}-plain`, { ...CARD, draw: scene(i, true) }]])), shut: { ...CARD, draw: shut },
};
const ready = new Set<string>();
/** Paints the named pictures that are not there yet. */
export function prepare(ctx: Ctx, names: string[]): void { for (const n of names) if (!ready.has(n) && !FILES.includes(n)) { const p = ART[n], b = new Brush(p.w, p.h, p.k ?? 2); p.draw(b); paint(ctx).write(n, b.done(), { width: p.w, height: p.h }); ready.add(n); } }
