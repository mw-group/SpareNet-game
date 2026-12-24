// The Gear and Clock Shop, the clocks: teeth, holes, turns. All in whole numbers; no pictures.

/** A pair p sits between shaft p and shaft p + 1: slot 2p drives, slot 2p + 1 is driven. */
export interface Clock {
  id: string; /** So many turns of the main shaft for so many of the hand. */ main: number; hand: number;
  /** For every pair: the teeth of both gears together, that is the distance of the holes. Empty: animals that meet. */
  holes: number[]; tray: number[]; /** Already in place: slot, teeth. */ fixed?: [number, number][];
  /** The hand must turn like the main shaft; a small bridge wheel can turn it round. */
  same?: boolean; bridge?: boolean;
  /** Beats: all three together, the busiest and the laziest alone together, nobody together before. */
  meet?: { all: number; pair?: number; none?: number };
  /** Where the shafts lie: the direction from each to the next, in degrees. */
  way: number[]; hard: number;
}
export const CLOCKS: Clock[] = [
  { id: 'frog', main: 2, hand: 1, holes: [63], tray: [9, 15, 21, 42, 48, 54], way: [0], hard: 61 },
  { id: 'snail', main: 3, hand: 1, holes: [72], tray: [8, 16, 18, 54, 56, 64], way: [-12], hard: 61 },
  { id: 'mill', main: 2, hand: 3, holes: [60], tray: [10, 18, 24, 36, 42, 50], way: [14], hard: 61 },
  { id: 'record', main: 3, hand: 2, holes: [90], tray: [18, 30, 36, 42, 48, 54, 60, 72], way: [0], hard: 64 },
  { id: 'shift', main: 6, hand: 1, holes: [72, 72], tray: [9, 24, 32, 40, 48, 63], fixed: [[0, 18], [1, 54]], way: [-34, 34], hard: 69 },
  { id: 'station', main: 12, hand: 1, holes: [40, 40], tray: [8, 10, 12, 15, 25, 28, 30, 32], same: true, way: [30, -30], hard: 85 },
  { id: 'cricket', main: 60, hand: 1, holes: [68, 81], tray: [8, 9, 20, 27, 36, 45, 48, 54, 60, 72], way: [-40, 26], hard: 85 },
  { id: 'ferry', main: 12, hand: 5, holes: [80, 96], tray: [16, 24, 32, 36, 40, 48, 56, 60, 64, 72], way: [40, -28], hard: 88 },
  { id: 'moon', main: 59, hand: 2, holes: [74, 68], tray: [8, 14, 15, 18, 20, 48, 50, 54, 59, 60], way: [-30, 38], hard: 88 },
  { id: 'animals', main: 1, hand: 1, holes: [], tray: [8, 10, 12, 15, 18, 20, 24], meet: { all: 60, pair: 30 }, way: [], hard: 89 },
  { id: 'smiths', main: 1, hand: 1, holes: [], tray: [4, 6, 8, 9, 10, 12, 16], meet: { all: 24, none: 12 }, way: [], hard: 89 },
  { id: 'week', main: 7, hand: 1, holes: [72, 72], tray: [8, 16, 18, 24, 32, 40, 48, 54, 56, 64], way: [36, -36], hard: 91 },
  { id: 'mail', main: 14, hand: 1, holes: [65, 65], tray: [9, 15, 20, 25, 30, 35, 40, 45, 50, 56], way: [-24, 46], hard: 91 },
  { id: 'tea', main: 24, hand: 7, holes: [60, 60], tray: [10, 12, 15, 25, 28, 32, 35, 45, 48, 50], way: [44, -20], hard: 91 },
  { id: 'sun', main: 365, hand: 1, holes: [81, 69, 84], tray: [8, 9, 12, 15, 18, 36, 45, 54, 60, 63, 72, 73], same: true, bridge: true, way: [-48, 40, -22], hard: 101 },
  { id: 'horse', main: 7, hand: 4, holes: [56, 24, 56], tray: [8, 10, 14, 16, 20, 21, 24, 32, 35, 36, 40, 48], same: true, bridge: true, way: [32, -60, 24], hard: 110 },
];
export type Seat = (number | null)[];
export const slots = (c: Clock): number => c.meet ? 3 : c.holes.length * 2;
export const start = (c: Clock): Seat => { const s: Seat = new Array(slots(c)).fill(null); c.fixed?.forEach(([i, n]) => { s[i] = n; }); return s; };
/** How a pair stands: 0 it runs, below 0 so many teeth are missing, above 0 so many are too much, NaN: a gear is not there. */
export const fit = (c: Clock, s: Seat, p: number): number => { const a = s[2 * p], b = s[2 * p + 1]; return a === null || b === null ? NaN : a + b - c.holes[p]; };
export const runs = (c: Clock, s: Seat): boolean => c.holes.every((_, p) => fit(c, s, p) === 0);
/** Turns of shaft k for one turn of the main shaft, as a fraction with its sign; null where nothing arrives. */
export function turns(c: Clock, s: Seat, k: number): [number, number] | null { let a = 1, b = 1; for (let p = 0; p < k; p++) { if (fit(c, s, p) !== 0) return null; a *= -s[2 * p]!; b *= s[2 * p + 1]!; } return [a, b]; }
export const gcd = (a: number, b: number): number => b ? gcd(b, a % b) : Math.abs(a);
export const lcm = (a: number, b: number): number => a / gcd(a, b) * b;
export type Verdict = 'right' | 'quick' | 'slow' | 'loose' | 'back' | 'early' | 'late';
/** What becomes of the clock when it is wound. */
export function judge(c: Clock, s: Seat, bridge = false): Verdict {
  if (s.some((v) => v === null)) return 'loose';
  if (c.meet) {
    const [a, b, d] = [...s as number[]].sort((x, y) => x - y), all = lcm(lcm(a, b), d), m = c.meet; if (all !== m.all) return all < m.all ? 'early' : 'late';
    const pairs = [lcm(a, b), lcm(b, d), lcm(a, d)], first = Math.min(...pairs); if (m.pair && (lcm(a, d) !== m.pair || Math.min(lcm(a, b), lcm(b, d)) <= m.pair)) return first < m.pair ? 'early' : 'late'; if (m.none && first < m.none) return 'early'; return 'right';
  }
  const t = turns(c, s, c.holes.length); if (!t) return 'loose'; const l = Math.abs(t[0]) * c.main, r = t[1] * c.hand; if (l !== r) return l > r ? 'quick' : 'slow';
  if (c.same) { const sign = Math.sign(t[0]) * (bridge ? -1 : 1); if (sign < 0) return 'back'; } return 'right';
}
/** Every way to fill the clock from its tray so that it is right; with `fits` every way that can be put together at all. */
export function solve(c: Clock, fits = false): number[][] {
  const out: number[][] = [], base = start(c), n = base.length, left = [...c.tray], s: Seat = [...base];
  if (c.meet) { for (let i = 0; i < left.length; i++) for (let j = i + 1; j < left.length; j++) for (let k = j + 1; k < left.length; k++) { const q = [left[i], left[j], left[k]]; if (fits || judge(c, q) === 'right') out.push(q); } return out; }
  const go = (i: number): void => { if (i >= n) { if (fits || judge(c, s, true) === 'right' || judge(c, s, false) === 'right') out.push([...s] as number[]); return; } if (base[i] !== null) { if (i % 2 === 0 || fit(c, s, i >> 1) === 0) go(i + 1); return; } for (let k = 0; k < left.length; k++) { const v = left[k]; if (v < 0) continue; if (i % 2 && s[i - 1]! + v !== c.holes[i >> 1]) continue; s[i] = v; left[k] = -1; go(i + 1); s[i] = null; left[k] = v; } }; go(0); return out;
}
export function dice(seed: number): () => number { let s = (seed * 2654435761) >>> 0 || 7; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

/** The empty board: all gears there are, the holes are drilled where they are needed. */
export const ALL = [4, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 24, 25, 27, 28, 30, 32, 35, 36, 40, 42, 45, 48, 50, 54, 56, 59, 60, 64, 72], ROOM = 100;
export interface Task { main: number; hand: number; pairs: number }
export const TASKS: Task[] = [{ main: 3, hand: 4, pairs: 1 }, { main: 3, hand: 2, pairs: 1 }, { main: 5, hand: 12, pairs: 1 }, { main: 4, hand: 5, pairs: 1 }, { main: 2, hand: 3, pairs: 1 }, { main: 1, hand: 4, pairs: 1 }, { main: 5, hand: 1, pairs: 1 }, { main: 10, hand: 1, pairs: 2 }, { main: 30, hand: 1, pairs: 2 }, { main: 7, hand: 60, pairs: 2 }];
/** A clock of the empty board: the holes follow the gears. */
export const free = (t: Task): Clock => ({ id: 'free', main: t.main, hand: t.hand, holes: new Array(t.pairs).fill(0), tray: ALL, way: t.pairs === 1 ? [0] : [-30, 30], hard: 0 });
export function drill(c: Clock, s: Seat): void { c.holes.forEach((_, p) => { const a = s[2 * p], b = s[2 * p + 1]; c.holes[p] = a !== null && b !== null && a + b <= ROOM ? a + b : a !== null && b !== null ? ROOM : 0; }); }

/** The guest of a week: two pairs from ten gears, right in one way only (first and second pair may change places). */
export function weekly(week: number): Clock {
  const r = dice(week * 31 + 5), some = [9, 10, 12, 15, 16, 18, 20, 21, 24, 25, 27, 28, 30, 32, 35, 36, 40, 42, 45, 48, 50, 54, 56, 60, 63, 64];
  for (;;) {
    const sum = 54 + Math.floor(r() * 30), two = some.filter((a) => a < sum && some.includes(sum - a) && a !== sum - a), low = two.filter((a) => a < sum / 2); if (low.length < 4) continue;
    const mix = (l: number[]): number[] => { const q = [...l]; for (let i = q.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [q[i], q[j]] = [q[j], q[i]]; } return q; }, take = mix(low).slice(0, 4), tray = take.flatMap((a) => [a, sum - a]), rest = mix(some.filter((a) => a < sum && !tray.includes(a) && !tray.includes(sum - a))).slice(0, 2);
    const [a, b] = take, f = a * b, g = (sum - a) * (sum - b), k = gcd(f, g), c: Clock = { id: 'week' + week, main: g / k, hand: f / k, holes: [sum, sum], tray: [...tray, ...rest].sort((x, y) => x - y), way: r() < 0.5 ? [-34, 34] : [34, -34], hard: 91 };
    if (c.main > 30 || c.hand > 12) continue; const n = solve(c); if (n.length === 2) return c;
  }
}
