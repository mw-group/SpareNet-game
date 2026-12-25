// The dancer, her partner and the skirt, drawn anew for every moment. They cannot be ready pictures: the hem has to stand where the numbers say.
import { along, type Body, type Frame, type P3 } from './motion';
import { CORAL, fill, GREY, INK, LEMON, limb, line, MINT, PAPER, type Path, type Pen, ring, rnd, SEA, SKIN, smooth, TAU } from './marker';
import { type Move, parts, type Skirt, WAIST } from './rules';

export interface Cam { x: number; y: number; k: number; tilt: number }
const put = (c: Cam, x: number, y: number, z: number): [number, number] => [c.x + x * c.k, c.y - y * Math.cos(c.tilt) * c.k + z * Math.sin(c.tilt) * c.k];

// ───────── Skirt ─────────

/** What tells the cloths apart: how much shines through, how deep the folds are, how it shines, and how it ends. */
interface Feel { tone: string; dark: string; light: string; body: number; folds: number; deep: number; shine: number; layers: number; hem: number }
export const FEEL: Feel[] = [
  { tone: '#cfd6de', dark: '#8b98aa', light: '#ffffff', body: 0.3, folds: 1.45, deep: 0.3, shine: 0.25, layers: 4, hem: 1.2 },
  { tone: '#c2c8d2', dark: '#7f8a9e', light: '#ffffff', body: 0.82, folds: 1.2, deep: 0.4, shine: 0.85, layers: 1, hem: 1.8 },
  { tone: '#d2cfc6', dark: '#8d897e', light: '#f3f1ea', body: 0.94, folds: 1, deep: 0.5, shine: 0.25, layers: 1, hem: 2.6 },
  { tone: '#aeb6c6', dark: '#59647c', light: '#ffffff', body: 0.96, folds: 0.86, deep: 0.62, shine: 1.25, layers: 1, hem: 2.4 },
  { tone: '#aba69d', dark: '#6d675e', light: '#c9c4ba', body: 1, folds: 0.7, deep: 0.5, shine: 0, layers: 1, hem: 5 },
  { tone: '#6f7282', dark: '#31333f', light: '#b4b7c8', body: 1, folds: 0.62, deep: 0.8, shine: -1, layers: 1, hem: 4 },
];
/** Colours of the twelve patterns: ground, folds, first and second colour of the print. */
export const DYES: [string, string, string, string][] = [
  ['#f0877f', '#c4504f', '#f0877f', '#f0877f'], ['#fbf7ee', '#a9b3c9', '#4a63b0', '#ef6f6c'], ['#7cc6b5', '#3f8f83', '#fffdf6', '#f7d35a'], ['#f7d987', '#c79a3a', '#b9772c', '#7f9a5a'],
  ['#c2585a', '#7c2c38', '#f3cf7a', '#3f55a5'], ['#a9c3dd', '#6886ac', '#3f55a5', '#fffdf6'], ['#f6efe0', '#b6a98f', '#d9565a', '#3d4a6b'], ['#e9f0dc', '#9db089', '#4c8a62', '#ef6f6c'],
  ['#fbf6e8', '#bcae93', '#2c2f3a', '#ef6f6c'], ['#f2a06b', '#c25a5c', '#f7d35a', '#8a4f8f'], ['#5fa9b8', '#2c6a80', '#cfeee6', '#f7d35a'], ['#33385c', '#171a33', '#f0c25a', '#fff0b8'],
];
/** The print, in cloth: across is 0 to 1 once around, down is 0 at the waist and 1 at the hem. w: width, c: which colour. */
interface Mark { p: Path; w: number; c: 0 | 1; dot?: boolean }
const PRINTS = new Map<number, Mark[]>();
function print(k: number): Mark[] {
  const old = PRINTS.get(k); if (old) return old; const o: Mark[] = [], col = (n: number, fn: (a: number, i: number) => void): void => { for (let i = 0; i < n; i++) fn(i / n, i); }, dot = (a: number, d: number, w: number, c: 0 | 1 = 0): void => { o.push({ p: [a, d], w, c, dot: true }); };
  if (k === 1) col(36, (a, i) => o.push({ p: [a, 0.06, a, 0.5, a, 0.99], w: i % 6 ? 1.6 : 4, c: i % 6 ? 0 : 1 }));
  if (k === 2) for (let r = 0; r < 8; r++) col(10 + r * 4, (a, i) => dot(a + (r % 2 ? 0.02 : 0), 0.12 + r * 0.115, 2.6 + r * 0.35, (i + r) % 7 ? 0 : 1));
  if (k === 3) col(20, (a, i) => { const h = 0.34 + (i % 3) * 0.12; o.push({ p: [a, 0.98, a + 0.004, h], w: 1.6, c: 1 }); for (let q = 0; q < 6; q++) for (const s of [-1, 1]) o.push({ p: [a, h + 0.08 + q * 0.045, a + s * 0.012, h + 0.03 + q * 0.045], w: 4, c: 0 }); });
  if (k === 4) { for (const d of [0.3, 0.36, 0.86, 0.94]) o.push({ p: Array.from({ length: 98 }, (_v, i) => (i % 2 ? d : i / 96)), w: 3, c: d < 0.5 ? 1 : 0 }); col(12, (a, i) => { o.push({ p: [a, 0.44, a + 0.035, 0.6, a, 0.78, a - 0.035, 0.6, a, 0.44], w: 3, c: 0 }); dot(a, 0.61, 6, 1); if (i % 2) dot(a + 0.042, 0.61, 4, 0); }); }
  if (k === 5) for (let i = 0; i < 90; i++) { const a = rnd(i + 3), d = 0.08 + rnd(i * 3.1) * 0.8; o.push({ p: [a, d, a + 0.006, d + 0.05 + rnd(i * 7) * 0.05], w: 2, c: i % 5 ? 0 : 1 }); }
  if (k === 6) { col(24, (a, i) => o.push({ p: [a, 0.06, a, 0.5, a, 0.98], w: i % 2 ? 1.5 : 6, c: i % 2 ? 1 : 0 })); for (let r = 0; r < 9; r++) o.push({ p: Array.from({ length: 98 }, (_v, i) => (i % 2 ? 0.12 + r * 0.1 : i / 96)), w: r % 2 ? 1.5 : 5, c: r % 2 ? 1 : 0 }); }
  if (k === 7) col(9, (a, i) => { const p: Path = []; for (let q = 0; q <= 14; q++) p.push(a + Math.sin(q * 0.75 + i) * 0.022, 0.98 - q * 0.062); o.push({ p, w: 2.2, c: 0 }); for (let q = 1; q < 14; q += 2) { const x = p[q * 2], y = p[q * 2 + 1]; o.push({ p: [x, y, x + (q % 4 === 1 ? 0.028 : -0.028), y - 0.03], w: 6, c: 0 }); if (q % 6 === 1) dot(x - 0.015, y + 0.02, 5, 1); } });
  if (k === 8) for (let r = 0; r < 7; r++) col(5 + r, (a, i) => { const x0 = a + rnd(i + r * 9) * 0.03, y = 0.2 + r * 0.115, p: Path = []; for (let q = 0; q < 16; q++) p.push(x0 + q * 0.0055, y + Math.sin(q * (1.3 + rnd(i + r)) + i) * 0.016); o.push({ p, w: 1.8, c: (i + r) % 6 ? 0 : 1 }); });
  if (k === 9) for (let r = 0; r < 12; r++) { const d = 0.3 + r * 0.06; o.push({ p: Array.from({ length: 98 }, (_v, i) => (i % 2 ? d + Math.sin((i / 96) * TAU * 4 + r) * 0.008 : i / 96)), w: 5 + r * 0.9, c: r < 6 ? 0 : 1 }); }
  if (k === 10) for (let r = 0; r < 9; r++) col(22, (a, i) => { const x = a + (r % 2 ? 1 / 44 : 0), y = 0.12 + r * 0.1; o.push({ p: [x - 1 / 44, y, x - 0.014, y + 0.05, x, y + 0.068, x + 0.014, y + 0.05, x + 1 / 44, y], w: 1.9, c: (i * 5 + r * 3) % 11 ? 0 : 1 }); });
  if (k === 11) { col(18, (a, i) => { const p: Path = []; for (let q = 0; q <= 8; q++) p.push(a + Math.sin(q * 1.2 + i * 2) * 0.006, 0.1 + q * 0.108); o.push({ p, w: 1.5, c: i % 3 ? 0 : 1 }); }); col(26, (a, i) => dot(a, 0.6 + rnd(i * 4) * 0.36, 2.2 + rnd(i) * 2, i % 3 ? 0 : 1)); }
  PRINTS.set(k, o); return o;
}
export const foldsOf = (s: Skirt): number => { const p = parts(s); return Math.max(5, Math.round((8 + 5 * p.f) * FEEL[s.cloth].folds)); };
/** The skirt. dye: number of the pattern, or null for grey working cloth. */
export function skirt(c: Pen, cam: Cam, s: Skirt, f: Frame, dye: number | null, alpha = 1): void {
  const q = parts(s), e = FEEL[s.cloth], n = foldsOf(s), col = dye === null ? null : DYES[dye], tone = col ? col[0] : e.tone, dark = col ? col[1] : e.dark, hem = along(s, f, 1)[0], spare = Math.max(0, q.rim / (TAU * Math.max(hem, 0.13)) - 1), deep = Math.min(0.3, 0.05 + spare * 0.16) * (f.lie > 0.5 ? 0.35 : 1), y0 = f.waist + f.up, turn = f.yaw;
  // a: angle as seen, 0 to the right, a quarter turn to the viewer. The folds only go inwards, and not at the sides, so that the outline keeps the computed angle.
  const wave = (a: number, u: number): number => Math.cos(n * (a + turn + f.twist * u ** 1.4)), at = (a: number, u: number, shrink = 1): [number, number] => { const [r, d] = along(s, f, u), side = Math.abs(Math.cos(a)) ** 8, R = r * (1 - deep * u * (1 - side) * (0.5 - 0.5 * wave(a, u))) * shrink; return put(cam, Math.cos(a) * R, y0 - d, Math.sin(a) * R); };
  const outline = (u: number, shrink = 1): Path => { const o: Path = [], w = put(cam, WAIST, y0, 0), v = put(cam, -WAIST, y0, 0); o.push(w[0], w[1]); for (let i = 1; i < 6; i++) o.push(...at(0, (u * i) / 6, shrink)); for (let i = 0; i <= 60; i++) o.push(...at((i / 60) * Math.PI, u, shrink)); for (let i = 5; i > 0; i--) o.push(...at(Math.PI, (u * i) / 6, shrink)); o.push(v[0], v[1]); return o; }, back = (u: number): Path => { const o: Path = []; for (let i = 0; i < 72; i++) o.push(...at((i / 72) * TAU, u)); return o; };
  const ga = c.globalAlpha; c.globalAlpha = ga * alpha; const flat = f.lie > 0.3 || f.open > 1.05;
  // Under it all a little paper white, so that legs and wall do not shine through heavy cloth.
  if (e.layers === 1) { if (flat) fill(c, back(1), PAPER, 0.9); fill(c, outline(1), PAPER, 0.9); }
  for (let l = 0; l < e.layers; l++) { const u = 1 - l * 0.1; if (flat) fill(c, back(u), tone, e.body); fill(c, outline(u), tone, e.body); if (e.layers > 1) line(c, outline(u).slice(12, -12), 1.3, dark, 0.6); }
  c.save(); const o = outline(1); c.beginPath(); c.moveTo(o[0], o[1]); for (let i = 2; i < o.length; i += 2) c.lineTo(o[i], o[i + 1]); c.closePath(); if (flat) { const b = back(1); c.moveTo(b[0], b[1]); for (let i = 2; i < b.length; i += 2) c.lineTo(b[i], b[i + 1]); c.closePath(); } c.clip();
  const from = flat ? -Math.PI : -0.05, till = flat ? Math.PI : Math.PI + 0.05, seen = (a: number): number => { let v = a % TAU; if (v > Math.PI) v -= TAU; if (v < -Math.PI) v += TAU; return v; };
  // Folds: a dark marker stroke in every valley, a light one on every ridge, wider towards the hem.
  const strip = (mid: number, wide: number, color: string, al: number, u0 = 0.05): void => { const L: Path = [], R: Path = []; for (let i = 0; i <= 7; i++) { const u = u0 + ((1.02 - u0) * i) / 7, a = seen(mid - turn - f.twist * u ** 1.4), w = wide * (0.3 + 0.7 * u); if (a < from - 0.1 || a > till + 0.1) { if (L.length) break; continue; } const p = at(a - w, u), r = at(a + w, u); L.push(p[0], p[1]); R.unshift(r[0], r[1]); } if (L.length > 4) fill(c, [...L, ...R], color, al); };
  for (let i = 0; i < n; i++) { const v = ((i + 0.5) / n) * TAU, r = (i / n) * TAU, w = Math.PI / n; strip(v, w * (0.35 + e.deep * 0.4), dark, 0.3 + e.deep * 0.35); if (e.deep > 0.45) strip(v + w * 0.15, w * 0.2, dark, 0.5, 0.25); if (e.shine > 0) { strip(r + w * 0.1, w * (e.shine > 1 ? 0.34 : 0.24), e.light, Math.min(0.85, e.shine * 0.62), 0.12); if (e.shine > 1) strip(r - w * 0.42, w * 0.07, e.light, 0.9, 0.3); } }
  if (dye) for (const m of print(dye)) {
    const color = col![2 + m.c], z: Path = []; if (m.dot) { const a = seen(m.p[0] * TAU - turn - f.twist * m.p[1] ** 1.4); if (a > from && a < till) { const p = at(a, m.p[1]), k = 0.35 + 0.65 * Math.abs(Math.sin(a)); fill(c, ring(p[0], p[1], m.w * k * cam.k / 200, m.w * cam.k / 200, 9), color, 0.95); } continue; }
    for (let i = 0; i < m.p.length; i += 2) { const a = seen(m.p[i] * TAU - turn - f.twist * m.p[i + 1] ** 1.4); if (a > from && a < till) { const p = at(a, m.p[i + 1]); if (z.length && Math.abs(p[0] - z[z.length - 2]) > cam.k * 0.6) { if (z.length > 2) line(c, z, (m.w * cam.k) / 200, color, 0.92); z.length = 0; } z.push(p[0], p[1]); } else { if (z.length > 2) line(c, z, (m.w * cam.k) / 200, color, 0.92); z.length = 0; } } if (z.length > 2) line(c, z, (m.w * cam.k) / 200, color, 0.92);
  }
  if (s.cloth === 4) for (let i = 0; i < 90; i++) { const a = seen(rnd(i) * TAU - turn), u = 0.1 + rnd(i * 5.3) * 0.86; if (a > from && a < till) { const p = at(a, u); line(c, [p[0], p[1], p[0] + 5, p[1] - 3], 1.5, i % 2 ? '#ffffff' : dark, 0.5); } }
  // Velvet drinks the light in the middle and shows it only at its edge.
  if (e.shine < 0) { line(c, o, cam.k * 0.13, INK, 0.2); line(c, o, cam.k * 0.03, e.light, 0.75); }
  c.restore();
  const low = Array.from({ length: 61 }, (_v, i) => at((i / 60) * Math.PI, 1)).flat(); line(c, low, e.hem, dark, 0.9); if (flat) line(c, back(1), e.hem * 0.6, dark, 0.8);
  // One quick ink line down each side: the left one stops early, as if the hand were already somewhere else.
  const edge = (a: number, till2: number): Path => Array.from({ length: 9 }, (_v, i) => at(a, (i / 8) * till2)).flat(); line(c, edge(0, 1), 2.2, INK, 0.85); line(c, edge(Math.PI, 0.86), 1.5, INK, 0.7);
  for (let h = 0; h < s.chain; h++) for (let i = 0; i <= 44; i++) { const a = (i / 44) * Math.PI, p = at(a, 0.985 - h * 0.035); fill(c, ring(p[0], p[1], 1.9, 1.5, 6), h % 2 ? '#8f7a3e' : '#b8973f', 0.95); }
  c.globalAlpha = ga;
}
/** Only the outline of a skirt: the one from the rehearsal before. */
export function ghost(c: Pen, cam: Cam, s: Skirt, f: Frame): void {
  const y0 = f.waist + f.up, o: Path = []; for (let i = 0; i <= 8; i++) { const [r, d] = along(s, f, 1 - i / 8), p = put(cam, -r, y0 - d, 0); o.push(p[0], p[1]); } for (let i = 0; i <= 8; i++) { const [r, d] = along(s, f, i / 8), p = put(cam, r, y0 - d, 0); o.push(p[0], p[1]); } const [r, d] = along(s, f, 1); for (let i = 0; i <= 30; i++) { const a = (i / 30) * Math.PI, p = put(cam, Math.cos(a) * r, y0 - d, Math.sin(a) * r); o.push(p[0], p[1]); } fill(c, o, SEA, 0.13); line(c, o, 2.4, SEA, 0.5);
}

