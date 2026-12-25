// The rules of Thin Ice: a lake of 7 by 60 cells, every cell bears so many steps more. No pictures, no engine; what a
// runner does is one small number a step, so that later the same lake can be shared by several machines.

export const WIDE = 7, LONG = 60;
/** 0 fox, 1 goose, 2 bear, 3 hare, 4 seal. */
export type Kind = 0 | 1 | 2 | 3 | 4;
/** -1 ahead to the left, 0 straight on, 1 ahead to the right, 2 the long leap. */
export type Move = -1 | 0 | 1 | 2;
export interface Beast { straight: number; slant: number; leap: number; dip: number; side: number; more: number }
const beast = (o: Partial<Beast>): Beast => ({ straight: 0.42, slant: 0.6, leap: 0.66, dip: 2.4, side: 1, more: 0, ...o });
export const BEASTS: Beast[] = [beast({}), beast({ slant: 0.5, straight: 0.41 }), beast({ side: 2 }), beast({ more: 1, dip: 4.1, slant: 0.65, straight: 0.424 }), beast({ dip: 1.1 })];

export interface Runner { id: number; kind: Kind; x: number; y: number; /** Where the step began, when it began and when it ends. */ fx: number; fy: number; t0: number; t1: number; move: Move; leaps: number; dips: number; /** Sits in the water until t1. */ wet: boolean; done: number; steps: number }
export interface Crack { t: number; x: number; y: number; who: number; left: number }
export interface Lake { ice: Int8Array; first: Int8Array; run: Runner[]; t: number; /** Everything that broke, for the look back. */ log: Crack[] }
export const at = (x: number, y: number): number => y * WIDE + x;
export const dice = (seed: number) => (): number => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };

