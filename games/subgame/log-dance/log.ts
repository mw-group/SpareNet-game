// Last One Dry: the rules. No pictures in here. Two people on one log; every beat both choose at once.

/** 0 stomp, 1 ride, 2 dig. Stomp beats ride, ride beats dig, dig beats stomp. */
export type Move = 0 | 1 | 2;
export const FULL = 6, TOP = 5, BEAT = 1, SLOW = 1.4;
/** How much one wobble weighs at speed `v`. */
export const load = (v: number): number => (v < 3 ? 1 : v < 5 ? 2 : 3);
/** What a beat does: the change for the left one, for the right one, and the new speed. */
export function beat(v: number, a: Move, b: Move): [number, number, number] {
  const L = load(v); if (a === 0 && b === 0) return [0, 0, Math.min(TOP, v + 1)]; if (a === 1 && b === 1) return [1, 1, Math.max(1, v - 1)]; if (a === 2 && b === 2) return [0, 0, 1];
  if (a === 0 && b === 1) return [0, -L, Math.min(TOP, v + 1)]; if (a === 1 && b === 0) return [-L, 0, Math.min(TOP, v + 1)];
  if (a === 0) return [-L - 1, 0, Math.max(1, v - 2)]; if (b === 0) return [0, -L - 1, Math.max(1, v - 2)];
  return a === 1 ? [1, -L, Math.max(1, v - 1)] : [-L, 1, Math.max(1, v - 1)];
}
export const beats = (a: Move): Move => ((a + 1) % 3) as Move;
/** The move that beats `m`. */
export const against = (m: Move): Move => ((m + 2) % 3) as Move;

// ───────── The way to play that nobody can read ─────────
type Three = [number, number, number];
/** Best mixture of the first player in a 3 by 3 game, and what it is worth. */
function solve(m: number[][]): [Three, number] {
  let best: Three = [0, 1, 0], worth = -1; const test = (p: Three): void => { let w = 9; for (let j = 0; j < 3; j++) w = Math.min(w, p[0] * m[0][j] + p[1] * m[1][j] + p[2] * m[2][j]); if (w > worth) { worth = w; best = p; } };
  test([1, 0, 0]); test([0, 1, 0]); test([0, 0, 1]);
  for (const [a, b] of [[0, 1], [0, 2], [1, 2]]) for (const [j, k] of [[0, 1], [0, 2], [1, 2]]) { const x = m[a][j] - m[a][k], y = m[b][j] - m[b][k], t = y / (y - x); if (t > 0 && t < 1) { const p: Three = [0, 0, 0]; p[a] = t; p[b] = 1 - t; test(p); } }
  const d = (j: number, k: number): number[] => [m[0][j] - m[0][k], m[1][j] - m[1][k], m[2][j] - m[2][k]], u = d(0, 1), v = d(0, 2), c = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], s = c[0] + c[1] + c[2]; if (Math.abs(s) > 1e-9) { const p = c.map((q) => q / s) as Three; if (p.every((q) => q >= 0)) test(p); }
  return [best, worth];
}
let calm: Three[] | null = null;
const at = (v: number, a: number, b: number): number => (v - 1) * 36 + (a - 1) * 6 + b - 1;
/** How often each move, at speed `v`, with `a` steps of steadiness against `b`. */
export function balance(v: number, a: number, b: number): Three {
  if (!calm) { let w = new Float64Array(180).fill(0.5); calm = Array.from({ length: 180 }, () => [0.3, 0.4, 0.3] as Three); for (let n = 0; n < 60; n++) { const x = new Float64Array(180); for (let q = 1; q <= 5; q++) for (let i = 1; i <= 6; i++) for (let j = 1; j <= 6; j++) { const m = [0, 1, 2].map((e) => [0, 1, 2].map((f) => { const [c, d, z] = beat(q, e as Move, f as Move), g = Math.min(FULL, i + c), h = Math.min(FULL, j + d); return g <= 0 ? (h <= 0 ? 0.5 : 0) : h <= 0 ? 1 : w[at(z, g, h)]; })), k = at(q, i, j); [calm[k], x[k]] = solve(m); } w = x; } }
  return calm[at(v, Math.max(1, a), Math.max(1, b))];
}
export function draw(p: readonly number[], r: number): Move { const s = p[0] + p[1] + p[2]; r *= s; return r < p[0] ? 0 : r < p[0] + p[1] ? 1 : 2; }

