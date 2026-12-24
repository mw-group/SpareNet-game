// What a cut tune is worth. No pictures here: the checks and the game use the same lines.
import { baseOf, type Note, type Tune } from './tunes';
import type { Veg } from './art';

/** Share of extra length a root has over the tune, by the level of the tool. */
export const EXTRA = [0.06, 0.11, 0.16];
/** How far the knife may slide, in quarters of a beat (one sigma). */
export const SLIP = [0.1, 0.055, 0.02];
const ALLOW = [1, 0.92, 0.78, 0.77, 0.7, 0.64, 0.59, 0.52, 0.5];
export const allowed = (no: number): number => ALLOW[Math.min(8, Math.floor((no - 1) / 5))];
export const total = (row: Note[]): number => row.reduce((s, n) => s + n.len, 0);

/** Share of the cooking time a root has used up when the fire stands at share `b` of its length. Carrots are twice as thick at the left end. */
export const burnt = (kind: Veg, b: number): number => (kind === 'c' ? (2 * b - (b * b) / 2) / 1.5 : b);
export const where = (kind: Veg, t: number): number => (kind === 'c' ? 2 - Math.sqrt(Math.max(0, 4 - 3 * t)) : t);

export interface Piece { from: number; to: number; kind: Veg }
export interface Sound { len: number; loud: boolean; piece: number }

/** The pieces of one row as times: `size` is the full length of the uncut root; `from` and `to` are places on it. */
export function times(pieces: Piece[], base: Veg, size: number): number[] { return pieces.map((p) => (burnt(base, p.to / size) - burnt(base, p.from / size)) * size); }
/** What one hears: lotus twice per slice, neighbouring silences as one. */
export function heard(lens: number[], kinds: Veg[]): Sound[] {
  const out: Sound[] = [];
  lens.forEach((len, i) => {
    const k = kinds[i], last = out[out.length - 1];
    if (k === 't') { if (last && !last.loud) last.len += len; else out.push({ len, loud: false, piece: i }); }
    else if (k === 'l') out.push({ len: len / 2, loud: true, piece: i }, { len: len / 2, loud: true, piece: i });
    else out.push({ len, loud: true, piece: i });
  });
  return out;
}
export interface RowResult { want: Sound[]; got: Sound[]; ok: boolean[]; scale: number; right: number; of: number }

/** Compares one row with the tune after stretching it to the same whole. */
export function judgeRow(row: Note[], lens: number[], kinds: Veg[], allow: number): RowResult {
  const want = heard(row.map((n) => n.len), row.map((n) => n.kind)), got = heard(lens, kinds);
  const whole = total(row), mine = lens.reduce((a, b) => a + b, 0), scale = whole / mine;
  // Two extra or missing notes must not make everything after them wrong: the best pairing in order counts.
  const n = want.length, m = got.length, fits = (i: number, j: number): number => (want[i].loud === got[j].loud && Math.abs(want[i].len - got[j].len * scale) <= allow + 1e-6 ? 1 : 0);
  const best: number[][] = Array.from({ length: n + 1 }, () => new Array<number>(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) best[i][j] = Math.max(fits(i, j) + best[i + 1][j + 1], best[i + 1][j], best[i][j + 1]);
  const ok = new Array<boolean>(m).fill(false);
  for (let i = 0, j = 0; i < n && j < m;) { if (fits(i, j) && best[i][j] === 1 + best[i + 1][j + 1]) { ok[j] = true; i++; j++; } else if (best[i][j] === best[i + 1][j + 1]) { i++; j++; } else if (best[i][j] === best[i][j + 1]) j++; else i++; }
  return { want, got, ok, scale, right: best[0][0], of: Math.max(n, m) };
}
export interface Verdict { rows: RowResult[]; share: number; passed: boolean; heatOk: boolean; stars: 0 | 1 | 2 | 3; coins: number }
/** `speed`: how fast the player's pan ran against the customer's foot, 1 is the same. */
export function judge(tune: Tune, rows: { lens: number[]; kinds: Veg[] }[], speed: number): Verdict {
  const list = rows.map((r, i) => judgeRow(tune.rows[i], r.lens, r.kinds, allowed(tune.no)));
  const right = list.reduce((s, r) => s + r.right, 0), of = list.reduce((s, r) => s + r.of, 0), share = right / of;
  const passed = share >= 0.7 - 1e-9, heatOk = Math.abs(Math.log(speed)) <= Math.log(1.1) + 1e-9;
  let stars = !passed ? 0 : share >= 0.97 ? 3 : share >= 0.85 ? 2 : 1;
  if (stars > 1 && !heatOk) stars--;
  return { rows: list, share, passed, heatOk, stars: stars as Verdict['stars'], coins: [3, 8, 12, 16][stars] };
}
/** The right cuts, as places on the root. */
export function ideal(row: Note[], size: number): number[] {
  const base = baseOf(row), whole = total(row), out: number[] = []; let t = 0;
  for (const n of row.slice(0, -1)) { t += n.len; out.push(where(base, t / whole) * size); }
  return out;
}
export const TOOLS = { knife: [30, 90], board: [35, 110], long: [25, 80], spoon: [45, 120] } as const;
export type Tool = keyof typeof TOOLS;
export const BOWL = 20;
/** A tail shorter than this is no note any more; it goes to the scraps. */
export const scrap = (row: Note[]): number => Math.min(...row.map((n) => n.len)) * 0.6;
