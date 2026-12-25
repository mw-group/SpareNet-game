// One hill, built from the numbers in courses.ts: heights, ground, long things (roads, fences, streams) and single
// things. The view and the map are both drawn from what stands here and nothing else.
import { noise, soft } from './brush';
import type { Course, Leg } from './courses';

export type P = [x: number, y: number];
export const G = { grass: 0, wood: 1, thicket: 2, road: 3, path: 4, marsh: 5, water: 6, cliff: 7, stream: 8, board: 9, rail: 10 } as const;
/** Metres a second, barefoot. 0 cannot be crossed. */
export const SPEED = [3.0, 2.2, 1.2, 3.6, 3.6, 1.2, 0, 0, 1.4, 3.4, 3.2];
export interface Thing { kind: string; x: number; y: number; /** Stands in the map, stands on the hill. */ map: boolean; real: boolean; /** Leg of the first set of flags that ends here. */ leg?: number; seed: number }
export interface Edge { kind: string; pts: P[]; map: boolean; real: boolean }
export interface Way { short: P[]; safe: P[] }
export interface World {
  c: Course; x0: number; y0: number; w: number; h: number;
  /** Heights every 2 metres, ground every metre; row 0 is the south edge. */
  hw: number; hh: number; height: Float32Array; ground: Uint8Array; drawn: Uint8Array;
  things: Thing[]; edges: Edge[]; ways: Way[]; sets: P[][];
}

export function rnd(seed: number): () => number { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const hash = (x: number, y: number, s = 0): number => { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export const dist = (a: P | Thing, b: P | Thing): number => { const p = Array.isArray(a) ? a : [a.x, a.y], q = Array.isArray(b) ? b : [b.x, b.y]; return Math.hypot(p[0] - q[0], p[1] - q[1]); };
export const long = (pts: P[]): number => pts.reduce((s, p, i) => (i ? s + dist(p, pts[i - 1]) : 0), 0);
/** Distance from a point to a line of points. */
export function away(x: number, y: number, pts: P[]): number {
  let best = 1e9; for (let i = 1; i < pts.length; i++) { const [ax, ay] = pts[i - 1], bx = pts[i][0] - ax, by = pts[i][1] - ay, t = Math.max(0, Math.min(1, ((x - ax) * bx + (y - ay) * by) / (bx * bx + by * by || 1))), d = (x - ax - bx * t) ** 2 + (y - ay - by * t) ** 2; if (d < best) best = d; } return Math.sqrt(best);
}
export function heightAt(w: World, x: number, y: number): number {
  const u = Math.max(0, Math.min(w.hw - 1.001, (x - w.x0) / 2)), v = Math.max(0, Math.min(w.hh - 1.001, (y - w.y0) / 2)), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * w.hw + i, H = w.height;
  return (H[k] * (1 - a) + H[k + 1] * a) * (1 - b) + (H[k + w.hw] * (1 - a) + H[k + w.hw + 1] * a) * b;
}
export const groundAt = (w: World, x: number, y: number): number => { const i = Math.floor(x - w.x0), j = Math.floor(y - w.y0); return i < 0 || j < 0 || i >= w.w || j >= w.h ? G.thicket : w.ground[j * w.w + i]; };

// ───────── Laying it out ─────────

/** A line from a to b that is `length` long: bent to one side, or first to one and then to the other. */
function bend(a: P, b: P, length: number, mode: number): P[] {
  const d = dist(a, b), n: P = [-(b[1] - a[1]) / d, (b[0] - a[0]) / d], side = mode % 2 ? -1 : 1, waves = mode < 2 ? 1 : mode < 4 ? 2 : 3;
  const at = (amp: number): P[] => { const out: P[] = [], m = Math.max(8, Math.round(length / 7)); for (let i = 0; i <= m; i++) { const t = i / m, o = side * amp * (Math.sin(Math.PI * waves * t) + 0.16 * Math.sin(Math.PI * (waves + 2) * t)); out.push([a[0] + (b[0] - a[0]) * t + n[0] * o, a[1] + (b[1] - a[1]) * t + n[1] * o]); } return out; };
  if (length <= d * 1.004) return at(0); let lo = 0, hi = length; for (let i = 0; i < 24; i++) { const mid = (lo + hi) / 2; if (long(at(mid)) < length) lo = mid; else hi = mid; } return at(lo);
}
/** A part of a line, pushed to one side. */
export function beside(pts: P[], from: number, to: number, off: number): P[] {
  const out: P[] = [], n = pts.length - 1; for (let i = Math.floor(from * n); i <= Math.ceil(to * n); i++) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n, i + 1)], l = dist(a, b) || 1; out.push([pts[i][0] - ((b[1] - a[1]) / l) * off, pts[i][1] + ((b[0] - a[0]) / l) * off]); } return out;
}
const straight = (a: P, b: P): P[] => { const n = Math.max(2, Math.round(dist(a, b) / 6)); return Array.from({ length: n + 1 }, (_, i) => [a[0] + ((b[0] - a[0]) * i) / n, a[1] + ((b[1] - a[1]) * i) / n] as P); };
const PATHLIKE = new Set(['road', 'path', 'board', 'rail']);

