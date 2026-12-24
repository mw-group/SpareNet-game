// The law of the loom. Four shafts, six treadles, each lifts two shafts. Where the shaft of a warp thread is lifted one sees
// the warp, elsewhere the weft. Nothing here knows pictures.
import type { Sample } from './samples';

/** The shafts lifted by each treadle. */
export const TREADLES: [number, number][] = [[0, 1], [1, 2], [2, 3], [3, 0], [0, 2], [1, 3]];
export type Row = 't' | 'p' | 'a' | 'b';
export const ROWS: Row[] = ['a', 't', 'p', 'b'];
export interface Draft { t: number[]; p: number[]; a: number[]; b: number[] }
export const HOW_MANY: Record<Row, number> = { t: 4, p: 6, a: 2, b: 2 };
const digits = (s: string): number[] => [...s].map(Number);
export const draftOf = (s: Pick<Sample, Row>): Draft => ({ t: digits(s.t), p: digits(s.p), a: digits(s.a), b: digits(s.b) });
export const copy = (d: Draft): Draft => ({ t: [...d.t], p: [...d.p], a: [...d.a], b: [...d.b] });
/** What lies on the loom before the player begins: the given rows, and plain ones where something has to be found; `flat` puts all threads on one shaft. */
export function startOf(s: Sample, flat = false): Draft { const d = draftOf(s), n = d.t.length; for (const r of s.open) d[r as Row] = r === 't' ? d.t.map((_, i) => (flat ? 0 : i % 4)) : r === 'p' ? d.p.map(() => 0) : Array(n).fill(r === 'a' ? 0 : 1) as number[]; return d; }
/** Is the warp on top at this row and thread? */
export const up = (d: Draft, row: number, col: number): boolean => { const q = TREADLES[d.p[row]], s = d.t[col]; return q[0] === s || q[1] === s; };
export const seen = (d: Draft, row: number, col: number): number => (up(d, row, col) ? d.a[col] : d.b[row]);
/** One repeat, row by row. */
export const face = (d: Draft): number[][] => d.p.map((_, r) => d.t.map((_, c) => seen(d, r, c)));
export interface Match { wrong: number; dx: number; dy: number }
/** The best way to lay one cloth over the other: moved by some threads and rows it is still the same cloth. */
export function match(mine: number[][], sample: number[][]): Match {
  const n = mine.length; let best: Match = { wrong: 1e9, dx: 0, dy: 0 };
  for (let dy = 0; dy < n; dy++) for (let dx = 0; dx < n; dx++) { let wrong = 0; for (let r = 0; r < n && wrong < best.wrong; r++) for (let c = 0; c < n; c++) if (mine[r][c] !== sample[(r + dy) % n][(c + dx) % n]) wrong++; if (wrong < best.wrong) best = { wrong, dx, dy }; }
  return best;
}
export const reversed = (mine: number[][], sample: number[][]): boolean => match(mine.map((r) => r.map((q) => 1 - q)), sample).wrong === 0;
/** The longest way a thread runs without being held, across and along; repeats are counted through. */
export function floats(d: Draft): { across: number; along: number; loose: [number, number][] } {
  const R = d.p.length, C = d.t.length, loose: [number, number][] = []; let across = 0, along = 0;
  const run = (n: number, at: (i: number) => boolean, put: (i: number) => void): number => { let most = 0; for (let i = 0; i < n; i++) if (at(i) !== at((i + n - 1) % n)) { let k = 1; while (k < n && at((i + k) % n) === at(i)) k++; if (k > most) most = k; if (k > 4) for (let q = 0; q < k; q++) put((i + q) % n); } return most || n; };
  for (let r = 0; r < R; r++) across = Math.max(across, run(C, (c) => up(d, r, c), (c) => loose.push([r, c]))); for (let c = 0; c < C; c++) along = Math.max(along, run(R, (r) => up(d, r, c), (r) => loose.push([r, c])));
  return { across, along, loose };
}
// ───── what can be said about a cloth ─────
const kinds = (rows: number[][]): number => new Set(rows.map((r) => r.join(''))).size;
const turn = (f: number[][]): number[][] => f[0].map((_, c) => f.map((r) => r[c]));
const mirror = (f: number[][]): boolean => { const n = f[0].length; for (let k = 0; k < n; k++) if (f.every((r) => r.every((v, c) => v === r[(k - c + 2 * n) % n]))) return true; return false; };
const dark = (f: number[][]): number => f.flat().filter((v) => v === 0).length;
const slant = (f: number[][]): boolean => [1, -1].some((s) => f.every((r, y) => r.every((v, x) => v === f[(y + 1) % f.length][(x + s + r.length) % r.length]))) && kinds(f) > 1;
/** The twelve sentences of the old charts, as rules. */
export const SAYS: ((d: Draft, f: number[][], most: number) => boolean)[] = [
  (_, f, m) => m <= 3 && slant(f), (_, f, m) => m <= 3 && mirror(f) && mirror(turn(f)) && kinds(f) >= 4 && kinds(turn(f)) >= 4, (_, f, m) => m <= 3 && kinds(f) === 8, (_, f, m) => m <= 4 && dark(f) === 16 && f.every((r) => r.includes(0)),
  (_, f, m) => m <= 3 && dark(f) === 32 && mirror(turn(f)) && kinds(f) >= 4, (_, f, m) => m <= 2 && kinds(f) === 2 && f.every((r, i) => r.join('') === f[(i + 2) % 8].join('')), (_, f, m) => m <= 2 && slant(f), (_, f, m) => m <= 3 && mirror(f) && dark(f) === 36,
  (_, f, m) => m <= 3 && kinds(turn(f)) === 8 && dark(f) === 32, (_, _f, m) => m === 1, (d, _, m) => m <= 2 && new Set(d.p).size === 6, (_, f, m) => m <= 3 && mirror(f) && kinds(f) >= 6,
];
export const obeys = (i: number, d: Draft): boolean => { const q = floats(d); return SAYS[i](d, face(d), Math.max(q.across, q.along)); };
// ───── the sample of a day ─────
const dice = (seed: number): (() => number) => { let s = seed | 0; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
/** Drawn from weaves people really use: straight, pointed and broken orders, with floats of four at most. */
export function dailySample(day: number): Sample {
  const r = dice(day * 31 + 7), pick = <T>(l: T[]): T => l[Math.floor(r() * l.length)], T = ['01230123', '01230321', '01233210', '01012323', '01232103', '01203123'], P = ['01230123', '01230321', '01232103', '45454545', '04250425', '01452345', '03210321', '02134513', '45014523'], K = ['00000000', '01010101', '00110011', '00001111', '01100110', '01011010', '00111100', '01110111'];
  for (;;) { const s: Sample = { t: pick(T), p: pick(P), a: pick(K), b: pick(K), open: pick(['tp', 'pa', 'pb', 'tb', 'ta', 'pab']) }; if (s.b === '00000000' && s.a === s.b) continue; if (s.b === '00000000') s.b = '11111111'; const d = draftOf(s), q = floats(d), f = face(d); if (Math.max(q.across, q.along) <= 4 && kinds(f) >= 3 && kinds(turn(f)) >= 3 && match(face(startOf(s)), f).wrong > 8) return s; }
}
/** True sentences about the sample that the cloth on the loom does not follow yet, most useful first. */
export type Truth = { row: Row; i: number; j: number; same: boolean } | { row: 'a' | 'b'; i: number; dark: boolean } | { row: Row; i: number; is: number };
export function truths(s: Sample, now: Draft): Truth[] {
  const goal = draftOf(s), out: Truth[] = [], open = s.open;
  for (const row of ['t', 'p'] as Row[]) if (open.includes(row)) for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) if ((goal[row][i] === goal[row][j]) !== (now[row][i] === now[row][j])) out.push({ row, i, j, same: goal[row][i] === goal[row][j] });
  out.sort((a, b) => ('same' in b && b.same ? 1 : 0) - ('same' in a && a.same ? 1 : 0));
  for (const row of ['a', 'b'] as ('a' | 'b')[]) if (open.includes(row)) for (let i = 0; i < 8; i++) if (goal[row][i] !== now[row][i]) out.push({ row, i, dark: goal[row][i] === 0 });
  for (const row of ['t', 'p'] as Row[]) if (open.includes(row)) for (let i = 0; i < 8; i++) if (goal[row][i] !== now[row][i]) out.push({ row, i, is: goal[row][i] });
  return out;
}