// ───────── Sixteen people and their habits ─────────
/** What somebody on the log knows, seen from his own side. */
export interface View { v: number; me: number; you: number; mine: Move[]; yours: Move[]; hurt: boolean }
export type Habit = 'stomp' | 'ride' | 'dig' | 'twice' | 'shy' | 'copy' | 'low' | 'gears' | 'sulk' | 'lead';
export const HABITS: Record<Habit, (w: View) => Three | null> = {
  stomp: () => [0.65, 0.2, 0.15], ride: () => [0.15, 0.7, 0.15], dig: () => [0.2, 0.2, 0.6],
  twice: (w) => { const n = w.mine.length; return n > 1 && w.mine[n - 1] === 0 && w.mine[n - 2] === 0 ? [0.05, 0.05, 0.9] : [0.62, 0.28, 0.1]; },
  shy: (w) => (w.v >= 3 ? [0.08, 0.12, 0.8] : [0.8, 0.12, 0.08]), copy: (w) => { const y = w.yours[w.yours.length - 1]; if (y === undefined) return null; const p: Three = [0.05, 0.05, 0.05]; p[y] = 0.9; return p; },
  low: (w) => (w.me <= 3 ? [0.04, 0.92, 0.04] : null), gears: (w) => (w.v < 3 ? [0.8, 0.1, 0.1] : w.v < 5 ? [0.1, 0.8, 0.1] : [0.1, 0.1, 0.8]),
  sulk: (w) => (w.hurt ? [0.05, 0.9, 0.05] : [0.7, 0.15, 0.15]), lead: (w) => (w.me > w.you ? [0.1, 0.8, 0.1] : w.me < w.you ? [0.8, 0.1, 0.1] : null),
};
export interface Rival { habit: Habit; often: number; /** Steps he gets back when he first loses his footing in a round. */ grab: number; /** For a rival made by hand: his own mixture. */ mix?: Three }
const R = (habit: Habit, often: number, grab = 0): Rival => ({ habit, often, grab });
export const RIVALS: Rival[] = [R('stomp', 0.95), R('ride', 0.95), R('twice', 0.6), R('shy', 0.75), R('copy', 0.4), R('low', 0.65), R('dig', 0.55), R('gears', 0.4), R('copy', 0.35), R('stomp', 0.35), R('sulk', 0.6, 2), R('lead', 0.45, 2), R('twice', 0.4, 2), R('gears', 0.4, 2), R('sulk', 0.45, 3), R('lead', 0.35, 3)];
/** What the rival does; `known` tells whether it was his habit. */
export function choose(r: Rival, w: View, d: () => number): Move { const h = d() < r.often ? HABITS[r.habit](w) : null; return draw(h ?? r.mix ?? balance(w.v, w.me, w.you), d()); }

// ───────── One round ─────────
export type Gear = 'sandals' | 'spikes' | 'pole';
export const GEAR: Gear[] = ['sandals', 'spikes', 'pole'], PRICE: Record<Gear, number> = { sandals: 2, spikes: 3, pole: 4 };
export interface Side { steady: number; moves: Move[]; hurt: boolean; grab: number; spikes: boolean; pole: boolean; saved: boolean }
export interface Step { a: Move; b: Move; da: number; db: number; v: number; was: number; /** Who was saved in this beat, by what. */ save: [string, string]; over: -1 | 0 | 1 | 2 }
export class Round {
  v = 1; readonly side: [Side, Side]; beats = 0; /** Sandals work once in a whole match. */ sandals: boolean;
  constructor(gear: readonly Gear[] = [], grab = 0, sandals = false) { const s = (g: number, sp: boolean, po: boolean): Side => ({ steady: FULL, moves: [], hurt: false, grab: g, spikes: sp, pole: po, saved: false }); this.side = [s(0, gear.includes('spikes'), gear.includes('pole')), s(grab, false, false)]; this.sandals = sandals; }
  view(i: 0 | 1): View { const m = this.side[i], y = this.side[1 - i]; return { v: this.v, me: m.steady, you: y.steady, mine: m.moves, yours: y.moves, hurt: m.hurt }; }
  step(a: Move, b: Move): Step {
    const was = this.v, [x, y, v] = beat(this.v, a, b), d = [x, y], save: [string, string] = ['', '']; this.v = v; this.beats++;
    this.side.forEach((s, i) => { s.moves.push(i ? b : a); if (s.spikes && d[i] <= -2) { d[i]++; s.spikes = false; save[i] = 'spikes'; } s.steady = Math.min(FULL, s.steady + d[i]); s.hurt = d[i] < 0; if (s.steady <= 0) { if (s.grab) { s.steady = s.grab; s.grab = 0; save[i] = 'grab'; } else if (s.pole) { s.steady = 2; s.pole = false; save[i] = 'pole'; } else if (!i && this.sandals) { s.steady = 1; this.sandals = false; save[i] = 'sandals'; } else s.steady = 0; } });
    const [p, q] = this.side; return { a, b, da: d[0], db: d[1], v, was, save, over: p.steady && q.steady ? -1 : p.steady ? 0 : q.steady ? 1 : 2 };
  }
}
export function dice(seed: number): () => number { let a = (seed ^ 0x9e3779b9) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

/** Somebody at the buttons: how often he just presses, how often he sees what is coming. */
export const PEOPLE = { weak: [0.45, 0.12], usual: [0.2, 0.4], good: [0.05, 0.8] } as const;
/** Best of three against `r`. Returns rounds won, rounds lost, beats. */
export function match(r: Rival, [wild, see]: readonly [number, number] | readonly number[], gear: readonly Gear[], d: () => number): [number, number, number] {
  let a = 0, b = 0, n = 0, sand = gear.includes('sandals'); while (a < 2 && b < 2) { const g = new Round(gear, r.grab, sand); for (;;) { const his = choose(r, g.view(1), d), x = d(); let m: Move; if (x < wild) m = Math.floor(d() * 3) as Move; else if (d() < see) { const h = HABITS[r.habit](g.view(1)), e = h ? h.map((p, i) => p * r.often + (r.mix ?? balance(g.v, g.side[1].steady, g.side[0].steady))[i] * (1 - r.often)) : balance(g.v, g.side[1].steady, g.side[0].steady); let best = -99; m = 1; for (const c of [1, 0, 2] as Move[]) { let s = 0; for (const f of [0, 1, 2] as Move[]) { const [p, q] = beat(g.v, c, f); s += e[f] * (Math.max(p, -g.side[0].steady) - Math.max(q, -g.side[1].steady)); } if (s > best) { best = s; m = c; } } } else { const v = g.view(0); m = draw(balance(v.v, v.me, v.you), d()); } const s = g.step(m, his); n++; if (s.over >= 0) { if (s.over === 0) a++; else if (s.over === 1) b++; sand = g.sandals; break; } if (n > 900) return [a, b, n]; } } return [a, b, n];
}
