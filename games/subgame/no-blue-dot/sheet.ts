// The paper map: painted once from the same hill the runner stands on, then shown turned, moved and enlarged.
// White is open wood, yellow is open land, dark green is what you cannot push through; brown lines are height,
// blue is water, black is stone and what people built.
import { Pic, box, circle, cut, join, line, oval, poly, ringed, both, noise, type Shape } from './brush';
import { G, dist, heightAt, type Edge, type P, type Thing, type World } from './world';

type V = [number, number];
const BLACK = '#26262e', BROWN = '#a65c24', BLUE = '#1f7fc0', GREEN = '#2f7a42', L = (pts: V[], r: number): Shape => line(pts, r);
const tri = (s: number, y = 0): Shape => poly([[0, y - s], [s * 0.9, y + s * 0.7], [-s * 0.9, y + s * 0.7]], 0.4), roof = (p: Pic, w: number, h: number): void => { p.fill(box(0, 0, w, h), BLACK); };
/** Drawn in a square of 26 by 26, the middle is the place. */
export const SIGN: Record<string, (p: Pic) => void> = {
  boulder: (p) => { p.fill(circle(0, 0, 5), BLACK); }, spike: (p) => { p.fill(tri(8, 1), BLACK); }, leanspike: (p) => { p.fill(ringed(tri(6.4, 1), 1.1), BLACK); }, twins: (p) => { for (const s of [-1, 1]) p.fill(circle(s * 5, 0, 3.8), BLACK); }, flatstone: (p) => { p.fill(oval(0, 0, 8, 3.6), BLACK); }, holestone: (p) => { p.fill(circle(0, 0, 6.5), BLACK); p.fill(circle(0, 0, 2.6), '#ffffff'); }, lowstone: (p) => p.fill(circle(0, 0, 2.8), BLACK), cairn: (p) => { p.fill(ringed(circle(0, 0, 6.4), 1.1), BLACK); p.fill(circle(0, 0, 2.2), BLACK); }, circle: (p) => { for (let i = 0; i < 9; i++) p.fill(circle(Math.cos(i * 0.698) * 8.4, Math.sin(i * 0.698) * 8.4, 1.9), BLACK); }, halfcircle: (p) => { for (let i = 0; i < 5; i++) p.fill(circle(Math.cos(i * 0.698) * 8.4, -Math.sin(i * 0.698) * 8.4, 1.9), BLACK); }, marker: (p) => { p.fill(box(0, 1, 6, 10), BLACK); p.fill(circle(0, -5, 3), BLACK); }, summit: (p) => { p.fill(ringed(tri(8, 1), 1.1), BROWN); p.fill(circle(0, 1.6, 2), BLACK); },
  lonetree: (p) => { p.fill(circle(0, 0, 6.4), GREEN); p.fill(circle(0, 0, 2.4), '#ffffff'); }, three: (p) => { for (const x of [-8, 0, 8]) p.fill(circle(x, 0, 3.6), GREEN); }, two: (p) => { for (const x of [-4.5, 4.5]) p.fill(circle(x, 0, 3.6), GREEN); }, peartree: (p) => { p.fill(circle(0, 0, 8), GREEN); p.fill(ringed(circle(0, 0, 4.4), 1.1), '#ffffff'); }, appletree: (p) => { p.fill(circle(0, 0, 5), GREEN); }, willow: (p) => { p.fill(both(circle(0, 2, 8), box(0, -4, 30, 12)), GREEN); for (const x of [-6, 0, 6]) p.fill(L([[x, 1], [x, 7]], 0.9), GREEN); }, stump: (p) => { for (const a of [0, 1.05, 2.1]) p.fill(L([[-Math.cos(a) * 5, -Math.sin(a) * 5], [Math.cos(a) * 5, Math.sin(a) * 5]], 0.9), GREEN); }, fallen: (p) => { p.fill(L([[-9, 4], [8, -3]], 1.7), GREEN); for (const s of [-4, 0, 4]) p.fill(L([[-9, 4], [-12, 4 + s * 1.4]], 0.9), GREEN); }, log: (p) => p.fill(L([[-9, 0], [9, 0]], 1.5), BLACK),
  pit: (p) => { p.fill(both(ringed(circle(0, -2, 7), 1.4), box(0, 6, 30, 16)), BROWN); for (const x of [-4, 0, 4]) p.fill(L([[x, 4.6 - Math.abs(x) * 0.3], [x, 0.8]], 0.8), BROWN); }, gully: (p) => { for (const s of [-1, 1]) p.fill(L([[s * 3, 8], [0, 0]], 1.2), BROWN); p.fill(L([[0, 0], [0, -8]], 1.2), BROWN); }, mound: (p) => { p.fill(oval(0, 0, 6, 4), BROWN); },
  well: (p) => { p.fill(ringed(box(0, 0, 11, 11), 1.3), BLUE); p.fill(circle(0, 0, 2.2), BLUE); }, cistern: (p) => { p.fill(box(0, 0, 13, 9), BLUE); p.fill(ringed(box(0, 0, 13, 9), 0.9), BLACK); }, spring: (p) => { p.fill(both(ringed(circle(0, 0, 6), 1.5), box(0, -6, 30, 13)), BLUE); p.fill(L([[0, 2], [0, 10]], 1.1), BLUE); }, puddle: (p) => { p.fill(circle(0, 0, 3.6), BLUE); }, sluice: (p) => { p.fill(L([[-7, -5], [7, 5]], 1.5), BLUE); p.fill(L([[-7, 5], [7, -5]], 1.5), BLUE); }, boat: (p) => { p.fill(both(circle(0, -6, 10), box(0, 4, 30, 12)), BLACK); },
  cabin: (p) => { roof(p, 14, 11); p.fill(box(7, -7, 3, 4), BLACK); }, hut: (p) => roof(p, 9, 9), shed: (p) => roof(p, 19, 10), pump: (p) => { roof(p, 9, 9); p.fill(ringed(circle(0, 0, 9), 1.1), BLUE); }, ruin: (p) => { p.fill(cut(ringed(box(0, 0, 14, 11), 1.1), join([box(4, -6, 5, 6), box(-7, 3, 5, 5)])), BLACK); }, tower: (p) => { p.fill(circle(0, 0, 6.4), BLACK); p.fill(box(0, 0, 1.8, 9), '#ffffff'); p.fill(box(0, 0, 9, 1.8), '#ffffff'); }, lookout: (p) => { p.fill(L([[-6, 7], [-3, -4]], 1.1), BLACK); p.fill(L([[6, 7], [3, -4]], 1.1), BLACK); p.fill(box(0, -6, 12, 5), BLACK); }, pole: (p) => { p.fill(L([[-3, 8], [-3, -8]], 1.1), BLACK); p.fill(poly([[-3, -8], [7, -5], [-3, -2]]), BLACK); }, hives: (p) => { for (const x of [-6, 0, 6]) p.fill(box(x, 0, 4, 5), BLACK); }, crate: (p) => { p.fill(ringed(box(0, 0, 8, 7), 1), BLACK); }, fold: (p) => { p.fill(cut(ringed(box(0, 0, 18, 13), 1.2), box(9, 0, 6, 5)), BLACK); }, railhead: (p) => { p.fill(box(0, 0, 11, 6, 2), BLACK); p.fill(L([[-8, 5], [8, 5]], 0.9), BLACK); }, gate: (p) => { for (const s of [-1, 1]) p.fill(L([[s * 6, -5], [s * 6, 5]], 1.5), BLACK); p.fill(L([[-6, 0], [6, -4]], 0.9), BLACK); }, bell: (p) => { p.fill(join([circle(0, -3, 4.4), poly([[-7, 5], [-4, -3], [4, -3], [7, 5]])]), BLACK); }, sign: (p) => { p.fill(L([[0, 7], [0, -6]], 1), BLACK); p.fill(box(0, -5, 10, 4), BLACK); }, fork: (p) => { p.fill(L([[0, 8], [0, -7]], 1.1), BLACK); p.fill(box(4, -6, 9, 3.6), BLACK); p.fill(box(-4, -1, 9, 3.6), BLACK); }, bridge: (p) => { for (const s of [-1, 1]) p.fill(L([[-7, s * 4], [7, s * 4]], 1.4), BLACK); }, boardwalk: (p) => { for (const x of [-6, -2, 2, 6]) p.fill(L([[x, -5], [x, 5]], 1), BLACK); }, start: (p) => { p.fill(ringed(tri(10, 1), 1.3), '#8a2c96'); },
  corner: () => undefined, fencecorner: () => undefined, gap: () => undefined, bank: () => undefined, bend: () => undefined, wallcross: () => undefined, wallend: () => undefined,
};
/** Symbols that can be looked up while playing: map signs of points, lines and ground. */
export interface Sheet { s: number; w: number; h: number; d: Uint8Array; x0: number; y1: number }
const cache = new Map<string, { w: number; d: Uint8ClampedArray }>();
export function sign(kind: string, k: number): { w: number; d: Uint8ClampedArray } { const id = kind + k; let v = cache.get(id); if (!v) { const p = new Pic(28, 28, k); SIGN[kind]?.(p); const q = p.done(); v = { w: q.width, d: q.data }; cache.set(id, v); } return v; }

