// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { COST, ROADS, known, slots, type Gear, type Term } from './debt';

export interface Kept { /** Roads walked to the end. */ done: number; coins: number; gear: Gear; /** For every road: 1 done, 2 the big bill, 4 no knife too late. */ stamps: number[]; tips: string[]; /** The terms taken along last. */ terms: Term[]; /** Roads walked backwards. */ old: number; li: number; bill: number; ended: boolean; sound: boolean }
export const fresh = (): Kept => ({ done: 0, coins: 0, gear: { sharp: 0, knives: 0, guard: 0 }, stamps: ROADS.map(() => 0), tips: [], terms: ['wall'], old: 0, li: 0, bill: 0, ended: false, sound: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('ledger', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('ledger', k);
export const stampCount = (k: Kept): number => k.stamps.reduce((a, s) => a + (s & 1) + ((s >> 1) & 1) + ((s >> 2) & 1), 0);
/** What was paid at the stall so far. */
export const spent = (g: Gear): number => (Object.keys(COST) as (keyof Gear)[]).reduce((a, k) => a + COST[k].slice(0, g[k]).reduce((x, y) => x + y, 0), 0);
export const affordable = (k: Kept): boolean => (Object.keys(COST) as (keyof Gear)[]).some((g) => (COST[g][k.gear[g]] ?? 1e9) <= k.coins);
/** The terms for a road: those of last time as far as they go, a fresh one first, and the rest filled up. */
export function packed(k: Kept, road: number): Term[] {
  const own = known(Math.max(road, k.done)), room = Math.min(own.length, k.done >= 15 ? 4 : slots(Math.max(road, Math.min(14, k.done)))), out = k.terms.filter((t) => own.includes(t)).slice(0, room), learnt = known(road).filter((t) => !known(road - 1).includes(t))[0];
  if (learnt && road === k.done && !out.includes(learnt)) { if (out.length >= room) out.pop(); out.push(learnt); }
  for (const t of [...own].reverse()) if (out.length < room && !out.includes(t)) out.push(t);
  return out;
}
