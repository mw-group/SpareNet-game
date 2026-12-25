// Count to the Second Wave, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { FROM, NIGHTS, PRICES, type Tools } from './waves';
/** What lies on the desk in the middle of a day. */
export interface Desk { k: number; t: number; lines: number[][]; pin: number[] | null; depth: number; order: number[]; off: number[] }
/** k: nights done; t: which of the three quakes; best: warned towns per night. */
export interface Progress { k: number; t: number; tries: number; coins: number; tools: Tools; best: number[]; near: number; drum: boolean | null; storms: number[]; told: string[]; ended: boolean; safe: number; desk: Desk | null }
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { k: p.k ?? 0, t: p.t ?? 0, tries: p.tries ?? 0, coins: p.coins ?? 0, tools: { pen: 0, compass: 0, phone: 0, ear: 0, ...p.tools }, best: Array.from({ length: NIGHTS }, (_, i) => p.best?.[i] ?? 0), near: p.near ?? -1, drum: p.drum ?? null, storms: p.storms ?? [], told: p.told ?? [], ended: p.ended ?? false, safe: p.safe ?? 0, desk: p.desk ?? null }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const KINDS: (keyof Tools)[] = ['pen', 'phone', 'ear', 'compass'];
export const price = (p: Progress, w: keyof Tools): number => p.tools[w] > 1 ? 0 : PRICES[w][p.tools[w]];
export const onSale = (p: Progress, w: keyof Tools): boolean => p.k >= FROM[w];
