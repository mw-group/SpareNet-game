// What is kept between two evenings.
import type { Ctx } from '../../../engine/api/core';
import { BASIC, FLATS, PLAYS, type Gear } from './rules';

export interface Saved {
  own: Record<string, number>; paint: Record<string, number>; gears: Gear[]; coins: number;
  /** Per play: nights that went well, most claps, whether the house was full once, the last rack. */
  nights: number[]; best: number[]; full: boolean[]; decks: string[][];
  met: string[]; shows: number; at: number; ended: boolean; face: number;
  long: { name: [number, number, number]; n: number; claps: number }[]; longDeck: string[]; seen: string[];
}
const NEW: Saved = { own: Object.fromEntries(BASIC.map((q) => [q, 2])), paint: {}, gears: [], coins: 0, nights: [], best: [], full: [], decks: [], met: [], shows: 0, at: 0, ended: false, face: -1, long: [], longDeck: [], seen: [] };
const copy = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
export const load = (ctx: Ctx): Saved => ({ ...copy(NEW), ...copy(ctx.save.get<Partial<Saved>>('company', {})) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('company', s);
export const isOpen = (s: Saved, i: number): boolean => i === 0 || (s.nights[i - 1] ?? 0) >= 2;
export const done = (s: Saved): number => PLAYS.filter((_, i) => (s.nights[i] ?? 0) >= 2).length;
export const allFull = (s: Saved): boolean => PLAYS.every((_, i) => s.full[i]);
/** The rack of a play as it was last time, if all of it is still there. */
export const lastDeck = (s: Saved, i: number, size: number): string[] | null => { const d = i < 0 ? s.longDeck : s.decks[i]; return d && d.length === size && d.every((q) => FLATS.some((x) => x.id === q) && d.filter((x) => x === q).length <= (s.own[q] ?? 0)) ? [...d] : null; };
export const today = (): number => { const d = new Date(); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); };
