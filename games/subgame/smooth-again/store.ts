// What is remembered: tickets, what the machine got, evenings that went well, little skates, glad guests, records.
import type { Ctx } from '../../../engine/api/core';
import { PRICE, type Tool } from './evenings';
import { PLAIN, type Gear, type Kind } from './rink';

export type Fan = Kind | 'song';
export const FANS: Fan[] = ['guest', 'kid', 'chain', 'spin', 'puck', 'pair', 'song'];
export interface Memory { coins: number; gear: Gear; done: number; skates: number[]; fails: number[]; glad: Record<string, number>; night: number; nightCrowd: number; shapes: number[]; told: string[]; opened: number }
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...{ coins: 0, gear: { ...PLAIN }, done: 0, skates: Array(12).fill(0) as number[], fails: Array(12).fill(0) as number[], glad: {}, night: 0, nightCrowd: 0, shapes: Array(12).fill(-1) as number[], told: [], opened: 0 }, ...ctx.save.get<Partial<Memory>>('hall', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('hall', memory(ctx)); }
export function buy(ctx: Ctx, what: Tool): boolean { const m = memory(ctx), cost = (PRICE[what] as readonly number[])[m.gear[what]]; if (cost === undefined || cost > m.coins) return false; m.coins -= cost; m.gear[what]++; keep(ctx); return true; }
/** How many of the three notes of a kind hang on the board. */
export const pinned = (m: Memory, f: Fan): number => Math.min(3, Math.floor((m.glad[f] ?? 0) / 5));
export function once(ctx: Ctx, what: string): boolean { const m = memory(ctx); if (m.told.includes(what)) return false; m.told.push(what); keep(ctx); return true; }
export const clock = (s: number): string => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
