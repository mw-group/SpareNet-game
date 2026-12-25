// What is kept between two runs. The summer itself is plain data and is written down after every step of a day.
import type { Ctx } from '../../../engine/api/core';
import { begin, DAYS, kids, little, night, seasonOf, skyOf, type Guest, type Hut, type Load, type Night, type Work } from './rules';
import { BOOK } from './words';

export type Phase = 'morning' | 'walk' | 'noon' | 'evening' | 'end';
export type Leaf = [season: number, day: number, who: string, line: number];
export interface Saved {
  h: Hut | null; phase: Phase; /** The small thing of this morning has already happened. */ told: boolean; load: Load; /** Let in tonight. */ n: number;
  book: Leaf[]; met: Partial<Record<Guest, number>>; seen: string[]; ended: boolean; /** What stood at the end of the first summer. */ base: Work[]; best: Record<string, number>;
}
const NEW: Saved = { h: null, phase: 'morning', told: false, load: {}, n: 0, book: [], met: {}, seen: [], ended: false, base: [], best: {} };
const copy = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
export const load = (ctx: Ctx): Saved => ({ ...copy(NEW), ...copy(ctx.save.get<Partial<Saved>>('hut', {})) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('hut', s);
export function start(s: Saved, season: number): void { s.h = begin(season, season ? s.base : []); s.phase = 'morning'; s.told = false; s.load = {}; }
export const wipe = (s: Saved): void => { s.met = {}; start(s, 0); };
/** Which scene goes on from here. */
export const sceneOf = (s: Saved): string => (s.phase === 'end' ? 'end' : s.phase === 'walk' ? 'walk' : s.phase === 'morning' && skyOf(s.h!) !== 's' ? 'morning' : 'hut');
/** The morning: what the day brings happens once. */
export function dawn(s: Saved): void { if (s.told) return; s.told = true; little(s.h!); }

/** A line for the guest book: a regular guest says his own, the others write about what there was and what was missing. */
export function write(s: Saved, r: Night, guest: Guest | undefined): Leaf[] {
  const h = s.h!, out: Leaf[] = [], add = (who: string, line: number): void => { const l: Leaf = [h.season, h.day, who, line]; s.book.push(l); out.push(l); }; if (!r.guests) return out;
  if (guest) { const k = s.met[guest] ?? 0; s.met[guest] = k + 1; add(guest, Math.min(2, k)); }
  const kind: keyof typeof BOOK = kids(h) ? 'child' : r.fed < r.guests ? 'rice' : r.drank < r.guests ? 'water' : r.warm < r.guests ? 'warm' : r.crowd > 0.12 ? 'crowd' : skyOf(h) === 's' ? 'storm' : skyOf(h) === 'r' && h.day % 2 ? 'rain' : 'good', used = s.book.filter((l) => l[2] === kind).length; add(kind, used % BOOK[kind].length); if (s.book.length > 90) s.book.splice(0, s.book.length - 90); return out;
}
/** Lights out: the page is turned. */
export function turn(s: Saved): Work | null { const h = s.h!, w = night(h); s.told = false; s.load = {}; s.phase = h.day > DAYS(h) ? 'end' : 'morning'; if (s.phase === 'end') { const k = String(h.season); s.best[k] = Math.max(s.best[k] ?? 0, Math.round(h.rep)); if (!h.season) { s.ended = true; s.base = [...h.done]; } } return w; }
export const guestOf = (h: Hut): Guest | undefined => seasonOf(h).visits[h.day];
