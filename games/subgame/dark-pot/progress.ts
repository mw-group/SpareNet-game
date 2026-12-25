// Pot in the Dark, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { FOODS, NOGEAR, OPENS, PRICES, TABLES, type Gear, type Kind } from './pot';
export interface Home { guests: Kind[]; odd: boolean; reverse: boolean; halves: boolean }
/** foods: for every thing 1 put in, 2 somebody caught it from me, 4 I caught it from somebody. */
export interface Progress { done: number; tickets: number; gear: Gear; foods: number[]; won: Partial<Record<Kind, number>>; best: Record<string, number>; pots: number; lost: Record<string, number>; cloths: number[]; cloth: number; ended: boolean; home: Home; party: { people: number; pots: number; odd: boolean } }
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { done: p.done ?? 0, tickets: p.tickets ?? 0, gear: { ...NOGEAR, ...p.gear }, foods: p.foods ?? FOODS.map(() => 0), won: p.won ?? {}, best: p.best ?? {}, pots: p.pots ?? 0, lost: p.lost ?? {}, cloths: p.cloths ?? [0], cloth: p.cloth ?? 0, ended: p.ended ?? false, home: { guests: ['owl', 'rabbit'], odd: true, reverse: false, halves: false, ...p.home }, party: { people: 3, pots: 3, odd: true, ...p.party } }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const finished = (p: Progress): boolean => p.done >= TABLES.length;
export const ITEM = ['ladle', 'memory', 'cup', 'mat'] as const;
export const cost = (p: Progress, k: keyof Gear): number => PRICES[k][p.gear[k]] ?? 0;
export const CLOTH = 90;
export const canBuy = (p: Progress): boolean => ITEM.some((k) => p.done >= OPENS[k] && cost(p, k) > 0 && cost(p, k) <= p.tickets);
/** Pots eaten well with somebody until each of the three things he tells; after the second he comes to your home. */
export const TELL = [1, 3, 6];
