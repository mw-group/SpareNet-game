// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import type { Tools } from './soup';

export interface Kept { /** The most taste that was left at the end of each road, -1 while it was never walked through. */ best: number[]; /** Who sits at a table in the village. */ table: number[]; /** The recipe of that best walk: hands as 200s, fights parted by /, things put in after +. */ how: string[]; coins: number; tools: Tools; seen: string[]; ended: boolean; sound: boolean }
export const fresh = (): Kept => ({ best: Array(12).fill(-1), table: [], how: Array(12).fill(''), coins: 0, tools: { pot: 0, sword: 0, shield: 0, fire: 0 }, seen: [], ended: false, sound: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('pot', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('pot', k);
export const open = (k: Kept, n: number): boolean => n === 0 || k.best[n - 1] >= 0;
/** The next road that was never walked through; -1 when all were. */
export const next = (k: Kept): number => k.best.findIndex((b) => b < 0);
