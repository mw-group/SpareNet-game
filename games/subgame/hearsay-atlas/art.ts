// Everything that is seen in the Hearsay Atlas. Each thing has one name; `art.get(name)` gives a picture for it: the file of that
// name if there is one (have.ts), otherwise the painting below. Look: needlework. A dark cloth, bright threads, marks cut out of felt.
// What has not been walked yet is only an outline in pale thread; what has been seen is filled in.

import type { Ctx } from '../../../engine/api/core';
import { paint, type Paint } from '../../../engine/api/paint';
import { box, dice, mix, oval, rgb, Sheet, smooth, type Pt, type RGB } from './brush';
import { HAVE } from './have';
import type { Ground, Mark, Thing, Who } from './rules';

export const C = { cream: '#fff1d6', ink: '#232a4d', coral: '#ff7457', gold: '#ffc24a', mint: '#7ddcb3', sky: '#69b4f2', leaf: '#4fae6e', violet: '#b697f2', dim: '#8f9ad0', rose: '#ff9fb0', brown: '#a5673f', night: '#1b2248' };
/** The cloths one can choose with the dyes. */
export const CLOTHS = ['#26305f', '#55264f', '#17494a', '#3d3347'];
export const CELL = 104;

// ───────── needle and felt ─────────

const light = (c: string, k: number): RGB => mix(rgb(c), k > 0 ? [255, 255, 255] : [10, 10, 40], Math.abs(k));
/** One stitch: a bit of thread that goes in and out, thick in the middle, with a gleam along it. */
function stitch(s: Sheet, a: Pt, b: Pt, w: number, tone: string, alpha = 1): void {
  s.lay(s.line([[a[0] + w * 0.12, a[1] - w * 0.3], [b[0] + w * 0.12, b[1] - w * 0.3]], w), [10, 12, 36], { alpha: 0.45 * alpha });
  s.lay(s.line([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], b], (t) => w * (0.72 + 0.28 * Math.sin(t * Math.PI))), tone, { alpha: alpha });
  s.lay(s.line([[a[0] + (b[0] - a[0]) * 0.2 - w * 0.08, a[1] + (b[1] - a[1]) * 0.2 + w * 0.18], [a[0] + (b[0] - a[0]) * 0.8 - w * 0.08, a[1] + (b[1] - a[1]) * 0.8 + w * 0.18]], w * 0.28), light(tone, 0.5), { alpha: 0.7 * alpha });
}
/** Stitches along a way. */
function seam(s: Sheet, p: Pt[], long: number, gap: number, w: number, tone: string, alpha = 1): void {
  let at = 0, down = true, from: Pt = p[0], left = long;
  for (let i = 1; i < p.length; i++) { let [x, y] = p[i - 1]; const [u, v] = p[i]; let d = Math.hypot(u - x, v - y); while (d > left) { const k = left / d; x += (u - x) * k; y += (v - y) * k; d -= left; if (down) stitch(s, from, [x, y], w, tone, alpha); down = !down; from = [x, y]; left = down ? long : gap; at++; } left -= d; }
  if (down && Math.hypot(from[0] - p[p.length - 1][0], from[1] - p[p.length - 1][1]) > long * 0.45) stitch(s, from, p[p.length - 1], w, tone, alpha); void at;
}
/** A shape filled with threads lying side by side. */
function satin(s: Sheet, p: Pt[], turn: number, w: number, tone: string, seed = 1, long = 26, bare = 0): void {
  const r = dice(seed), a = s.area(p), xs = p.map((v) => v[0]), ys = p.map((v) => v[1]), mx = (Math.min(...xs) + Math.max(...xs)) / 2, my = (Math.min(...ys) + Math.max(...ys)) / 2, far = Math.hypot(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)) / 2, c = Math.cos(turn * Math.PI / 180), d = Math.sin(turn * Math.PI / 180);
  if (!bare) s.lay(a, light(tone, -0.35));
  for (let v = -far; v < far; v += w * (0.92 + bare)) for (let u = -far - r() * long; u < far; u += long * (1.02 + bare)) { const n = long * (0.92 + r() * 0.1), t = light(tone, (r() - 0.45) * 0.24), A: Pt = [mx + u * c - v * d, my + u * d + v * c], B: Pt = [mx + (u + n) * c - v * d, my + (u + n) * d + v * c]; s.lay(s.line([A, B], w), t, { within: a }); s.lay(s.line([[A[0] - d * -w * 0.2, A[1] + c * w * 0.2], [B[0] - d * -w * 0.2, B[1] + c * w * 0.2]], w * 0.22), light(tone, 0.45), { within: a, alpha: 0.5 }); }
}
/** A piece of felt: soft, a little furry at the rim, lying on the cloth. */
function felt(s: Sheet, p: Pt[], tone: string, o: { up?: number; sewn?: string; w?: number; flat?: boolean } = {}): void {
  const up = o.up ?? 4; if (!o.flat) s.shade(p, up * 2.2, up * 0.5, -up, 0.55, '#060a24'); s.fill(p, tone, { tooth: 0.5, cloud: 0.16, rim: 0.16, reach: 5 }); s.lay(s.soft(s.area(p), 3), tone, { alpha: 0.25 });
  if (o.sewn) { let cx = 0, cy = 0; for (const v of p) { cx += v[0] / p.length; cy += v[1] / p.length; } const q = p.map(([x, y]) => { const d = Math.hypot(x - cx, y - cy) || 1; return [x - (x - cx) / d * 7, y - (y - cy) / d * 7] as Pt; }); seam(s, [...q, q[0]], 8, 6, o.w ?? 3, o.sewn); }
}
const eyes = (s: Sheet, x: number, y: number, gap: number, r = 3.6): void => { for (const d of [-1, 1]) { s.fill(oval(x + d * gap, y, r, r * 1.15), C.ink); s.fill(oval(x + d * gap - r * 0.3, y + r * 0.4, r * 0.32), '#ffffff'); } };
/** The cloth itself: threads over and under. */
function weave(tone: string): (x: number, y: number) => RGB { const c = rgb(tone); return (x, y) => { const a = Math.floor(x / 2.6), b = Math.floor(y / 2.6), over = (a + b) & 1, u = (x / 2.6 - a) - 0.5, v = (y / 2.6 - b) - 0.5, k = over ? 0.05 - Math.abs(u) * 0.12 : -0.02 - Math.abs(v) * 0.12, q = k + Math.sin(x * 0.021 + Math.sin(y * 0.017) * 2) * 0.025; return [c[0] * (1 + q * 1.5) + 4, c[1] * (1 + q * 1.5) + 4, c[2] * (1 + q * 1.5) + 4]; }; }

