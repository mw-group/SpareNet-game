// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { HOUSES, star, type Gear } from './job';

export interface Kept { /** The least damage of every house, -1 before it is done. */ least: number[]; coins: number; gear: Gear; seen: string[]; tales: number[]; ended: boolean; sound: boolean }
export const fresh = (): Kept => ({ least: HOUSES.map(() => -1), coins: 0, gear: { belt: 0, cloth: 0, shoes: 0 }, seen: [], tales: [], ended: false, sound: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('van', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('van', k);
export const done = (k: Kept, n: number): boolean => k.least[n] >= 0;
export const clean = (k: Kept, n: number): boolean => done(k, n) && k.least[n] <= star(n);
export const patches = (k: Kept): string => k.least.map((v) => (v >= 0 ? '1' : '0')).join('');
/** Two orders not done yet hang on the board at once. */
export function open(k: Kept, n: number): boolean { if (done(k, n)) return true; let b = 0; for (let i = 0; i < n; i++) if (!done(k, i)) b++; return b < 2; }
export const next = (k: Kept): number => k.least.findIndex((v) => v < 0);
