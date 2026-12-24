// Every picture of the game has a name and a function here. When a picture of the same name lies in assets/img, write its
// name into FILES: it is then shown instead of the painted one, and nothing else has to change.
//
// The look is a print from cut lino: a few flat inks, a thick black line that is never quite even, light cut out with a gouge.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { blob, box, Brush, disc, flow, hash, line, mix, noise, path, Path, poly, rgba, type RGBA } from './brush';

/** Pictures that exist as files (assets/img/<name>.png). */
export const FILES: string[] = [];
export const PAL = { ink: '#1b1720', cream: '#f7e9c8', red: '#d9462a', gold: '#efb234', teal: '#1f6462', blue: '#2b3f73', brown: '#7b4329', pale: '#a9cfc2' };
/** The five bells: ink of the metal, of its light side. */
export const METAL: [string, string][] = [['#f3cd57', '#fff0b4'], ['#3fa08d', '#a8e0cd'], ['#e2512f', '#ffb08a'], ['#3d5fa8', '#9dbdf0'], ['#8a4c2c', '#dc9a62']];
type Draw = (b: Brush) => void;
interface Picture { w: number; h: number; k?: number; draw: Draw }

/** The black line of the block: a little thicker here, a little thinner there. */
const edge = (b: Brush, p: Path, w = 5, c = PAL.ink): void => { let n = 0; for (const q of p.parts) n += q.length; b.stroke(p, (t) => w * (0.78 + 0.5 * noise(t * n * 0.35, w * 3.1, n)), c); };
/** Strokes of a gouge inside a form, along the angle `turn`, thinning out. */
function cuts(b: Brush, p: Path, c: string, o: { x: number; y: number; w: number; h: number; gap: number; turn?: number; thick?: number; seed?: number; full?: number }): void {
  const { x, y, w, h, gap, turn = 0, thick = 2.4, seed = 1, full = 0.62 } = o, a = (turn * Math.PI) / 180, cx = x + w / 2, cy = y + h / 2, r = Math.hypot(w, h) / 2;
  b.inside(p, () => { for (let v = -r, k = 0; v < r; v += gap, k++) for (let u = -r + hash(k, 1, seed) * gap * 3; u < r; ) { const l = gap * (1.5 + hash(k, Math.round(u), seed) * 5); if (hash(k, Math.round(u) + 9, seed) < full) { const f = (s: number): [number, number] => [cx + Math.cos(a) * s - Math.sin(a) * v, cy + Math.sin(a) * s + Math.cos(a) * v], [x0, y0] = f(u), [x1, y1] = f(u + l); if (Math.max(x0, x1) > x - 9 && Math.min(x0, x1) < x + w + 9 && Math.max(y0, y1) > y - 9 && Math.min(y0, y1) < y + h + 9) b.stroke(line(x0, y0, x1, y1), (t) => thick * Math.sin(Math.PI * Math.min(1, t * 1.15 + 0.03)) + 0.3, c); } u += l + gap; } });
}
/** Ink never lies quite evenly on paper. */
const print = (draw: Draw): Draw => (b) => { draw(b); const { px, pw, ph, k } = b; for (let y = 0; y < ph; y++) for (let x = 0; x < pw; x++) { const i = (y * pw + x) * 4; if (!px[i + 3]) continue; const n = hash(x, y, 7), f = n > 0.985 ? 1.22 : 0.965 + 0.07 * noise((x / k) * 0.5, (y / k) * 0.5, 4); px[i] *= f; px[i + 1] *= f; px[i + 2] *= f; } };
const dim = (draw: Draw, to: string, t: number): Draw => (b) => { draw(b); const c = rgba(to), p = b.px; for (let i = 0; i < p.length; i += 4) for (let q = 0; q < 3; q++) p[i + q] = p[i + q] * (1 - t) + c[q] * p[i + 3] * t; };

