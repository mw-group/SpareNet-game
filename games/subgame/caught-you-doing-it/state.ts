// What is kept between two visits: tricks learned and how far the others got, markets, applause spent, tricks with names of their own.

import type { Ctx } from '../../../engine/api/core';
import type { Way } from './rig';
import { ANIMALS, CLAPS, COMES, FAIR, FAIRS, LAST, MARKETS, SHOP } from './rules';

export interface Named { animal: number; prop: number; way: Way; words: [number, number, number] }
export interface Saved { v: 1; knows: boolean[]; habit: number[]; fairs: boolean[]; fairAt: number[]; spent: number; owns: string[]; told: string[]; album: Named[]; ended: boolean; last: number }
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, knows: Array(24).fill(false) as boolean[], habit: Array(24).fill(8) as number[], fairs: Array(10).fill(false) as boolean[], fairAt: Array(10).fill(8) as number[], spent: 0, owns: [], told: [], album: [], ended: false, last: 0, ...ctx.save.get<Partial<Saved>>('yard', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('yard', state); }
/** True the first time only. */
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
export const claps = (g: Saved): number => g.knows.reduce((n, k, i) => n + (k ? CLAPS[i % 3] : 0), 0) + g.fairs.filter((f) => f).length * FAIR;
export const coins = (g: Saved): number => claps(g) - g.spent;
export const learned = (g: Saved, animal: number): number => [0, 1, 2].filter((k) => g.knows[animal * 3 + k]).length;
export const here = (g: Saved): number[] => COMES.filter((c) => claps(g) >= c.need).map((c) => c.animal);
export const nextComes = (g: Saved): number => COMES.filter((c) => claps(g) < c.need)[0]?.need ?? LAST;
/** Markets one may go to now: the animal lives here, knows most of its tricks, and there is enough applause. */
export const markets = (g: Saved): number[] => MARKETS.map((_, i) => i).filter((i) => !g.fairs[i] && claps(g) >= FAIRS[i] && here(g).includes(MARKETS[i].animal) && learned(g, MARKETS[i].animal) >= 2);
export function buy(ctx: Ctx, g: Saved, i: number): boolean { const s = SHOP[i]; if (g.owns.includes(s.id) || coins(g) < s.cost) return false; g.spent += s.cost; g.owns.push(s.id); save(ctx); return true; }
export const everyone = ANIMALS.length;
