// The Cat Has Not Decided, what is kept: the cats that were found, dried fish, how often one got away.
import type { Ctx } from '../../../engine/api/core';
import { BRIBES, bribe, FISH, HOUSES } from './houses';

export interface Progress { /** 1 found with a fish for help, 2 without. */ done: Record<number, number>; fish: number; given: number; lost: Record<number, number>; /** How long the player held out as the cat. */ cat: Record<number, number>; ended: boolean }
export const load = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { done: {}, fish: 0, given: 0, lost: {}, cat: {}, ended: false });
export const store = (ctx: Ctx, p: Progress): void => ctx.save.set('progress', p);
export const count = (p: Progress): number => Object.keys(p.done).length;
/** Three houses that are not done stand open at a time. */
export const open = (p: Progress, i: number): boolean => { let n = 0; for (let k = 0; k < i; k++) if (!p.done[k]) n++; return !!p.done[i] || n < 3; };
export const next = (p: Progress, after = -1): number => { for (let k = 1; k <= HOUSES.length; k++) { const i = (after + k + HOUSES.length) % HOUSES.length; if (!p.done[i] && open(p, i)) return i; } return -1; };
export const canGive = (p: Progress): boolean => p.given < BRIBES && p.fish >= bribe(p.given);
export function found(p: Progress, i: number, helped: boolean): number { const first = !p.done[i]; p.done[i] = Math.max(p.done[i] ?? 0, helped ? 1 : 2); if (first) p.fish += FISH; return first ? FISH : 0; }
export function lost(p: Progress, i: number): number { p.lost[i] = (p.lost[i] ?? 0) + 1; const n = Math.min(1, p.fish); p.fish -= n; return n; }
