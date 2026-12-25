// What is kept, and small helpers for people and garments that all pages use.
import type { Actor, Ctx } from '../../../engine/api/core';
import { coat, FACE, type Trim } from './art';
import type { Stage } from './kit';
import { family, GARMENTS, misses, replay, sewn, spools, START, type Owner, type State } from './rules';
import { OWNERS, say, W } from './words';

/** What was added while one owner had it: motif, buttons, thread; -1 nothing. */
export type Added = [number, number, number];
export interface Run { ways: number[][]; trims: Added[] }
export interface Now extends Run { g: number; gen: number; /** How many owners have been served in this run. */ done: number }
export interface Kept { books: Record<string, Run & { got: number[]; runs: number; full: boolean }>; paper: boolean; folder: boolean; motifs: number[]; buttons: number[]; threads: number[]; spent: number; now: Now | null; home: { seed: number; kind: number; names: string[]; from: number } | null }
export const kept = (ctx: Ctx): Kept => ({ books: {}, paper: false, folder: false, motifs: [], buttons: [], threads: [], spent: 0, now: null, home: null, ...ctx.save.get<Partial<Kept>>('all', {}) });
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('all', k);
export const HOME = 6;
/** Spools: the best of every owner of the six garments, less what was spent. */
export const purse = (k: Kept): number => Object.entries(k.books).reduce((a, [g, b]) => a + (Number(g) === HOME ? 0 : b.got.reduce((x, y) => x + y, 0)), 0) - k.spent;
export const fresh = (g: number): Now => ({ g: g, gen: 0, done: 0, ways: Array.from({ length: 8 }, () => []), trims: Array.from({ length: 8 }, (): Added => [-1, -1, -1]) });
export const finished = (k: Kept, g: number): boolean => !!k.books[g];

let made = '', home: Owner[] = [];
export function owners(k: Kept, g: number): Owner[] { if (g < HOME) return GARMENTS[g]; const h = k.home!, key = `${h.seed}/${h.from}`; if (made !== key) { made = key; home = family(h.seed, Array.from({ length: 8 }, (_v, i) => h.from + i * 11)); } return home; }
export const kindOf = (k: Kept, g: number): number => (g < HOME ? g : k.home!.kind);
export interface Who { name: string; hi: string; end: string; year: number; face: [number, number] }
export function who(k: Kept, g: number, i: number, L: number): Who {
  const year = owners(k, g)[i].year; if (g < HOME) { const [n, hi, end] = OWNERS[g][i]; return { name: n[L], hi: hi[L], end: end[L], year: year, face: [g, i] }; }
  const name = k.home!.names[i]; return { name: name, hi: say(W.ownHi, L, name), end: say(W.ownEnd, L, name, year), year: year, face: FACE[i] };
}
/** The state after owner i; -1 is the new garment. */
export const stateAt = (r: Run, i: number): State => (i < 0 ? START : replay(r.ways.slice(0, i + 1)).states[i]);
export const offAt = (k: Kept, g: number, r: Run, i: number): number[] => misses(stateAt(r, i), owners(k, g)[i].wish);
export function trimAt(r: Run, i: number): Trim { const l = r.trims.slice(0, i + 1), last = (q: 1 | 2): number => l.reduce((a, t) => (t[q] >= 0 ? t[q] : a), -1); return { motifs: l.map((t) => t[0]), button: last(1), thread: last(2) }; }
export const coatAt = (k: Kept, g: number, r: Run, i: number, year: number | null = null): string => coat(kindOf(k, g), sewn(replay(r.ways.slice(0, i + 1)).ways), trimAt(r, i), year);

/** Somebody wearing the garment. x, y is the middle; the parts come back in the order body, coat, head. */
export function dressed(s: Stage, k: Kept, g: number, r: Run, i: number, x: number, y: number, size: number, layer: number, year: number | null, mood = 0): Actor[] {
  const [a, b] = who(k, g, i, 0).face; return [s.pic(`u${a}-${b}`, x, y, layer, size), s.pic(coatAt(k, g, r, i, year), x, y, layer + 0.1, size), s.pic(`h${a}-${b}-${mood}`, x, y + 178 * size, layer + 0.2, size)];
}
export const moodOf = (off: number): number => Math.min(2, off);
export { spools };