// ───────── the ground ─────────

const H = CELL / 2, FULL = box(0, 0, CELL, CELL);
/** `on`: seen. A river has a mask of where it goes on: 1 north, 2 east, 4 south, 8 west. */
function land(s: Sheet, g: Ground, on: boolean, mask = 0): void {
  const r = dice(g.charCodeAt(0) + mask), a = on ? 1 : 0.9;
  if (g === 's') { if (on) { satin(s, FULL, 0, 6, '#2f6fc0', 3, 34); } for (let i = 0; i < 4; i++) { const y = 36 - i * 25, p: Pt[] = []; for (let x = -H; x <= H; x += 6.5) p.push([x, y + Math.sin((x + i * 26) * Math.PI / 26) * 5]); seam(s, p, 13, 7, on ? 5 : 3.4, on ? '#bfe4ff' : '#4d79b8', a); } }
  if (g === 'p') { if (on) satin(s, FULL, 90, 6, '#8fc26a', 4, 30); for (let i = 0; i < 5; i++) { const x = [-32, 6, 34, -14, 26][i], y = [26, 34, 8, -14, -32][i], t = on ? '#e9f7a8' : '#7d9c74'; for (const d of [-7, 0, 7]) stitch(s, [x + d * 0.4, y - 6], [x + d, y + 8 - Math.abs(d) * 0.4], on ? 4 : 3, t, a); } if (on) for (const [x, y] of [[-34, -8], [38, 34], [6, -36]]) s.fill(oval(x, y, 4), C.gold); }
  if (g === 'h') { if (on) satin(s, FULL, 90, 6, '#b98a4b', 6, 30); for (const [x, y, k] of [[-20, 6, 1], [24, -14, 1.05], [16, 30, 0.7]] as const) { const p = smooth([[x - 30 * k, y - 16 * k], [x - 12 * k, y + 14 * k], [x, y + 20 * k], [x + 12 * k, y + 14 * k], [x + 30 * k, y - 16 * k]], false, 5); if (on) { satin(s, [...p, [x, y - 20 * k]], 72, 5, '#e39a3f', 7 + x, 17); seam(s, p, 9, 3, 4.6, '#ffe0a0'); } else { seam(s, p, 9, 5, 3.6, '#c08d52', a); seam(s, [[x + 4 * k, y + 10 * k], [x + 15 * k, y - 10 * k]], 8, 5, 2.6, '#c08d52', a); } } }
  if (g === 'w') { if (on) satin(s, FULL, 90, 6, '#2f7d59', 8, 30); for (const [x, y, k] of [[-26, 12, 1], [24, 20, 0.9], [0, -24, 1.1]] as const) { const t = on ? '#8ee0a0' : '#5c9c7c'; stitch(s, [x, y - 20 * k], [x, y - 6 * k], on ? 6 : 4, on ? '#c98b57' : '#8b7a6a', a); if (on) { const p = oval(x, y + 6 * k, 19 * k); satin(s, p, 30, 5, '#4fb56f', 9 + x, 14); } for (let i = 0; i < 8; i++) { const q = i * Math.PI / 4; stitch(s, [x + Math.cos(q) * 9 * k, y + 6 * k + Math.sin(q) * 9 * k], [x + Math.cos(q) * 18 * k, y + 6 * k + Math.sin(q) * 18 * k], on ? 4.4 : 3.4, t, a); } } }
  if (g === 'r') {
    if (on) satin(s, FULL, 90, 6, '#8fc26a', 4, 30);
    const ends: Pt[] = ([[1, [0, H]], [2, [H, 0]], [4, [0, -H]], [8, [-H, 0]]] as [number, Pt][]).filter(([b]) => mask & b).map(([, p]) => p), ways: Pt[][] = ends.length === 0 ? [[[-26, -8], [26, 8]]] : ends.length === 1 ? [[ends[0], [0, 0], [-ends[0][0] * 0.4, -ends[0][1] * 0.4]]] : ends.length === 2 ? [[ends[0], [ends[0][0] * 0.3 + ends[1][0] * 0.02, ends[0][1] * 0.3], [ends[1][0] * 0.3, ends[1][1] * 0.3], ends[1]]] : ends.map((e) => [e, [0, 0]] as Pt[]);
    for (const w of ways) { const p = smooth(w, false, 6); s.lay(s.line(p, 50), on ? '#2a66b5' : '#31508f', { alpha: on ? 1 : 0.75 }); }
    for (const w of ways) { const p = smooth(w, false, 6); for (const off of on ? [-18, -9, 0, 9, 18] : [-22, 0, 22]) { const q = p.map(([x, y], i) => { const n = p[Math.min(i + 1, p.length - 1)], m = p[Math.max(0, i - 1)], d = Math.hypot(n[0] - m[0], n[1] - m[1]) || 1; return [x - (n[1] - m[1]) / d * off, y + (n[0] - m[0]) / d * off] as Pt; }); seam(s, q, 15 + r() * 3, off === 0 || on ? 6 : 3, on ? 5.4 : 3.6, on ? (Math.abs(off) === 9 ? '#bfe4ff' : '#6fb8f5') : '#6c9ad6', a); } }
  }
}