const built = new Map<string, World>();
export function world(c: Course): World { let w = built.get(c.id); if (!w) { w = make(c); built.clear(); built.set(c.id, w); } return w; }

function make(c: Course): World {
  const seed = [...c.id].reduce((s, q) => s * 31 + q.charCodeAt(0), 7) >>> 0, r = rnd(seed), M = 92, stops: P[] = [[0, 0], ...c.legs.map((l) => [l.x, l.y] as P)];
  const x0 = Math.floor(Math.min(...stops.map((p) => p[0]))) - M, y0 = Math.floor(Math.min(...stops.map((p) => p[1]))) - M, w = Math.ceil(Math.max(...stops.map((p) => p[0]))) + M - x0, h = Math.ceil(Math.max(...stops.map((p) => p[1]))) + M - y0;
  const things: Thing[] = [], edges: Edge[] = [], ways: Way[] = [], inside = (p: P, m = 14): boolean => p[0] > x0 + m && p[1] > y0 + m && p[0] < x0 + w - m && p[1] < y0 + h - m;
  const put = (kind: string, x: number, y: number, more: Partial<Thing> = {}): Thing => { const t: Thing = { kind, x, y, map: true, real: true, seed: Math.floor(r() * 1e6), ...more }; things.push(t); return t; }, line = (kind: string, pts: P[], more: Partial<Edge> = {}): void => { edges.push({ kind, pts, map: true, real: true, ...more }); };

  // Ways: the short one is the straight line, the safe one follows something and leaves it near the flag.
  c.legs.forEach((l, i) => {
    const a = stops[i], b = stops[i + 1], short = straight(a, b), L = dist(a, b); let safe = short, side = 1;
    if (l.road) {
      let best = -1e9, pick: P[] = short, end: P = b, bow = 1; const last = l.last;
      for (let mode = 0; mode < 6; mode++) for (const turn of last ? [-1, 1] : [0]) {
        const back = Math.atan2(a[1] - b[1], a[0] - b[0]) + turn * (0.9 + r() * 0.5), e: P = [b[0] + Math.cos(back) * last, b[1] + Math.sin(back) * last], q = bend(a, e, l.road, mode); let v = -Math.floor(mode / 2) * 7 + r() * 4;
        for (const p of q) { if (!inside(p, 16)) v -= 14; for (let s = 0; s < stops.length; s++) if (s !== i && s !== i + 1 && dist(p, stops[s]) < 20) v -= 5; for (const o of ways) if (away(p[0], p[1], o.safe) < 9) v -= 0.8; }
        if (v > best) { best = v; pick = q; end = e; bow = mode % 2 ? -1 : 1; }
      }
      safe = last ? [...pick, b] : pick; side = -bow; const kind = l.rail;
      if (PATHLIKE.has(kind)) line(kind, pick); else { line('path', pick); line(kind, beside(pick, 0.02, 1, (kind === 'stream' || kind === 'ditch' ? 6 : 3.4) * bow)); }
      if (l.from) put(l.from, end[0] + 2.5 * bow, end[1] + 2);
    }
    ways.push({ short, safe });
    // Something to hold on to along the first part of the short way.
    const kinds = { goose: ['fence', 'row'], orchard: ['row', 'fence'], birch: ['bank', 'ditch', 'fence'], quarry: ['wall', 'ditch', 'rail'], streams: ['ditch', 'fence', 'row'], mist: ['wall', 'fence', 'ditch'], stones: ['wall', 'bank'], marsh: ['ditch', 'fence', 'row'], ridge: ['wall', 'ditch', 'fence'], night: ['fence', 'wall', 'row'] }[c.id] ?? ['fence'];
    if (l.kind === 'gap') { const o = beside(short, 0, 1, 5); const cutAt = (f: number, wide: number): number => Math.round(f * (o.length - 1) - wide); if (l.road) line('wall', beside(straight(b, [b[0] + (b[0] - a[0]) * 0.3 - (b[1] - a[1]) * 0.35, b[1] + (b[1] - a[1]) * 0.3 + (b[0] - a[0]) * 0.35]), 0.06, 1, 0)); else { line('wall', o.slice(0, cutAt(0.55, 1))); line('wall', o.slice(cutAt(0.55, -2), cutAt(1, 0))); line('wall', straight([o[o.length - 1][0] + (b[0] - a[0]) / L * 5, o[o.length - 1][1] + (b[1] - a[1]) / L * 5], [o[o.length - 1][0] + (b[0] - a[0]) / L * 50, o[o.length - 1][1] + (b[1] - a[1]) / L * 50])); } }
    else if (l.kind === 'wallcross') { const nx = -(b[1] - a[1]) / L, ny = (b[0] - a[0]) / L; line('wall', straight([b[0] - nx * 90, b[1] - ny * 90], [b[0] + nx * 70, b[1] + ny * 70])); line('wall', straight([b[0] - (ny + nx * 0.2) * 40, b[1] + (nx - ny * 0.2) * 40], [b[0] + (ny + nx * 0.2) * 60, b[1] - (nx - ny * 0.2) * 60])); }
    else if (l.kind === 'bend') { const nx = -(b[1] - a[1]) / L, ny = (b[0] - a[0]) / L, q: P[] = []; for (let s = -150; s <= 130; s += 8) { const o = 7 * Math.cos((s / 34) * Math.PI) + 8 * Math.sin(s / 70); q.push([b[0] + nx * s + ((b[0] - a[0]) / L) * (o - 1), b[1] + ny * s + ((b[1] - a[1]) / L) * (o - 1)]); } line('stream', q.filter((p) => inside(p, 2))); }
    else if (l.hold >= 5) line(kinds[i % kinds.length], beside(short, 0.03, Math.min(0.94, Math.max(0.1, l.hold / 100)), 8 * side));
    // The flag's own place, and what looks like it.
    const flag = put(l.kind, b[0], b[1], { leg: i }); void flag; const app = Math.atan2(b[1] - a[1], b[0] - a[0]);
    if (l.kind === 'corner') { const n: P = [b[0] + Math.cos(app + 1.7) * 60, b[1] + Math.sin(app + 1.7) * 60]; line('fence', straight(b, n)); }
    if (l.kind === 'bridge' && !edges.some((e) => e.kind === 'stream' && away(b[0], b[1], e.pts) < 14)) { const n = app + Math.PI / 2, q: P[] = []; for (let s = -170; s <= 170; s += 8) q.push([b[0] + Math.cos(n) * s + Math.cos(app) * 9 * Math.sin(s / 26), b[1] + Math.sin(n) * s + Math.sin(app) * 9 * Math.sin(s / 26)]); line('stream', q.filter((p) => inside(p, 1))); }
    if (l.like) { for (let n = 0; n < 60; n++) { const t = app + (r() < 0.5 ? -1 : 1) * (0.9 + r() * 1.5), d = 42 + r() * 26, p: P = [b[0] + Math.cos(t) * d, b[1] + Math.sin(t) * d]; if (!inside(p) || things.some((o) => dist(o, p) < 22) || stops.some((o) => dist(o, p) < 30)) continue; if (l.like === 'fencecorner') { line('fence', straight([p[0] - 34, p[1]], p)); line('fence', straight(p, [p[0], p[1] - 30])); } put(l.like, p[0], p[1]); break; } }
  });
  // Cliffs, only where the prompt has them: a gap on the straight line, and one that keeps you on top.
  const cliffs: P[][] = [];
  if (c.id === 'quarry') {
    const at = (i: number, f: number, half: number, gap: number): void => { const a = stops[i], b = stops[i + 1], d = dist(a, b), n: P = [-(b[1] - a[1]) / d, (b[0] - a[0]) / d], m: P = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; for (const s of [-1, 1]) cliffs.push(straight([m[0] + n[0] * s * gap, m[1] + n[1] * s * gap], [m[0] + n[0] * s * half + (b[0] - a[0]) / d * 14, m[1] + n[1] * s * half + (b[1] - a[1]) / d * 14])); };
    at(1, 0.58, 78, 8); at(4, 0.5, 62, 8); cliffs.push(beside(ways[2].short, 0.35, 0.84, 15)); for (const q of cliffs) line('cliff', q);
  }

  // Strewn things, never near another, so that every one can be told from its neighbours by where it stands.
  for (let n = 0, m = 0; n < 9000 && m < (w * h) / (c.gap * c.gap * 1.15); n++) { const p: P = [x0 + 16 + r() * (w - 32), y0 + 16 + r() * (h - 32)]; if (things.some((o) => dist(o, p) < c.gap * 0.72) || dist(p, [0, 0]) < 24) continue; if (edges.some((e) => away(p[0], p[1], e.pts) < 5)) continue; m++; put(c.strew[Math.floor(r() * c.strew.length)], p[0], p[1]); }
  put('start', 0, 0);

  // What the spring map does not know.
  if (c.id === 'marsh') { const a = stops[5], b = stops[6]; put('lookout', b[0] + 26, b[1] - 34, { map: false }); void a; }

  // ── Heights ──
  const knots: [number, number, number][] = [[0, 0, 0]]; let up = 0;
  c.legs.forEach((l, i) => {
    const a = stops[i], b = stops[i + 1], L = dist(a, b), from = up; up += l.climb >= 6 ? l.climb : l.drift >= 5 && l.climb <= 2 ? -l.drift * 1.1 : l.climb * 0.4; knots.push([b[0], b[1], up]);
    if (l.drift >= 4 && l.climb < l.drift * 1.7) { const tan = Math.tan((Math.min(21, l.drift / (L * 0.003)) * Math.PI) / 180), s = r() < 0.5 ? -1 : 1, nx = -(b[1] - a[1]) / L, ny = (b[0] - a[0]) / L; for (const f of [0.35, 0.68]) for (const o of [-46, 46]) knots.push([a[0] + (b[0] - a[0]) * f + nx * o, a[1] + (b[1] - a[1]) * f + ny * o, from + (up - from) * f + s * o * tan * 0.9]); }
    if (l.rail === 'ridge') for (const f of [0.3, 0.65]) for (const o of [-60, 60]) knots.push([a[0] + (b[0] - a[0]) * f - ((b[1] - a[1]) / L) * o, a[1] + (b[1] - a[1]) * f + ((b[0] - a[0]) / L) * o, from + (up - from) * f - 16]);
  });
  const hw = Math.ceil(w / 2) + 1, hh = Math.ceil(h / 2) + 1, height = new Float32Array(hw * hh), sig = 1 / (2 * 62 * 62), flat = c.id === 'goose' || c.id === 'marsh';
  for (let j = 0; j < hh; j++) for (let i = 0; i < hw; i++) { const x = x0 + i * 2, y = y0 + j * 2; let s = 0, t = 0; for (const [kx, ky, kh] of knots) { const d = (x - kx) ** 2 + (y - ky) ** 2, q = Math.exp(-d * sig) + 1e-5 / (1 + d * 1e-4); s += q; t += q * kh; } height[j * hw + i] = (t / s) * (flat ? 0.7 : 1) + (soft(x / 58 + seed % 91, y / 58) - 0.5) * c.rough * 1.7 + (soft(x / 15, y / 15 + seed % 37) - 0.5) * 0.7; }
  const near = (pts: P[], rad: number, fn: (k: number, d: number, x: number, y: number) => void): void => { for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i]; for (let j = Math.max(0, Math.floor((Math.min(a[1], b[1]) - rad - y0) / 2)); j <= Math.min(hh - 1, Math.ceil((Math.max(a[1], b[1]) + rad - y0) / 2)); j++) for (let q = Math.max(0, Math.floor((Math.min(a[0], b[0]) - rad - x0) / 2)); q <= Math.min(hw - 1, Math.ceil((Math.max(a[0], b[0]) + rad - x0) / 2)); q++) { const x = x0 + q * 2, y = y0 + j * 2, d = away(x, y, [a, b]); if (d < rad) fn(j * hw + q, d, x, y); } } };
  const carve = (pts: P[], rad: number, deep: number): void => { const m = new Map<number, number>(); near(pts, rad, (k, d) => { const v = Math.cos((d / rad) * Math.PI * 0.5) ** 2; if (v > (m.get(k) ?? 0)) m.set(k, v); }); for (const [k, v] of m) height[k] += deep * v; };
  for (const e of edges) { if (e.kind === 'stream') carve(e.pts, 11, -1.7); if (e.kind === 'ditch') carve(e.pts, 4, -0.9); if (e.kind === 'dam') carve(e.pts, 8, 2.2); if (e.kind === 'bank') carve(e.pts, 6, 1.5); }
  for (const q of cliffs) { const done = new Set<number>(); near(q, 42, (k, d, x, y) => { if (done.has(k)) return; done.add(k); const a = q[0], b = q[q.length - 1], s = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]); if (s > 0) height[k] += 6.5 * Math.max(0, 1 - away(x, y, q) / 42); }); }
  const dent = (x: number, y: number, rad: number, deep: number): void => near([[x, y], [x + 0.01, y]], rad, (k, d) => { height[k] += deep * Math.cos((d / rad) * Math.PI * 0.5) ** 2; });
  for (const t of things) { if (t.kind === 'pit') dent(t.x, t.y, t.leg === undefined ? 6 : 9, t.leg === undefined ? -1.6 : -3.6); if (t.kind === 'mound' || t.kind === 'summit') dent(t.x, t.y, 16, t.leg === undefined ? 1.8 : 3); if (t.kind === 'gully') { const a = t.seed % 6, q: P[] = [[t.x, t.y], [t.x + Math.cos(a) * 24, t.y + Math.sin(a) * 24], [t.x + Math.cos(a + 0.3) * 44, t.y + Math.sin(a + 0.3) * 44]]; carve(q, 8, -3); edges.push({ kind: 'gully', pts: q, map: true, real: true }); } if (t.kind === 'flatstone' && t.leg !== undefined) dent(t.x, t.y, 40, -4); }

  // ── Ground ──
  const ground = new Uint8Array(w * h), n1 = seed % 97, sample: number[] = []; for (let i = 0; i < 2400; i++) sample.push(soft((r() * w) / 46 + n1, (r() * h) / 46)); sample.sort((a, b) => a - b); const wood = sample[Math.floor(sample.length * (1 - c.wood))], bush = sample[Math.floor(sample.length * (1 - c.thick))];
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const e = (noise(i / 6, j / 6) - 0.5) * 0.04; ground[j * w + i] = soft(i / 46 + n1 + 40, j / 46 + 9) + e > bush ? G.thicket : soft(i / 46 + n1, j / 46) + e > wood ? G.wood : G.grass; }
  const cells = (pts: P[], rad: number, fn: (k: number, d: number, along: number, x: number, y: number) => void): void => { let run = 0; for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], l = dist(a, b) || 1; for (let j = Math.max(0, Math.floor(Math.min(a[1], b[1]) - rad - y0)); j <= Math.min(h - 1, Math.ceil(Math.max(a[1], b[1]) + rad - y0)); j++) for (let q = Math.max(0, Math.floor(Math.min(a[0], b[0]) - rad - x0)); q <= Math.min(w - 1, Math.ceil(Math.max(a[0], b[0]) + rad - x0)); q++) { const x = x0 + q + 0.5, y = y0 + j + 0.5, t = ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / (l * l); if (t < -0.02 - rad / l || t > 1.02 + rad / l) continue; const u = Math.max(0, Math.min(1, t)), d = Math.hypot(x - a[0] - (b[0] - a[0]) * u, y - a[1] - (b[1] - a[1]) * u); if (d < rad) fn(j * w + q, d, run + u * l, x, y); } run += l; } };
  c.legs.forEach((l, i) => { const L = dist(stops[i], stops[i + 1]), sum = l.ground.reduce((s, q) => s + q[1], 0); cells([stops[i], stops[i + 1]], 40, (k, d, s, x, y) => { if (d > 24 + noise(x / 9, y / 9) * 14) return; let v = ((s + (noise(x / 7 + 50, y / 7) - 0.5) * 10) / L) * sum, g = l.ground[l.ground.length - 1][0]; for (const [kind, len] of l.ground) { if (v <= len) { g = kind; break; } v -= len; } ground[k] = g === 'S' ? G.wood : g === 'D' ? (c.id === 'marsh' ? G.marsh : G.thicket) : G.grass; }); });
  // Around a flag and around every single thing the wood is thin, so that it can be seen from its proper distance.
  for (const t of things) cells([[t.x, t.y], [t.x + 0.1, t.y]], t.leg !== undefined ? 11 : 5, (k) => { if (ground[k] !== G.marsh) ground[k] = G.grass; });
  const drawn = ground.slice();
  for (const e of edges) if (e.kind === 'cliff') cells(e.pts, 1.6, (k) => { ground[k] = drawn[k] = G.cliff; });
  for (const e of edges) if (e.kind === 'stream') cells(e.pts, 1.5, (k) => { ground[k] = drawn[k] = G.stream; });
  for (const e of edges) { const g = e.kind === 'road' ? G.road : e.kind === 'path' ? G.path : e.kind === 'board' ? G.board : e.kind === 'rail' ? G.rail : -1; if (g < 0) continue; cells(e.pts, e.kind === 'road' ? 1.9 : 1.1, (k) => { if (ground[k] !== G.road) { ground[k] = g; drawn[k] = g; } }); }
  const pool = (x: number, y: number, rad: number, g: number, both = true): void => cells([[x - rad * 0.5, y], [x + rad * 0.5, y + rad * 0.2]], rad * 1.5, (k, d, _s, u, v) => { if (d < rad * (0.62 + noise(u / 5, v / 5) * 0.4) && ground[k] !== G.road && ground[k] !== G.path) { ground[k] = g; if (both) drawn[k] = g; } });
  for (const t of things) { if (t.kind === 'cistern') pool(t.x + 9, t.y + 5, 7, G.water); if (t.kind === 'puddle') pool(t.x, t.y, 2.4, G.marsh); if (t.kind === 'spring') pool(t.x + 3, t.y + 2, 2, G.marsh); if (t.kind === 'boat') pool(t.x + 14, t.y - 6, 10, G.water); if (t.kind === 'mound') pool(t.x + 16, t.y + 12, 12, G.marsh); }
  if (c.id === 'goose') { pool(-32, -44, 17, G.water); things.push({ kind: 'geese', x: -18, y: -24, map: false, real: true, seed: 3 }); }
  if (c.id === 'marsh') { const a = stops[1], b = stops[2]; pool(a[0] + (b[0] - a[0]) * 0.42, a[1] + (b[1] - a[1]) * 0.42, 24, G.marsh, false); for (const f of [0.2, 0.7]) pool(stops[2][0] + (stops[3][0] - stops[2][0]) * f, stops[2][1] - 34, 16, G.water); }

  const out: World = { c, x0, y0, w, h, hw, hh, height, ground, drawn, things, edges, ways, sets: [] };
  out.sets = [stops.slice(1), pickFlags(out, 2, c.legs.length), pickFlags(out, 3, c.legs.length)]; return out;
}

