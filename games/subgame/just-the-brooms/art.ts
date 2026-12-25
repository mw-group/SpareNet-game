// Every picture of Just the Brooms, one name and one function each. All of them are knitted: a drawing is laid on a chart,
// one cell one stitch, and the chart is worked in six yarns. A picture of the same name in PICTURES takes the drawn one's place.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, box, colour, curve, oval } from './draw';
import { LETTERS } from './letters';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};
type P2 = [number, number]; type RGB = [number, number, number]; type Draw = { width: number; height: number; k: number; draw: () => Pic };
const list: Record<string, Draw> = {};
/** The six yarns, and grey for granite. */
const K = '#2b313c', M = '#f6ecdb', B = '#b52a4a', I = '#b9d6e3', D = '#4f7d98', R = '#e6a5ae', G = '#8a949f', YARN = [K, M, B, I, D, R, G];
const rgb = (c: string): RGB => { const q = colour(c); return [q[0], q[1], q[2]]; };
const hash = (x: number, y: number): number => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const snap = (r: number, g: number, b: number, yarn: string[]): string => { let best = yarn[0], least = 9; for (const c of yarn) { const q = colour(c), d = (q[0] - r) ** 2 + (q[1] - g) ** 2 + (q[2] - b) ** 2; if (d < least) { least = d; best = c; } } return best; };
/** Works a chart into V-shaped stitches; `deep` is how dark the gaps between them are. */
function weave(p: Pic, at: (x: number, y: number) => RGB | null, cell: number, row = cell * 0.86, deep = 0.34): Pic {
  const { w, h, k, d } = p, n = k * cell < 18 ? 2 : 1; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let r = 0, g = 0, b = 0, a = 0; for (let q = 0; q < n * n; q++) {
      const ux = (x + ((q % n) + 0.5) / n) / k / cell, cx = Math.floor(ux), u = Math.abs(ux - cx - 0.5) * 2, vy = (y + (Math.floor(q / n) + 0.5) / n) / k / row + 0.5 * u - 0.25, cy = Math.floor(vy), c = at(cx, cy); if (!c) continue; const t = vy - cy, e = Math.min(t, 1 - t) * 2;
      let m = e < 0.42 ? 1 - deep * (1 - e / 0.42) : 1; if (u < 0.18) m *= 1 - deep * 0.55; else if (u > 0.86) m *= 1 - deep * 0.7; else if (t > 0.34 && t < 0.62) m *= 1.05; m *= 0.97 + hash(cx, cy) * 0.06; r += Math.min(1, c[0] * m); g += Math.min(1, c[1] * m); b += Math.min(1, c[2] * m); a++;
    } const i = (y * w + x) * 4, z = n * n; d[i] = r / z; d[i + 1] = g / z; d[i + 2] = b / z; d[i + 3] = a / z;
  } return p;
}
interface How { yarn?: string[]; /** Knits a row of charcoal round it. */ edge?: string | null; k?: number; deep?: number }
/** Lays a drawing on the chart and knits it. */
function knit(name: string, w: number, h: number, cell: number, draw: (p: Pic) => void, o: How = {}): void {
  const k = o.k ?? 2; list[name] = { width: w, height: h, k, draw: () => {
    const row = cell * 0.86, s = 4 / cell, low = new Pic(w, h, s), X = Math.ceil(w / cell), Y = Math.ceil(h / row) + 1, at: (string | null)[] = []; draw(low);
    // The yarn most of a cell's sixteen points ask for; blurred points between two colours do not vote.
    for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++) { const votes = new Map<string, number>(); let none = 0; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const px = Math.min(low.w - 1, x * 4 + i), py = Math.min(low.h - 1, Math.floor((y + (j + 0.5) / 4) * row * s)), q = (py * low.w + px) * 4, v = low.d[q + 3]; if (v < 0.5) { none++; continue; } const r = low.d[q] / v, g = low.d[q + 1] / v, b = low.d[q + 2] / v, c = snap(r, g, b, o.yarn ?? YARN), z = colour(c), d = (z[0] - r) ** 2 + (z[1] - g) ** 2 + (z[2] - b) ** 2; votes.set(c, (votes.get(c) ?? 0) + (d < 0.0004 ? 1 : 0.12)); } let best: string | null = null, most = 0; for (const [c, n] of votes) if (n > most) { most = n; best = c; } at.push(none < 9 && (y + 1) * row <= h + 0.1 ? best : null); }
    if (o.edge) { const e = at.slice(); for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++) if (!e[y * X + x] && ((x && e[y * X + x - 1]) || (x < X - 1 && e[y * X + x + 1]) || (y && e[(y - 1) * X + x]) || (y < Y - 1 && e[(y + 1) * X + x])) && (y + 1) * row <= h) at[y * X + x] = o.edge; }
    const c = at.map((q) => (q ? rgb(q) : null)); return weave(new Pic(w, h, k), (x, y) => (x < 0 || y < 0 || x >= X || y >= Y ? null : c[y * X + x]), cell, row, o.deep);
  } };
}
/** A chart given by a rule. */
const chart = (name: string, w: number, h: number, cell: number, at: (x: number, y: number) => string | null, k = 2, deep = 0.34): void => { list[name] = { width: w, height: h, k, draw: () => { const memo = new Map<string, RGB>(), row = cell * 0.86; return weave(new Pic(w, h, k), (x, y) => { if ((y + 1) * row > h + 0.1) return null; const c = at(x, y); if (!c) return null; let q = memo.get(c); if (!q) memo.set(c, (q = rgb(c))); return q; }, cell, row, deep); } }; };
/** Something drawn over the rest with a charcoal line of `wide` units round it. */
function apart(p: Pic, wide: number, fn: (q: Pic) => void): void { const o = new Pic(p.w / p.k, p.h / p.k, p.k), n = Math.round(wide * p.k), { w, h } = p; fn(o); const k = colour(K); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { if (o.d[(y * w + x) * 4 + 3] < 0.5) continue; for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) { const a = x + i, b = y + j; if (a < 0 || b < 0 || a >= w || b >= h || i * i + j * j > n * n + 1) continue; const q = (b * w + a) * 4; p.d[q] = k[0]; p.d[q + 1] = k[1]; p.d[q + 2] = k[2]; p.d[q + 3] = 1; } } for (let i = 0; i < p.d.length; i += 4) { const u = 1 - o.d[i + 3]; for (let j = 0; j < 4; j++) p.d[i + j] = p.d[i + j] * u + o.d[i + j]; } }
const poly = (l: P2[]): string => 'M' + l.map((q) => `${q[0]} ${q[1]}`).join('L') + 'Z';