// ───────── the marks, cut out of felt ─────────

const BACK: Record<Mark, string> = { pier: '#fff1d6', ferry: '#8fd0ff', mill: '#ffd98a', orchard: '#a9e0a0', well: '#ffb3a0', kiln: '#d8c4ff', bridge: '#ffd0b0', light: '#fff1d6', bell: '#ffc24a', inn: '#9fe3cf', tea: '#ffa5b5', statue: '#c9d3ea' };
const T = (s: Sheet, p: Pt[], tone: string, up = 2): void => felt(s, p, tone, { up: up });
const MARKS: Record<Mark, (s: Sheet) => void> = {
  pier: (s) => { for (const x of [-22, 0, 22]) T(s, box(x, -12, 8, 38, 3), C.brown); T(s, box(0, 8, 66, 13, 4), '#c98350'); T(s, box(0, -24, 74, 9, 4), C.sky); for (const x of [-20, 0, 20]) stitch(s, [x, 4], [x, 12], 3, C.cream); },
  ferry: (s) => { T(s, smooth([[-34, -4], [-24, -22], [24, -22], [34, -4]], true, 4), C.coral); stitch(s, [0, -4], [0, 32], 5, C.brown); T(s, [[4, 30], [28, 2], [4, 2]], C.cream); T(s, [[-4, 24], [-20, 2], [-4, 2]], C.gold); seam(s, [[-36, -30], [36, -30]], 10, 5, 4, '#2f6fc0'); },
  mill: (s) => { T(s, [[-18, -30], [18, -30], [12, 12], [-12, 12]], C.cream); T(s, [[-15, 10], [0, 26], [15, 10]], C.coral); for (let i = 0; i < 4; i++) { const a = 0.6 + i * Math.PI / 2, c = Math.cos(a), d = Math.sin(a); T(s, [[c * 5 - d * 2, 8 + d * 5 + c * 2], [c * 33 - d * 2, 8 + d * 33 + c * 2], [c * 33 + d * 9, 8 + d * 33 - c * 9], [c * 8 + d * 9, 8 + d * 8 - c * 9]], '#7a5cc9', 1.5); } s.fill(oval(0, 8, 5), C.ink); T(s, box(0, -23, 10, 15, 4), C.brown, 1); },
  orchard: (s) => { T(s, box(0, -20, 9, 26, 3), C.brown); T(s, smooth([[-28, 2], [-22, 24], [0, 32], [22, 24], [28, 2], [0, -10]]), '#3f9a5c'); for (const [x, y] of [[-14, 8], [2, 20], [14, 4], [-2, 0]]) T(s, oval(x, y, 6), C.coral, 1.5); },
  well: (s) => { for (const x of [-20, 20]) T(s, box(x, 4, 7, 40, 2), C.brown); T(s, [[-32, 18], [0, 34], [32, 18], [28, 12], [-28, 12]], '#7a5cc9'); T(s, box(0, -18, 50, 24, 6), '#e9eefc'); for (const [x, y] of [[-14, -12], [4, -12], [-5, -24], [14, -24]]) stitch(s, [x - 6, y], [x + 6, y], 3, C.dim); stitch(s, [0, 14], [0, 2], 3, C.ink); T(s, box(0, -1, 12, 9, 2), C.gold, 1); },
  kiln: (s) => { T(s, smooth([[-32, -26], [-28, 0], [0, 16], [28, 0], [32, -26]], true, 5), '#8b7a94'); T(s, smooth([[-10, -26], [-9, -10], [0, -4], [9, -10], [10, -26]]), '#3a2a4a', 1); s.fill(smooth([[-6, -25], [-4, -15], [0, -11], [4, -15], [6, -25]]), C.coral); for (const [x, y, r] of [[10, 22, 6], [18, 32, 5]]) T(s, oval(x, y, r), '#ffffff', 1.5); },
  bridge: (s) => { s.lay(s.line(oval(0, -26, 28, 34, 0, 0, 180), 13), '#c98350'); for (let i = 1; i < 8; i++) { const a = i * Math.PI / 8; stitch(s, [Math.cos(a) * 23, -26 + Math.sin(a) * 29], [Math.cos(a) * 33, -26 + Math.sin(a) * 39], 3.4, C.cream); } seam(s, [[-36, -30], [36, -30]], 10, 5, 4.4, '#2f6fc0'); seam(s, [[-14, -20], [14, -20]], 9, 5, 4, C.sky); },
  light: (s) => { T(s, [[-15, -32], [15, -32], [9, 12], [-9, 12]], C.cream); for (const y of [-22, -4]) s.fill([[-14 + (y + 32) * 0.13, y - 5], [14 - (y + 32) * 0.13, y - 5], [13 - (y + 32) * 0.14, y + 5], [-13 + (y + 32) * 0.14, y + 5]], C.coral); T(s, box(0, 18, 18, 13, 2), C.gold, 1.5); T(s, [[-13, 24], [0, 36], [13, 24]], C.coral, 1.5); for (const d of [-1, 1]) for (const y of [12, 20, 28]) stitch(s, [d * 15, 18 + (y - 20) * 0.3], [d * 32, y], 3.4, '#f0a020'); },
  bell: (s) => { for (const x of [-20, 20]) T(s, box(x, -6, 8, 52, 2), '#7a5cc9'); T(s, [[-32, 18], [0, 34], [32, 18]], '#7a5cc9'); T(s, smooth([[-14, -14], [-9, 4], [0, 12], [9, 4], [14, -14]], true, 5), '#d08020'); s.fill(oval(0, -17, 4), C.ink); },
  inn: (s) => { T(s, box(0, -12, 50, 36, 2), C.cream); T(s, [[-34, 4], [-22, 26], [22, 26], [34, 4]], '#2f6fc0'); T(s, box(0, -18, 13, 24, 2), C.brown, 1); for (const x of [-17, 17]) s.fill(box(x, -8, 9, 10, 1), C.gold); T(s, box(30, -2, 9, 18, 4), C.coral, 1.5); },
  tea: (s) => { T(s, smooth([[-18, 4], [-14, -20], [14, -20], [18, 4]], true, 4), '#ffffff'); s.lay(s.line(oval(20, -6, 8, 9), 5), '#ffffff'); s.fill(oval(0, 4, 17, 4), '#b5743a'); for (const x of [-7, 6]) seam(s, smooth([[x, 12], [x + 5, 20], [x - 3, 27], [x + 3, 34]], false, 4), 6, 2, 3.4, C.coral); T(s, box(0, -28, 44, 7, 3), C.brown, 1.5); },
  statue: (s) => { T(s, box(0, -28, 46, 10, 3), '#6f7ba8'); T(s, smooth([[-17, -24], [-14, 2], [14, 2], [17, -24]], true, 4), '#8f9ad0'); T(s, oval(0, 14, 15, 17), '#a6b0de'); for (const x of [-6, 6]) stitch(s, [x - 4, 15], [x + 4, 15], 3, C.ink); stitch(s, [-4, 6], [4, 6], 3, C.ink); T(s, oval(0, -8, 7), C.leaf, 1); },
};

