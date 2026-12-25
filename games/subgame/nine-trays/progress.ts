// Nine Trays High, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { PRICES, ROUTES, type Kit, type Tray } from './ride';
export interface Progress { done: number; coins: number; kit: Kit; cloths: number[]; cloth: number; best: Record<string, number>; bestDuo: Record<string, number>; high: Record<string, number>; empty: Record<string, number>; truths: number[]; fails: number; last: Record<string, number>; tray: Tray; ended: boolean; rides: number; told: string[] }
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { done: p.done ?? 0, coins: p.coins ?? 0, kit: p.kit ?? [0, 0, 0, 0], cloths: p.cloths ?? [], cloth: p.cloth ?? -1, best: p.best ?? {}, bestDuo: p.bestDuo ?? {}, high: p.high ?? {}, empty: p.empty ?? {}, truths: p.truths ?? [], fails: p.fails ?? 0, last: p.last ?? {}, tray: p.tray ?? 0, ended: p.ended ?? false, rides: p.rides ?? 0, told: p.told ?? [] }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
/** The next part costs the same whichever it is: what differs is only what one needs most. */
export const price = (p: Progress): number => PRICES[p.kit.reduce((a, b) => a + b, 0)] ?? 0;
export const CLOTH = 6000;
export const finished = (p: Progress): boolean => p.done >= ROUTES.length;
export const canBuy = (p: Progress): boolean => price(p) ? p.coins >= price(p) : p.cloths.length < 4 && p.coins >= CLOTH;
/** Bamboo from the fourth road on, linked trays from the seventh. */
export const trays = (p: Progress): Tray[] => p.done > 5 ? [0, 1, 2] : p.done > 2 ? [0, 1] : [0];
