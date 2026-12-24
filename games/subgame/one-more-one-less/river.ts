// One Longer, One Shorter: the rules. No pictures in here. A river is a row of cells, everything is a whole number.
import { RIVERS } from './rivers';

export { RIVERS };
/** What is in a cell: '#' a stone, 'o' a lily pad, '=' a mossy stone, '.' water. */
export type Cell = '#' | 'o' | '=' | '.';
export interface River { cells: string; most: number }
/** Where the walker is, and how long the step was that brought him there. */
export interface Spot { at: number; len: number }

export const LILY = 3, FALLS = 3, FIRST = 2, STEP = 0.62, LATE = 0.12, PRICE = 2;

/** The river with the player's own stones in it. */
export function paved(r: River, own: readonly number[]): River { if (!own.length) return r; const c = [...r.cells]; for (const i of own) c[i] = '#'; return { cells: c.join(''), most: r.most }; }

/** The lengths the next step may have, short to long. */
export function choices(r: River, s: Spot): number[] { if (r.cells[s.at] === '=') return [s.len]; const l: number[] = []; for (let n = Math.max(1, s.len - 1); n <= Math.min(r.most, s.len + 1); n++) l.push(n); return l; }

/** What a step does: 'across', 'stand', 'wet' (water) or 'sink' (too long a step for a lily pad). */
export type Landing = 'across' | 'stand' | 'wet' | 'sink';
export function land(r: River, at: number, len: number): Landing { if (at >= r.cells.length) return 'across'; const c = r.cells[at]; return c === '.' ? 'wet' : c === 'o' && len > LILY ? 'sink' : 'stand'; }

/** For every place and step length: the fewest steps to the far bank, or Infinity when there is no way any more. */
export function ways(r: River): (s: Spot) => number {
  const n = r.cells.length, m = r.most + 1, best = new Float64Array(n * m).fill(Infinity);
  for (let at = n - 1; at >= 0; at--) for (let len = 1; len <= r.most; len++) {
    const s = { at, len }; let b = Infinity;
    for (const k of choices(r, s)) { const w = land(r, at + k, k); if (w === 'across') b = Math.min(b, 1); else if (w === 'stand') b = Math.min(b, 1 + best[(at + k) * m + k]); }
    best[at * m + len] = b;
  }
  return (s) => (s.at >= n ? 0 : best[s.at * m + s.len]);
}
export const START: Spot = { at: 0, len: FIRST };

/** The two sandbanks: from these cells on, a fall starts again there and not at the near bank. */
export const banks = (r: River): number[] => [Math.round(r.cells.length / 3), Math.round((r.cells.length * 2) / 3)];

/** One walk through one river. */
export class Walk {
  river: River; private fewest: (s: Spot) => number; readonly banks: number[];
  now: Spot = { ...START }; from: Spot = { ...START }; falls = 0; steps = 0; stage = 0;
  /** Where he stood since the last start, for the footprints and for "from here there was no way". */
  trail: Spot[] = [{ ...START }]; /** Where he fell, and with which step. */ spots: Spot[] = []; prints: Spot[] = [{ ...START }];
  constructor(r: River) { this.river = r; this.fewest = ways(r); this.banks = banks(r); }
  /** A stone of his own at a place, from now on. */
  pave(at: number): void { this.river = paved(this.river, [at]); this.fewest = ways(this.river); if (this.stage) this.from = this.alive(this.from); }
  options(): number[] { return choices(this.river, this.now); }
  /** The length a wish leads to: +1, 0 or -1. A wish that is not allowed is the nearest that is. */
  length(wish: number): number { const o = this.options(), w = this.now.len + wish; return o.includes(w) ? w : o.reduce((a, b) => (Math.abs(b - w) < Math.abs(a - w) ? b : a)); }
  /** Takes the step. After a fall call `again`. */
  step(len: number): Landing {
    const at = this.now.at + len, w = land(this.river, at, len); this.steps++;
    if (w === 'wet' || w === 'sink') { this.falls++; if (!this.spots.some((s) => s.at === at)) this.spots.push({ at, len }); this.trail.push({ at, len }); return w; }
    this.now = { at, len }; this.trail.push(this.now); this.prints.push(this.now);
    if (w === 'stand') for (let i = this.stage; i < this.banks.length; i++) if (at >= this.banks[i]) { this.stage = i + 1; this.from = this.alive(this.now); this.trail = [this.from]; }
    return w;
  }
  /** A sandbank never holds somebody who cannot get on: the nearest step length that still leads across. */
  private alive(s: Spot): Spot { for (let d = 0; d < this.river.most; d++) for (const l of [s.len - d, s.len + d]) if (l >= 1 && l <= this.river.most && this.fewest({ at: s.at, len: l }) < Infinity) return { at: s.at, len: l }; return s; }
  get lost(): boolean { return this.falls >= FALLS; }
  /** Back to the sandbank, or to the near bank. */
  again(): void { this.prints = this.prints.filter((p) => p.at <= this.from.at); this.now = { ...this.from }; this.trail = [{ ...this.from }]; }
  /** The last place from which there still was a way, and the step that would have been right there. */
  mistake(): { at: number; len: number; took: number } | null {
    for (let i = this.trail.length - 2; i >= 0; i--) { const s = this.trail[i]; if (this.fewest(s) === Infinity) continue; let best = 0, b = Infinity; for (const k of choices(this.river, s)) { const w = land(this.river, s.at + k, k), v = w === 'across' ? 0 : w === 'stand' ? this.fewest({ at: s.at + k, len: k }) : Infinity; if (v < b) { b = v; best = k; } } return { at: s.at, len: best, took: this.trail[i + 1].len }; }
    return null;
  }
  /** Would a stone at a place where he fell lead on? If not, it would only be a longer way into the water. */
  helps(s: Spot): boolean { return s.at < this.river.cells.length && ways(paved(this.river, [s.at]))(s) < Infinity; }
  /** Is there still a way from here? */
  open(s: Spot = this.now): boolean { return this.fewest(s) < Infinity; }
  shortest(): number { return this.fewest(START); }
}

/** A small random number maker, so that everybody gets the same river on the same day. */
export function dice(seed: number): () => number { let a = (seed ^ 0x9e3779b9) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const DAILY = { steps: 40, walks: 4, stones: 3, most: 6 };
/** The river of a day (a number like 20261224). A hidden walk is laid first, so there is always a way. */
export function daily(day: number): River {
  const d = dice(day * 7919); for (let n = 0; ; n++) {
    let len = FIRST, at = 0; const must = new Map<number, Cell>([[0, '#']]); let same = false;
    for (let i = 0; i < DAILY.steps; i++) { if (!same) len = Math.max(1, Math.min(DAILY.most, len + [-1, 0, 0, 1, 1][Math.floor(d() * 5)])); if (len === DAILY.most && d() < 0.6 && !same) len--; at += len; const x = d(), k: Cell = x < 0.12 && len <= LILY ? 'o' : x < 0.22 ? '=' : '#'; must.set(at, k); same = k === '='; }
    let s = ''; for (let i = 0; i < at; i++) { const x = d(); s += must.get(i) ?? (x < 0.4 ? '#' : x < 0.44 ? 'o' : x < 0.48 ? '=' : '.'); }
    const r = { cells: s, most: DAILY.most }; if (ways(r)(START) < Infinity || n > 50) return r;
  }
}