// ───────── the people ─────────

const SKIN = ['#ffd9b8', '#f2bd94', '#d99a6c'];
function face(s: Sheet, skin: number, o: { hair?: string; brow?: string; beard?: string; mouth?: 'o' | '-' | 'u' }): void { felt(s, oval(0, -4, 33, 35), SKIN[skin], { up: 3 }); if (o.beard) felt(s, smooth([[-31, -8], [-22, -34], [0, -44], [22, -34], [31, -8], [12, -16], [-12, -16]]), o.beard, { up: 1.5 }); eyes(s, 0, 0, 12); for (const x of [-21, 21]) s.fill(oval(x, -10, 6, 4), C.rose, { alpha: 0.75 }); if (o.brow) for (const d of [-1, 1]) stitch(s, [d * 6, 11], [d * 18, 12], 4.4, o.brow); const m = o.mouth ?? 'u', y = o.beard ? -20 : -17; if (m === 'o') s.fill(oval(0, y, 5, 6), '#8a3140'); else s.lay(s.line(m === '-' ? [[-7, y], [7, y]] : smooth([[-9, y + 3], [0, y - 4], [9, y + 3]], false, 6), 3.4), '#8a3140'); }
const PEOPLE: Record<Who, (s: Sheet) => void> = {
  boatman: (s) => { face(s, 2, { beard: '#ffffff', brow: '#ffffff', mouth: 'o' }); felt(s, smooth([[-36, 14], [-28, 36], [28, 36], [36, 14], [0, 20]]), '#2f6fc0', { sewn: C.cream }); },
  tea: (s) => { felt(s, oval(0, 36, 15), '#6b4a3a'); felt(s, smooth([[-37, -8], [-36, 26], [0, 40], [36, 26], [37, -8]]), '#6b4a3a'); face(s, 0, {}); felt(s, smooth([[-33, 8], [-24, 30], [0, 34], [24, 30], [33, 8], [10, 21], [-10, 21]]), '#6b4a3a', { up: 1.5 }); felt(s, oval(20, 34, 8), C.coral, { up: 2 }); },
  shepherd: (s) => { face(s, 1, { brow: '#5a3a2a', mouth: '-' }); for (let i = 0; i < 9; i++) { const a = i * Math.PI / 8; felt(s, oval(Math.cos(a) * 33, 6 + Math.sin(a) * 28, 11), C.cream, { up: 1.5 }); } felt(s, smooth([[-22, 28], [0, 42], [22, 28], [0, 24]]), C.cream, { up: 1.5 }); },
  post: (s) => { felt(s, smooth([[-36, -22], [-36, 16], [0, 36], [36, 16], [36, -22], [22, -30], [-22, -30]]), '#33304f'); face(s, 0, {}); felt(s, smooth([[-33, 10], [-28, 34], [28, 34], [33, 10], [0, 18]]), C.coral, { sewn: C.cream }); felt(s, smooth([[-26, 12], [0, 6], [30, 10], [30, 16], [-26, 18]]), '#c9402e', { up: 2 }); },
  mender: (s) => { face(s, 2, { beard: '#4a3428', brow: '#4a3428', mouth: '-' }); felt(s, smooth([[-34, 10], [-30, 24], [0, 34], [30, 24], [34, 10], [0, 18]]), C.gold, { sewn: C.brown }); stitch(s, [30, -30], [44, 34], 6, C.brown); },
  school: (s) => { face(s, 0, { mouth: 'o' }); felt(s, smooth([[-34, 6], [-30, 30], [0, 40], [30, 30], [34, 6], [18, 18], [4, 10], [-12, 18]]), '#33304f', { up: 1.5 }); felt(s, smooth([[-24, 28], [-14, 42], [14, 42], [24, 28]]), C.gold, { sewn: C.coral, w: 2.4 }); },
  keeper: (s) => { face(s, 1, { beard: '#c9d3ea', mouth: 'u' }); felt(s, smooth([[-34, 12], [-24, 40], [10, 46], [30, 36], [34, 12], [0, 20]]), '#2f7d59', { sewn: C.gold }); for (const d of [-1, 1]) s.lay(s.line(oval(d * 12, 0, 9), 2.6), C.gold); },
  watch: (s) => { face(s, 1, { brow: '#33304f', mouth: '-' }); s.fill(oval(-12, 1, 6, 5), SKIN[1]); stitch(s, [-17, 0], [-7, 0], 3, C.ink); felt(s, smooth([[-46, 8], [0, 48], [46, 8], [0, 16]]), '#c98350', { sewn: C.cream }); },
  master: (s) => { felt(s, smooth([[-38, -14], [-36, 22], [0, 40], [36, 22], [38, -14], [20, -34], [-20, -34]]), '#e6e9f7'); face(s, 0, { beard: '#ffffff', brow: '#ffffff' }); felt(s, smooth([[-32, 12], [-20, 34], [0, 38], [20, 34], [32, 12], [0, 24]]), '#e6e9f7', { up: 1.5 }); felt(s, box(0, 24, 58, 9, 4), C.violet, { up: 1.5 }); },
};
const THINGS: Record<Thing, (s: Sheet) => void> = {
  shoes: (s) => { for (const [x, y] of [[-14, 10], [14, -12]]) { felt(s, smooth([[x - 26, y - 8], [x - 26, y + 16], [x - 8, y + 16], [x + 2, y + 2], [x + 26, y - 2], [x + 28, y - 10]]), C.coral); felt(s, box(x + 1, y - 13, 56, 9, 4), C.cream, { up: 1.5 }); } },
  snack: (s) => { felt(s, [[-26, -36], [26, -36], [30, 12], [-30, 12]], '#c98350', { sewn: C.cream }); for (const [x, y] of [[-14, 18], [14, 18], [0, 28]]) { felt(s, oval(x, y, 15, 13), C.cream); s.fill(oval(x, y + 8, 3), C.coral); } felt(s, [[-30, 14], [-15, 6], [0, 14], [15, 6], [30, 14], [28, -10], [-28, -10]], '#c98350', { up: 1.5 }); },
  glass: (s) => { felt(s, [[-38, -20], [-28, -34], [8, 0], [-4, 14]], '#7a5cc9'); felt(s, [[-6, 14], [10, -2], [34, 18], [16, 36]], C.gold, { sewn: C.brown }); felt(s, oval(27, 29, 15, 9, -45), C.sky, { up: 1.5 }); },
  boat: (s) => { felt(s, smooth([[-40, 2], [-26, -26], [26, -26], [40, 2], [0, -6]]), C.brown, { sewn: C.cream }); stitch(s, [-18, 30], [16, -24], 6, C.gold); felt(s, oval(-22, 34, 7, 12, 35), C.gold, { up: 1.5 }); seam(s, [[-40, -34], [40, -34]], 11, 5, 5, C.sky); },
  pocket: (s) => { felt(s, smooth([[-30, 22], [-30, -20], [0, -36], [30, -20], [30, 22]], true, 4), '#2f6fc0', { sewn: C.gold }); felt(s, box(0, 22, 66, 14, 4), C.sky, { up: 2 }); felt(s, oval(0, 22, 5), C.coral, { up: 1.5 }); },
  dyes: (s) => { for (const [x, y, t] of [[-20, 12, C.coral], [20, 14, C.mint], [0, -16, C.violet]] as const) { felt(s, smooth([[x - 18, y - 14], [x - 14, y + 8], [x, y + 14], [x + 14, y + 8], [x + 18, y - 14]], true, 4), C.cream); felt(s, oval(x, y + 9, 13, 7), t, { up: 1 }); } },
};

