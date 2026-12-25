// Excuse Me, My Floor, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { HOUSES, KITS, type Kit } from './lift';
export interface Progress { done: number; coins: number; kit: Kit; notes: number[]; best: Record<string, number>; told: string[]; tower: number; ended: boolean; days: number; party: { people: number; fill: boolean; mode: number; house: number } }
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { done: p.done ?? 0, coins: p.coins ?? 0, kit: { sole: 0, bag: 0, voice: 0, watch: 0, ...p.kit }, notes: p.notes ?? Array.from({ length: 12 }, () => 0), best: p.best ?? {}, told: p.told ?? [], tower: p.tower ?? 0, ended: p.ended ?? false, days: p.days ?? 0, party: p.party ?? { people: 2, fill: true, mode: 0, house: 5 } }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const finished = (p: Progress): boolean => p.done >= HOUSES.length;
export const PART = ['sole', 'bag', 'voice', 'watch'] as const;
export const cost = (p: Progress, k: keyof Kit): number => KITS[k][p.kit[k]] ?? 0;
export const canBuy = (p: Progress): boolean => PART.some((k) => cost(p, k) > 0 && cost(p, k) <= p.coins);