export interface Shore { water: number; thin: number; odd?: 'bridge' | 'holes' | 'rift'; long?: number }
/** Makes a lake; one runner alone always finds a way across without a leap and without getting wet. */
export function freeze(s: Shore, seed: number): Int8Array {
  const r = dice(seed * 7919 + 13), long = s.long ?? LONG, ice = new Int8Array(WIDE * long); for (let i = 0; i < 9; i++) r();
  for (let y = 0; y < long; y++) for (let x = 0; x < WIDE; x++) { const end = y >= long - 5 ? 0.08 : 0, v = r(), w = s.odd === 'holes' ? 0.04 : s.water; ice[at(x, y)] = y < 2 ? 3 : v < w ? 0 : v < w + s.thin + end ? 1 : v < w + s.thin + end + (1 - w - s.thin) * 0.6 ? 2 : 3; }
  if (s.odd === 'holes') for (let y = 3; y < long - 3; y += 3) for (const x0 of [Math.floor(r() * 3), 3 + Math.floor(r() * 3)]) { if (r() < 0.24) continue; const q = y + (r() < 0.4 ? 1 : 0); for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) ice[at(Math.min(6, x0 + a), Math.min(long - 1, q + b))] = 0; }
  // The dry way: a walk that wanders.
  const walk = (y0: number, y1: number, x: number): number => { let d = 0; for (let y = y0; y <= y1; y++) { if (ice[at(x, y)] === 0) ice[at(x, y)] = r() < 0.7 ? 1 : 2; if (r() < 0.55) d = Math.floor(r() * 3) - 1; x = Math.max(0, Math.min(6, x + (r() < 0.6 ? d : 0))); } return x; };
  walk(2, long - 1, Math.floor(r() * 7));
  if (s.odd === 'bridge') { for (let y = 27; y < 32; y++) for (let x = 0; x < WIDE; x++) ice[at(x, y)] = x === 3 ? 6 : 0; for (let y = 23; y < 27; y++) for (let x = 0; x < WIDE; x++) if (Math.abs(x - 3) <= 27 - y - 1 && !ice[at(x, y)]) ice[at(x, y)] = 1; ice[at(3, 26)] = 5; ice[at(2, 26)] = ice[at(4, 26)] = 3; for (const x of [2, 3, 4]) ice[at(x, 32)] = 3; }
  if (s.odd === 'rift') for (let x = 0; x < WIDE; x++) for (const k of [0, 1]) { const y = 24 + x * 2 + k; ice[at(x, y)] = x & 1 ? 2 : 0; if (x & 1) { ice[at(x, y + 1)] = Math.max(1, ice[at(x, y + 1)]); if (!k) ice[at(x, y - 1)] = Math.max(1, ice[at(x, y - 1)]); } }
  return ice;
}
export const lanes = (n: number): number[] => (n === 1 ? [3] : n === 2 ? [2, 4] : n === 3 ? [1, 3, 5] : n === 4 ? [2, 0, 4, 6] : n === 5 ? [3, 0, 2, 4, 6] : [3, 0, 1, 2, 5, 6]);
export function begin(ice: Int8Array, who: { kind: Kind; leaps: number }[]): Lake {
  const l = lanes(who.length); return { ice: ice.slice(), first: ice, t: 0, log: [], run: who.map((w, id) => ({ id, kind: w.kind, x: l[id], y: -1, fx: l[id], fy: -1, t0: 0, t1: 0, move: 0, leaps: w.leaps + BEASTS[w.kind].more, dips: 0, wet: false, done: 0, steps: 0 })) };
}
const long = (l: Lake): number => l.ice.length / WIDE;
function wear(l: Lake, x: number, y: number, n: number, who: number): void { if (x < 0 || x >= WIDE || y < 0 || y >= long(l)) return; const i = at(x, y); if (l.ice[i] <= 0) return; l.ice[i] = Math.max(0, l.ice[i] - n); l.log.push({ t: l.t, x, y, who, left: l.ice[i] }); }
export const able = (r: Runner, m: Move): boolean => (m === 2 ? r.leaps > 0 : r.x + m >= 0 && r.x + m < WIDE);
/** A runner sets out: the ice it leaves gets thinner. */
function go(l: Lake, r: Runner, m: Move): void {
  if (!able(r, m)) m = 0; const b = BEASTS[r.kind]; r.fx = r.x; r.fy = r.y; r.t0 = l.t; r.move = m; r.wet = false; r.steps++;
  if (m === 2) { r.leaps--; wear(l, r.x, r.y, 2, r.id); for (let d = 1; d <= b.side; d++) { wear(l, r.x - d, r.y, 1, r.id); wear(l, r.x + d, r.y, 1, r.id); } r.y += 2; r.t1 = l.t + b.leap; } else { wear(l, r.x, r.y, 1, r.id); r.x += m; r.y++; r.t1 = l.t + (m ? b.slant : b.straight); }
}
export type News = { what: 'step' | 'dip' | 'shore' | 'go'; r: Runner; ice: number };
/** Runs the lake on to time `to`. `choose` is asked at every landing. */
export function run(l: Lake, to: number, choose: (r: Runner) => Move, tell?: (n: News) => void): void {
  for (;;) {
    let r: Runner | null = null; for (const q of l.run) if (!q.done && q.t1 <= to && (!r || q.t1 < r.t1)) r = q; if (!r) break; l.t = Math.max(l.t, r.t1);
    if (r.y >= long(l)) { r.done = r.t1; tell?.({ what: 'shore', r, ice: 9 }); continue; }
    if (r.y >= 0 && !r.wet && l.ice[at(r.x, r.y)] <= 0) { r.wet = true; r.dips++; r.t0 = l.t; r.t1 = l.t + BEASTS[r.kind].dip; r.fx = r.x; r.fy = r.y; tell?.({ what: 'dip', r, ice: 0 }); continue; }
    if (r.y >= 0 && !r.wet) tell?.({ what: 'step', r, ice: l.ice[at(r.x, r.y)] }); go(l, r, choose(r)); tell?.({ what: 'go', r, ice: 0 });
  }
  l.t = Math.max(l.t, to);
}
export const place = (l: Lake, id: number): number => { const me = l.run[id]; return 1 + l.run.filter((q) => q !== me && (me.done ? q.done && q.done < me.done - 1e-6 : q.done || q.y > me.y)).length; };

// ───────── Minds ─────────
export interface Mind { see: number; miss: number }
export const MINDS: Mind[] = [{ see: 2, miss: 0.12 }, { see: 3, miss: 0.05 }, { see: 5, miss: 0.015 }];
/** What each step would cost, looking some steps ahead on the ice as it is now (order: left, straight, right, leap). Sometimes water is taken for ice. */
export function weigh(l: Lake, r: Runner, m: Mind, rnd: () => number): number[] {
  const b = BEASTS[r.kind], L = long(l), seen = new Map<number, number>(), look = (x: number, y: number): number => { if (y >= L) return 9; const i = at(x, y); let v = seen.get(i); if (v === undefined) { v = l.ice[i]; if (v <= 0 && rnd() < m.miss) v = 1; seen.set(i, v); } return v; }, LEAP = b.leap - 0.15;
  const best = (x: number, y: number, leaps: number, n: number): number => { if (y >= L || n === 0) return y >= L ? -(y - L) * 0.02 : 0; let c = 1e9; for (const d of [0, -1, 1]) { const q = x + d; if (q < 0 || q > 6) continue; c = Math.min(c, (d ? b.slant : b.straight) + (look(q, y + 1) <= 0 ? b.dip : 0) + best(q, y + 1, leaps, n - 1)); } if (leaps > 0) c = Math.min(c, LEAP + (look(x, y + 2) <= 0 ? b.dip : 0) + best(x, y + 2, leaps - 1, n - 1)); return c; };
  const cost = [99, 99, 99, 99]; for (const d of [0, -1, 1, 2] as Move[]) { if (!able(r, d)) continue; const x = d === 2 ? r.x : r.x + d, y = r.y + (d === 2 ? 2 : 1); cost[d + 1] = (d === 2 ? LEAP : d ? b.slant : b.straight) + (look(x, y) <= 0 ? b.dip : 0) + best(x, y, r.leaps - (d === 2 ? 1 : 0), m.see - 1); } return cost;
}
export function think(l: Lake, r: Runner, m: Mind, rnd: () => number): Move {
  const cost = weigh(l, r, m, rnd); let pick: Move = 0, least = 1e9; for (const d of [0, -1, 1, 2] as Move[]) { const c = cost[d + 1] + rnd() * 0.02 + Math.abs((d === 2 ? r.x : r.x + d) - 3) * 0.004; if (cost[d + 1] < 90 && c < least) { least = c; pick = d; } } return pick;
}