function plate(s: Sheet, kind: string, w: number, h: number): void {
  const r = Math.min(16, h / 3), p = box(0, 0, w - 12, h - 12, r), tone = kind === 'main' ? C.coral : kind === 'dark' ? '#151b3d' : kind === 'gold' ? C.gold : kind === 'doubt' ? '#ffd27a' : kind === 'mint' ? '#a9ecd0' : kind === 'torn' ? '#ffc0b0' : C.cream;
  if (kind === 'line2') { s.fill(p, '#ece4f2', { tooth: 0.2 }); return; }
  felt(s, p, tone, { up: 4 }); const q = box(0, 0, w - 26, h - 26, Math.max(4, r - 6)); seam(s, [...q, q[0]], 10, 7, 2.8, kind === 'dark' ? C.dim : kind === 'main' ? '#ffd9c8' : kind === 'gold' ? '#a86a10' : C.coral, kind === 'note' ? 0.6 : 0.9);
}
const round = (r: number): Pt[] => Array.from({ length: 145 }, (_, i) => [Math.cos(i * Math.PI / 72) * r, Math.sin(i * Math.PI / 72) * r]);
function hoop(s: Sheet, r: number, inside: (() => void) | null, ring = '#d99a5c'): void { s.shade(round( r), 14, 3, -8, 0.6, '#060a24'); s.fill(round( r - 4), CLOTHS[0]); s.lay(s.area(round( r - 4)), weave(CLOTHS[0])); inside?.(); s.lay(s.line(round( r - 7), 16), ring, { cloud: 0.3, tooth: 0.3 }); s.lay(s.line(round( r - 4), 3), '#ffd9a0', { alpha: 0.6 }); s.lay(s.line(round( r - 13), 3), '#7a4a28', { alpha: 0.6 }); felt(s, box(0, r - 2, 26, 18, 4), C.gold, { up: 2 }); }