/** Another set of flags on the same hill: other things of the map, as many, as far, with a real turn at each. */
export function pickFlags(w: World, seed: number, count: number): P[] {
  const r = rnd(seed * 977 + w.w), want = w.c.legs.reduce((s, l, i) => s + Math.hypot(l.x - (i ? w.c.legs[i - 1].x : 0), l.y - (i ? w.c.legs[i - 1].y : 0)), 0), each = want / count;
  const pool = w.things.filter((t) => t.map && t.real && t.leg === undefined && !['start', 'sign', 'fencecorner', 'willow'].includes(t.kind) && ![G.marsh, G.water, G.thicket, G.cliff].includes(groundAt(w, t.x, t.y) as 5)); let best: P[] = [], least = 1e9;
  for (let n = 0; n < 900; n++) {
    const got: P[] = []; let a: P = [0, 0], before: P | null = null, sum = 0, bad = 0;
    for (let i = 0; i < count; i++) { const l = pool.filter((t) => { const d = dist(t, a); if (d < 110 || d > each * 1.6 || got.some((q) => dist(q, t) < 100)) return false; if (!before) return true; const u = Math.atan2(a[1] - before[1], a[0] - before[0]), v = Math.atan2(t.y - a[1], t.x - a[0]); return Math.abs(Math.atan2(Math.sin(v - u), Math.cos(v - u))) > 0.7; }); if (!l.length) { bad = 1; break; } const t = l[Math.floor(r() * l.length)]; sum += dist(t, a); got.push([t.x, t.y]); before = a; a = [t.x, t.y]; }
    if (bad) continue; const e = Math.abs(sum - want); if (e < least) { least = e; best = got; } if (least < want * 0.05) break;
  }
  return best;
}

