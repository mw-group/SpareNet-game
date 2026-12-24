// You Cut, I Choose, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { GUESTS, type Note } from './guests';
export interface Progress {
  /** Guests who were served well enough, from the first on. */
  done: number; candy: number; tools: number[]; /** Taken along, two at most. */ pack: number[]; book: number; shapes: number[];
  /** Notes about every guest, one list for each person who comes along. */
  notes: Record<string, Note[][]>; visits: Record<string, number>; best: Record<string, number>; both: number[]; ended: boolean; told: string[];
}
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { done: p.done ?? 0, candy: p.candy ?? 0, tools: p.tools ?? [], pack: p.pack ?? [], book: p.book ?? 0, shapes: p.shapes ?? [0], notes: p.notes ?? {}, visits: p.visits ?? {}, best: p.best ?? {}, both: p.both ?? [], ended: p.ended ?? false, told: p.told ?? [] }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const PRICE = [14, 22, 28, 34, 40], BOOKS = [46, 54, 62], MOULD = [0, 70, 80, 92];
export const cost = (p: Progress, tool: number): number => tool < 5 ? p.tools.includes(tool) ? 0 : PRICE[tool] : tool === 5 ? BOOKS[p.book] ?? 0 : MOULD[p.shapes.length] ?? 0;
export const canBuy = (p: Progress): boolean => [0, 1, 2, 3, 4, 5, 6].some((t) => cost(p, t) > 0 && p.candy >= cost(p, t));
export const pay = (n: number): number => 20 + 4 * n;
export const finished = (p: Progress): boolean => p.done >= GUESTS.length;
