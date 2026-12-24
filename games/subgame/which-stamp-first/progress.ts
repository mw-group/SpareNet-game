// Which Stamp Went First, what is kept: the pictures that are in the book, the ways that were found, the corners that were lifted.
import type { Ctx } from '../../../engine/api/core';
import { LIFTS, SAMPLES } from './levels';

export interface Progress { done: Record<number, number>; ways: Record<number, string[]>; /** For each lifted corner the sample and the square. */ lifts: [number, number][]; ended: boolean }
export const load = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { done: {}, ways: {}, lifts: [], ended: false });
export const store = (ctx: Ctx, p: Progress): void => ctx.save.set('progress', p);
export const count = (p: Progress): number => Object.keys(p.done).length;
/** Three sheets of blotting paper for a picture, a fourth when it was right at once. */
export const blots = (p: Progress): number => Object.values(p.done).reduce((n, v) => n + v, 0) - p.lifts.reduce((n, _l, i) => n + LIFTS[i], 0);
/** At most two samples may be left for later. */
export const open = (p: Progress, i: number): boolean => { let n = 0; for (let k = 0; k < i; k++) if (!p.done[k]) n++; return !!p.done[i] || n < 3; };
export const next = (p: Progress, after = -1): number => { for (let k = 1; k <= SAMPLES.length; k++) { const i = (after + k + SAMPLES.length) % SAMPLES.length; if (!p.done[i] && open(p, i)) return i; } return -1; };