/** The great bay that the twenty scraps hide: one picture, five by four. */
function bay(s: Sheet): void {
  satin(s, box(0, 0, 640, 512), 0, 9, '#2c62b0', 2, 60); const r = dice(9);
  for (let i = 0; i < 26; i++) { const y = 240 - i * 19, p: Pt[] = []; for (let x = -320; x <= 320; x += 9) p.push([x, y + Math.sin((x + i * 40) / 21) * 5]); seam(s, p, 18, 16, 4, '#8cc8f8', 0.7); }
  const isle = (p: Pt[], tone: string): void => { const q = smooth(p); felt(s, q, '#f7dfae', { up: 6 }); const m = q.reduce((a, v) => [a[0] + v[0] / q.length, a[1] + v[1] / q.length], [0, 0]); const inner = q.map(([x, y]) => [m[0] + (x - m[0]) * 0.88, m[1] + (y - m[1]) * 0.88] as Pt); satin(s, inner, 60, 7, tone, 5, 30); };
  isle([[-320, 256], [-320, 60], [-250, 90], [-200, 160], [-120, 180], [-90, 256]], '#6fb86a'); isle([[320, 256], [130, 256], [150, 190], [230, 170], [270, 90], [320, 60]], '#d99a4a'); isle([[-320, -256], [-320, -90], [-260, -80], [-220, -150], [-130, -170], [-110, -256]], '#4fa58a'); isle([[320, -256], [60, -256], [110, -190], [200, -180], [240, -110], [320, -90]], '#a884dc');
  isle([[-90, 20], [-70, 90], [0, 116], [80, 84], [104, 10], [66, -64], [-10, -92], [-80, -52]], '#8fc26a'); for (const [x, y] of [[-30, 40], [30, 60], [48, -10], [-44, -20]]) { satin(s, oval(x, y, 17), 30, 5, '#3f9a5c', 4, 14); } s.lay(s.line(smooth([[-6, 110], [6, 60], [-10, 10], [8, -40], [0, -90]], false), 12), '#69b4f2'); felt(s, box(0, 6, 34, 26, 4), C.coral, { up: 3 }); felt(s, [[-24, 18], [0, 42], [24, 18]], C.cream, { up: 3 });
  for (let i = 0; i < 9; i++) { const x = -260 + r() * 520, y = -130 + r() * 260; if (Math.abs(x) < 130 && Math.abs(y) < 130) continue; felt(s, smooth([[x - 14, y], [x - 9, y - 9], [x + 9, y - 9], [x + 14, y]], true, 4), C.cream, { up: 2 }); stitch(s, [x, y], [x, y + 18], 3, C.brown); felt(s, [[x + 2, y + 18], [x + 14, y + 3], [x + 2, y + 3]], C.coral, { up: 1 }); }
}
function title(s: Sheet): void { hoop(s, 306, () => {
  const inside = s.area(oval(0, 0, 296)), t = new Sheet(1, 1, 1); void t; satin(s, oval(0, 0, 296), 0, 8, '#2c62b0', 3, 52); for (let i = 0; i < 22; i++) { const y = 280 - i * 27, p: Pt[] = [], w = Math.sqrt(Math.max(0, 288 * 288 - y * y)); for (let x = -w; x <= w; x += 8) p.push([x, y + Math.sin((x + i * 31) / 19) * 5]); if (p.length > 3) seam(s, p, 17, 14, 4.4, '#8cc8f8', 0.8); } void inside;
  const q = smooth([[-190, -30], [-170, 80], [-80, 150], [60, 160], [170, 90], [206, -20], [130, -130], [0, -170], [-120, -130]]); felt(s, q, '#f7dfae', { up: 8 }); satin(s, q.map(([x, y]) => [x * 0.92, y * 0.92]), 90, 7, '#8fc26a', 5, 34); const riv = smooth([[-30, 150], [-10, 90], [-50, 30], [-10, -40], [10, -165]], false); s.lay(s.line(riv, 40), '#2f6fc0'); seam(s, riv, 18, 6, 6, '#bfe4ff');
  for (const [x, y, k] of [[-120, 40, 1.4], [-84, 76, 1], [90, 90, 1.3], [132, 60, 1]] as const) { const p = smooth([[x - 34 * k, y - 18 * k], [x - 12 * k, y + 16 * k], [x, y + 24 * k], [x + 12 * k, y + 16 * k], [x + 34 * k, y - 18 * k]], false, 5); satin(s, [...p, [x, y - 24 * k]], 74, 6, '#e39a3f', 8, 20); seam(s, p, 10, 4, 5, '#ffe0a0'); }
  for (const [x, y] of [[-120, -50], [-84, -84], [-150, -14], [70, -96], [100, -60]]) { stitch(s, [x, y - 26], [x, y - 8], 7, C.brown); satin(s, oval(x, y + 6, 23), 30, 6, '#3f9a5c', 9, 17); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; stitch(s, [x + Math.cos(a) * 9, y + 6 + Math.sin(a) * 9], [x + Math.cos(a) * 20, y + 6 + Math.sin(a) * 20], 4, '#8ee0a0'); } }
  seam(s, smooth([[0, -200], [40, -110], [40, -20], [90, 20], [150, 0]], false), 16, 11, 7, C.coral); }); }