// ───────── Ice ─────────
export const PX = 96;
const ICE = ['#edf4f6', '#e4eff3'], rings = [[1.83, '#8fbdd3'], [1.22, '#e7f1f4'], [0.61, '#e3aab4'], [0.17, '#fbf6ea']] as const;
chart('ice', 512, 440, 8, (x, y) => (hash(x >> 1, y >> 1) > 0.8 ? ICE[1] : ICE[0]), 2, 0.09);
chart('house', 368, 372, 8, (x, y) => { const r = Math.hypot((x + 0.5) * 8 - 184, (y + 0.5) * 6.88 - 186) / PX; let c: string | null = null; for (const [a, q] of rings) if (r < a) c = q; return c; }, 2, 0.14);
chart('line', 12, 440, 6, () => D, 2, 0.2); chart('hog', 24, 440, 8, () => B, 2, 0.2);
const band = (x: number, y: number): string => { const q = ((x % 16) + 16) % 16, d = Math.abs(q - 7.5) + Math.abs(y - 4); return y === 0 || y === 8 ? B : d < 1.6 ? B : d < 4 ? M : (q === 15 || q === 0) && (y === 4) ? I : K; };
chart('board', 1280, 62, 8, (x, y) => (y > 8 ? null : band(x, y)), 1.5);
knit('crowd', 1280, 124, 8, (p) => { p.fill(box(0, 0, 1290, 130), D); for (let r = 0; r < 2; r++) for (let i = 0; i < 21; i++) { const x = -620 + i * 62 + r * 30, y = -18 + r * 44, c = [B, M, I, K, R][Math.floor(hash(i, r + 3) * 5)], h = [M, B, K, I][Math.floor(hash(i, r + 9) * 4)]; p.fill(box(x, y + 40, 46, 46, 14), c); p.fill(oval(x, y + 6, 15, 17), M); p.fill(box(x, y - 8, 34, 18, 8), h === c ? K : h); p.fill(box(x - 6, y + 6, 6, 7), K); p.fill(box(x + 7, y + 6, 6, 7), K); } }, { k: 1.5 });