// ───────── Bells ─────────
/** Width of each bell; the picture is square around it, its pivot in the middle of the upper edge. */
export const WIDE = [84, 100, 122, 150, 196];
const bellForm = (x: number, y: number, w: number, h: number): Path => path().move(x - w * 0.5, y + h).bend(x - w * 0.36, y + h * 0.82, x - w * 0.33, y + h * 0.42).bend(x - w * 0.3, y, x, y).bend(x + w * 0.3, y, x + w * 0.33, y + h * 0.42).bend(x + w * 0.36, y + h * 0.82, x + w * 0.5, y + h).bend(x, y + h * 1.1, x - w * 0.5, y + h).close();
const bell = (n: number, face: 'sleep' | 'sing' | 'none'): Draw => (b) => {
  const [c, l] = METAL[n], w = WIDE[n], x = b.w / 2, y = w * 0.2, h = w * 0.86, e = 3 + w / 50, p = bellForm(x, y, w * 0.92, h);
  b.stroke(line(x, 0, x, y), w * 0.08, PAL.ink); b.fill(disc(x, y + 1, w * 0.13, w * 0.09), PAL.ink); b.fill(disc(x, y + h * 1.02, w * 0.105), PAL.ink); b.fill(disc(x - w * 0.02, y + h * 1.0, w * 0.05), l);
  b.fill(p, c); b.inside(p, () => { b.fill(blob(x + w * 0.12, y, x + w * 0.5, y, x + w * 0.6, y + h, x + w * 0.2, y + h * 1.1, x + w * 0.25, y + h * 0.5), mix(c, PAL.ink, 0.5)); b.fill(blob(x - w * 0.24, y + h * 0.12, x - w * 0.1, y + h * 0.05, x - w * 0.16, y + h * 0.5, x - w * 0.3, y + h * 0.86, x - w * 0.36, y + h * 0.8), l); for (const [v, t] of [[0.76, 0.05], [0.3, 0.03]]) b.stroke(path().move(x - w * 0.5, y + h * v).bend(x, y + h * (v + 0.1), x + w * 0.5, y + h * v), w * t, PAL.ink); });
  cuts(b, p, l, { x: x - w * 0.1, y: y + h * 0.1, w: w * 0.3, h: h * 0.9, gap: Math.max(5, w * 0.05), turn: 78, thick: 1.4 + w / 90, seed: n + 2, full: 0.4 }); edge(b, p, e);
  if (face === 'none') return;
  const ey = y + h * 0.5, g = w * 0.13, r = w * 0.055;
  for (const s of [-1, 1]) if (face === 'sleep') b.stroke(path().arc(x + s * g, ey, r * 1.2, r * 0.9, 15, 165), 2 + w / 60, PAL.ink); else { b.fill(disc(x + s * g, ey, r * 1.35), PAL.cream); b.fill(disc(x + s * g, ey - r * 0.2, r * 0.75), PAL.ink); }
  if (face === 'sleep') b.stroke(path().arc(x, ey + h * 0.13, r * 1.1, r * 0.7, 20, 160), 2 + w / 70, PAL.ink); else { b.fill(disc(x, ey + h * 0.17, r * 1.5, r * 1.9), PAL.ink); b.fill(disc(x, ey + h * 0.2, r * 0.9, r * 0.8), PAL.red); }
  if (n === 4) for (const s of [-1, 1]) b.stroke(flow([x + s * 3, ey + h * 0.09, x + s * w * 0.1, ey + h * 0.07, x + s * w * 0.17, ey + h * 0.12]), (t) => 7 * (1 - t) + 2, PAL.cream);
};
// ───────── People and doves ─────────
/** Tao, who pulls: standing, hanging with both feet off the floor, holding fast, glad. The rope goes through the middle. */
const tao = (pose: 'stand' | 'pull' | 'hold' | 'glad'): Draw => (b) => {
  const x = 90, up = pose === 'pull', y = up ? 92 : pose === 'hold' ? 84 : 70, foot = up ? [[x - 34, 176], [x + 36, 170]] : [[x - 17, 196], [x + 17, 196]];
  for (const [fx, fy] of foot) { const l = path().move(x + (fx < x ? -9 : 9), y + 72).bend(fx + (up ? 0 : 0), y + 90, fx, fy - 8); b.stroke(l, 17, PAL.ink); b.stroke(l, 10, PAL.blue); b.fill(disc(fx + (fx < x ? -5 : 5), fy - 4, 13, 7), PAL.ink); }
  const body = blob(x - 20, y + 30, x + 20, y + 30, x + 26, y + 80, x, y + 88, x - 26, y + 80); b.fill(body, PAL.red); cuts(b, body, '#ff9a70', { x: x - 26, y: y + 30, w: 30, h: 56, gap: 8, turn: 80, thick: 2.6 }); edge(b, body, 4.6); b.fill(blob(x - 14, y + 48, x + 14, y + 48, x + 16, y + 84, x - 16, y + 84), PAL.cream); edge(b, blob(x - 14, y + 48, x + 14, y + 48, x + 16, y + 84, x - 16, y + 84), 3);
  const face = disc(x, y + 8, 25, 24); b.fill(face, '#f3c08e'); b.inside(face, () => { b.fill(blob(x + 8, y - 20, x + 34, y - 20, x + 34, y + 34, x + 14, y + 30), '#d98f62'); }); edge(b, face, 4.6);
  const hair = path().arc(x, y + 3, 27, 26, 175, 365).bend(x + 10, y - 6, x - 8, y - 8).bend(x - 20, y - 6, x - 27, y + 5).close(); b.fill(hair, PAL.ink); b.fill(poly(x - 4, y - 24, x + 6, y - 38, x + 10, y - 22), PAL.ink); b.stroke(path().arc(x, y + 4, 21, 21, 215, 262), 3, '#5c4a66');
  if (pose === 'glad') { for (const s of [-1, 1]) b.stroke(path().arc(x + s * 9, y + 9, 5, 5, 195, 345), 3.4, PAL.ink); b.fill(path().arc(x, y + 16, 8, 9, 0, 180).close(), PAL.ink); } else if (up) { for (const s of [-1, 1]) b.stroke(line(x + s * 5, y + 9, x + s * 13, y + 6), 3.4, PAL.ink); b.stroke(line(x - 6, y + 21, x + 6, y + 21), 3.4, PAL.ink); } else { for (const s of [-1, 1]) b.fill(disc(x + s * 9, y + 8, 3.2, 4.4), PAL.ink); b.stroke(path().arc(x, y + 17, 5, 3, 15, 165), 3, PAL.ink); }
  const hands = pose === 'glad' ? [[x - 40, y - 26], [x + 40, y - 26]] : pose === 'hold' ? [[x - 3, y + 46], [x + 5, y + 58]] : up ? [[x - 2, y - 44], [x + 3, y - 60]] : [[x - 2, y - 20], [x + 3, y - 34]];
  hands.forEach(([hx, hy], i) => { const s = i ? 1 : -1, a = path().move(x + s * 18, y + 38).bend(x + s * 40, y + (pose === 'glad' ? 20 : 12), hx, hy); b.stroke(a, 15, PAL.ink); b.stroke(a, 8.5, PAL.red); b.fill(disc(hx, hy, 8), PAL.ink); b.fill(disc(hx, hy, 5), '#f3c08e'); });
};
const dove = (up: boolean): Draw => (b) => { const p = blob(12, 40, 22, 28, 40, 30, 62, 40, 74, 38, 58, 54, 34, 58, 18, 52); b.fill(p, PAL.cream); cuts(b, p, PAL.pale, { x: 24, y: 36, w: 44, h: 22, gap: 7, turn: 12 }); edge(b, p, 4); const h = disc(18, 30, 10); b.fill(h, PAL.cream); edge(b, h, 4); b.fill(poly(9, 29, 0, 33, 10, 35), PAL.gold); if (up) { b.fill(disc(16, 28, 2.4), PAL.ink); const w = blob(34, 36, 40, 6, 56, 0, 58, 20, 52, 40); b.fill(w, PAL.cream); cuts(b, w, PAL.pale, { x: 34, y: 0, w: 26, h: 40, gap: 6, turn: 100 }); edge(b, w, 4); } else { b.stroke(path().arc(16, 28, 3.4, 2.6, 10, 170), 2.4, PAL.ink); const w = blob(30, 36, 48, 36, 62, 46, 44, 52, 32, 48); b.fill(w, PAL.pale); edge(b, w, 3); } };
/** One of the three who rang here before: 0 to 2, stern or pleased. */
const master = (n: number, glad: boolean): Draw => (b) => {
  const f = box(6, 6, 88, 104, 3), x = 50; b.fill(f, [PAL.gold, PAL.red, PAL.teal][n]); const inn = box(16, 16, 68, 84, 2); b.fill(inn, PAL.cream); edge(b, f, 5); edge(b, inn, 3);
  b.inside(inn, () => { b.fill(blob(x, 72, x + 28, 80, x + 34, 112, x - 34, 112, x - 28, 80), [PAL.blue, PAL.ink, PAL.brown][n]); b.fill(disc(x, 54, 19, 21), '#f3c08e'); b.fill(blob(x + 6, 32, x + 26, 40, x + 22, 74, x + 8, 76), '#d98f62');
    if (n === 0) { b.fill(path().arc(x, 48, 22, 20, 180, 360).close(), PAL.ink); b.fill(blob(x - 14, 66, x, 62, x + 14, 66, x + 9, 88, x, 94, x - 9, 88), PAL.pale); } else if (n === 1) { b.fill(disc(x, 30, 13, 10), PAL.ink); b.fill(path().arc(x, 48, 21, 18, 180, 360).close(), PAL.ink); } else { b.fill(box(x - 24, 34, 48, 9, 2), PAL.red); b.fill(path().arc(x, 35, 17, 15, 180, 360).close(), PAL.red); b.stroke(flow([x - 14, 66, x - 6, 62, x, 65, x + 6, 62, x + 14, 66]), 5, PAL.ink); } });
  for (const s of [-1, 1]) if (glad) b.stroke(path().arc(x + s * 7.5, 55, 4, 4, 195, 345), 2.8, PAL.ink); else { b.fill(disc(x + s * 7.5, 54, 2.4, 3), PAL.ink); b.stroke(line(x + s * 3.5, 48, x + s * 12, 46.6), 2.4, PAL.ink); }
  if (n !== 2) b.stroke(glad ? path().arc(x, 64, 6, 4, 10, 170) : line(x - 4, 67, x + 4, 67), 2.6, PAL.ink);
};
/** People in the street, from behind the board they hold up. */
const HATS = ['#efb234', '#3fa08d', '#d9462a', '#a9cfc2', '#f7e9c8'];
const person = (n: number, glad: boolean): Draw => (b) => { const x = 40; const body = blob(x - 26, 62, x, 54, x + 26, 62, x + 32, 112, x - 32, 112); b.fill(body, [PAL.blue, PAL.red, PAL.teal, PAL.brown, PAL.ink][n]); edge(b, body, 4.4); const f = disc(x, 38, 20); b.fill(f, ['#f3c08e', '#e0a878', '#f7d3a8', '#c98a5c', '#f3c08e'][n]); edge(b, f, 4.2); const h = n % 2 ? path().arc(x, 32, 22, 21, 180, 360).close() : box(x - 18, 6, 36, 22, 4); b.fill(h, HATS[n]); edge(b, h, 4.2); if (!(n % 2)) b.stroke(line(x - 27, 28, x + 27, 28), 6, PAL.ink); for (const s of [-1, 1]) if (glad) b.stroke(path().arc(x + s * 8, 41, 4, 4, 195, 345), 3, PAL.ink); else b.fill(disc(x + s * 8, 39, 2.6, 3.4), PAL.ink); if (glad) b.fill(path().arc(x, 46, 6, 7, 0, 180).close(), PAL.ink); else b.fill(disc(x, 49, 3, 3.6), PAL.ink); };

