// The rules: how deep everybody sleeps, how a knock and awake neighbours wake them, the twenty streets, knockers by habit,
// and streets made by a number (every early round, a street of one's own).

/** '.' sleeper, 'D' very deep, 'L' loud when awake, 'B' baby that must sleep on, '_' empty house. */
export type Kind = '.' | 'D' | 'L' | 'B' | '_';
export interface Street { r: number; c: number; k: number[]; t: Kind[] }
export interface Level { street: Street; bell: number; arm: number; gold: number; hit: number; noise: number }
/** What a sleeper forgets each second, a baby twice as fast and more; how much louder a loud one is. */
export const FADE = 0.3, CALM = 1.1, LOUD = 2.5, BABY = 12, DEEP = 3;
/** Knocks a second, for a held finger and for a quick one alike. */
export const RATE = 4.4;
export const HITS = [1, 1.25, 1.5, 1.75, 2], NOISES = [1, 1.1, 1.2, 1.3, 1.4], COSTS = [0, 45, 55, 65, 80], OWN_TIP = 110, PRETTY = 25;

export function dice(seed: number): () => number { let s = (Math.imul(seed, 2654435761) ^ 0x5bd1e995) >>> 0; const next = (): number => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; for (let i = 0; i < 4; i++) next(); return next; }
export function near(s: Street): number[][] { const { r, c } = s, n = r * c; return Array.from({ length: n }, (_, i) => { const x = i % c, o: number[] = []; if (x) o.push(i - 1); if (x < c - 1) o.push(i + 1); if (i >= c) o.push(i - c); if (i < n - c) o.push(i + c); return o; }); }
export const sleeper = (t: Kind): boolean => t !== 'B' && t !== '_';

/** One morning in one street. */
export class Morning {
  v: number[]; awake: boolean[]; hit: number[]; taps = 0; time = 0; left: number; own = 0; cried = false; near: number[][];
  constructor(readonly s: Street, readonly power: number, readonly noise: number) { const n = s.k.length; this.v = Array(n).fill(0) as number[]; this.awake = Array(n).fill(false) as boolean[]; this.hit = Array(n).fill(0) as number[]; this.near = near(s); this.left = s.t.filter(sleeper).length; }
  voice(i: number): number { return this.awake[i] ? (this.s.t[i] === 'L' ? LOUD : 1) * this.noise : 0; }
  around(i: number): number { let a = 0; for (const j of this.near[i]) a += this.voice(j); return a; }
  /** The sound of one knock is heard at once, the waking comes with the next step. */
  knock(i: number): boolean { if (this.awake[i] || !sleeper(this.s.t[i])) return false; this.v[i] += this.power; this.hit[i]++; this.taps++; return true; }
  /** Moves on by a moment; who woke. */
  step(dt: number): number[] {
    this.time += dt; const add = this.v.map((_, i) => this.around(i)), woke: number[] = [];
    this.v.forEach((v, i) => { const t = this.s.t[i]; if (this.awake[i] || t === '_') return; this.v[i] = Math.max(0, v + (add[i] - (t === 'B' ? CALM : FADE)) * dt); if (this.v[i] >= this.s.k[i]) { this.awake[i] = true; woke.push(i); if (t === 'B') this.cried = true; else { this.left--; if (!this.hit[i]) this.own++; } } });
    return woke;
  }
}

