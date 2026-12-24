// Just Warm Enough, what is kept: every table that was served, and what stands on the shelf.
import type { Ctx } from '../../../engine/api/core';
import { TABLES, tip, WARES } from './tables';

export interface Progress { done: Record<number, { parts: number; way: string }>; wares: string[]; slate: number[]; ended: boolean }
export const load = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { done: {}, wares: [], slate: [-1, -1, -1], ended: false });
export const store = (ctx: Ctx, p: Progress): void => ctx.save.set('progress', p);
export const count = (p: Progress): number => Object.keys(p.done).length;
export const coins = (p: Progress): number => Object.entries(p.done).reduce((n, [i, d]) => n + tip(+i, d.parts), 0) - WARES.filter((w) => p.wares.includes(w[0])).reduce((n, w) => n + w[1], 0);
/** At most two tables may be left for later. */
export const waiting = (p: Progress, i: number): number => { let n = 0; for (let k = 0; k < i; k++) if (!p.done[k]) n++; return n; };
export const open = (p: Progress, i: number): boolean => !!p.done[i] || waiting(p, i) < 3;
export const next = (p: Progress, after = -1): number => { for (let k = 1; k <= TABLES.length; k++) { const i = (after + k) % TABLES.length; if (!p.done[i] && open(p, i)) return i; } return TABLES.length - 1; };
export const visits = (p: Progress, guest: string): number => TABLES.filter((t, i) => p.done[i] && t.guests.includes(guest)).length;
