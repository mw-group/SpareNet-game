// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { PRICE, TOWERS, type Bag, type Tool } from './tilt';

/** A climb left in the middle: noted whenever a new floor is reached. */
export interface Snap { tower: number; trip: number; turned: boolean; t: number; f: number; got: number[] }
export interface Kept {
  /** Trips passed, 0 to 18. */ passed: number; money: number; bag: Bag; /** Who has come across. */ met: boolean[]; /** The highest floor seen in every tower. */ seen: number[]; /** Towers brought down the other way with all eight. */ turned: boolean[];
  snap: Snap | null; tips: string[]; sound: boolean; said: number; finals: number;
}
export const TRIPS = 18;
export const fresh = (): Kept => ({ passed: 0, money: 0, bag: { hook: 0, spikes: 0, horn: 0, belt: 0 }, met: Array(48).fill(false), seen: Array(6).fill(0), turned: Array(6).fill(false), snap: null, tips: [], sound: true, said: 0, finals: 0 });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('tower', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('tower', k);
export const isOpen = (k: Kept, tower: number): boolean => k.passed >= tower * 3;
/** Trips passed of one tower, 0 to 3. */
export const trips = (k: Kept, tower: number): number => Math.max(0, Math.min(3, k.passed - tower * 3));
/** The trip that is next in a tower: once all three are done, the third again. */
export const nextTrip = (k: Kept, tower: number): number => tower * 3 + Math.min(2, trips(k, tower));
export const across = (k: Kept, tower: number): number => k.met.slice(tower * 8, tower * 8 + 8).filter(Boolean).length;
export const people = (k: Kept): number => k.met.filter(Boolean).length;
export const affordable = (k: Kept): boolean => (Object.keys(PRICE) as Tool[]).some((u) => (PRICE[u][k.bag[u]] ?? 1e9) <= k.money);
export const floorsOf = (tower: number): number => TOWERS[tower].floors.length;
