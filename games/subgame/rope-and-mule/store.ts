// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { COST, type Bag, type Kind, type Knot } from './rope';

export type Friend = '' | 'ram' | 'kite' | 'slab';
export interface Kept {
  /** Valleys with a bridge, and the side roads that are open. */ done: number; side: boolean[]; money: number; bag: Bag; knots: number; knot: Knot; /** Rope let out, 0 for all of it. */ length: number; friend: Friend;
  /** Three pieces of old rope in every valley, the last twelve in the side roads. */ ends: boolean[]; bells: Partial<Record<Kind, number>>; finals: number; night: number; lamps: number; tips: string[]; sound: boolean;
  /** The road under way: which valley, which of its pieces, and how the two of them were. */ at: { n: number; field: number; hp: [number, number]; money: number; bells: Kind[] } | null;
  /** Who plays: alone, two at one screen, or alone as the mule. */ who: 'one' | 'two' | 'mule';
}
export const fresh = (): Kept => ({ done: 0, side: [false, false, false, false], money: 0, bag: { twist: 0, splice: 0, pad: 0, feed: 0 }, knots: 0, knot: '', length: 0, friend: '', ends: Array.from({ length: 60 }, () => false), bells: {}, finals: 0, night: 0, lamps: 0, tips: [], sound: true, at: null, who: 'one' });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('road', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('road', k);
export const affordable = (k: Kept): boolean => (Object.keys(COST) as (keyof Bag)[]).some((g) => (COST[g][k.bag[g]] ?? 1e9) <= k.money);
/** Side road i opens when the great one of its mountain has given in. */
export const sideOpen = (k: Kept, i: number): boolean => k.done >= (i + 1) * 4;
/** Every piece counts, wherever it was found; forty-eight are enough for the whole story. */
export const found = (k: Kept): number => Math.min(48, k.ends.filter(Boolean).length);
