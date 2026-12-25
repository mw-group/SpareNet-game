// One Notch Round, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { NIGHTS, SEATS, type Tower } from './night';
export type Seats = (Tower | null)[];
export interface Progress { done: number; wood: number; level: number; seats: Seats; best: Record<string, number>; lost: Record<string, number>; guest: Record<string, number>; nights: number; turns: number; caught: number; told: string[]; ended: boolean }
export const FIRST: Seats = ['bow', null, null, null, 'whistle', null, 'hammer', null];
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { done: p.done ?? 0, wood: p.wood ?? 0, level: p.level ?? 0, seats: p.seats && p.seats.length === SEATS ? p.seats : [...FIRST], best: p.best ?? {}, lost: p.lost ?? {}, guest: p.guest ?? {}, nights: p.nights ?? 0, turns: p.turns ?? 0, caught: p.caught ?? 0, told: p.told ?? [], ended: p.ended ?? false }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const finished = (p: Progress): boolean => p.done >= NIGHTS.length;
export const LEVELS = 19, SEAT = 60, SWAP = 10;
export const forceCost = (level: number): number => 26 + 6 * level;
export const earn = (k: number, cakes: number): number => cakes > 0 ? 50 + 5 * k + 2 * cakes : Math.round((50 + 5 * k) * 0.3);
/** What the changes since the morning cost: a new tower 60, another in the place of an old one 10. Swapping seats is free. */
export function price(before: Seats, now: Seats): number { const left = before.filter((t): t is Tower => !!t); let fresh = 0; for (const t of now) if (t) { const i = left.indexOf(t); if (i >= 0) left.splice(i, 1); else fresh++; } const more = Math.max(0, now.filter(Boolean).length - before.filter(Boolean).length); return more * SEAT + (fresh - more) * SWAP; }
/** The seed of a night: the same thieves come again in the same order. */
export const seedOf = (k: number): number => 7001 + k * 131;
/** Seats that others have set: night, strength, the cakes to keep. */
export const GUESTS: { night: number; level: number; seats: Seats; keep: number; who: number; open: number }[] = [
  { night: 6, level: 1, seats: ['hammer', 'whistle', 'bow', 'fan', 'magnet', 'hammer', 'bow', 'magnet'], keep: 4, who: 0, open: 7 },
  { night: 8, level: 7, seats: ['magnet', 'can', 'bow', 'magnet', 'whistle', 'can', 'whistle', 'fan'], keep: 6, who: 1, open: 9 },
  { night: 8, level: 6, seats: ['bow', 'can', 'hammer', 'fan', 'whistle', 'magnet', 'fan', 'can'], keep: 4, who: 2, open: 10 },
  { night: 11, level: 9, seats: ['magnet', 'bow', 'bow', 'hammer', 'whistle', 'fan', 'can', 'magnet'], keep: 5, who: 3, open: 12 },
  { night: 14, level: 13, seats: ['hammer', 'whistle', 'hammer', 'can', 'whistle', 'magnet', 'can', 'bow'], keep: 4, who: 4, open: 15 },
  { night: 19, level: 19, seats: ['can', 'bow', 'magnet', 'magnet', 'whistle', 'hammer', 'hammer', 'whistle'], keep: 5, who: 4, open: 18 },
];
