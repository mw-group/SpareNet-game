// One Thing Apart, what is kept: coins, cleared streets, and the tune of every parade that marched.
import type { Ctx } from '../../../engine/api/core';
import { PARADES, pay, TOLLS } from './parades';

export interface Progress { /** Fewest questions asked. */ done: Record<number, number>; /** The orders found, newest first. */ tunes: Record<number, number[][]>; open: number[]; ended: boolean }
export const load = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { done: {}, tunes: {}, open: [0, 1], ended: false });
export const store = (ctx: Ctx, p: Progress): void => ctx.save.set('progress', p);
export const count = (p: Progress): number => Object.keys(p.done).length;
export const coins = (p: Progress): number => Object.entries(p.done).reduce((n, [i, asked]) => n + pay(+i, asked), 0) - p.open.reduce((n, s) => n + TOLLS[s], 0);
export const marched = (p: Progress, street: number): number => [0, 1, 2, 3].filter((k) => p.done[street * 4 + k] !== undefined).length;
/** A street counts when three of its four parades have marched. */
export const passed = (p: Progress): number => TOLLS.filter((_t, s) => marched(p, s) >= 3).length;
/** The next parade: in this street first, then in any open one. */
export function next(p: Progress, after = -1): number {
  const free = PARADES.map((_r, i) => i).filter((i) => p.done[i] === undefined && p.open.includes(i >> 2));
  return free.find((i) => i > after && i >> 2 === after >> 2) ?? free[0] ?? -1;
}
