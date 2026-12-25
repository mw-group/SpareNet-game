// What is kept between two visits: which evening of which winter, how fat everybody is, songs, what stands on the table and on the shelf.

import type { Ctx } from '../../../engine/api/core';
import { BEGIN, budsOf, BUDS, SHOP, type Own } from './rules';

export interface Saved { v: 1; winter: number; n: number; seed: number; fat: number[]; had: number; froze: number[]; fed: boolean; songs: number; spent: number; owns: string[]; edges: number[]; visits: number; cold: number; flowers: boolean[]; nests: boolean[]; told: string[]; own: Own; ended: boolean; thawed: boolean; most: number }
let state: Saved | null = null;
/** winter 0 to 2, or 3 for one's own; n counts evenings from 1; `cold` nights in the kitchen of this winter; `visits` of all. */
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, winter: 0, n: 1, seed: (Date.now() % 1000000) + 1, fat: Array(15).fill(BEGIN) as number[], had: 0, froze: [], fed: false, songs: 0, spent: 0, owns: [], edges: Array(15).fill(0) as number[], visits: 0, cold: 0, flowers: [false, false, false], nests: Array(12).fill(false) as boolean[], told: [], own: { birds: 9, sky: ['clear', 'wind', 'clear', 'snow', 'clear', 'wind', 'snow'], cool: 2, end: 4, owl: 7 }, ended: false, thawed: false, most: 0, ...ctx.save.get<Partial<Saved>>('tree', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('tree', state); }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
export const purse = (g: Saved): number => g.songs - g.spent;
export const buds = (g: Saved): number => budsOf(g.songs);
export function buy(ctx: Ctx, g: Saved, i: number): boolean { const s = SHOP[i]; if (g.owns.includes(s.id) || purse(g) < s.cost) return false; g.spent += s.cost; g.owns.push(s.id); save(ctx); return true; }
export function begin(ctx: Ctx, g: Saved, winter: number): void { g.winter = winter; g.n = 1; g.had = 0; g.froze = []; g.fed = false; g.cold = 0; g.thawed = false; g.fat = Array(15).fill(BEGIN) as number[]; g.most = Math.max(g.most, Math.min(2, winter)); save(ctx); }
/** What the winter after this one asks for: buds and one thing from the shelf. */
export const WANTS = [{ buds: 7, thing: 'seeds' }, { buds: 10, thing: 'stove' }, { buds: 12, thing: '' }];
export const mayNext = (g: Saved, w: number): boolean => buds(g) >= WANTS[w].buds && (!WANTS[w].thing || g.owns.includes(WANTS[w].thing));
export const nextBud = (g: Saved): number => (BUDS[buds(g)] ?? 0) - g.songs;
