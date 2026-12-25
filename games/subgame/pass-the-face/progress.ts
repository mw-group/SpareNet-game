// Pass the Face On, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { CASES, fresh, type Face, type Habit } from './rules';
/** An old testimony beside the face it was about. */
export interface Old { said: Face; real: Face; dark: boolean[] }
export interface Friend { habit: Habit; times: number }
export interface Progress {
  done: number; coins: number; /** Frame, notebook pages, tea. */ up: number[]; me: Face | null; look: Face | null;
  old: Record<string, Old[]>; /** The player's own pencil: 0 nothing, 1 up, 2 down, 3 not looked. */ marks: Record<string, number[]>;
  fails: number; tries: number; station: number; ended: boolean; mixed: number; friends: Record<string, Friend>; row: number[]; people: Face[]; told: string[];
}
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { done: p.done ?? 0, coins: p.coins ?? 0, up: p.up ?? [0, 0, 0], me: p.me ?? null, look: p.look ?? null, old: p.old ?? {}, marks: p.marks ?? {}, fails: p.fails ?? 0, tries: p.tries ?? 0, station: p.station ?? 0, ended: p.ended ?? false, mixed: p.mixed ?? 0, friends: p.friends ?? {}, row: p.row ?? [], people: p.people ?? [], told: p.told ?? [] }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const PRICE = [[14, 48, 70], [22, 60, 80], [34, 114]], STATION = 200;
export const price = (p: Progress, t: number): number => PRICE[t][p.up[t]] ?? 0;
export const canBuy = (p: Progress): boolean => p.up.every((n, t) => n >= PRICE[t].length) ? p.station < 4 && p.coins >= STATION : p.up.some((_, t) => price(p, t) > 0 && p.coins >= price(p, t));
export const pay = (n: number): number => 16 + 4 * n;
export const finished = (p: Progress): boolean => p.done >= CASES.length;
export const keeps = (p: Progress): number => 1 + p.up[1];
/** Little things that may be used: the six ordinary ones and the presents of the first twelve owners. */
export const things = (p: Progress): number => 6 + Math.min(12, p.done);
export function remember(p: Progress, id: string, o: Old): void { const l = p.old[id] ?? []; l.unshift(o); p.old[id] = l.slice(0, 4); }
export const friend = (p: Progress, id: number): Friend => (p.friends[id] ??= { habit: fresh(), times: 0 });