// ───────── The tower and the town ─────────
/** Sky, far town, and the colour in the air for each hour. */
export const LOOKS: Record<string, { sky: string; sun: string; town: string; near: string; ray: string }> = {
  morning: { sky: '#f3b89a', sun: '#fbe5b0', town: '#c5705a', near: '#7f3f45', ray: '#f8cfae' }, noon: { sky: '#8fcbbf', sun: '#f7e9c8', town: '#4d978c', near: '#24605e', ray: '#a9dacb' }, evening: { sky: '#e2603a', sun: '#f6c04e', town: '#a4372f', near: '#5a2333', ray: '#ec7a4e' },
  autumn: { sky: '#eeb444', sun: '#d9462a', town: '#c0782c', near: '#73402a', ray: '#f4c663' }, snow: { sky: '#b9cbd6', sun: '#f3f1e4', town: '#7f9ab0', near: '#46607e', ray: '#cbd9e0' }, night: { sky: '#252a55', sun: '#f7e9c8', town: '#1a1d3e', near: '#14142a', ray: '#2f3667' },
};
const backdrop = (look: string): Draw => (b) => {
  const c = LOOKS[look], sx = look === 'evening' ? 600 : 610, sy = look === 'evening' ? 520 : 210; b.flood(c.sky);
  // Rays cut round the sun, as on old prints.
  for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2 + 0.05, r0 = 96 + hash(i, 1, 3) * 24, r1 = 900 + hash(i, 2, 3) * 300; b.stroke(line(sx + Math.cos(a) * r0, sy + Math.sin(a) * r0, sx + Math.cos(a) * r1, sy + Math.sin(a) * r1), (t) => 3 + t * 34, c.ray); }
  b.fill(disc(sx, sy, 66), c.sun); if (look === 'night') b.fill(disc(sx + 26, sy - 16, 56), c.ray);
  if (look === 'night' || look === 'snow') for (let i = 0; i < 70; i++) b.fill(disc(hash(i, 1, 9) * 720, hash(i, 2, 9) * 900, look === 'snow' ? 2.5 + hash(i, 3, 9) * 3 : 1.4 + hash(i, 3, 9) * 2), PAL.cream);
  if (look !== 'night') for (const [x, y, s] of [[90, 200, 1], [640, 380, 0.7], [70, 420, 0.7]]) { const p = blob(x - 66 * s, y + 10 * s, x - 34 * s, y - 14 * s, x, y - 20 * s, x + 34 * s, y - 10 * s, x + 66 * s, y + 10 * s, x, y + 16 * s); b.fill(p, c.sun); cuts(b, p, c.sky, { x: x - 66 * s, y: y - 4, w: 132 * s, h: 24 * s, gap: 8, thick: 2.4 }); }
  const roofs = (y: number, col: string, seed: number, big: number): void => { let x = -30; for (let i = 0; x < 740; i++) { const w = big * (0.7 + hash(i, 1, seed) * 0.6), h = big * (0.5 + hash(i, 2, seed) * 0.9); b.fill(poly(x, 1280, x, y - h, x + w / 2, y - h - w * 0.42, x + w, y - h, x + w, 1280), col); x += w + 2; } };
  roofs(860, c.town, 3, 74); roofs(960, c.near, 8, 112);
};
/** The street in front: cobbles, and in winter snow. */
const street = (snow: boolean): Draw => (b) => { const c = snow ? '#dfe7ea' : '#4a3a48', l = snow ? '#ffffff' : '#7a6472', p = path().move(0, 26).bend(360, 0, 720, 26).line(720, b.h, 0, b.h).close(); b.fill(p, c); cuts(b, p, l, { x: 0, y: 10, w: 720, h: b.h, gap: 19, thick: 4.4, seed: 5, full: 0.55 }); b.stroke(path().move(0, 26).bend(360, 0, 720, 26), 7, PAL.ink); };
export const TOWER = { w: 560, h: 1010 };
/** Cut open like a chest of drawers: roof, dark inside with beams, the ringer's room below. Its origin is the upper left corner; the middle is x 280. */
const tower = (snow: boolean): Draw => (b) => {
  const x = 280, wall = poly(24, 150, 536, 150, 546, 1010, 14, 1010), inn = poly(58, 176, 502, 176, 508, 984, 52, 984);
  b.fill(wall, PAL.cream); b.inside(wall, () => { for (let i = 0; i < 44; i++) for (const s of [0, 1]) { const y = 156 + i * 20, w = 15 + hash(i, s, 6) * 15; b.stroke(line(s ? 540 - w : 20, y, s ? 546 : 20 + w, y), 3, '#c9a878'); } b.fill(poly(520, 150, 546, 150, 546, 1010, 524, 1010), '#d9b98a'); }); edge(b, wall, 8);
  b.fill(inn, '#33263f'); cuts(b, inn, '#47365a', { x: 52, y: 176, w: 456, h: 808, gap: 24, turn: 90, thick: 5, seed: 4, full: 0.5 }); b.inside(inn, () => { b.fill(poly(52, 820, 508, 820, 508, 984, 52, 984), '#5d3140'); }); cuts(b, box(52, 826, 456, 160), '#7c4650', { x: 52, y: 826, w: 456, h: 160, gap: 20, turn: 0, thick: 4, seed: 9, full: 0.5 }); edge(b, inn, 6);
  for (const [y, h] of [[196, 15], [388, 15], [600, 18], [818, 20]]) { const p = box(48, y, 464, h); b.fill(p, '#b06a3a'); cuts(b, p, '#e2a062', { x: 48, y, w: 464, h, gap: 7, thick: 2, seed: y }); edge(b, p, 4.6); }
  const floor = box(44, 966, 472, 24); b.fill(floor, '#b06a3a'); cuts(b, floor, '#e2a062', { x: 44, y: 966, w: 472, h: 24, gap: 8, thick: 2.4 }); edge(b, floor, 5);
  const roof = path().move(0, 158).bend(180, 120, x, 6).bend(380, 120, 560, 158).close(); b.fill(roof, PAL.red); b.inside(roof, () => { for (let r = 0; r < 9; r++) for (let i = 0; i < 24; i++) { const y = 28 + r * 17, u = i * 25 - (r % 2) * 12; b.stroke(path().arc(u, y, 12, 9, 10, 170), 3, '#8e2320'); } b.fill(poly(x + 40, 0, 560, 100, 560, 170, x + 120, 170), '#8e232080'); }); edge(b, roof, 8); if (snow) { const s = path().move(4, 156).bend(180, 118, x, 4).bend(380, 118, 556, 156).bend(500, 128, 450, 130).bend(410, 96, 370, 100).bend(340, 60, x, 46).bend(210, 70, 180, 104).bend(120, 104, 90, 134).bend(50, 130, 4, 156).close(); b.fill(s, '#ffffff'); edge(b, s, 5); } b.fill(disc(x, 12, 11), PAL.gold); edge(b, disc(x, 12, 11), 5);
};
const HOUSES = [[PAL.gold, PAL.red], [PAL.teal, PAL.gold], [PAL.red, PAL.blue], [PAL.pale, PAL.brown], [PAL.blue, PAL.gold], ['#d98f4a', PAL.teal]];
/** Three windows upstairs; `lit` counts bits, -1 is a house nobody has opened yet. */
const house = (n: number, lit: number): Draw => (b) => {
  const [c0, r0] = HOUSES[n % 6], off = lit < 0, c = off ? '#54475f' : c0, r = off ? '#3d3247' : r0, y = 62; const wall = box(14, y, 172, 122); b.fill(wall, c); cuts(b, wall, mix(c, off ? '#6b5c78' : '#ffffff', 0.4), { x: 14, y, w: 60, h: 122, gap: 11, turn: 90, thick: 3, seed: n, full: 0.45 }); b.fill(box(166, y, 20, 122), mix(c, PAL.ink, 0.35)); edge(b, wall, 6);
  const v = n % 3, roof = v === 0 ? poly(2, y + 4, 36, 14, 164, 14, 198, y + 4) : v === 1 ? poly(2, y + 4, 100, 2, 198, y + 4) : path().move(4, y + 4).bend(20, 14, 100, 10).bend(180, 14, 196, y + 4).close(); b.fill(roof, r); cuts(b, roof, mix(r, off ? '#6b5c78' : '#ffffff', 0.35), { x: 2, y: 2, w: 196, h: 62, gap: 11, turn: 0, thick: 3.4, seed: n + 4 }); edge(b, roof, 6);
  for (let i = 0; i < 3; i++) { const x = 28 + i * 52, on = lit >= 0 && !!(lit & (1 << i)), p = box(x, y + 20, 40, 48, 3); b.fill(p, on ? '#ffe28a' : PAL.ink); if (on) { b.fill(disc(x + 20, y + 58, 11, 14), PAL.ink); b.fill(disc(x + 20, y + 44, 8), PAL.ink); } b.stroke(line(x + 20, y + 20, x + 20, y + 40), 3, PAL.ink); edge(b, p, 4.4); }
  const d = path().move(84, 184).line(84, y + 96).bend(100, y + 80, 116, y + 96).line(116, 184).close(); b.fill(d, off ? '#2c2435' : PAL.ink);
};
// ───────── Signs ─────────
const board = (on: boolean, done: boolean): Draw => (b) => { const w = b.w, p = box(6, 6, w - 12, 92, 6); b.fill(line(0, 0, 0, 0).close(), PAL.ink); b.stroke(line(w / 2, 96, w / 2, b.h), 9, PAL.ink); b.fill(p, done ? '#ffe28a' : on ? PAL.cream : '#b9a88f'); edge(b, p, on ? 7 : 5, on ? PAL.red : PAL.ink); if (on) edge(b, box(1.5, 1.5, w - 3, 101, 8), 3); };
const star = (c: string): Draw => (b) => { const r = b.w / 2, q: number[] = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, k = i % 2 ? 0.42 : 0.9; q.push(r + Math.cos(a) * r * k, r + Math.sin(a) * r * k); } b.fill(poly(...q), c); edge(b, poly(...q), 3.4); };
const rope: Draw = (b) => { const w = b.w; b.fill(box(0, 0, w, b.h), '#e0b06a'); for (let y = -20; y < b.h; y += 14) b.stroke(line(0, y + 14, w, y), 3.4, '#8a5a2c'); b.fill(box(0, 0, 3, b.h), PAL.ink); b.fill(box(w - 3, 0, 3, b.h), PAL.ink); };
const fuse: Draw = (b) => { const h = b.h; b.fill(box(0, 0, b.w, h, h / 2), '#e0b06a'); for (let x = -20; x < b.w; x += 14) b.stroke(line(x, h, x + 14, 0), 3.4, '#8a5a2c'); edge(b, box(1, 1, b.w - 2, h - 2, h / 2), 3.4); };
const spark: Draw = (b) => { const r = b.w / 2, q: number[] = []; for (let i = 0; i < 18; i++) { const a = (i * Math.PI) / 9, k = i % 2 ? 0.45 : 0.95; q.push(r + Math.cos(a) * r * k, r + Math.sin(a) * r * k); } b.fill(poly(...q), PAL.red); b.fill(disc(r, r, r * 0.42), PAL.gold); b.fill(disc(r, r, r * 0.22), PAL.cream); };
const wave = (c: string): Draw => (b) => { const r = b.w / 2; for (let i = 0; i < 20; i++) { const a = i * 18; b.stroke(path().arc(r, r, r - 8, r - 8, a + 3, a + 15), 9, PAL.ink); b.stroke(path().arc(r, r, r - 8, r - 8, a + 4, a + 14), 5, c); } };
const window = (on: boolean): Draw => (b) => { const p = path().move(14, 146).line(14, 60).bend(70, -28, 126, 60).line(126, 146).close(); b.fill(p, on ? '#ffe28a' : '#3d3247'); if (on) { b.inside(p, () => { b.fill(blob(70, 86, 98, 104, 104, 160, 36, 160, 42, 104), PAL.red); b.fill(disc(70, 74, 19), '#f3c08e'); b.fill(path().arc(70, 70, 20, 18, 180, 360).close(), PAL.ink); for (const s of [-1, 1]) b.stroke(path().arc(70 + s * 7, 78, 4, 4, 195, 345), 3, PAL.ink); }); } else cuts(b, p, '#54475f', { x: 14, y: 20, w: 112, h: 126, gap: 14, turn: 90, thick: 4 }); if (!on) { b.stroke(line(70, 18, 70, 146), 6, PAL.ink); b.stroke(line(14, 84, 126, 84), 6, PAL.ink); } edge(b, p, 8); const s = box(4, 142, 132, 14, 3); b.fill(s, '#b06a3a'); edge(b, s, 5); };
const hand: Draw = (b) => { const p = blob(38, 26, 47, 26, 50, 50, 64, 50, 80, 58, 82, 78, 68, 100, 44, 100, 28, 82, 18, 66, 27, 61, 37, 68); b.fill(p, PAL.cream); cuts(b, p, '#e2bd8c', { x: 46, y: 54, w: 38, h: 46, gap: 9, turn: 60, thick: 3 }); edge(b, p, 6); };
const paper: Draw = (b) => { const c = rgba('#2a2238'), d = rgba('#382c4a'); b.flood((x, y): RGBA => { const t = noise(x / 90, y / 90, 3); return [c[0] + (d[0] - c[0]) * t, c[1] + (d[1] - c[1]) * t, c[2] + (d[2] - c[2]) * t, 1]; }); cuts(b, box(0, 0, 720, 1280), '#43365a', { x: 0, y: 0, w: 720, h: 1280, gap: 44, turn: 0, thick: 5, seed: 3, full: 0.3 }); for (let i = 0; i < 60; i++) b.fill(disc(hash(i, 1, 5) * 720, hash(i, 2, 5) * 260, 1.6 + hash(i, 3, 5) * 2.4), PAL.cream); };
const couple: Draw = (b) => { for (const [x, c, h] of [[36, PAL.ink, PAL.ink], [88, PAL.cream, PAL.brown]] as const) { const p = blob(x - 14, 52, x + 14, 52, x + (c === PAL.cream ? 30 : 17), 118, x - (c === PAL.cream ? 30 : 17), 118); b.fill(p, c); edge(b, p, 4.4); const f = disc(x, 34, 17); b.fill(f, '#f3c08e'); edge(b, f, 4); b.fill(path().arc(x, 30, 18, 17, 180, 360).close(), h); for (const s of [-1, 1]) b.stroke(path().arc(x + s * 6, 36, 3.4, 3.4, 195, 345), 2.6, PAL.ink); } b.fill(blob(76, 20, 88, 8, 102, 20, 114, 70, 104, 74, 100, 34), '#ffffffd0'); b.fill(disc(62, 76, 11), PAL.red); b.fill(disc(66, 70, 6), PAL.gold); };