// ───────── Sixteen lakes ─────────
export interface Lap extends Shore { rivals: { kind: Kind; mind: number }[]; leaps: number; need: number; seed: number }
const lap = (water: number, thin: number, rivals: [Kind, number][], leaps: number, need = 2, odd?: Shore['odd']): Lap => ({ water: water / 100, thin: thin / 100, rivals: rivals.map(([kind, mind]) => ({ kind, mind })), leaps, need, odd, seed: 0 });
export const LAKES: Lap[] = [
  lap(14, 30, [[2, 0], [1, 0], [3, 0]], 1), lap(15, 31, [[0, 0], [4, 0], [2, 0]], 1), lap(15, 31, [[1, 0], [1, 0], [0, 0]], 1), lap(16, 32, [[3, 0], [0, 0], [4, 0]], 1),
  lap(16, 32, [[0, 1], [2, 0], [1, 0]], 2), lap(17, 33, [[2, 1], [4, 0], [3, 0]], 2), lap(18, 34, [[1, 1], [0, 0], [2, 0]], 2, 2, 'bridge'), lap(18, 34, [[0, 1], [3, 0], [1, 0]], 2),
  lap(19, 35, [[1, 1], [2, 0], [0, 0]], 3), lap(19, 35, [[2, 1], [0, 0], [4, 0]], 3), lap(20, 36, [[4, 1], [1, 0], [3, 0]], 3, 2, 'holes'), lap(21, 37, [[0, 1], [2, 0], [1, 0]], 3),
  lap(21, 37, [[1, 1], [0, 1], [2, 0]], 2), lap(22, 38, [[2, 1], [0, 1], [4, 0]], 2, 2, 'rift'), lap(22, 38, [[0, 1], [1, 1], [3, 1]], 3, 3), lap(23, 39, [[2, 1], [0, 1], [1, 1]], 3, 3),
];
const SEEDS = [37, 14, 20, 37, 62, 81, 35, 33, 27, 8, 86, 13, 13, 76, 72, 69]; LAKES.forEach((l, i) => { l.seed = SEEDS[i]; });
/** The small pond before the first lake, alone: every number is planned. */
export const POND = 20;
export function pond(): Int8Array { const ice = new Int8Array(WIDE * POND).fill(2), set = (y: number, v: number[]): void => { v.forEach((n, x) => { ice[at(x, y)] = n; }); }; set(0, [3, 3, 3, 3, 3, 3, 3]); set(1, [2, 3, 2, 3, 2, 3, 2]); set(2, [2, 2, 2, 2, 2, 2, 2]); set(3, [2, 1, 1, 0, 1, 1, 2]); set(4, [1, 2, 2, 0, 2, 2, 1]); set(7, [1, 1, 1, 2, 1, 1, 1]); set(8, [0, 0, 0, 0, 0, 0, 0]); set(9, [3, 3, 3, 3, 3, 3, 3]); set(12, [0, 1, 1, 0, 1, 1, 0]); set(13, [1, 1, 0, 1, 0, 1, 1]); set(15, [0, 0, 0, 0, 0, 0, 0]); set(16, [2, 2, 2, 2, 2, 2, 2]); return ice; }
export const wage = (i: number, ok: boolean): number => { const v = 20 + 4 * (i + 1); return ok ? v : Math.round(v / 2); };
export const PRICE = { leap3: 120, leap4: 400, beast: [0, 60, 60, 0, 300] };
/** The lake of a day and the lakes of a round for several. */
export const daily = (day: number): Shore => ({ water: 0.2, thin: 0.37, odd: ([undefined, 'holes', undefined, 'rift', undefined, 'bridge', undefined] as Shore['odd'][])[((day % 7) + 7) % 7] });
export const POINTS = [5, 3, 2, 1, 0, 0];