// ───────── People ─────────

export interface Look { suit: string; hair: string; kind: 'knot' | 'bob' | 'tail' | 'crop'; skin: string }
export const LOOKS: Record<string, Look> = { wei: { suit: CORAL, hair: '#2d2a33', kind: 'knot', skin: SKIN }, qing: { suit: MINT, hair: '#6b4a3a', kind: 'bob', skin: SKIN }, luo: { suit: SEA, hair: '#a3a5ad', kind: 'tail', skin: '#eec3a6' }, an: { suit: '#5a6072', hair: '#2d2a33', kind: 'crop', skin: '#eec3a6' } };
type See = (p: P3) => [number, number, number];
/** A turned body: gives points on paper and how near they are. */
const seen = (cam: Cam, yaw: number, y: number, lean = 0): See => (p) => { const z0 = p[2] + lean * Math.max(0, p[1]), x = p[0] * Math.cos(yaw) - z0 * Math.sin(yaw), z = p[0] * Math.sin(yaw) + z0 * Math.cos(yaw), q = put(cam, x, y + p[1], z); return [q[0], q[1], z]; };
/** An arm or a leg: skin with one shadow stroke, and an ink line along one side only. */
function bone(c: Pen, a: [number, number, number], b: [number, number, number], d: [number, number, number], w: number, w2: number, skin: string, k: number): void { const p = smooth([a[0], a[1], b[0], b[1], d[0], d[1]], 6, false), s = limb(p, w * k, w2 * k); fill(c, s, PAPER); fill(c, s, skin, 0.72); const n = p.length, half = p.map((v, i) => v + (i % 2 ? 0 : w * k * 0.22)); line(c, half.slice(0, n - 2), w * k * 0.4, skin, 0.7); line(c, s.slice(0, n), 1.8, INK, 0.8); }
export function legs(c: Pen, cam: Cam, b: Body, f: Frame, look: Look): void {
  const y = f.waist + f.up, S = seen(cam, f.yaw, y, b.lean), k = cam.k, L: [P3, P3, P3][] = [[[-0.07, -0.06, 0], b.kL, b.fL], [[0.07, -0.06, 0], b.kR, b.fR]]; L.map((l) => l.map(S)).sort((p, q) => p[1][2] - q[1][2]).forEach((l) => { bone(c, l[0], l[1], l[2], 0.12, 0.045, look.skin, k); const [kx, ky] = l[1], [fx, fy] = l[2], a = Math.atan2(fy - ky, fx - kx), t: Path = limb([fx - Math.cos(a) * 0.05 * k, fy - Math.sin(a) * 0.05 * k, fx + Math.cos(a) * 0.09 * k, fy + Math.sin(a) * 0.03 * k + 0.02 * k], 0.055 * k, 0.02 * k); fill(c, t, look.suit); line(c, t.slice(0, 6), 1.5, INK, 0.7); });
}
export function torso(c: Pen, cam: Cam, b: Body, f: Frame, look: Look, mood = 0): void {
  const y = f.waist + f.up, S = seen(cam, f.yaw, y, b.lean), k = cam.k, sl = S([-0.165, 0.37, 0]), sr = S([0.165, 0.37, 0]), neck = S([0, 0.41, 0]), front = Math.cos(f.yaw), side = Math.sin(f.yaw);
  const arm = (e: P3, h: P3, s: P3): { z: number; go: () => void } => { const p = S(s), q = S(e), r = S(h); return { z: (q[2] + r[2]) / 2, go: () => { bone(c, p, q, r, 0.062, 0.03, look.skin, k); const a = Math.atan2(r[1] - q[1], r[0] - q[0]); line(c, [r[0], r[1], r[0] + Math.cos(a) * 0.06 * k, r[1] + Math.sin(a) * 0.06 * k], 0.03 * k, look.skin); } }; }, arms = [arm(b.eL, b.hL, [-0.165, 0.36, 0]), arm(b.eR, b.hR, [0.165, 0.36, 0])]; arms.filter((a) => a.z < -0.02).forEach((a) => a.go());
  // The trunk is a slim shape between shoulders and waist; it never gets thinner than a body seen from the side.
  const half = Math.max(0.105, Math.abs(0.165 * front)) * k, waist = Math.max(0.09, Math.abs(0.12 * front) + Math.abs(0.09 * side)) * k, m = [(sl[0] + sr[0]) / 2, (sl[1] + sr[1]) / 2], w = S([0, 0, 0]), body = smooth([m[0] - half, m[1], neck[0], neck[1] + 0.025 * k, m[0] + half, m[1], m[0] + half * 0.86, m[1] + 0.13 * k, w[0] + waist, w[1] - 0.05 * k, w[0] + waist, w[1] + 0.025 * k, w[0] - waist, w[1] + 0.025 * k, w[0] - waist, w[1] - 0.05 * k, m[0] - half * 0.86, m[1] + 0.13 * k], 5);
  bone(c, S([0, 0.36, 0]), S([0, 0.44, 0.01]), S([0, 0.52, 0.015]), 0.07, 0.06, look.skin, k); fill(c, body, PAPER); fill(c, body, look.suit, 0.85); c.save(); c.beginPath(); c.moveTo(body[0], body[1]); for (let i = 2; i < body.length; i += 2) c.lineTo(body[i], body[i + 1]); c.closePath(); c.clip(); for (let i = 0; i < 3; i++) line(c, [m[0] + half * (0.25 + i * 0.3), m[1] - 8, w[0] + waist * (0.35 + i * 0.3), w[1] + 10], 0.05 * k, look.suit, 0.55); c.restore(); line(c, body.slice(0, Math.round(body.length * 0.62)), 1.9, INK, 0.8); line(c, [w[0] - waist, w[1], w[0] + waist, w[1]], 0.05 * k, INK, 0.85);
  head(c, S, k, f.yaw, look, mood); arms.filter((a) => a.z >= -0.02).forEach((a) => a.go());
}
function head(c: Pen, S: See, k: number, yaw: number, look: Look, mood: number): void {
  const h = S([0, 0.63, 0.02]), front = Math.cos(yaw), rx = 0.082 * k, ry = 0.112 * k, H = look.hair, on = (x: number, y: number, z: number): [number, number, number] => S([x, 0.63 + y, 0.02 + z]);
  if (look.kind === 'knot' || look.kind === 'tail') { const b = on(0, look.kind === 'knot' ? 0.12 : 0.02, -0.11); if (b[2] < 0) { fill(c, ring(b[0], b[1], 0.05 * k, 0.046 * k, 16), H); if (look.kind === 'tail') { const t = on(0, -0.2, -0.15); fill(c, limb(smooth([b[0], b[1], (b[0] + t[0]) / 2, (b[1] + t[1]) / 2 - 5, t[0], t[1]], 5, false), 0.07 * k, 0.015 * k), H); } } }
  const face = smooth([h[0] - rx, h[1] - 0.02 * k, h[0] - rx * 0.86, h[1] + ry * 0.45, h[0], h[1] + ry, h[0] + rx * 0.86, h[1] + ry * 0.45, h[0] + rx, h[1] - 0.02 * k, h[0] + rx * 0.7, h[1] - ry * 0.85, h[0], h[1] - ry, h[0] - rx * 0.7, h[1] - ry * 0.85], 5); fill(c, face, PAPER); fill(c, face, look.skin, 0.72); line(c, face.slice(0, 40), 1.7, INK, 0.75);
  if (look.kind === 'bob') { for (const s of [-1, 1]) { const q = on(s * 0.085, -0.03, -0.02); fill(c, ring(q[0], q[1], 0.032 * k, 0.095 * k, 14), H); } }
  // The hair is a cap that lies on the back of the head: from behind one sees nothing else.
  const b = on(0, 0.035, -0.045); fill(c, ring(b[0], b[1] - (front > 0 ? 0.03 * k : 0), 0.095 * k, (front > 0 ? 0.068 + 0.02 * (1 - front) : 0.115) * k, 24), H); if (front > 0.1) fill(c, smooth([h[0] - rx * 1.06, h[1] - 0.005 * k, h[0] - rx * 0.8, h[1] - ry * 1.02, h[0], h[1] - ry * 1.16, h[0] + rx * 0.8, h[1] - ry * 1.02, h[0] + rx * 1.06, h[1] - 0.005 * k, h[0] + rx * 0.7, h[1] - ry * 0.55, h[0], h[1] - ry * 0.68, h[0] - rx * 0.7, h[1] - ry * 0.5], 4), H); line(c, [b[0] - 0.05 * k, b[1] - 0.05 * k, b[0] + 0.02 * k, b[1] - 0.075 * k], 2, '#ffffff', 0.55);
  if (front > 0.15) { for (const s of [-1, 1]) { const q = on(s * 0.036, -0.004, 0.075); line(c, [q[0] - 0.015 * k, q[1], q[0], q[1] + 0.006 * k, q[0] + 0.015 * k, q[1] - 0.001 * k], 2.2, INK, 0.9); } const m = on(0, -0.066, 0.075); line(c, [m[0] - 0.018 * k, m[1] - (mood > 0 ? 0.006 * k : 0), m[0], m[1] + (mood > 0 ? 0.005 * k : 0), m[0] + 0.018 * k, m[1] - (mood > 0 ? 0.006 * k : 0)], 3, '#d8474f', 0.95); }
  if (look.kind === 'knot' && front > 0) { const t = on(0, 0.15, -0.05); fill(c, ring(t[0], t[1], 0.045 * k, 0.042 * k, 16), H); }
}
/** The one who lifts: stands behind her, arms up at her waist. */
export function partner(c: Pen, cam: Cam, f: Frame, look: Look): void {
  const ga = c.globalAlpha, k = cam.k, z = -0.3, S: See = (p) => { const q = put(cam, p[0], 1.02 + p[1], p[2] + z); return [q[0], q[1], p[2] + z]; }, hand = Math.min(f.waist + f.up, 2.12) - 1.02, reach = Math.min(1, f.lift); c.globalAlpha = ga * Math.min(1, reach * 2);
  for (const s of [-1, 1]) { const a = S([s * 0.09, 0, 0]), b = S([s * 0.13, -0.5, 0.04]), d = S([s * 0.14, -1, 0]), l = limb(smooth([a[0], a[1], b[0], b[1], d[0], d[1]], 5, false), 0.17 * k, 0.1 * k); fill(c, l, PAPER); fill(c, l, '#8d93a3', 0.8); line(c, l.slice(0, 20), 1.8, INK, 0.75); fill(c, ring(d[0] + s * 4, d[1], 0.06 * k, 0.025 * k, 12), INK); }
  const T = [S([-0.21, 0.42, 0]), S([0.21, 0.42, 0]), S([0.14, 0, 0]), S([-0.14, 0, 0])], t = smooth([T[0][0], T[0][1], T[1][0], T[1][1], T[2][0], T[2][1], T[3][0], T[3][1]], 5); fill(c, t, PAPER); fill(c, t, look.suit, 0.85); line(c, t.slice(0, 26), 1.9, INK, 0.8);
  const n = S([0, 0.42, 0]), m = S([0, 0.5, 0]), o = S([0, 0.58, 0]); bone(c, n, m, o, 0.09, 0.08, look.skin, k); head(c, S, k * 1.06, 0.1, look, 1);
  for (const s of [-1, 1]) { const a = S([s * 0.2, 0.4, 0]), h = S([s * 0.13, Math.max(0.1, hand), 0.2]), e = S([s * 0.34, (0.4 + Math.max(0.1, hand)) / 2, 0.08]); bone(c, a, e, h, 0.075, 0.045, look.skin, k); } c.globalAlpha = ga;
}