const LAND: Record<number, V3> = { [G.grass]: [252, 214, 118], [G.wood]: [255, 254, 248], [G.thicket]: [104, 184, 112], [G.road]: [255, 254, 248], [G.path]: [255, 254, 248], [G.marsh]: [252, 224, 140], [G.water]: [110, 190, 232], [G.cliff]: [255, 254, 248], [G.stream]: [255, 254, 248], [G.board]: [252, 224, 140], [G.rail]: [252, 214, 118] };
type V3 = [number, number, number];
/** `only`: the very first map, with nothing on it but roads, water and what stands at this place. */
export function sheet(w: World, s = 2.4, only: P | null = null): Sheet {
  const W = Math.round(w.w * s), H = Math.round(w.h * s), d = new Uint8Array(W * H * 4), y1 = w.y0 + w.h, flat = ['goose', 'marsh'].includes(w.c.id), step = flat ? 1 : w.c.id === 'orchard' || w.c.id === 'mist' ? 1.5 : w.c.id === 'ridge' ? 4 : 2.5;
  const wet = (i: number, j: number): boolean => i >= 0 && j >= 0 && i < w.w && j < w.h && w.drawn[j * w.w + i] === G.water;
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const x = w.x0 + (i + 0.5) / s, y = y1 - (j + 0.5) / s, gi = Math.min(w.w - 1, (i / s) | 0), gj = Math.min(w.h - 1, Math.max(0, Math.floor(y - w.y0))), was = w.drawn[gj * w.w + gi], g = !only ? was : was === G.water || (wet(gi - 5, gj) && wet(gi + 5, gj)) || (wet(gi, gj - 5) && wet(gi, gj + 5)) ? G.water : G.grass, c = LAND[g], o = (j * W + i) * 4, n = 0.97 + 0.03 * noise(i / 2, j / 2); let R = c[0] * n, Gr = c[1] * n, B = c[2] * n;
    const h = heightAt(w, x, y), gx = heightAt(w, x + 1, y) - h, gy = heightAt(w, x, y + 1) - h, q = h / step, e = Math.abs(q - Math.round(q)) * step, slope = Math.hypot(gx, gy), px = (e / Math.max(0.02, slope)) * s, wide = Math.round(q) % 5 === 0 ? 1.5 : 0.85, l = slope < 0.004 || only ? 0 : Math.max(0, Math.min(1, wide + 0.5 - px)) * 0.85; if (l > 0 && g !== G.water) { R += (166 - R) * l; Gr += (92 - Gr) * l; B += (36 - B) * l; }
    if (g === G.marsh && j % 7 < 1.6) { R = 40; Gr = 140; B = 204; }
    d[o] = R; d[o + 1] = Gr; d[o + 2] = B; d[o + 3] = 255;
  }
  const out: Sheet = { s, w: W, h: H, d, x0: w.x0, y1 };
  if (only) { for (const e of w.edges) if (e.map && (e.kind === 'road' || e.kind === 'stream')) edge(out, e); for (const t of w.things) if (t.map && (t.kind === 'start' || dist([t.x, t.y], only) < 14)) stamp(out, t.kind, t.x, t.y); return out; }
  if (s >= 1) for (const e of w.edges) if (e.map) edge(out, e); for (const e of w.edges) if (e.map && s < 1 && e.kind === 'stream') rule(out, e.pts, 1, [31, 127, 192]); else if (e.map && s < 1 && e.kind === 'road') rule(out, e.pts, 0.9, [38, 38, 46], 0.7); else if (e.map && s >= 1 && (e.kind === 'road' || e.kind === 'path')) edge(out, e);
  if (s >= 1) for (const t of w.things) if (t.map && !(t.kind === 'lowstone' && w.c.id === 'birch')) stamp(out, t.kind, t.x, t.y); return out;
}
const at = (m: Sheet, p: P): V => [(p[0] - m.x0) * m.s, (m.y1 - p[1]) * m.s];
const ink = (m: Sheet, o: number, c: V3, a: number): void => { if (a <= 0) return; m.d[o] += (c[0] - m.d[o]) * a; m.d[o + 1] += (c[1] - m.d[o + 1]) * a; m.d[o + 2] += (c[2] - m.d[o + 2]) * a; };
/** A line of `r` pixels half width; `gap` leaves holes every so many pixels. */
export function rule(m: Sheet, pts: P[], r: number, c: V3, alpha = 1, on = 0, off = 0): void {
  let run = 0; for (let i = 1; i < pts.length; i++) {
    const a = at(m, pts[i - 1]), b = at(m, pts[i]), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    for (let y = Math.max(0, Math.floor(Math.min(a[1], b[1]) - r - 1)); y <= Math.min(m.h - 1, Math.ceil(Math.max(a[1], b[1]) + r + 1)); y++) for (let x = Math.max(0, Math.floor(Math.min(a[0], b[0]) - r - 1)); x <= Math.min(m.w - 1, Math.ceil(Math.max(a[0], b[0]) + r + 1)); x++) { const t = ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / (l * l); if (t < 0 && i > 1 && !on) { /* the piece before drew the joint */ } const u = Math.max(0, Math.min(1, t)); if (on && (run + u * l) % (on + off) > on) continue; ink(m, (y * m.w + x) * 4, c, Math.max(0, Math.min(1, r + 0.5 - Math.hypot(x - a[0] - (b[0] - a[0]) * u, y - a[1] - (b[1] - a[1]) * u))) * alpha); }
    run += l;
  }
}
/** Short strokes across a line, on one side or both. */
function teeth(m: Sheet, pts: P[], every: number, len: number, c: V3, sides: number, r = 0.8): void { let next = every / 2, run = 0; for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], l = dist(a, b) || 1; while (next < run + l) { const t = (next - run) / l, x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t, nx = (b[1] - a[1]) / l, ny = -(b[0] - a[0]) / l; rule(m, [[x - (sides === 2 ? nx * len : 0), y - (sides === 2 ? ny * len : 0)], [x + nx * len, y + ny * len]], r, c); next += every; } run += l; } }
export function edge(m: Sheet, e: Edge): void {
  const K: V3 = [38, 38, 46], N: V3 = [166, 92, 36], U: V3 = [31, 127, 192], g: V3 = [47, 122, 66];
  switch (e.kind) {
    case 'road': rule(m, e.pts, 3.2, K); rule(m, e.pts, 1.9, [236, 200, 150]); break; case 'path': rule(m, e.pts, 1.25, K, 1, 9, 4); break; case 'fence': rule(m, e.pts, 0.9, K); teeth(m, e.pts, 5, 1.7, K, 1); break; case 'wall': rule(m, e.pts, 1, K); teeth(m, e.pts, 5, 0.12, K, 2, 2.4); break; case 'stream': rule(m, e.pts, 1.8, U); break; case 'ditch': rule(m, e.pts, 1.2, U, 1, 8, 4); break; case 'bank': rule(m, e.pts, 1.2, N); teeth(m, e.pts, 3.2, 1.9, N, 1, 0.7); break; case 'dam': rule(m, e.pts, 1.1, N); teeth(m, e.pts, 3.2, 1.8, N, 2, 0.7); break; case 'cliff': rule(m, e.pts, 2, K); teeth(m, e.pts, 3, 2.4, K, 1, 1); break; case 'rail': rule(m, e.pts, 0.9, K); teeth(m, e.pts, 3.6, 1.6, K, 2, 0.8); break; case 'board': rule(m, e.pts, 1.9, K, 1, 3, 3); break; case 'gully': rule(m, e.pts, 1.2, N, 1, 5, 3); break;
    case 'row': { let run = 0; for (let i = 1; i < e.pts.length; i++) { run += dist(e.pts[i], e.pts[i - 1]); if (run > 7.5) { run = 0; rule(m, [e.pts[i], [e.pts[i][0] + 0.05, e.pts[i][1]]], 3.4, g); } } break; } default:
  }
}
export function stamp(m: Sheet, kind: string, x: number, y: number): void { const q = sign(kind, 1), [cx, cy] = at(m, [x, y]), ox = Math.round(cx - q.w / 2), oy = Math.round(cy - q.w / 2); for (let j = 0; j < q.w; j++) for (let i = 0; i < q.w; i++) { const X = ox + i, Y = oy + j; if (X < 0 || Y < 0 || X >= m.w || Y >= m.h) continue; const k = (j * q.w + i) * 4; ink(m, (Y * m.w + X) * 4, [q.d[k], q.d[k + 1], q.d[k + 2]], q.d[k + 3] / 255); } }
/** Circles round the flags of this race, joined by lines, with their numbers. */
export function course(m: Sheet, flags: P[]): Sheet {
  const out = { ...m, d: m.d.slice() }, V: V3 = [138, 44, 150], R = 9; let a: P = [0, 0];
  flags.forEach((f, i) => { const l = dist(a, f), u: P = [(f[0] - a[0]) / l, (f[1] - a[1]) / l]; rule(out, [[a[0] + u[0] * R, a[1] + u[1] * R], [f[0] - u[0] * R, f[1] - u[1] * R]], 0.9, V, 0.55); const ring: P[] = Array.from({ length: 33 }, (_, q) => [f[0] + Math.cos((q * Math.PI) / 16) * R, f[1] + Math.sin((q * Math.PI) / 16) * R]); rule(out, ring, 1.5, V); if (i === flags.length - 1) rule(out, ring.map((p) => [f[0] + (p[0] - f[0]) * 0.76, f[1] + (p[1] - f[1]) * 0.76]), 1.2, V); digit(out, i + 1, f[0] + 13, f[1] + 11, V); a = f; }); return out;
}
/** Numbers made of seven strokes, so that no font is needed inside the map's pixels. */
function digit(m: Sheet, n: number, x: number, y: number, c: V3): void { const S: [V, V][] = [[[-1, 2], [1, 2]], [[1, 2], [1, 0]], [[1, 0], [1, -2]], [[-1, -2], [1, -2]], [[-1, 0], [-1, -2]], [[-1, 2], [-1, 0]], [[-1, 0], [1, 0]]], on = ['012345', '12', '01643', '01623', '5612', '05623', '056432', '012', '0123456', '012356'][n]; for (const pass of [0, 1]) for (const q of on) { const [a, b] = S[+q]; rule(m, [[x + a[0] * 2.2, y + a[1] * 2.2], [x + b[0] * 2.2, y + b[1] * 2.2]], pass ? 1.5 : 3.2, pass ? c : [255, 254, 248]); } }

