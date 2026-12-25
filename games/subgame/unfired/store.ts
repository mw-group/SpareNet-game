// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { COST, FIRES, RULE, type Body, type Gear } from './clay';

export interface Kept {
  /** Floors this knight has done. */ done: number; /** The furthest any knight came: what is known stays known. */ far: number; clay: number; gear: Gear; body: Body; shards: number;
  prints: boolean[]; tips: string[]; /** Knights that stand on the shelf, by the name of their goal. */ shelf: string[]; ends: number; deep: number; sound: boolean;
  /** The body in the bottomless kiln and where it stands. */ pit: { floor: number; /** Where the body was fired last. */ at: number; body: Body } | null;
}
export const newBody = (): Body => ({ fired: [], right: 'mallet', left: 'plate', glaze: '', goal: '' });
export const fresh = (): Kept => ({ done: 0, far: 0, clay: 0, gear: { knead: 0, add: 0, glaze: 0 }, body: newBody(), shards: 0, prints: Array.from({ length: 12 }, () => false), tips: [], shelf: [], ends: 0, deep: 0, sound: true, pit: null });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('clay', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('clay', k);
/** How many parts should be fired by now, and are not yet. */
export const owed = (k: Kept): number => FIRES.filter((n) => n < k.done).length - k.body.fired.filter((p) => p !== 'heart').length;
export const open = (k: Kept, g: keyof Gear): boolean => g !== 'glaze' || k.far >= RULE.glaze;
export const affordable = (k: Kept): boolean => (Object.keys(COST) as (keyof Gear)[]).some((g) => open(k, g) && (COST[g][k.gear[g]] ?? 1e9) <= k.clay);