// ───────── Stones ─────────
const stone = (p: Pic, c: string, turn: number, s = 1): void => { p.at(0, 0, 0, s, s, () => { p.fill(oval(0, 0, 24, 24), G); for (const [x, y] of [[-20, 4], [17, -13], [8, 20], [-9, -19]] as P2[]) p.fill(oval(x, y, 2.6), D); p.fill(oval(0, 0, 17.5), c); p.at(0, 0, turn, 1, 1, () => { p.fill(box(0, 0, 26, 7.4, 2), M); }); }); };
for (let n = 0; n < 8; n++) for (const [t, c] of [['r', B], ['g', K]]) knit(`stone-${t}${n}`, 56, 55, 4, (p) => stone(p, c, n * 22.5), { edge: K });
knit('dot-r', 28, 28, 4, (p) => { p.fill(oval(0, 0, 9), B); }, { edge: M }); knit('dot-g', 28, 28, 4, (p) => { p.fill(oval(0, 0, 9), K); }, { edge: M });
knit('aim', 56, 55, 4, (p) => { p.fill(box(0, 0, 52, 14), M); p.fill(box(0, 0, 14, 52), M); p.fill(box(0, 0, 44, 6), B); p.fill(box(0, 0, 6, 44), B); }, { edge: K });
knit('puff', 28, 24, 4, (p) => { p.fill(oval(0, 0, 9, 6), '#ffffff'); }, { yarn: ['#ffffff', I] });