/** The thin arc under a bell that shows how high it must go: radius and half its angle in degrees. */
const arc = (r: number, half: number): Picture => { const w = Math.ceil(2 * r * Math.sin((half * Math.PI) / 180)) + 40, h = Math.ceil(r * (1 - Math.cos((half * Math.PI) / 180))) + 24; return { w, h, draw: (b) => { const p = path().arc(w / 2, h - 12 - r, r, r, 90 - half, 90 + half); b.stroke(p, 9, PAL.ink); b.stroke(p, 4, '#a08bb8'); } }; };
/** How far a bell swings when it is just loud enough, in degrees, and how far below its pivot the arc lies. */
export const SWING = 26, REACH = WIDE.map((w) => w * 1.2);
export const Q = (n: number): number => Math.round(WIDE[n] * 1.24);
export const ART: Record<string, Picture> = {
  ...Object.fromEntries(Object.keys(LOOKS).map((k) => [`sky-${k}`, { w: 720, h: 1280, k: 1, draw: print(backdrop(k)) }])),
  street: { w: 720, h: 230, draw: print(street(false)) }, 'street-snow': { w: 720, h: 230, draw: print(street(true)) }, tower: { ...TOWER, k: 1.5, draw: print(tower(false)) }, 'tower-snow': { ...TOWER, k: 1.5, draw: print(tower(true)) }, paper: { w: 720, h: 1280, k: 1, draw: print(paper) },
  ...Object.fromEntries(METAL.flatMap((_, n) => [[`bell${n}`, { w: Q(n), h: Q(n), draw: print(bell(n, 'sleep')) }], [`bell${n}-sing`, { w: Q(n), h: Q(n), draw: print(bell(n, 'sing')) }], [`bell${n}-dim`, { w: Q(n), h: Q(n), draw: dim(bell(n, 'sleep'), '#33263f', 0.62) }], [`sign${n}`, { w: 54, h: 54, k: 3, draw: (b: Brush) => { b.at(0, 0, 54 / Q(n), 0, () => bell(n, 'none')(Object.assign(Object.create(b) as Brush, { w: Q(n) }))); } }]])),
  ...Object.fromEntries((['stand', 'pull', 'hold', 'glad'] as const).map((p) => [`tao-${p}`, { w: 180, h: 204, draw: print(tao(p)) }])), 'dove-sleep': { w: 80, h: 64, draw: dove(false) }, 'dove-fly': { w: 80, h: 64, draw: dove(true) },
  ...Object.fromEntries([0, 1, 2].flatMap((n) => [[`master${n}`, { w: 100, h: 116, draw: print(master(n, false)) }], [`master${n}-glad`, { w: 100, h: 116, draw: print(master(n, true)) }]])),
  ...Object.fromEntries([0, 1, 2, 3, 4].flatMap((n) => [[`person${n}`, { w: 80, h: 112, draw: print(person(n, false)) }], [`person${n}-glad`, { w: 80, h: 112, draw: print(person(n, true)) }]])),
  ...Object.fromEntries(Array.from({ length: 12 }, (_, n) => n).flatMap((n) => [-1, 0, 1, 2, 3, 4, 5, 6, 7].map((l) => [`house${n}-${l < 0 ? 'shut' : l}`, { w: 200, h: 188, draw: print(house(n, l)) }]))),
  ...Object.fromEntries([2, 3, 4].flatMap((n) => { const w = 26 + n * 48; return [[`board${n}`, { w, h: 132, draw: print(board(false, false)) }], [`board${n}-on`, { w, h: 132, draw: print(board(true, false)) }], [`board${n}-done`, { w, h: 132, draw: print(board(false, true)) }]]; })),
  ...Object.fromEntries(REACH.map((r, n) => [`arc${n}`, arc(r, SWING)])),
  star: { w: 34, h: 34, k: 3, draw: star(PAL.gold) }, dot: { w: 22, h: 22, k: 3, draw: (b) => { b.fill(disc(11, 11, 10), PAL.ink); b.fill(disc(11, 11, 6.6), PAL.cream); } }, rope: { w: 20, h: 980, k: 1.5, draw: print(rope) }, fuse: { w: 470, h: 24, draw: print(fuse) }, spark: { w: 54, h: 54, draw: spark }, wave: { w: 220, h: 220, draw: wave(PAL.gold) },
  'window-on': { w: 140, h: 160, draw: print(window(true)) }, 'window-off': { w: 140, h: 160, draw: print(window(false)) }, hand: { w: 100, h: 106, draw: hand }, couple: { w: 124, h: 122, draw: print(couple) },
};
const ready = new Set<string>();
/** Paints the named pictures that are not there yet. */
export function prepare(ctx: Ctx, names: string[]): void { for (const n of names) if (!ready.has(n) && !FILES.includes(n)) { const p = ART[n], b = new Brush(p.w, p.h, p.k ?? 2); p.draw(b); paint(ctx).write(n, b.done(), { width: p.w, height: p.h }); ready.add(n); } }
