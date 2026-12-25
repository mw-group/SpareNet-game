// One of Us Has the Wrong Map, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { OPENS, PRICES, ROUTES, type Bag } from './map';
export interface Progress { done: number; coins: number; bag: Bag; me: number; met: number[]; eaten: number[]; best: Record<string, number>; told: string[]; days: number; ended: boolean; village: number[]; moved: number[]; table: { people: number; wrong: number; errors: number; mine: boolean } }
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { done: p.done ?? 0, coins: p.coins ?? 0, bag: { notes: 0, tea: 0, bell: 0, lamp: 0, ...p.bag }, me: p.me ?? 4, met: p.met ?? [0, 0, 0, 0, 0, 0], eaten: p.eaten ?? [], best: p.best ?? {}, told: p.told ?? [], days: p.days ?? 0, ended: p.ended ?? false, village: p.village ?? [], moved: p.moved ?? [], table: p.table ?? { people: 3, wrong: 1, errors: 5, mine: false } }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const finished = (p: Progress): boolean => p.done >= ROUTES.length;
export const ITEM = ['notes', 'tea', 'bell', 'lamp'] as const;
export const cost = (p: Progress, k: keyof Bag): number => PRICES[k][p.bag[k]] ?? 0;
export const canBuy = (p: Progress): boolean => ITEM.some((k) => p.done >= OPENS[k] && cost(p, k) > 0 && cost(p, k) <= p.coins);
/** Days walked with a friend until each of the three stories. */
export const STORY = [2, 5, 9];
/** Who sits where: the player first, then the others from the left. */
export const seats = (me: number, n: number, turn = 0): number[] => { const rest = [0, 1, 2, 3, 4, 5].filter((i) => i !== me), out = [me]; for (let i = 0; i < n - 1; i++) out.push(rest[(i + turn) % rest.length]); return out; };