// ───────── People ─────────
/** A sweeper, broom to the lower (or upper) left. `f` 0 stands and waits, 1 and 2 sweep. */
function man(p: Pic, c: string, f: number, up = false, hat = K): void {
  const s = up ? -1 : 1, px = f === 0 ? -14 : f === 1 ? -44 : -32, py = f === 0 ? 40 : 52 * s, y0 = up ? 5 : 0, lean = f ? -6 : 0; p.fill(box(8, y0 + 34, 10, 34, 3), K); p.fill(box(26 + (f ? 6 : 0), y0 + 34, 10, 34, 3), K); p.fill(box(5, y0 + 51, 18, 9, 3), D); p.fill(box(25 + (f ? 7 : 0), y0 + 51, 18, 9, 3), D);
  p.fill(poly([[2 + lean, y0 - 16], [30 + lean, y0 - 16], [34, y0 + 22], [2, y0 + 22]]), c); p.fill(box(17, y0 + 5, 30, 5), M); p.line(`M${f === 0 ? -14 : 12} ${f === 0 ? -34 : y0 - (up ? 2 : 6)}L${px} ${py}`, M, 5.4); if (f === 0) p.fill(box(px, py + 8, 26, 10, 2), B); else p.fill(box(px, py, 26, 11, 2), c === B ? K : B);
  p.line(`M${6 + lean} ${y0 - 8}L${f === 0 ? -12 : -6} ${y0 + (up ? -4 : 8)}`, c, 9); p.line(`M${28 + lean} ${y0 - 8}L${f === 0 ? -10 : 2} ${y0 + (up ? -12 : -2)}`, c, 9); p.fill(oval(f === 0 ? -12 : -8, y0 + (up ? -6 : 9), 4.5), M);
  p.fill(oval(13 + lean, y0 - 28, 12, 13), M); p.fill(box(13 + lean, y0 - 40, 26, 10, 4), hat); p.fill(oval(7 + lean, y0 - 27, 2.6), K); p.fill(oval(2 + lean, y0 - 22, 2.4), R); p.fill(box(18 + lean, y0 - 16, 20, 5, 2), I);
}
for (const [t, c] of [['r', B], ['g', D]]) for (let f = 0; f < 3; f++) { knit(`man-${t}${f}`, 104, 124, 4, (p) => { man(p, c, f); }, { edge: K }); if (t === 'r') knit(`two-${f}`, 104, 124, 4, (p) => { man(p, c, f, f > 0, M); }, { edge: K }); }
for (const [t, c] of [['r', B], ['g', D]]) {
  knit('skip-' + t, 72, 127, 4, (p) => { p.line('M26 -40L26 38', M, 5); p.fill(box(26, 42, 20, 9), K); p.fill(box(-10, 34, 9, 26), K); p.fill(box(6, 34, 9, 26), K); p.fill(box(-2, 6, 34, 40, 8), c); p.fill(box(-2, 6, 34, 5), M); p.fill(oval(-2, -24, 12, 13), M); p.fill(box(-2, -36, 26, 10, 4), t === 'r' ? K : B); p.fill(box(-7, -24, 4.6, 4.6), K); p.fill(box(3, -24, 4.6, 4.6), K); p.line('M12 -4L24 2', c, 9); }, { edge: K });
  knit('hand-' + t, 104, 72, 4, (p) => { p.fill(box(-34, 24, 34, 9, 3), K); p.line('M-20 20L-2 8', K, 11); p.fill(box(4, 24, 26, 9, 3), K); p.fill(poly([[-26, -8], [8, -20], [16, 6], [-10, 14]]), c); p.line('M8 -10L40 8', c, 9); p.fill(oval(18, -22, 11, 12), M); p.fill(box(17, -32, 24, 9, 4), t === 'r' ? I : B); p.fill(box(23, -21, 4.4, 4.4), K); }, { edge: K });
}
const HATS: ((x: number, y: number) => string)[] = [() => K, (_x, y) => (y % 4 < 2 ? B : M), (x) => (x % 4 < 2 ? K : I), (x, y) => ((x + y) % 4 < 2 ? M : D), (x, y) => ((x >> 1) + (y >> 1)) % 2 ? B : K, (x, y) => (y > 4 ? M : (x + y) % 3 ? D : M), (x, y) => (Math.abs((x % 6) - 3) + Math.abs(y - 4) < 2 ? M : B), (x, y) => (y % 3 === 0 ? R : K), (x, y) => (x % 3 === 1 && y % 3 === 1 ? B : I), (x, y) => ((x * 3 + y * 5) % 7 < 2 ? I : B), (x, y) => (y < 3 ? B : x % 4 === 1 ? B : M)];
HATS.forEach((f, n) => chart('hat-' + n, 48, 42, 4, (x, y) => { const X = Math.abs(x - 5.5); if (y < 3) return X < 2.2 - (y === 1 ? 0 : 0.8) ? (n === 0 ? I : M) : null; if (y > 10) return null; const w = y < 5 ? 3 : y < 7 ? 4 : 5; if (X > w + 0.6) return null; if (X > w - 0.4 || y === 3) return K; return y > 8 ? (n % 2 ? K : M) : f(x, y - 3); }));