// ───────── Moving ─────────

/** Seconds for one metre in this direction. */
export function cost(w: World, x: number, y: number, dx: number, dy: number, shoes = 0): number { const g = groundAt(w, x, y), v = SPEED[g] || 1.2, up = (heightAt(w, x + dx * 2, y + dy * 2) - heightAt(w, x, y)) / 2; return (1 / v + 0.9 * Math.max(0, up)) / (1 + shoes * 0.03); }
export function walkTime(w: World, pts: P[], shoes = 0): number { let s = 0; for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], d = dist(a, pts[i]); if (d < 1e-6) continue; const n = Math.max(1, Math.round(d / 2)), ux = (pts[i][0] - a[0]) / d, uy = (pts[i][1] - a[1]) / d; for (let q = 0; q < n; q++) s += (d / n) * cost(w, a[0] + ux * ((q + 0.5) * d) / n, a[1] + uy * ((q + 0.5) * d) / n, ux, uy, shoes); } return s; }
/** The slope to the right of someone going (dx, dy), as metres down for each metre. */
export const lean = (w: World, x: number, y: number, dx: number, dy: number): number => (heightAt(w, x - dy * 2, y + dx * 2) - heightAt(w, x + dy * 2, y - dx * 2)) / 4;
export interface Walker { x: number; y: number; /** Direction of the body, radians, 0 east, turning left. */ a: number; steps: number; next: number }
/** One moment of walking. `fx, fy` is where the legs push, seen from the body: forward and to the left. */
export function walk(w: World, m: Walker, fwd: number, left: number, dt: number, shoes: number, roll: () => number): number {
  const l = Math.hypot(fwd, left); if (l < 0.05) return 0; const c = Math.cos(m.a), s = Math.sin(m.a), dx = (c * fwd - s * left) / l, dy = (s * fwd + c * left) / l, step = (Math.min(1, l) * dt) / cost(w, m.x, m.y, dx, dy, shoes);
  const side = lean(w, m.x, m.y, dx, dy), drift = step * 0.003 * Math.max(-35, Math.min(35, (Math.atan(side) * 180) / Math.PI)); let nx = m.x + dx * step + dy * drift, ny = m.y + dy * step - dx * drift;
  const open = (x: number, y: number): boolean => SPEED[groundAt(w, x, y)] > 0 && x > w.x0 + 3 && y > w.y0 + 3 && x < w.x0 + w.w - 3 && y < w.y0 + w.h - 3;
  if (!open(nx, ny)) { if (open(nx, m.y)) ny = m.y; else if (open(m.x, ny)) nx = m.x; else return 0; }
  const went = Math.hypot(nx - m.x, ny - m.y); m.x = nx; m.y = ny; m.steps += went; const g = groundAt(w, nx, ny);
  if (g === G.wood || g === G.thicket) { m.next -= went; if (m.next < 0) { m.next = 14 + roll() * 16; m.a += ((roll() < 0.5 ? -1 : 1) * (2 + roll() * 4) * Math.PI) / 180; } }
  return went;
}