// ───────── knockers by habit ─────────
export interface Habit { rate: number; move: number; noise: number; care: number; wait: number; plain?: boolean }
export const GOOD: Habit = { rate: 4.5, move: 0.35, noise: 2, care: 30, wait: 1 }, PLAIN: Habit = { rate: 4, move: 0.45, noise: 6, care: 20, wait: 0.5 }, NEW: Habit = { rate: 3.5, move: 0.6, noise: 12, care: 14, wait: 0.2 }, NEAREST: Habit = { rate: 4.5, move: 0.35, noise: 1, care: 0, wait: 0, plain: true };
/** What it is worth to wake window i now: how much that helps the others, against the knocks it takes. */
export function worth(m: Morning, i: number, p: Habit, left: number, luck: () => number): number {
  const { k, t } = m.s, cost = (k[i] - m.v[i]) / m.power; if (p.plain) return -cost + luck() * p.noise; let g = 0;
  for (const j of m.near[i]) { if (m.awake[j] || t[j] === '_') continue; const a = m.around(j) + (t[i] === 'L' ? LOUD : 1) * m.noise; if (t[j] === 'B') { const rest = m.left - 1; g -= a > 1.15 ? p.care * Math.min(1, rest / 5) : 0; } else g += Math.min(1, (Math.max(0, a - FADE) * 12) / k[j]) * Math.min(k[j], 14); }
  const helped = m.around(i) - FADE, alone = helped > 0 && (k[i] - m.v[i]) / helped < left - 3 ? p.wait * (k[i] - m.v[i]) : 0; return g - cost - alone + luck() * p.noise;
}
export function best(m: Morning, p: Habit, left: number, luck: () => number): number { let b = -1e9, at = -1; for (let i = 0; i < m.v.length; i++) if (!m.awake[i] && sleeper(m.s.t[i])) { const w = worth(m, i, p, left, luck); if (w > b) { b = w; at = i; } } return at; }
export interface Result { win: boolean; time: number; taps: number; own: number }
/** A whole morning by habit. */
export function walk(l: Pick<Level, 'street' | 'hit' | 'noise'>, p: Habit, seed: number, secs = 120, arm = 1e9): Result {
  const m = new Morning(l.street, l.hit, l.noise), luck = dice(seed + 77), DT = 0.1; let acc = 0, at = -1;
  while (m.time < secs) { acc += p.rate * DT; while (acc >= 1) { acc -= 1; if (at < 0 || m.awake[at]) { at = best(m, p, secs - m.time, luck); acc -= p.move * p.rate; } if (at >= 0 && m.taps < arm) m.knock(at); } m.step(DT); if (m.cried) return { win: false, time: m.time, taps: m.taps, own: m.own }; if (!m.left) return { win: true, time: m.time, taps: m.taps, own: m.own }; }
  return { win: false, time: secs, taps: m.taps, own: m.own };
}
const part = (a: number[], f: number): number => [...a].sort((x, y) => x - y)[Math.floor(a.length * f)];
/** Bell and arms for a street nobody has seen yet: `f` times what an ordinary knocker needs; null when it cannot be done. */
export function fit(street: Street, hit: number, noise: number, f: number, n = 24): Level | null {
  const l = { street: street, hit: hit, noise: noise }, a = Array.from({ length: n }, (_, i) => walk(l, PLAIN, i * 77 + 9, 90)), g = Array.from({ length: n }, (_, i) => walk(l, GOOD, i * 77 + 9, 90)), won = a.filter((q) => q.win), gw = g.filter((q) => q.win); if (gw.length < n / 2) return null;
  const all = won.length > n / 3 ? won : gw, bell = Math.ceil(part(all.map((q) => q.time), 0.5) * f), arm = Math.ceil(Math.max(part(all.map((q) => q.taps), 0.6), part(gw.map((q) => q.taps), 0.6)) * 1.04);
  return { ...l, bell: bell, arm: arm, gold: Math.max(1, Math.min(arm - 1, Math.ceil(part(gw.map((q) => q.taps), 0.25)))) };
}

