// Every picture of the inn, painted here unless a file of the same name lies in assets/. Folded and cut like a model of stiff paper:
// everything is made of flat facets, each one lit by the way it faces; no lines, no gradients.

import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { both, Brush, circle, hex, lit, mix, poly, rect, stick, without, type RGB, type Shape } from './brush';
import { FILES } from './pictures';

interface Pic { size: [number, number]; sharp?: number; draw: (b: Brush) => void }
export const PICS: Record<string, Pic> = {};
const at = (w: number, h: number, draw: (b: Brush) => void, sharp?: number): Pic => ({ size: [w, h], sharp: sharp, draw: draw });
const NIGHT = '#23405a', SEA = '#3f9aa6', SAND = '#f3dcae', CORAL = '#ee6c4d', BRICK = '#a8432f', LAMP = '#ffc857', WOOD = '#9a6240', PLASTER = '#fbf0da', INK = '#1d2b3a';
const LX = -0.55, LY = 0.83, two = (f: (q: number) => void): void => { f(-1); f(1); };
const flat = (b: Brush, s: Shape, c: string | RGB, a = 1): void => { b.fill(s, c, { alpha: a }); };

/** A convex shape cut like a stone: a flat front, and around it slanting sides that catch the light or lie in the shade. */
function cut(b: Brush, p: number[], c: string, o: { in?: number; lift?: number; hard?: number } = {}): void {
  const n = p.length / 2, base = hex(c), k = o.in ?? 0.62; let mx = 0, my = 0, area = 0; for (let i = 0; i < n; i++) { mx += p[i * 2] / n; my += p[i * 2 + 1] / n; const j = (i + 1) % n; area += p[i * 2] * p[j * 2 + 1] - p[j * 2] * p[i * 2 + 1]; } const q = p.map((v, i) => (i % 2 ? my + (v - my) * k + (o.lift ?? 0) : mx + (v - mx) * k)), way = area > 0 ? 1 : -1;
  b.fill(poly(p), base); for (let i = 0; i < n; i++) { const j = (i + 1) % n, ax = p[i * 2], ay = p[i * 2 + 1], bx = p[j * 2], by = p[j * 2 + 1], l = Math.hypot(bx - ax, by - ay) || 1, light = ((by - ay) * way * LX + (ax - bx) * way * LY) / l; b.fill(poly([ax, ay, bx, by, q[j * 2], q[j * 2 + 1], q[i * 2], q[i * 2 + 1]]), lit(base, light * (light > 0 ? 0.3 : 0.42) * (o.hard ?? 1)), { over: true }); }
  b.fill(poly(q), lit(base, 0.05), { over: true });
}
/** Regular corners around a point, for `cut`. */
const ring = (x: number, y: number, rx: number, ry: number, n: number, from = 0): number[] => Array.from({ length: n * 2 }, (_, i) => { const a = from + (Math.floor(i / 2) / n) * Math.PI * 2; return i % 2 ? y + Math.sin(a) * ry : x + Math.cos(a) * rx; }), box = (x: number, y: number, w: number, h: number): number[] => [x - w / 2, y - h / 2, x + w / 2, y - h / 2, x + w / 2, y + h / 2, x - w / 2, y + h / 2];
const chance = (i: number, j: number, s: number): number => { let h = (Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(s, 1274126177)) | 0; h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
/** A crumpled sheet: uneven triangles of about `size`, each one colour. */
function sheet(size: number, seed: number, amp: number, base: (x: number, y: number) => RGB): (x: number, y: number) => RGB {
  const vx = (i: number, j: number): number => (i + (chance(i, j, seed) - 0.5) * 0.7) * size, vy = (i: number, j: number): number => (j + (chance(i, j, seed + 1) - 0.5) * 0.7) * size, vz = (i: number, j: number): number => chance(i, j, seed + 2);
  let t: number[] = [], c: RGB = [0, 0, 0]; const inside = (x: number, y: number, q: number[]): boolean => { const s = (a: number, d: number): number => (q[d] - q[a]) * (y - q[a + 1]) - (q[d + 1] - q[a + 1]) * (x - q[a]), u = s(0, 2), v = s(2, 4), w = s(4, 0); return (u >= 0 && v >= 0 && w >= 0) || (u <= 0 && v <= 0 && w <= 0); };
  return (x, y) => {
    if (t.length && inside(x, y, t)) return c; const I = Math.floor(x / size), J = Math.floor(y / size);
    for (let j = J - 1; j <= J + 1; j++) for (let i = I - 1; i <= I + 1; i++) for (const m of (i + j) % 2 ? [[0, 0, 1, 0, 0, 1], [1, 0, 1, 1, 0, 1]] : [[0, 0, 1, 0, 1, 1], [0, 0, 1, 1, 0, 1]]) {
      const q: number[] = [], z: number[] = []; for (let k = 0; k < 6; k += 2) { q.push(vx(i + m[k], j + m[k + 1]), vy(i + m[k], j + m[k + 1])); z.push(vz(i + m[k], j + m[k + 1])); } if (!inside(x, y, q)) continue;
      const ax = q[2] - q[0], ay = q[3] - q[1], az = (z[1] - z[0]) * size, bx = q[4] - q[0], by = q[5] - q[1], bz = (z[2] - z[0]) * size, nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx, l = Math.hypot(nx, ny, nz) || 1, s = nz < 0 ? -1 : 1, k = (s * (nx * LX + ny * LY)) / l; t = q; c = lit(base((q[0] + q[2] + q[4]) / 3, (q[1] + q[3] + q[5]) / 3), k * amp); return c;
    }
    return c;
  };
}

// ───────── outside: four seasons over the bay ─────────
const SKY: [string, string, string, string, string][] = [['#8fb6c6', '#e4e4dc', '#4d8fa3', '#e9eef0', '#7f98a4'], ['#9fd0cf', '#fbe0c8', '#46a3a8', '#8fb56a', '#e79aa6'], ['#5fbcd0', '#fdeab8', '#2f9fb4', '#5c9a5a', '#3f7f58'], ['#e8a06a', '#fbdc9c', '#4a8ea0', '#c9743f', '#a8432f']];
SKY.forEach(([top, low, sea, hill, far], i) => { PICS['sky' + i] = at(1700, 760, (b) => {
  const T = hex(top), L = hex(low), S = hex(sea), D = hex(NIGHT); b.wash(sheet(150, 3 + i, 0.09, (_x, y) => mix(L, T, (y + 20) / 340))); const sun = ring(560, 210, 62, 62, 9, 0.2); cut(b, sun, i === 0 ? '#fdf6e0' : i === 3 ? '#fbe08a' : '#fff0b0', { hard: 0.3 });
  b.fill(poly([200, -20, 330, 40, 420, 10, 540, 74, 660, 16, 850, 30, 850, -60, 200, -60]), sheet(70, 21, 0.3, () => mix(hex(far), L, 0.35))); b.fill((_x, y) => y + 24, sheet(92, 31 + i, 0.2, (_x, y) => mix(S, D, (-y - 20) / 460)));
  b.fill(poly([-850, 60, -640, 96, -380, 20, 60, 10, 250, -110, 380, -250, 470, -390, -850, -390]), sheet(86, 41, 0.34, (_x, y) => mix(hex(hill), D, (-y - 20) / 640)));
  for (const [x, y, z] of [[400, -190, 1], [330, -120, 0.7], [-800, 60, 1.2]] as const) { cut(b, box(x, y - 26 * z, 10 * z, 34 * z), WOOD); for (let k = 0; k < 3; k++) cut(b, [x - (44 - k * 11) * z, y + k * 26 * z, x + (44 - k * 11) * z, y + k * 26 * z, x, y + (48 + k * 26) * z], i === 0 ? '#dfe8e8' : i === 1 ? '#f0a7b2' : i === 2 ? '#3f7f58' : '#d9572f', { in: 0.4 }); }
}, 0.8); });
/** The roof and the rock the inn stands on. */
PICS.roof = at(920, 150, (b) => { b.fill(poly([-452, -66, 452, -66, 380, 62, -360, 62]), sheet(58, 5, 0.5, (_x, y) => mix(hex(BRICK), hex('#7a2f2a'), (40 - y) / 160))); cut(b, [-456, -74, 456, -74, 440, -56, -440, -56], '#7a2f2a', { in: 0.9 }); cut(b, [-366, 56, 386, 56, 376, 72, -356, 72], '#c9573a', { in: 0.9 }); cut(b, box(250, 52, 52, 40), '#c9a07a'); });
PICS.rock = at(960, 150, (b) => { b.fill(poly([-440, 74, 440, 74, 470, 20, 440, -75, -470, -75, -460, 10]), sheet(64, 8, 0.4, (_x, y) => mix(hex('#8f8578'), hex(NIGHT), (60 - y) / 190))); });

// ───────── rooms ─────────
const PAPERS = ['#d9775c', '#e6bd74', '#6fa89a', '#8c9e62', '#b0708a', '#6f9cbc'];
PAPERS.forEach((c, i) => { PICS['room' + i] = at(140, 130, (b) => {
  b.wash(sheet(72, 11 + i * 5, 0.16, (_x, y) => lit(hex(c), y > 30 ? 0.05 : -0.04))); const d = lit(hex(c), -0.22); for (let k = 0; k < 5; k++) { const x = -56 + k * 28; if (i % 3 === 0) flat(b, poly([x, 14, x + 7, 22, x, 30, x - 7, 22]), d, 0.5); else if (i % 3 === 1) flat(b, rect(x, 8, 5, 104), d, 0.35); else { flat(b, poly([x - 8, 34, x + 8, 34, x, 46]), d, 0.45); flat(b, poly([x + 6, 6, x + 22, 6, x + 14, 18]), d, 0.45); } }
  flat(b, rect(0, 61, 140, 8), lit(hex(c), -0.45)); for (let k = 0; k < 5; k++) flat(b, poly([-70 + k * 28, -65, -42 + k * 28, -65, -36 + k * 24, -43, -60 + k * 24, -43]), lit(hex('#b98255'), k % 2 ? 0.02 : 0.12)); flat(b, rect(0, -42, 140, 3), lit(hex(c), -0.4));
}, 1.5); });
/** What a room has beside its bed: the sea in the window, a stove, the bath of the top floor, or only a shelf. */
PICS.sea = at(90, 80, (b) => { cut(b, box(0, 4, 78, 62), WOOD, { in: 0.86 }); const s = rect(0, 4, 66, 50); b.fill(s, '#bfe3e2'); b.fill(both(s, (_x, y) => y + 1), sheet(20, 4, 0.3, () => hex(SEA))); cut(b, [4, 0, 22, 0, 16, -8, 8, -8], PLASTER); cut(b, [12, 1, 12, 20, 25, 3], '#fff', { in: 0.4 }); flat(b, rect(0, 4, 4, 50), WOOD); });
PICS.stove = at(70, 96, (b) => { cut(b, box(6, 26, 12, 46), '#3a4552'); cut(b, [-26, -40, 26, -40, 30, -4, 20, 10, -20, 10, -30, -4], '#3a4552', { in: 0.72 }); cut(b, box(0, -18, 26, 22), '#ff8a3c', { in: 0.6 }); flat(b, poly([-8, -28, 8, -28, 5, -16, 0, -8, -5, -16]), LAMP); two((q) => cut(b, box(q * 20, -43, 8, 9), '#2a333e')); });
PICS.bath = at(100, 80, (b) => { cut(b, [-40, -36, 40, -36, 46, 2, -46, 2], '#c98f56', { in: 0.8 }); for (const x of [-24, 0, 24]) flat(b, rect(x, -17, 2, 36), '#8a5a34', 0.6); flat(b, rect(0, -8, 88, 5), '#6b4a34'); cut(b, [-46, 2, 46, 2, 36, 10, -36, 10], '#8fd4d4', { in: 0.7 }); for (const x of [-18, 6, 24]) flat(b, poly([x, 14, x + 7, 22, x, 32, x - 5, 22]), '#ffffff', 0.75); });
PICS.shelf = at(70, 60, (b) => { cut(b, box(0, -8, 56, 6), WOOD); cut(b, [-22, -5, -10, -5, -8, 8, -13, 16, -19, 16, -24, 8], '#6fa89a'); cut(b, box(6, 4, 8, 18), CORAL); cut(b, box(15, 2, 7, 14), PLASTER); });
PICS.futon = at(100, 34, (b) => { cut(b, [-46, -14, 46, -14, 42, 2, -42, 2], PLASTER, { in: 0.8 }); cut(b, [-14, -8, 46, -8, 42, 9, -14, 9], '#6f9cbc', { in: 0.8 }); cut(b, box(-32, 4, 22, 12), '#ffffff'); });
// Walls: plaster over bricks, with a lighter cut edge. When one falls, its two ends stay.
const bricks = (b: Brush, s: Shape): void => { b.fill(s, (x, y) => { const j = Math.floor(y / 9), i = Math.floor((x + (j % 2) * 9) / 18); return lit(hex('#c9573a'), (chance(i, j, 3) - 0.5) * 0.35); }); };
PICS.wall = at(22, 132, (b) => { cut(b, box(0, 0, 18, 132), PLASTER, { in: 0.5 }); cut(b, box(0, 61, 22, 9), '#c98f56'); cut(b, box(0, -61, 22, 9), '#c98f56'); }, 1.5);
PICS.stub = at(34, 132, (b) => { cut(b, [-9, 66, 9, 66, 9, 50, 3, 42, -2, 48, -9, 40], PLASTER); bricks(b, poly([-6, 58, 7, 60, 7, 51, 2, 46, -6, 48])); cut(b, [-9, -66, 9, -66, 9, -56, 1, -51, -9, -57], PLASTER); }, 1.5);
PICS.floor = at(150, 20, (b) => { cut(b, box(0, 0, 150, 15), '#c98f56', { in: 0.9 }); for (const x of [-50, 0, 50]) flat(b, rect(x, 0, 2, 13), '#8a5a34'); }, 1.5);
PICS.hole = at(150, 150, (b) => { cut(b, [-75, 67, -34, 67, -28, 74, -36, 83, -75, 83].map((v, i) => (i % 2 ? v - 75 : v)), '#c98f56', { in: 0.8 }); cut(b, [75, 67, 32, 67, 38, 75, 28, 83, 75, 83].map((v, i) => (i % 2 ? v - 75 : v)), '#c98f56', { in: 0.8 }); two((q) => cut(b, [q * 15 - 3, -68, q * 15 + 3, -68, q * 13 + 3, 22, q * 13 - 3, 22], WOOD)); for (let y = -56; y < 20; y += 16) cut(b, box(0, y, 30, 5), '#c98f56'); }, 1.5);
for (let i = 0; i < 4; i++) PICS['chunk' + i] = at(40, 40, (b) => { cut(b, ring(0, 0, 15 - i, 13, 5 + (i % 2), i), i % 2 ? '#c9573a' : PLASTER); });
PICS.dust = at(80, 60, (b) => { cut(b, ring(-14, -4, 22, 17, 7), '#eadfc8', { hard: 0.6 }); cut(b, ring(14, 2, 21, 18, 6, 0.4), '#f6eddb', { hard: 0.6 }); });
PICS.shut = at(90, 80, (b) => { for (const a of [-1, 1]) cut(b, [-34, a * 22 - 6, -30, a * 22 + 6, 34, -a * 22 + 6, 30, -a * 22 - 6], '#c98f56'); cut(b, [-10, -30, 10, -30, 14, -10, -14, -10], '#8fa6b0'); });

// ───────── people ─────────
interface Look { skin: string; hair: string; coat: string; hat?: string; more?: string; old?: boolean; small?: number; long?: boolean }
const SKIN = ['#f1bd94', '#c98a5e', '#8f5a3c'], HAIR = ['#33333f', '#6b3f2a', '#c9c3b8', '#a8432f'];
/** Somebody standing, seen from the front, about 100 high. */
function person(b: Brush, p: Look): void {
  const coat = lit(hex(p.coat), -0.2), dark = '#' + coat.map((v) => Math.round(v).toString(16).padStart(2, '0')).join(''); two((q) => cut(b, box(q * 10, -45, 12, 11), INK)); two((q) => cut(b, [q * 17, -4, q * 26, -8, q * 30, -26, q * 21, -29], dark)); cut(b, [-26, -40, 26, -40, 21, -6, 13, 3, -13, 3, -21, -6], p.coat, { in: 0.6 }); if (p.long) two((q) => cut(b, [q * 12, 34, q * 25, 32, q * 29, 4, q * 22, -8, q * 15, -2], p.hair));
  cut(b, [-17, 3, 17, 3, 23, 20, 18, 36, -18, 36, -23, 20], p.skin, { in: 0.76, hard: 0.7 }); if (p.hair) { cut(b, [-23, 20, -17, 27, 17, 29, 23, 20, 21, 38, 9, 46, -9, 46, -21, 38], p.hair, { in: 0.55 }); }
  two((q) => { flat(b, poly([q * 8, 13, q * 8 + 2.6, 17, q * 8, 21, q * 8 - 2.6, 17]), INK); flat(b, poly([q * 15 - 4, 10, q * 15 + 4, 10, q * 15, 14]), CORAL, 0.5); }); flat(b, poly([-4, 9, 4, 9, 0, 6]), '#8a3a30'); if (p.old) flat(b, poly([-9, 9, 9, 9, 6, 3, 0, 5, -6, 3]), '#e9e6de');
}
const extra: Record<string, (b: Brush, p: Look) => void> = {
  straw: (b) => { cut(b, [-34, 30, 34, 30, 12, 50, -12, 50], '#e6bd74', { in: 0.5 }); cut(b, [-22, -2, 22, -2, 18, 4, -18, 4], '#3f7f58'); }, book: (b) => { cut(b, [-22, -30, 0, -34, 0, -16, -22, -12], PLASTER); cut(b, [22, -30, 0, -34, 0, -16, 22, -12], '#ffffff'); two((q) => b.fill(without(circle(q * 8, 17, 7), circle(q * 8, 17, 5)), INK)); cut(b, ring(0, 48, 9, 7, 6), '#33333f'); },
  tea: (b) => { cut(b, [-20, -34, 20, -34, 20, -14, -20, -14], '#6b8f4a'); flat(b, poly([-6, -24, 0, -18, 6, -24, 0, -30]), PLASTER); cut(b, [-25, 34, 25, 34, 20, 42, -20, 42], CORAL); }, flower: (b) => { for (const [x, y] of [[-18, 38], [-6, 45], [10, 44], [20, 36]]) cut(b, ring(x, y, 7, 7, 5), '#f6a7b8'); cut(b, box(0, -22, 40, 6), '#fbe3a0'); }, wed: (b) => { cut(b, [-21, 36, 21, 36, 26, 48, 0, 54, -26, 48], '#ffffff'); cut(b, box(0, -14, 10, 22), LAMP); },
  rain: (b, p) => { cut(b, [-27, 22, -20, 6, -26, 40, 0, 54, 26, 40, 20, 6, 27, 22, 22, 44, 0, 50, -22, 44], p.coat); cut(b, [-26, 24, -16, 38, 0, 42, 16, 38, 26, 24, 24, 44, 0, 54, -24, 44], p.coat); cut(b, ring(24, -10, 4, 7, 6), '#8fd4d4'); }, swim: (b) => { b.fill(without(poly(ring(0, -24, 34, 15, 10)), poly(ring(0, -20, 20, 6, 8))), (x) => hex(Math.floor((x + 40) / 13) % 2 ? '#ffffff' : CORAL)); }, band: (b) => { cut(b, box(0, 30, 46, 9), '#ffffff'); cut(b, [22, 30, 34, 38, 32, 24], '#ffffff'); cut(b, [-5, -40, 5, -40, 5, 2, -5, 2], PLASTER); },
  case: (b) => { cut(b, box(22, -36, 26, 20), '#8a5a34'); cut(b, box(22, -24, 10, 5), INK); cut(b, [-24, 34, 24, 34, 16, 48, -14, 48], '#5d6b78'); }, beret: (b, p) => { cut(b, [-27, 36, 20, 34, 26, 42, 6, 52, -22, 48], p.more ?? CORAL); cut(b, box(24, -14, 5, 30), WOOD); cut(b, ring(24, 4, 5, 6, 5), LAMP); }, stage: (b) => { two((q) => flat(b, poly([q * 8 - 5, 24, q * 8 + 5, 24, q * 12, 34, q * 8, 28]), CORAL)); cut(b, [-22, 38, -24, 56, -10, 46, 0, 60, 10, 46, 24, 56, 22, 38], LAMP); flat(b, poly([-22, -16, 0, -8, 22, -16, 0, -24]), LAMP); },
  scarf: (b) => { cut(b, [-22, -4, 22, -4, 19, 6, -19, 6], CORAL); cut(b, [6, -4, 17, -4, 19, -28, 8, -28], CORAL); cut(b, [-23, 30, 23, 30, 17, 50, -17, 50], '#6f9cbc'); cut(b, ring(0, 52, 6, 6, 6), '#ffffff'); }, cap: (b, p) => { cut(b, [-24, 32, 24, 32, 20, 46, -20, 46], p.more ?? NIGHT); cut(b, [-26, 28, 26, 28, 22, 34, -22, 34], INK); flat(b, poly([-5, 39, 0, 45, 5, 39, 0, 34]), LAMP); }, bun: (b, p) => { cut(b, ring(0, 50, 10, 8, 7), p.hair); cut(b, box(0, 45, 24, 4), CORAL); }, drum: (b) => { cut(b, box(0, 31, 46, 8), CORAL); cut(b, ring(0, -24, 22, 17, 9), PLASTER, { in: 0.7 }); cut(b, box(0, -41, 38, 5), BRICK); two((q) => flat(b, stick(q * 30, -8, q * 14, -20, 2), WOOD)); },
};
const KINDS: [string, string[]][] = [['straw', ['#5b7f95', '#7a6a54', '#4d6b58']], ['book', ['#6f8fb0', '#a9a08c', '#55708f']], ['tea', ['#b98255', '#8c6f4a', '#a8623f']], ['flower', ['#e79aa6', '#c9b0d8', '#f0b48c']], ['wed', ['#c9372f', '#33405a', '#b0384a']], ['rain', ['#f2c23c', '#6fa89a', '#e58a4a']], ['swim', ['#4fb0c0', '#f0b84c', '#ee8a7a']], ['band', ['#2f5f9a', '#c9473a', '#2f7f78']], ['case', ['#7d8f6a', '#9a8a78', '#5f7f9a']], ['beret', ['#d98a4a', '#7f9a7a', '#8f6f9a']], ['stage', ['#8a3a6a', '#2f7f8f', '#c9473a']], ['scarf', ['#55708f', '#8f4a3f', '#5a7a5f']]];
KINDS.forEach(([what, coats], k) => coats.forEach((c, v) => { PICS[`k${k}-${v}`] = at(84, 124, (b) => { const p: Look = { skin: SKIN[(k + v) % 3], hair: HAIR[(k * 2 + v) % 4], coat: c, long: (k + v) % 3 === 1, more: v % 2 ? '#3f7f58' : CORAL }; person(b, p); extra[what](b, p); }, 2); }));
/** Those who come back. */
const BACK: [string, Look][] = [['cap', { skin: SKIN[1], hair: HAIR[2], coat: '#4f6f86', old: true, more: '#3f7f58' }], ['tea', { skin: SKIN[0], hair: HAIR[0], coat: '#3f7f58' }], ['beret', { skin: SKIN[2], hair: HAIR[0], coat: '#f0b84c', more: '#b0384a', long: true }], ['wed', { skin: SKIN[0], hair: HAIR[1], coat: '#23405a' }], ['drum', { skin: SKIN[1], hair: HAIR[0], coat: '#c9372f' }], ['stage', { skin: SKIN[0], hair: HAIR[3], coat: '#4a2f5f', old: true }], ['cap', { skin: SKIN[2], hair: HAIR[2], coat: '#ffffff', more: '#ffffff' }], ['bun', { skin: SKIN[0], hair: HAIR[2], coat: '#8f6f9a' }]];
BACK.forEach(([what, p], i) => { PICS['r' + i] = at(84, 124, (b) => { person(b, p); extra[what](b, p); }, 2.5); });
/** The innkeeper, with the hammer. */
PICS.keeper = at(120, 130, (b) => { const p: Look = { skin: SKIN[1], hair: HAIR[1], coat: '#2f7f78' }; person(b, p); cut(b, [-22, 30, 22, 30, 18, 42, -18, 42], LAMP); cut(b, [-15, -40, 15, -40, 13, -10, -13, -10], PLASTER); cut(b, box(36, -12, 7, 52), WOOD); cut(b, box(36, 18, 34, 18), '#8fa6b0'); }, 2.5);

// ───────── signs and small things ─────────
const icon = (draw: (b: Brush) => void): Pic => at(80, 80, draw, 2);
PICS.hammer = icon((b) => { cut(b, [-22, -30, -14, -34, 12, 8, 4, 12], WOOD); cut(b, [-14, 16, 8, 34, 30, 8, 14, -8], '#8fa6b0', { in: 0.7 }); });
PICS['v-sea'] = icon((b) => { cut(b, [-34, -18, 34, -18, 34, 4, 20, 14, 8, 2, -6, 14, -20, 2, -34, 10], SEA, { in: 0.6 }); cut(b, [-2, 10, -2, 34, 18, 12], '#ffffff'); }); PICS['v-stove'] = icon((b) => { cut(b, [-20, -28, 20, -28, 26, -4, 12, 12, 6, 32, -8, 12, -18, 18, -26, -4], CORAL); cut(b, [-10, -26, 10, -26, 12, -10, 0, 8, -12, -10], LAMP); }); PICS['v-bath'] = icon((b) => { cut(b, [-26, -28, 26, -28, 32, 2, -32, 2], '#c98f56', { in: 0.7 }); for (const x of [-14, 2, 18]) cut(b, [x, 8, x + 7, 18, x, 32, x - 6, 20], '#8fd4d4'); });
PICS.night = icon((b) => { b.fill(without(poly(ring(0, 0, 24, 24, 9)), poly(ring(12, 6, 21, 21, 9))), hex('#e0a838')); }); PICS.coin = icon((b) => { cut(b, ring(0, 0, 25, 25, 9, 0.2), '#e8b23c'); flat(b, rect(0, 0, 11, 11), '#8a5a1c'); }); PICS.rooms = icon((b) => { cut(b, [-28, -28, 28, -28, 28, 6, -28, 6], CORAL, { in: 0.7 }); cut(b, [-34, 6, 34, 6, 0, 34], BRICK); cut(b, box(0, -16, 14, 22), LAMP); });
PICS.lantern = icon((b) => { cut(b, box(0, 30, 24, 7), INK); cut(b, [-14, -26, 14, -26, 24, -6, 24, 8, 14, 26, -14, 26, -24, 8, -24, -6], '#ff8a5c', { in: 0.6 }); cut(b, box(0, -29, 24, 7), INK); flat(b, poly([-7, -8, 0, 10, 7, -8]), LAMP); }); PICS.calendar = icon((b) => { cut(b, box(0, -2, 52, 58), PLASTER, { in: 0.86 }); cut(b, box(0, 22, 52, 14), CORAL); for (let i = 0; i < 9; i++) flat(b, rect(-15 + (i % 3) * 15, 4 - Math.floor(i / 3) * 12, 8, 7), i === 4 ? CORAL : '#8fa6b0'); });
PICS.mason = icon((b) => { cut(b, [-30, -8, 10, 14, 22, -10], '#8fa6b0'); cut(b, [12, 4, 20, -4, 34, 20, 26, 28], WOOD); for (const [x, y] of [[-18, -26], [10, -26]]) cut(b, box(x, y, 26, 12), '#c9573a'); }); PICS.board = icon((b) => { cut(b, box(-18, -14, 7, 44), WOOD); cut(b, box(18, -14, 7, 44), WOOD); cut(b, box(0, 12, 64, 34), LAMP, { in: 0.84 }); for (const x of [-16, 0, 16]) flat(b, poly([x - 5, 6, x + 5, 6, x, 18]), BRICK); });
PICS.second = icon((b) => { cut(b, [-38, -30, 38, -30, 12, 20, -4, 6, -14, 12], '#6b8f6a'); cut(b, box(4, 10, 30, 22), PLASTER); cut(b, [-16, 20, 24, 20, 4, 38], BRICK); }); PICS.full = at(120, 80, (b) => { cut(b, box(0, 0, 108, 56), '#c98f56', { in: 0.88 }); cut(b, ring(0, 0, 20, 20, 8), CORAL); two((q) => cut(b, box(q * 40, 34, 5, 16), INK)); });
/** What the eight leave on the shelf behind the counter. */
const GIFTS: ((b: Brush) => void)[] = [
  (b) => { cut(b, [-30, -14, 30, -14, 22, -30, -20, -30], WOOD); cut(b, box(0, 6, 4, 40), WOOD); cut(b, [2, -10, 2, 26, 26, -8], PLASTER); }, (b) => { cut(b, [-22, -28, 22, -28, 28, 0, 18, 14, -18, 14, -28, 0], '#6b8f4a'); cut(b, box(0, 20, 26, 9), BRICK); cut(b, [24, -10, 38, 4, 28, 6, 22, 0], '#6b8f4a'); }, (b) => { cut(b, box(0, 0, 66, 50), LAMP, { in: 0.8 }); b.fill(rect(0, 0, 52, 36), sheet(18, 2, 0.4, (_x, y) => (y > 0 ? hex('#bfe3e2') : hex(SEA)))); }, (b) => { two((q) => cut(b, [q * 6, -28, q * 28, -28, q * 30, 0, q * 18, 24, q * 6, 8], q < 0 ? '#c9372f' : '#23405a')); cut(b, box(0, 6, 16, 10), LAMP); },
  (b) => { cut(b, ring(0, -4, 27, 24, 9), PLASTER, { in: 0.7 }); cut(b, box(0, 18, 40, 7), BRICK); two((q) => flat(b, stick(q * 10, 32, q * 30, 6, 2.6), WOOD)); }, (b) => { cut(b, [-26, 20, 26, 20, 22, -12, 0, -32, -22, -12], '#ffffff', { in: 0.7 }); two((q) => cut(b, [q * 6, 4, q * 18, 8, q * 14, -2], CORAL)); cut(b, [-26, 20, -30, 36, 0, 24, 30, 36, 26, 20], LAMP); }, (b) => { cut(b, ring(0, 0, 26, 26, 10), '#c98f56', { in: 0.76 }); cut(b, ring(0, 0, 18, 18, 8), PLASTER); cut(b, [-4, 0, 0, 16, 4, 0], CORAL); cut(b, [-4, 0, 0, -16, 4, 0], NIGHT); }, (b) => { cut(b, box(0, -8, 48, 32), '#8f6f9a', { in: 0.8 }); cut(b, [-24, 8, 24, 8, 0, -12], '#b79ac0'); cut(b, ring(0, -6, 6, 6, 6), CORAL); },
];
GIFTS.forEach((f, i) => { PICS['gift' + i] = icon(f); });
PICS.hand = at(80, 100, (b) => { cut(b, [-14, -44, 18, -44, 26, -14, 20, 2, 4, 4, 2, 40, -8, 44, -14, 38, -14, -4, -26, -8, -24, -22], '#ffffff', { in: 0.7, hard: 0.6 }); }, 2);
PICS.flake = at(20, 20, (b) => { cut(b, ring(0, 0, 7, 7, 6), '#ffffff', { hard: 0.4 }); }); PICS.petal = at(20, 20, (b) => { cut(b, [-7, 0, 0, 5, 8, 2, 1, -5], '#f6a7b8'); }); PICS.leaf = at(24, 24, (b) => { cut(b, [-9, -2, 0, 8, 9, 3, 3, -8], '#e2703a'); }); PICS.drop = at(6, 40, (b) => { flat(b, rect(0, 0, 2.4, 34), '#dff2f2', 0.7); });

export const IMAGES = FILES;
const made: Record<string, boolean> = {};
export const look = (n: string): Brush => { const p = PICS[n], b = new Brush(p.size[0], p.size[1], p.sharp ?? 2); p.draw(b); return b; };
export function ready(ctx: Ctx, name: string): string { if (FILES[name] || made[name]) return name; const b = look(name), s = PICS[name].size; paint(ctx).write(name, b.done(), { width: s[0], height: s[1] }); made[name] = true; return name; }
export function pic(ctx: Ctx, name: string, x: number, y: number, layer: number, scale = 1): Actor { const s = PICS[name].size; return ctx.world.spawn({ x: x, y: y, image: ready(ctx, name), size: { width: s[0] * scale, height: s[1] * scale }, layer: layer }); }
