// The evening that is being walked, put together from what was saved.
import type { Ctx } from '../../../engine/api/core';
import { keep, load, type Run, type Saved } from './kit';
import { BOOKS, CHILDREN, type Evening, evening, free, LIGHT, type Night, NIGHTS, type Stop, type Test } from './rules';

export const nightOf = (r: Run, s: Saved): Night => (r.kind === 'night' ? NIGHTS[r.n] : r.kind === 'book' ? BOOKS[r.n] : free(s.streak, r.seed));
export const deal = (r: Run, s: Saved): Evening => evening(nightOf(r, s), r.seed, r.blocked, s.kit.book);
/** Begins an evening and keeps it. */
export function begin(ctx: Ctx, kind: Run['kind'], n: number): Saved {
  const s = load(ctx), seed = Math.floor(Math.random() * 1e6) + 1, r: Run = { kind, n, seed, blocked: kind === 'night' ? s.caught : null, line: [], at: 0, way: 0, group: 0, oil: 0, marks: {}, log: [], talks: 2, told: [], sweets: s.kit.candy, out: [], found: [], tries: 0, used: [] };
  s.run = r; const e = deal(r, s); r.line = e.line.slice(); r.oil = e.night.oil + s.kit.oil; keep(ctx, s); return s;
}
/** The stops of the way that was taken. */
export const stopsOf = (r: Run, e: Evening): Stop[] => (r.way === 2 ? e.right : e.stops);
/** Who walks with the teacher now: on the ninth night only one half. */
export const here = (r: Run, e: Evening): number[] => (e.parts && r.way && !r.changed ? r.line.filter((c) => e.parts![r.way - 1].includes(c)) : e.parts && r.way ? r.line.filter((c) => e.parts![2 - r.way].includes(c)) : r.line);
export const together = (r: Run): number[] => r.line;
export const sight = (r: Run, s: Saved): number => nightOf(r, s).sight ?? LIGHT[s.kit.torch];
export const knows = (s: Saved, c: number, t: Test): boolean => { const i = CHILDREN[c].odd.indexOf(t); return i >= 0 && s.habits[c][i]; };
export const FIRST = 2;