interface Face { hat?: string; hair?: string; beard?: string; glass?: boolean; coat: string; band?: string; long?: boolean; pom?: string; brow?: boolean; tash?: string; cap?: string }
/** 11 old owner, 12 captain Mu, 13 thrower Ling, 14 the player. */
const FACES: Face[] = [{ cap: D, hair: K, coat: D, band: M, tash: K }, { hair: K, long: true, coat: M, band: B, glass: true }, { hat: R, hair: G, coat: K, band: R, pom: M }, { cap: M, hair: G, coat: M, band: I, tash: G }, { hat: B, coat: K, band: M, beard: K, pom: M }, { hair: M, coat: D, band: K, beard: M, brow: true }, { hair: B, coat: I, band: K, long: true }, { hat: K, coat: B, band: K, beard: G, pom: K }, { hair: G, coat: K, band: I, long: true, brow: true }, { hat: I, hair: K, coat: K, band: B, glass: true, pom: B }, { hat: G, coat: G, band: M, beard: M, brow: true, pom: B }, { cap: K, hair: K, coat: B, band: M, beard: K, brow: true }, { hair: D, coat: B, band: M, long: true }, { hat: K, coat: B, band: M, hair: K, pom: I }];
const face = (p: Pic, f: Face, mood: number): void => {
  p.fill(box(0, 66, 116, 62, 24), f.coat); p.fill(box(0, 56, 112, 9), f.band ?? M); if (f.long && f.hair) p.fill(box(0, 4, 92, 96, 34), f.hair); p.fill(box(0, 34, 30, 26, 8), M); p.fill(oval(0, 0, 36, 42), M); if (f.hair) { p.fill(poly([[-40, -6], [-38, -36], [-14, -52], [20, -52], [40, -30], [40, -6], [28, -24], [-6, -30], [-30, -20]]), f.hair); } if (f.beard) p.within(oval(0, 2, 38, 44), () => { p.fill(box(0, 38, 90, 40), f.beard!); }).fill(oval(0, 40, 26, 14), f.beard);
  if (f.hat) { p.fill(box(0, -36, 82, 34, 16), f.hat); p.fill(box(0, -24, 88, 13, 4), f.hat === K ? D : K); if (f.pom) p.fill(oval(0, -58, 10, 9), f.pom); } if (f.cap) { p.fill(box(0, -38, 78, 28, 12), f.cap); p.fill(box(12, -24, 86, 9, 3), f.cap === K ? D : K); }
  for (const s of [-1, 1]) { if (mood === 1) p.fill(box(s * 14, 0, 14, 4.6), K); else p.fill(box(s * 14, -2, 7, 10), K); p.fill(oval(s * 25, 14, 6, 5), R); if (f.glass) p.line(box(s * 14, -1, 24, 21, 5), D, 4.6); if (f.brow) p.fill(box(s * 14, -13, 15, 5), f.beard ?? f.hair ?? K); }
  if (f.tash) p.fill(box(0, 15, 34, 8, 3), f.tash); if (mood === 1) p.fill(box(0, 27, 15, 5), f.beard === K ? M : K); else if (mood === 2) { p.fill(box(0, 26, 22, 9, 3), B); } else p.fill(box(1, 25, 18, 4.6), f.beard === K ? M : B);
};
FACES.forEach((f, n) => { for (let m = 0; m < 3; m++) knit(`f${n}-${m}`, 150, 155, 5, (p) => { p.at(0, 6, 0, 1, 1, () => { face(p, f, m); }); }, { edge: K }); });