// ───────── the twenty streets ─────────
/** From the tenth street on a few knocks more than the sum says: real hands waste some between two windows. */
const SPARE = 3;
/** rows x columns, bell, arms, few enough for the whistle, windows from the top. */
const ROWS: [number, number, number, number, string][] = [
  [2, 9, 24, 23, '6 6 4 4/6 4 5 4'], [2, 13, 40, 35, '8 5 8 6 5/8 5 8 8 7'], [2, 15, 46, 43, '5 7 7 7 6 L7/8 8 8 5 5 6'], [3, 18, 55, 52, '6 D27 7 5 8/6 7 9 5 8/6 8 7 8 6'],
  [3, 13, 37, 33, '7 9 7 7 6/10 L6 10 6 6/8 10 8 7 7'], [3, 15, 46, 44, '8 6 6 9 7/9 9 10 7 8/8 7 8 10 B12'], [3, 21, 65, 62, '10 10 11 12 10 8/9 11 D36 7 10 9/10 9 9 12 8 L9'], [3, 21, 63, 59, '11 7 10 8 12 7/7 -- -- 10 11 11/10 12 10 8 11 --'],
  [3, 18, 56, 53, '12 11 10 11 9 12/L12 12 11 8 12 8/11 11 11 10 9 B12'], [3, 25, 80, 77, '14 8 L9 14 11 10 10/12 D42 11 14 10 12 8/13 L13 14 13 9 D42 8'], [3, 24, 76, 72, '8 -- 14 -- 13 8 --/12 13 D42 14 12 -- 12/13 8 10 11 9 14 10'], [3, 22, 71, 65, '10 9 14 12 9 14 B12/13 14 12 9 15 14 10/B12 11 15 11 9 15 L13'],
  [4, 25, 83, 75, '10 12 12 D45 11 11/D45 12 15 8 9 10/14 14 15 L12 12 8/8 15 15 11 8 11'], [4, 17, 49, 44, 'B12 8 10 8 13 9/15 L12 8 11 10 12/14 10 8 14 8 14/B12 15 10 8 9 8'], [4, 24, 68, 64, '13 -- 10 12 9 L15/-- 13 10 L16 12 --/15 16 9 9 13 13/16 -- 13 13 -- 13'], [4, 23, 65, 62, '14 -- -- 14 -- L13 10/12 10 12 12 10 15 L12/10 11 10 12 15 16 16/B12 14 10 12 10 11 --'],
  [4, 31, 102, 97, '16 L13 15 10 14 11 17/13 12 17 14 13 17 17/12 L15 15 11 16 17 11/D51 17 15 13 D51 D51 10'], [4, 22, 67, 63, 'B12 18 14 13 18 18 14/13 14 14 16 L16 18 14/13 18 12 L18 16 17 14/B12 10 12 14 12 16 B12'], [4, 30, 93, 90, 'L10 13 13 15 11 15 D54 13/-- 18 16 L10 18 11 13 11/L17 16 -- 17 -- 15 12 17/15 12 18 18 -- 12 D54 12'], [4, 27, 88, 84, '12 19 12 19 15 -- -- B12/D57 14 18 14 L19 17 15 15/13 15 D57 18 L12 L12 15 --/16 14 12 13 13 11 -- B12'],
];
export function read(text: string): Street { const rows = text.split('/').map((q) => q.split(' ')), all = rows.flat(); return { r: rows.length, c: rows[0].length, k: all.map((q) => (q === '--' ? 1e9 : Number(q.replace(/\D/g, '')))), t: all.map((q) => (q === '--' ? '_' : /^[DLB]/.test(q) ? (q[0] as Kind) : '.')) }; }
export const LEVELS: Level[] = ROWS.map(([, bell, arm, gold, text], i) => ({ street: read(text), bell: bell, arm: arm + (i > 8 ? SPARE : 0), gold: gold, hit: HITS[i >> 2], noise: NOISES[i >> 2] }));

// ───────── streets by number ─────────
export interface Plan { r: number; c: number; lo: number; hi: number; deep?: number; loud?: number; baby?: number; empty?: number }
export function build(p: Plan, seed: number): Street {
  const luck = dice(seed), n = p.r * p.c, s: Street = { r: p.r, c: p.c, k: Array.from({ length: n }, () => p.lo + Math.floor(luck() * (p.hi - p.lo + 1))), t: Array.from({ length: n }, () => '.' as Kind) }, by = near(s);
  const put = (t: Kind, m: number, k?: number): void => { for (let j = 0; j < m; ) { const i = Math.floor(luck() * n); if (s.t[i] !== '.') continue; s.t[i] = t; if (k) s.k[i] = k; j++; } };
  put('D', p.deep ?? 0, p.hi * DEEP); put('L', p.loud ?? 0); const corners = [0, p.c - 1, n - p.c, n - 1].filter((i) => s.t[i] === '.' && !by[i].some((j) => s.t[j] === 'L'));
  for (let m = p.baby ?? 0; m > 0 && corners.length; m--) { const i = corners.splice(Math.floor(luck() * corners.length), 1)[0]; s.t[i] = 'B'; s.k[i] = BABY; } put('_', p.empty ?? 0, 1e9); return s;
}
const EARLY: Plan[] = [{ r: 3, c: 6, lo: 9, hi: 15, loud: 2, deep: 1 }, { r: 3, c: 7, lo: 9, hi: 15, loud: 2, baby: 1 }, { r: 4, c: 6, lo: 10, hi: 16, loud: 2, empty: 3 }, { r: 4, c: 7, lo: 10, hi: 18, loud: 2, deep: 2, baby: 1 }, { r: 4, c: 8, lo: 10, hi: 18, loud: 3, deep: 2, baby: 1, empty: 4 }], TIGHT = [1.12, 1.08, 1.05, 1.02, 0.98];
/** The j-th street of an early round; the same for everybody on that day. Streets hardly anybody can do are thrown away. */
export function early(day: number, j: number): Level { for (let turn = 0; ; turn++) { const l = fit(build(EARLY[j], day * 31 + j + turn * 9973), HITS[4], NOISES[4], TIGHT[j]); if (!l) continue; let n = 0; for (let i = 0; i < 16; i++) { const q = walk(l, GOOD, i * 131 + 5, l.bell, l.arm); if (q.win) n++; } if (n >= 8 || turn > 12) return l; } }
export const coinsOf = (l: Level, own: number): number => l.street.t.filter(sleeper).length + own;