// ───────── What the choreographer wants, drawn behind her ─────────

/** ok: the skirt is inside. on: 0 to 1, how clearly it shows. over: only the lines, on top of the cloth. */
export function wanted(c: Pen, cam: Cam, m: Move, f: Frame, L: number, ok: boolean, on: number, over = false): void {
  const ga = c.globalAlpha, y = f.waist + f.up, tint = ok ? MINT : LEMON, edge = ok ? '#2f8a78' : '#c9992a', w = ok ? 4.5 : 3; c.globalAlpha = ga * on; const dash = (p: Path): void => { if (ok) { line(c, p, w, edge, 1); return; } for (let i = 0; i + 3 < p.length; i += 4) line(c, [p[i], p[i + 1], p[i + 2], p[i + 3]], w, edge, 0.95); }, way = (a: P3, b: P3, n = 24): Path => Array.from({ length: n + 1 }, (_v, i) => put(cam, a[0] + ((b[0] - a[0]) * i) / n, a[1] + ((b[1] - a[1]) * i) / n, a[2] + ((b[2] - a[2]) * i) / n)).flat();
  if (m.k === 'spin' || m.k === 'leap') for (const s of [-1, 1]) { const r = L * 1.12, pt = (g: number, q = r): P3 => [s * (WAIST + Math.sin((g * Math.PI) / 180) * q), y - Math.cos((g * Math.PI) / 180) * q, 0], p: Path = [...put(cam, s * WAIST, y, 0)]; for (let i = 0; i <= 12; i++) { const v = pt(m.lo + ((m.hi - m.lo) * i) / 12); p.push(...put(cam, v[0], v[1], v[2])); } fill(c, p, tint, 0.75); dash(way([s * WAIST, y, 0], pt(m.lo))); dash(way([s * WAIST, y, 0], pt(m.hi))); }
  else if (m.k === 'kneel') { const disc = (cm: number): Path => Array.from({ length: 73 }, (_v, i) => put(cam, Math.cos((i / 72) * TAU) * (cm / 200), 0, Math.sin((i / 72) * TAU) * (cm / 200))).flat(), a = disc(m.lo), b = disc(m.hi), back = Array.from({ length: a.length / 2 }, (_v, i) => [a[a.length - 2 - i * 2], a[a.length - 1 - i * 2]]).flat(); if (!over) fill(c, [...b, ...back], tint, 0.6); dash(a); dash(b); }
  else if (m.k === 'stop') { const at = (g: number, r: number): [number, number] => { const a = Math.PI * 0.5 - (g * Math.PI) / 180, R = r + (g / 360) * 0.12; return put(cam, Math.cos(a) * R, 0, Math.sin(a) * R); }, arc = (g0: number, g1: number, r: number): Path => Array.from({ length: 41 }, (_v, i) => at(g0 + ((g1 - g0) * i) / 40, r)).flat(), A = arc(m.lo, m.hi, 0.5), Z = arc(m.hi, m.lo, 0.66); dash(arc(0, m.lo, 0.58)); fill(c, [...A, ...Z], tint, 0.75); line(c, [...A, ...Z], w, edge, 0.95, true); const g = (f.twist * 180) / Math.PI, h = at(g, 0.58), o = at(0, 0.3); if (g > 1) { line(c, arc(0, g, 0.58), 5, CORAL, 0.9); fill(c, ring(h[0], h[1], 9, 7, 14), CORAL); line(c, ring(h[0], h[1], 9, 7, 14), 2, INK, 0.8, true); } else line(c, [o[0], o[1], ...at(0, 0.6)], 3, CORAL, 0.8); }
  else { const X = 0.72, a = y - m.lo / 100, b = y - m.hi / 100; for (const s of [-1, 1]) { const p = [...put(cam, s * 0.2, a, 0), ...put(cam, s * X, a, 0), ...put(cam, s * X, b, 0), ...put(cam, s * 0.2, b, 0)]; fill(c, p, tint, 0.55); dash(way([s * 0.2, a, 0], [s * X, a, 0])); dash(way([s * 0.2, b, 0], [s * X, b, 0])); } }
  c.globalAlpha = ga;
}
/** The soft grey stroke under her feet. */
export function shadow(c: Pen, cam: Cam, f: Frame, r: number): void { const p = put(cam, 0, 0, 0), k = 1 / (1 + f.up * 0.8); for (let i = 0; i < 3; i++) fill(c, ring(p[0] + i * 6 - 6, p[1] + 2, (0.16 + r * 0.75) * cam.k * k * (1 - i * 0.2), (0.16 + r * 0.75) * cam.k * Math.sin(cam.tilt) * k * (1 - i * 0.2), 30), GREY, 0.28); }
export { put };