// ───────── Places ─────────
const pine = (p: Pic, x: number, y: number, s: number, c = K): void => { for (let i = 0; i < 3; i++) p.fill(poly([[x, y - s * (1.5 - i * 0.42)], [x - s * (0.32 + i * 0.13), y - s * (0.85 - i * 0.42)], [x + s * (0.32 + i * 0.13), y - s * (0.85 - i * 0.42)]]), c); p.fill(box(x, y + 4, s * 0.18, 16), D); };
const snow = (p: Pic, seed: number, n = 46): void => { for (let i = 0; i < n; i++) p.fill(box((hash(i, seed) - 0.5) * 1260, (hash(seed, i + 70) - 0.62) * 460, 9, 8), M); };
const home = (p: Pic, x: number, y: number, w: number, h: number, c: string): void => { p.fill(box(x, y - h / 2, w, h), c); p.fill(poly([[x - w * 0.64, y - h], [x, y - h - w * 0.5], [x + w * 0.64, y - h]]), M); p.fill(box(x - w * 0.22, y - h * 0.5, w * 0.2, h * 0.34), R); p.fill(box(x + w * 0.22, y - h * 0.5, w * 0.2, h * 0.34), R); };
const SCENE: ((p: Pic) => void)[] = [
  (p) => { p.fill(box(0, 0, 1290, 640), D); snow(p, 1); p.fill(poly([[-660, 120], [-380, -40], [-60, 90], [260, -70], [660, 100], [660, 330], [-660, 330]]), I); home(p, -420, 130, 150, 96, B); home(p, -190, 150, 120, 80, K); home(p, 330, 140, 260, 110, B); p.fill(box(330, 110, 60, 62), K); pine(p, -560, 170, 90); pine(p, 90, 160, 100); pine(p, 560, 170, 110); p.fill(box(0, 260, 1290, 200), M); },
  (p) => { p.fill(box(0, 0, 1290, 640), K); snow(p, 2, 60); p.fill(oval(420, -190, 46), M); p.fill(poly([[-660, 60], [-420, -170], [-200, 40], [40, -130], [330, 60], [660, -60], [660, 330], [-660, 330]]), D); p.fill(poly([[-480, -112], [-420, -170], [-362, -112], [-420, -92]]), M); p.fill(poly([[-14, -90], [40, -130], [98, -88], [40, -66]]), M); p.fill(box(0, 210, 1290, 260), I); home(p, 380, 130, 230, 90, B); for (let i = -5; i < 2; i++) pine(p, i * 96 - 60, 110 + (i & 1) * 16, 84); for (let i = 0; i < 7; i++) p.fill(box(-560 + i * 180, 170 + (i % 3) * 40, 90, 8), M); },
  (p) => { p.fill(box(0, 0, 1290, 640), I); snow(p, 3); p.fill(box(0, 60, 900, 230, 80), D); p.fill(box(0, 80, 840, 190, 60), K); for (let i = -4; i < 5; i++) p.fill(box(i * 90, 50, 46, 60), i & 1 ? R : M); p.fill(box(0, 130, 130, 100), B); p.fill(box(0, 136, 90, 88), M); pine(p, -560, 180, 120); pine(p, 560, 180, 120); p.fill(box(0, 260, 1290, 180), M); },
  (p) => { p.fill(box(0, 0, 1290, 640), B); snow(p, 4); p.fill(oval(0, 160, 560, 250), K); p.fill(oval(0, 170, 510, 205), I); for (let i = -5; i < 6; i++) p.line(`M${i * 92} 170L${i * 46} -40`, K, 9); p.fill(box(0, 170, 1120, 26), M); for (const s of [-1, 1]) { p.line(`M${s * 590} 180L${s * 590} -140`, M, 9); p.fill(box(s * 590 - 36 * s, -112, 76, 52), M); p.fill(box(s * 590 - 36 * s, -112, 76, 18), D); } p.fill(box(0, 270, 1290, 200), M); },
  (p) => { p.fill(box(0, 0, 1290, 640), K); for (const s of [-1, 1]) for (let i = 0; i < 3; i++) p.fill(poly([[s * (120 + i * 190), -320], [s * (170 + i * 190), -320], [s * (60 + i * 300), 200], [s * (-60 + i * 260), 200]]), i & 1 ? D : '#3c4654'); for (let i = 0; i < 15; i++) for (let r = 0; r < 3; r++) p.fill(oval(-630 + i * 90 + r * 30, 30 + r * 46, 20, 22), [B, M, D, R, I][Math.floor(hash(i, r) * 5)]); p.fill(box(0, 176, 1290, 30), B); p.fill(box(0, 270, 1290, 170), I); p.fill(oval(0, 270, 300, 62), D); p.fill(oval(0, 270, 200, 41), M); p.fill(oval(0, 270, 96, 20), B); },
];
SCENE.forEach((f, n) => knit('place-' + n, 1280, 620, 10, (p) => { f(p); for (const y of [-300, 300]) for (let x = -64; x < 64; x++) for (let j = 0; j < 4; j++) p.fill(box(x * 10 + 5, y + (j - 1.5) * 8.6, 10.4, 9), (x + j) % 6 === 0 || (x - j + 60) % 6 === 0 ? M : B); }, { k: 1.4, deep: 0.26, yarn: [...YARN, '#3c4654'] }));
const scene = (p: Pic, x: number, y: number, s: number): void => { p.at(x, y, 0, s, s, () => { for (const [a, q] of [[176, D], [118, M], [60, B], [18, M]] as [number, string][]) p.fill(oval(110, 40, a * 1.1, a * 0.66), q); }); apart(p, 7, (q) => { q.at(x, y, 0, s, s, () => { q.at(-70, 40, 0, 1.7, 1.7, () => { stone(q, B, 24); }); }); }); apart(p, 7, (q) => { q.at(x, y, 0, s, s, () => { q.at(54, -38, 0, 1.5, 1.5, () => { man(q, B, 1); }); }); }); };
knit('title', 1280, 620, 8, (p) => { p.fill(box(0, 0, 1290, 640), I); p.fill(box(0, -270, 1290, 260), K); snow(p, 8, 40); p.fill(box(0, -140, 1290, 9), B); scene(p, 250, 60, 1.25); for (let x = -80; x < 80; x++) for (let j = 0; j < 7; j++) p.fill(box(x * 8 + 4, 290 + (j - 3) * 6.9, 8.3, 7.2), band(x, j + 1)); }, { k: 1.4, deep: 0.26 });
knit('cover', 836, 470.5, 7, (p) => { p.fill(box(0, 0, 850, 480), I); p.fill(box(0, -200, 850, 130), K); for (let i = 0; i < 26; i++) p.fill(box((hash(i, 5) - 0.5) * 820, -228 + hash(5, i) * 80, 8, 7), M); p.fill(box(0, -132, 850, 8), B); scene(p, -6, 40, 1.62); for (let x = -61; x < 61; x++) for (let j = 0; j < 7; j++) p.fill(box(x * 7 + 3.5, 212 + (j - 3) * 6, 7.3, 6.3), band(x, j + 1)); }, { k: 2 });
/** The name in big stitches: cream with a charcoal row round it. */
for (const [l, c] of [['zh', 5], ['ja', 5], ['en', 4.4]] as const) { const r = LETTERS[l], w = Math.max(...r.map((q) => q.length)) + 2, h = r.length + 2; chart('name-' + l, w * c, h * c, c, (x, y) => { const on = (a: number, b: number): boolean => r[b - 1]?.[a - 1] === '#'; if (on(x, y)) return M; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) if (on(x + a, y + b)) return B; return null; }); }

