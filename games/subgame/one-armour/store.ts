// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { FOES, type Gear } from './ring';

export interface Kept { /** The fewest turns each foe took, 0 while it stands. */ best: number[]; stamp: number[]; coins: number; gear: Gear; seen: string[]; /** The day a solution was looked at, per foe. */ peek: Record<string, string>; ended: boolean; sound: boolean }
export const fresh = (): Kept => ({ best: FOES.map(() => 0), stamp: [], coins: 0, gear: { oil: 0, hide: 0, meal: 0 }, seen: [], peek: {}, ended: false, sound: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('band', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('band', k);
export const beaten = (k: Kept): number => k.best.filter((b) => b > 0).length;
export const open = (k: Kept, n: number): boolean => n === 0 || k.best[n - 1] > 0;
/** The next foe that still stands; -1 when none does. */
export const next = (k: Kept): number => k.best.findIndex((b) => !b);
export const today = (): string => { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
/** After every five wins one part of the armour is mended. */
export const mended = (k: Kept): number => Math.min(4, Math.floor(beaten(k) / 5));