// ───────── Shown in the hand ─────────
export interface Hold { /** Middle of the window on the hill, metres. */ x: number; y: number; /** Design pixels a metre. */ zoom: number; /** Turn, radians: 0 has north up. */ turn: number }
/** Copies the turned, enlarged part of the map into a block of w by h pixels with round corners. */
export function show(m: Sheet, v: Hold, out: Uint8Array, w: number, h: number, scale: number, fine: boolean): void {
  const c = Math.cos(v.turn), s = Math.sin(v.turn), k = m.s / (v.zoom * scale), mx = (v.x - m.x0) * m.s, my = (m.y1 - v.y) * m.s, r = 22 * scale, rim = 14 * m.s, d = m.d;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const o = (j * w + i) * 4, dx = i + 0.5 - w / 2, dy = j + 0.5 - h / 2, ex = Math.max(0, Math.abs(dx) - w / 2 + r), ey = Math.max(0, Math.abs(dy) - h / 2 + r); if (ex * ex + ey * ey > r * r) { out[o + 3] = 0; continue; }
    const x = mx + (dx * c + dy * s) * k, y = my + (dy * c - dx * s) * k; let R = 250, g = 246, b = 232, a = 255;
    if (x >= 0 && y >= 0 && x < m.w - 1 && y < m.h - 1) { if (fine) { const p = Math.max(0, x - 0.5), q = Math.max(0, y - 0.5), I = p | 0, J = q | 0, u = p - I, t = q - J, n = (J * m.w + I) * 4, e = n + m.w * 4, A = (1 - u) * (1 - t), B = u * (1 - t), C = (1 - u) * t, D = u * t; R = d[n] * A + d[n + 4] * B + d[e] * C + d[e + 4] * D; g = d[n + 1] * A + d[n + 5] * B + d[e + 1] * C + d[e + 5] * D; b = d[n + 2] * A + d[n + 6] * B + d[e + 2] * C + d[e + 6] * D; } else { const n = ((y | 0) * m.w + (x | 0)) * 4; R = d[n]; g = d[n + 1]; b = d[n + 2]; } }
    else if (x < -rim || y < -rim || x > m.w + rim || y > m.h + rim) { R = 72; g = 92; b = 84; a = 235; }
    // Folds: the sheet has been in a pocket.
    else { /* paper edge */ } const fx = Math.abs(((x / m.w) * 4 + 40) % 1 - 0.5) * 2, fy = Math.abs(((y / m.h) * 3 + 30) % 1 - 0.5) * 2; if (a === 255) { const f = 1 - Math.max(0, fx - 0.985) * 9 - Math.max(0, fy - 0.985) * 9 - (fx > 0.9 ? (fx - 0.9) * 0.18 : 0); R *= f; g *= f; b *= f; }
    out[o] = R; out[o + 1] = g; out[o + 2] = b; out[o + 3] = a;
  }
}
/** Where a place on the hill is inside the window, in design pixels from its middle (y up), and back. */
export const onSheet = (v: Hold, p: P): P => { const c = Math.cos(v.turn), s = Math.sin(v.turn), x = (p[0] - v.x) * v.zoom, y = (p[1] - v.y) * v.zoom; return [x * c + y * s, y * c - x * s]; };
export const onHill = (v: Hold, p: P): P => { const c = Math.cos(v.turn), s = Math.sin(v.turn), x = p[0] / v.zoom, y = p[1] / v.zoom; return [v.x + x * c - y * s, v.y + y * c + x * s]; };
export type { Thing };
