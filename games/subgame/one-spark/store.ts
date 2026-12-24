// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { PLACES, type Gear } from './spark';

export interface Kept { /** The shortest walk to every lamp in seconds, -1 while it is dark. */ best: number[]; /** Places reached warm. */ seal: number[]; oil: number; gear: Gear; seen: string[]; ended: boolean; sound: boolean }
export const fresh = (): Kept => ({ best: PLACES.map(() => -1), seal: [], oil: 0, gear: { wick: 0, warm: 0, oil: 0 }, seen: [], ended: false, sound: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('street', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('street', k);
export const done = (k: Kept, n: number): boolean => k.best[n] >= 0;
/** Two dark houses can be tried at once. */
export function open(k: Kept, n: number): boolean { if (done(k, n)) return true; let b = 0; for (let i = 0; i < n; i++) if (!done(k, i)) b++; return b < 2; }
export const next = (k: Kept): number => k.best.findIndex((v) => v < 0);
