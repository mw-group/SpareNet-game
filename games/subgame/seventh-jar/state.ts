// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import type { Jar, Kind, Place, Loaf, Weather } from './rules';

export interface Kept {
  chapter: number; day: number; coins: number; brick: number; jars: { no: number; mem: Kind[]; place?: Place }[]; woken: Kind[] | null;
  /** Bread kind → best score. */
  book: Record<string, number>; fails: number; note: { no: number; miss: number } | null; ended: boolean; weather: Weather;
  card: number; stamps: number[]; record: number; last: number; split: number; read: number; told: string[];
}
const NEW: Kept = { chapter: 0, day: 1, coins: 0, brick: 0, jars: [{ no: 0, mem: ['w', 'w', 'w'] }], woken: null, book: {}, fails: 0, note: null, ended: false, weather: 'sun', card: 0, stamps: [], record: 0, last: 0, split: 0, read: -1, told: [] };
export function load(ctx: Ctx): Kept { const s = ctx.save.get<Partial<Kept>>('shop', {}), k = { ...NEW, ...s }; return JSON.parse(JSON.stringify(k)) as Kept; }
export function store(ctx: Ctx, k: Kept): void { k.last = Date.now(); ctx.save.set('shop', k); }
/** One percent of scent for each hour away, eight at most. */
export const scentOf = (k: Kept): number => (k.last ? Math.max(0, Math.min(8, Math.floor((Date.now() - k.last) / 3600000))) : 0);
/** Jars stand where they stood yesterday. A new one goes on the table, and when that is full, beside the oven or on the sill. */
export const jarsOf = (k: Kept): Jar[] => {
  const s = scentOf(k), l: Jar[] = [], full = (p: Place): boolean => l.filter((j) => j.no !== 6 && j.place === p).length >= (p === 'table' ? 4 : p === 'sill' ? 2 : k.brick > 0 ? 2 : 1);
  for (const j of [...k.jars].sort((a, b) => Number(!a.place) - Number(!b.place))) { let place: Place = j.place ?? 'table'; if (j.no !== 6 && full(place)) place = (['table', 'stove', 'sill'] as const).find((p) => !full(p)) ?? 'table'; l.push({ no: j.no, mem: [...j.mem], own: null, place, scent: s }); }
  return l.sort((a, b) => a.no - b.no);
};
export interface Shown { loaves: Loaf[]; best: Loaf[]; total: number; chapter: number; done: boolean; earned: number; spent: number; gift: number; fresh: number[]; missing: 'points' | 'taste' | 'seven' | null; stamp: boolean }
