// What is kept: how far one has climbed, copper coins, what stands on the shelf, seals, the names on the board.

import type { Ctx } from '../../../engine/api/core';

export interface Saved { v: 1; at: number; money: number; goods: string[]; bare: boolean; silver: boolean[]; empty: boolean[]; lag: number; whole5: string; part6: number; whole6: string; weeks: number[]; used: Record<string, number>; told: string[] }
let state: Saved | null = null;
/** `at` evenings rung to the end; `bare` go up without the things; `used` how often each card was rung. */
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, at: 0, money: 0, goods: [], bare: false, silver: Array(18).fill(false) as boolean[], empty: Array(18).fill(false) as boolean[], lag: 0, whole5: '', part6: 0, whole6: '', weeks: [], used: {}, told: [], ...ctx.save.get<Partial<Saved>>('tower', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('tower', state); }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
export const has = (g: Saved, id: string): boolean => g.goods.includes(id);
