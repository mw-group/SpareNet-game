// What is kept between two runs. A day in the field is plain data and is written down in every quiet moment.
import type { Ctx } from '../../../engine/api/core';
import { newDay, NONE, PLOTS, PRICES, standing, wage, type Day, type Gear, type Tool } from './rules';

export interface Saved {
  /** Fields kept so far. */ done: number; coins: number; gear: Gear; /** Times the present field was lost: a heart more for each, up to three. */ back: number;
  /** The day that is going on, and which field it is. */ day: Day | null; at: number; /** Per field how it stood in the evening, one sign per clump. */ maps: string[]; seen: string[]; ended: boolean;
}
const NEW: Saved = { done: 0, coins: 0, gear: { ...NONE }, back: 0, day: null, at: 0, maps: [], seen: [], ended: false };
const copy = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
export const load = (ctx: Ctx): Saved => ({ ...copy(NEW), ...copy(ctx.save.get<Partial<Saved>>('reeds', {})) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('reeds', s);
export const fresh = (): Saved => copy(NEW);
/** Goes down to a field, counted from 0. */
export function begin(s: Saved, n: number): void { s.at = n; s.day = newDay(PLOTS[n], { ...s.gear }, n === s.done ? Math.min(3, s.back) : 0, Math.floor(Math.random() * 1e9)); }
export const mapOf = (d: Day): string => d.stand.map((v) => (v ? '1' : '0')).join('');
/** The evening: wages, the map, or a heart more for tomorrow. Returns the coins. */
export function finish(s: Saved): number {
  const d = s.day!, n = s.at, first = n === s.done; let pay = 0; if (d.mode === 'won') { s.maps[n] = mapOf(d); if (first) { pay = wage(n + 1, standing(d)); s.coins += pay; s.done++; s.back = 0; } } else if (first) s.back = Math.min(3, s.back + 1); s.day = null; return pay;
}
export const price = (s: Saved, t: Tool): number | null => PRICES[t][s.gear[t]] ?? null;
export function buy(s: Saved, t: Tool): boolean { const p = price(s, t); if (p === null || p > s.coins) return false; s.coins -= p; s.gear[t]++; return true; }
