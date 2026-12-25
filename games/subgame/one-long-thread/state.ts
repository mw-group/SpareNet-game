// What is kept: how far the quilt is sewn, thread ends, needle work, the 72 patterns, silver thimbles, quilts of one's own.

import type { Ctx } from '../../../engine/api/core';
import type { Tool } from './stages';

/** `pats` bits of a stage: 1 done, 2 five in one loop (or a big one in time), 4 never cut. `sewn` stitches and `loops` tell how dense the last border is drawn. */
export interface Saved { v: 1; at: number; last: number; ends: number; tools: Tool[]; pats: number[]; silver: boolean[]; told: string[]; auto: boolean; sewn: number; loops: number; quilt: number[]; best: Record<string, number>; ended: boolean }
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, at: 0, last: 0, ends: 0, tools: [], pats: Array(24).fill(0) as number[], silver: Array(24).fill(false) as boolean[], told: [], auto: false, sewn: 0, loops: 0, quilt: Array(24).fill(-1) as number[], best: {}, ended: false, ...ctx.save.get<Partial<Saved>>('quilt', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('quilt', state); }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }

/** Which creature the pattern `q` (0..2) of a stage shows; the big ones lend three others. */
const SHOWS = [[0, 0, 0], [0, 1, 1], [2, 1, 2], [3, 1, 3], [3, 2, 0], [0, 2, 4], [6, 0, 6], [5, 6, 0], [4, 1, 4], [11, 4, 11], [5, 11, 6], [11, 5, 6], [7, 3, 7], [8, 7, 8], [9, 7, 0], [9, 8, 4], [8, 5, 3], [9, 8, 7], [10, 2, 10], [9, 11, 4], [10, 6, 5], [11, 7, 3], [10, 8, 2], [10, 9, 0]];
export const shows = (i: number, q: number): number => SHOWS[i][q];
/** How many patches of each creature are at hand for one's own quilt. */
export const stock = (g: Saved): number[] => { const n = Array(12).fill(0) as number[]; g.pats.forEach((p, i) => { for (let q = 0; q < 3; q++) if (p & (1 << q)) n[SHOWS[i][q]]++; }); return n; };
export const patterns = (g: Saved): number => g.pats.reduce((a, p) => a + (p & 1) + ((p >> 1) & 1) + ((p >> 2) & 1), 0);
