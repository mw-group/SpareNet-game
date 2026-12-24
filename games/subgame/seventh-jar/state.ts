// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import type { Jar, Kind, Loaf, Weather } from './rules';

export interface Kept {
  chapter: number; day: number; coins: number; brick: number; jars: { no: number; mem: Kind[] }[]; woken: Kind[] | null;
  /** Bread kind → best score. */
  book: Record<string, number>; fails: number; note: { no: number; miss: number } | null; ended: boolean; weather: Weather;
  card: number; stamps: number[]; record: number; last: number; split: number; read: number; told: string[];
}
const NEW: Kept = { chapter: 0, day: 1, coins: 0, brick: 0, jars: [{ no: 0, mem: ['w', 'w', 'w'] }], woken: null, book: {}, fails: 0, note: null, ended: false, weather: 'sun', card: 0, stamps: [], record: 0, last: 0, split: 0, read: -1, told: [] };
export function load(ctx: Ctx): Kept { const s = ctx.save.get<Partial<Kept>>('shop', {}), k = { ...NEW, ...s }; return JSON.parse(JSON.stringify(k)) as Kept; }
export function store(ctx: Ctx, k: Kept): void { k.last = Date.now(); ctx.save.set('shop', k); }
/** One percent of scent for each hour away, eight at most. */
export const scentOf = (k: Kept): number => (k.last ? Math.max(0, Math.min(8, Math.floor((Date.now() - k.last) / 3600000))) : 0);
export const jarsOf = (k: Kept): Jar[] => { const s = scentOf(k), l: Jar[] = k.jars.map((j) => ({ no: j.no, mem: [...j.mem], own: null, place: 'table' as const, scent: s })); return l; };
export interface Shown { loaves: Loaf[]; best: Loaf[]; total: number; chapter: number; done: boolean; earned: number; spent: number; gift: number; fresh: number[]; missing: 'points' | 'taste' | 'seven' | null; stamp: boolean }