// ───────── Trees: not stored, the same every time they are asked for ─────────
export const CELL = 4.4;
export interface Tree { x: number; y: number; kind: number; size: number }
/** Kinds: 0 to 2 leafy, 3 and 4 fir, 5 and 6 birch, 7 and 8 fruit tree, 9 and 10 bush. */
export function treeAt(w: World, i: number, j: number): Tree | null {
  const a = hash(i, j, 1), b = hash(i, j, 2), c = hash(i, j, 3), fruit = w.c.id === 'orchard', x = (i + (fruit ? 0.5 : 0.15 + a * 0.7)) * CELL, y = (j + (fruit ? 0.5 : 0.15 + b * 0.7)) * CELL, g = groundAt(w, x, y);
  if (g === G.wood) { if (fruit) return i % 2 || c > 0.93 ? null : { x, y, kind: c < 0.5 ? 7 : 8, size: 0.9 + a * 0.2 }; if (c > 0.5) return null; const birch = w.c.id === 'birch' || (w.c.id === 'night' && x > -80 && y > 400), n = c * 2; return { x, y, kind: birch ? (n < 0.45 ? 5 : n < 0.9 ? 6 : 3) : n < 0.6 ? Math.floor(n * 5) : n < 0.8 ? 3 : 4, size: 0.8 + b * 0.5 }; }
  if (g === G.thicket) return c > 0.92 ? null : { x, y, kind: c < 0.25 ? 3 : c < 0.4 ? 4 : c < 0.68 ? 9 : 10, size: 0.8 + a * 0.5 };
  if (g === G.marsh) return c < 0.35 ? { x, y, kind: 11, size: 0.7 + a * 0.6 } : null; return null;
}
export const flagName = (l: Leg): string => l.kind;
