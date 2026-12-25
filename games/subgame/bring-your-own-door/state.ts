// What is kept: stretches passed with their stamps, quiet neighbours, hinges, fittings, best times, puzzles solved.

import type { Ctx } from '../../../engine/api/core';
import type { Fit } from './house';

/** `st` bits of a stretch: 1 reached them, 2 in time, 4 nobody followed. */
export interface Saved { v: 1; at: number; hinges: number; fits: Fit[]; st: number[]; quiet: boolean[]; told: string[]; runs: number[]; puz: boolean[]; ended: boolean }
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, at: 0, hinges: 0, fits: [], st: Array(28).fill(0) as number[], quiet: Array(28).fill(false) as boolean[], told: [], runs: [0, 0, 0, 0], puz: Array(12).fill(false) as boolean[], ended: false, ...ctx.save.get<Partial<Saved>>('door', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('door', state); }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
/** Who has painted a stroke on the door: 0..27 those one was sent for, 28..55 the quiet ones. */
export const strokes = (g: Saved): number[] => [...g.st.flatMap((b, i) => (b & 1 ? [i] : [])), ...g.quiet.flatMap((q, i) => (q ? [28 + i] : []))];