// ───────── Small things ─────────
const big = (p: Pic, x: number, y: number, c: string, r = 12): void => { p.fill(oval(x, y, r), K); p.fill(oval(x, y, r * 0.66), c); };
const CUT: ((p: Pic) => void)[] = [(p) => { big(p, -13, 0, B, 15); big(p, 14, 0, B, 15); }, (p) => { for (const x of [-18, 0, 18]) p.fill(box(x, 0, 9, 40), B); }, (p) => { p.fill(poly([[-22, -22], [22, -22], [20, 6], [0, 26], [-20, 6]]), D); p.fill(box(0, -4, 8, 30), M); }, (p) => { big(p, 0, -13, B, 13); big(p, -14, 11, B, 13); big(p, 14, 11, B, 13); }, (p) => { p.line(oval(0, 0, 18, 21), K, 9); }, (p) => { p.fill(poly([[-26, 0], [-4, -20], [-4, 20]]), B); p.fill(box(10, 0, 30, 13), B); }, (p) => { p.line(curve([[20, 14], [18, -14], [-6, -20], [-20, -2], [-12, 14]]), B, 8); p.fill(poly([[-26, 6], [2, 8], [-13, 26]]), B); }, (p) => { p.fill(box(0, 0, 44, 13), B); p.fill(box(0, 0, 13, 44), B); }, (p) => { const l: P2[] = []; for (let i = 0; i < 10; i++) { const a = (i * Math.PI) / 5 - Math.PI / 2, r = i & 1 ? 11 : 27; l.push([Math.cos(a) * r, Math.sin(a) * r]); } p.fill(poly(l), D); }, (p) => { p.fill(poly([[-25, 18], [-25, -16], [-11, 0], [0, -22], [11, 0], [25, -16], [25, 18]]), B); p.fill(box(0, 20, 50, 7), K); }];
CUT.forEach((f, n) => knit('cut-' + n, 65, 64.5, 5, f, { edge: null })); knit('cut-x', 65, 64.5, 5, (p) => { for (const x of [-20, 0, 20]) p.fill(box(x, 0, 9, 5), G); });
knit('handle', 900, 70, 8, (p) => { p.fill(box(0, 0, 880, 40, 10), R); p.fill(box(0, 12, 870, 8), G); p.fill(box(-418, 0, 40, 60, 4), K); p.fill(box(422, 0, 16, 46, 4), B); }, { edge: K });
knit('ball', 45, 43, 5, (p) => { p.fill(oval(0, 0, 18), B); p.line('M-16 -6Q0 -14 16 2', R, 4.5); p.line('M-14 8Q4 0 12 12', R, 4.5); }, { edge: K }); knit('tick', 45, 43, 5, (p) => { p.line('M-15 1L-4 12L16 -12', B, 9); }, { edge: M }); knit('lock', 45, 43, 5, (p) => { p.line('M-9 0L-9 -10Q0 -20 9 -10L9 0', K, 5); p.fill(box(0, 8, 32, 22, 2), K); p.fill(box(0, 8, 6, 9), M); });
knit('b-pause', 70, 69, 5, (p) => { p.fill(box(0, 0, 58, 58, 10), M); p.fill(box(-9, 0, 9, 28), K); p.fill(box(10, 0, 9, 28), K); }, { edge: K }); knit('b-back', 70, 69, 5, (p) => { p.fill(box(0, 0, 58, 58, 10), M); p.fill(poly([[-18, 0], [3, -19], [3, 19]]), K); p.fill(box(11, 0, 18, 11), K); }, { edge: K });
knit('finger', 60, 77, 4, (p) => { p.fill(box(-4, -8, 13, 46, 6), M); p.fill(box(4, 16, 34, 32, 9), M); p.fill(box(4, 33, 34, 8), B); }, { edge: K }); knit('broom', 60, 77, 4, (p) => { p.line('M14 -32L-6 18', M, 7); p.fill(box(-8, 24, 36, 14, 3), B); }, { edge: K });

export const PICTURE_NAMES = Object.keys(list);
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].width, height: list[name].height });
export function drawing(name: string): Pic { return list[name].draw(); }
const done = new Set<string>();
/** Makes sure these pictures are there: painted once, kept until the game ends. */
export function need(ctx: Ctx, names: string[]): void { for (const n of names) { if (PICTURES[n] || done.has(n)) continue; if (!list[n]) throw new Error('no picture ' + n); done.add(n); paint(ctx).write(n, drawing(n).bytes(), sizeOf(n)); } }
