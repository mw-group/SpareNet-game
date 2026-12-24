// What is kept between two visits: how full each show was, tickets, repairs, curtains.

import type { Ctx } from '../../../engine/api/core';
import { BONUS, CURTAIN_COST, EXTRA, GATES, REPAIRS, SHOWS, type Repair, type Wish } from './rules';

/** Where everybody sat: guest number, row, seat. */
export type Sheet = [number, number, number][];
export interface Saved { v: 1; best: Record<number, number>; tickets: number; repairs: Repair[]; curtains: number[]; curtain: number; sheets: Record<number, Sheet>; told: string[]; extra: Record<number, number>; wish: Wish | null; ownBest: number; nights: number }
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, best: {}, tickets: 0, repairs: [], curtains: [0], curtain: 0, sheets: {}, told: [], extra: {}, wish: null, ownBest: 0, nights: 0, ...ctx.save.get<Partial<Saved>>('house', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('house', state); }
export const starsOf = (g: Saved, id: number): number => { const n = g.best[id] ?? 0, s = SHOWS[id - 1]; return n >= s.full ? 2 : n >= s.need ? 1 : 0; };
export const stars = (g: Saved): number => SHOWS.reduce((a, s) => a + starsOf(g, s.id), 0);
export const gate = (id: number): number => { const p = Math.floor((id - 1) / 2); return p ? GATES[p - 1] : 0; };
export const open = (g: Saved, id: number): boolean => stars(g) >= gate(id) || starsOf(g, id) > 0;
export const extraOpen = (g: Saved): boolean => stars(g) >= EXTRA;
export const current = (g: Saved): number => SHOWS.find((s) => !starsOf(g, s.id) && open(g, s.id))?.id ?? SHOWS.find((s) => starsOf(g, s.id) < 2 && open(g, s.id))?.id ?? 24;
export const has = (g: Saved, x: Repair): boolean => g.repairs.includes(x);
export function finish(ctx: Ctx, g: Saved, id: number, n: number): number { const was = starsOf(g, id), s = SHOWS[id - 1]; if (n >= s.need && n > (g.best[id] ?? 0)) g.best[id] = n; const now = starsOf(g, id), got = (now && !was ? s.need : 0) + (now === 2 && was < 2 ? BONUS : 0); g.tickets += got; save(ctx); return got; }
export function repair(ctx: Ctx, g: Saved, id: Repair): boolean { const c = REPAIRS.find((r) => r.id === id)!.cost; if (has(g, id) || g.tickets < c) return false; g.tickets -= c; g.repairs.push(id); save(ctx); return true; }
export function hang(ctx: Ctx, g: Saved, n: number): boolean { if (!g.curtains.includes(n)) { if (g.tickets < CURTAIN_COST) return false; g.tickets -= CURTAIN_COST; g.curtains.push(n); } g.curtain = n; save(ctx); return true; }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