type Made = [w: number, h: number, k: number, how: (s: Sheet) => void];
export const PAINTINGS: Record<string, Made> = {
  title: [660, 660, 1.4, title], bay: [640, 512, 1.4, bay],
  knot: [84, 84, 1.8, (s) => { felt(s, smooth([[-24, -22], [-27, 4], [-9, 18], [9, 18], [27, 4], [24, -22]]), '#8f9ad0', { up: 4, sewn: C.cream, w: 2.4 }); felt(s, smooth([[-13, 16], [-19, 33], [0, 27], [19, 33], [13, 16]]), C.dim, { up: 1.5 }); s.lay(s.line(smooth([[-7, 6], [0, 11], [7, 5], [0, -3], [0, -8]], false, 5), 5), C.cream); s.fill(oval(0, -16, 3), C.cream); }],
  none: [44, 44, 2, (s) => { stitch(s, [-9, -9], [9, 9], 5, C.cream, 0.9); stitch(s, [9, -9], [-9, 9], 5, C.cream, 0.9); }],
  walker: [76, 92, 2, (s) => { felt(s, smooth([[-19, -40], [-13, -8], [13, -8], [19, -40]], true, 4), C.coral, { up: 4 }); for (const x of [-8, 8]) felt(s, oval(x, -41, 7, 4), C.ink, { up: 1 }); felt(s, oval(0, 6, 18), SKIN[0], { up: 2 }); eyes(s, 0, 5, 7, 2.6); felt(s, smooth([[-26, 14], [0, 42], [26, 14], [0, 18]]), C.gold, { up: 2, sewn: C.brown, w: 2 }); }],
  thread: [44, 14, 2, (s) => stitch(s, [-15, 0], [15, 0], 8, C.coral)], glint: [120, 120, 1.4, (s) => { s.lay(s.line(box(0, 0, 100, 100, 14).concat([[50, 36]]), 7), C.gold); }], aim: [116, 116, 1.5, (s) => { const p = box(0, 0, 98, 98, 14); seam(s, [...p, p[0]], 14, 8, 6, C.gold); }],
  coast: [CELL, 16, 1.5, (s) => seam(s, [[-H, 0], [H, 0]], 11, 2, 5, C.cream)], edge: [CELL, 8, 1.2, (s) => seam(s, [[-H + 4, 0], [H - 4, 0]], 5, 9, 1.8, C.dim, 0.5)],
  torn: [52, 52, 2.2, (s) => { s.fill(oval(0, 0, 22), '#8a1f2a'); s.lay(s.line([[-13, 9], [-4, 2], [-8, -3]], 5), C.cream); s.lay(s.line([[13, -9], [4, -2], [8, 3]], 5), C.cream); }], right: [52, 52, 2.2, (s) => { s.fill(oval(0, 0, 22), '#1f7a56'); s.lay(s.line([[-11, 0], [-3, -8], [12, 9]], 6), C.cream); }], proven: [52, 52, 2.2, (s) => { s.fill(oval(0, 0, 22), '#c9302e'); for (const d of [-1, 1]) s.lay(s.line([[-9, -9 * d], [9, 9 * d]], 6), C.cream); }], doubt: [52, 52, 2.2, (s) => { s.fill(oval(0, 0, 22), C.gold); s.lay(s.line(smooth([[-7, 7], [0, 13], [7, 6], [0, -1], [0, -6]], false, 5), 5), C.ink); s.fill(oval(0, -13, 3), C.ink); }], sure: [52, 52, 2.2, (s) => { s.fill(oval(0, 0, 22), C.gold); const p: Pt[] = Array.from({ length: 10 }, (_, i) => { const a = Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? 7 : 16; return [Math.cos(a) * q, Math.sin(a) * q]; }); s.fill(p, C.ink); }],
  spool: [64, 64, 2, (s) => { felt(s, box(0, 20, 38, 9, 4), '#d99a5c', { up: 2 }); felt(s, box(0, -20, 38, 9, 4), '#d99a5c', { up: 2 }); for (let i = 0; i < 6; i++) stitch(s, [-15, 13 - i * 5.4], [15, 14 - i * 5.4], 5.6, C.coral); }],
  bead: [30, 30, 2.2, (s) => { s.fill(oval(1, -2, 11), [10, 12, 36] as RGB, { alpha: 0.4 }); s.fill(oval(0, 0, 10), C.gold); s.fill(oval(-3, 4, 3), '#ffffff'); }], 'bead-off': [30, 30, 2.2, (s) => { s.lay(s.line(oval(0, 0, 9), 3), C.dim); }],
  'seal-quick': [84, 84, 2, (s) => { felt(s, oval(0, 0, 34), C.gold, { sewn: C.coral }); felt(s, oval(0, 0, 14), C.coral, { up: 1.5 }); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; stitch(s, [Math.cos(a) * 17, Math.sin(a) * 17], [Math.cos(a) * 25, Math.sin(a) * 25], 4, C.coral); } }], 'seal-guess': [84, 84, 2, (s) => { felt(s, oval(0, 0, 34), C.violet, { sewn: C.cream }); s.fill(smooth([[-22, 0], [0, 14], [22, 0], [0, -14]]), C.cream); s.fill(oval(0, 0, 9), C.ink); s.fill(oval(-3, 3, 3), '#ffffff'); }], 'seal-whole': [84, 84, 2, (s) => { felt(s, oval(0, 0, 34), C.mint, { sewn: '#1f7a56' }); s.lay(s.line([[-15, 0], [-4, -11], [17, 13]], 8), '#1f7a56'); }], 'seal-none': [84, 84, 2, (s) => seam(s, oval(0, 0, 31), 8, 8, 3, C.dim)],
  hoop: [220, 224, 1.5, (s) => hoop(s, 98, null)], 'hoop-shut': [220, 224, 1.5, (s) => { s.lay(s.line(oval(0, 0, 92), 5), C.dim, { alpha: 0.5 }); seam(s, oval(0, 0, 80), 12, 12, 3, C.dim, 0.6); }],
  scrap: [130, 130, 1.4, (s) => { felt(s, box(0, 0, 124, 124, 5), '#37427c', { up: 3 }); const p = box(0, 0, 106, 106, 4); seam(s, [...p, p[0]], 10, 8, 3, C.dim); }],
  pause: [44, 44, 2.4, (s) => { for (const x of [-8, 8]) s.fill(box(x, 0, 8, 26, 3), C.ink); }], left: [44, 44, 2.4, (s) => s.lay(s.line([[7, 13], [-8, 0], [7, -13]], 7), C.ink)], right2: [44, 44, 2.4, (s) => s.lay(s.line([[-7, 13], [8, 0], [-7, -13]], 7), C.ink)], needle: [150, 30, 2, (s) => { s.lay(s.line([[-68, 0], [40, 0], [68, 0]], (t) => 1.5 + t * 6), '#e3e9fb'); s.lay(s.line([[46, 0], [58, 0]], 2.4), C.ink); }],
  finger: [70, 80, 2, (s) => { felt(s, smooth([[-7, 34], [7, 34], [9, 6], [26, 0], [24, -26], [10, -36], [-12, -36], [-26, -12], [-19, -5], [-9, -10]]), C.cream, { up: 4 }); }],
};
for (const g of ['p', 'h', 'w', 's'] as Ground[]) for (const on of [0, 1]) PAINTINGS[`land-${g}-${on}`] = [CELL, CELL, 1.4, (s) => land(s, g, !!on)];
for (let m = 0; m < 16; m++) for (const on of [0, 1]) PAINTINGS[`river-${m}-${on}`] = [CELL, CELL, 1.4, (s) => land(s, 'r', !!on, m)];
CLOTHS.forEach((c, i) => { PAINTINGS['cloth-' + i] = [720, 1280, 0.9, (s) => { s.lay(s.all(), weave(c)); s.lay(s.all(), (x, y) => { const d = Math.max(0, Math.hypot(x / 460, y / 800) - 0.55); return [6, 8, 30, Math.min(0.55, d)]; }); }]; });
for (const m of Object.keys(MARKS) as Mark[]) PAINTINGS['mark-' + m] = [96, 96, 2, (s) => { felt(s, box(0, 0, 84, 84, 20), BACK[m], { up: 4 }); MARKS[m](s); }];
for (const w of Object.keys(PEOPLE) as Who[]) PAINTINGS['who-' + w] = [108, 108, 2, PEOPLE[w]];
for (const t of Object.keys(THINGS) as Thing[]) PAINTINGS['thing-' + t] = [100, 100, 2, THINGS[t]];

const TINT: Record<Ground, string> = { p: '#8fc26a', h: '#d08c3e', r: '#4f9be8', w: '#2f8a5c', s: '#2c62b0' };
/** A whole isle, very small, for the pages of the atlas. */
function mini(s: Sheet, land: string[], on: boolean): void { const n = land.length, w = land[0].length, k = 118 / Math.max(n, w); land.forEach((l, j) => [...l].forEach((g, i) => { const p = box((i - (w - 1) / 2) * k, ((n - 1) / 2 - j) * k, k, k); if (on) satin(s, p, g === 's' || g === 'r' ? 0 : 90, 3.4, TINT[g as Ground], i + j * 7, 12); else { s.fill(p, TINT[g as Ground], { alpha: 0.28 }); } })); }
/** Borders for the pages, twelve kinds. */
function frill(s: Sheet, i: number): void { const tone = [C.coral, C.gold, C.mint, C.sky, C.violet, C.rose][i % 6], two = [C.cream, C.coral, C.gold][i % 3]; for (let x = -330; x <= 330; x += 22) { const n = Math.round((x + 330) / 22); if (i % 4 === 0) { stitch(s, [x - 9, n % 2 ? 6 : -6], [x + 9, n % 2 ? -6 : 6], 4.4, tone); } else if (i % 4 === 1) { stitch(s, [x - 6, -6], [x + 6, 6], 3.6, n % 2 ? tone : two); stitch(s, [x + 6, -6], [x - 6, 6], 3.6, n % 2 ? tone : two); } else if (i % 4 === 2) { felt(s, oval(x, 0, 7), n % 2 ? tone : two, { up: 2 }); } else { for (const a of [90, 210, 330]) { const q = a * Math.PI / 180; stitch(s, [x, 0], [x + Math.cos(q) * 9, Math.sin(q) * 9], 4, n % 2 ? tone : two); } } } }

const done = new Set<string>();
export class Art {
  private tool: Paint;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  private make(name: string, w: number, h: number, k: number, how: (s: Sheet) => void): string { if (HAVE[name]) return name; if (!done.has(name)) { const s = new Sheet(w, h, k); how(s); this.tool.write(name, s.pixels(), { width: w, height: h }); done.add(name); } return name; }
  get(name: string): string { const p = PAINTINGS[name]; if (!p) throw new Error('art.ts has no ' + name); return this.make(name, ...p); }
  has(name: string): boolean { return done.has(name) || !!HAVE[name]; }
  mini(id: string, land: string[], on: boolean): string { return this.make(`mini-${id}-${on ? 1 : 0}`, 124, 124, 1.5, (s) => mini(s, land, on)); }
  frill(i: number): string { return this.make('frill-' + i, 700, 26, 1.3, (s) => frill(s, i)); }
  plate(kind: string, w: number, h: number): string { const a = Math.round(w), b = Math.round(h); return this.make(`plate-${kind}-${a}x${b}`, a, b, Math.min(1.6, 2000 / Math.max(a, b)), (s) => plate(s, kind, a, b)); }
}
