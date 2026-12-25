// What is remembered: coins, gear, how far the town has come, seals, doors by the sea, and a place left on any evening.
import type { Ctx } from '../../../engine/api/core';
import { BARE, type Gear, type Rule, type State } from './town';
import { PRICE, type Ware } from './road';

/** A place that is being played: `n` 0 to 9 on the way there, from 0 on the road back. */
export interface Run { n: number; back: boolean; state: State; gear: Gear }
export interface Back { seed: number; n: number; rules: Rule[] }
export interface Memory { coins: number; gear: Gear; done: number; seals: number[]; doors: number[]; tries: number; best: number; back: Back | null; run: Run | null; told: string[] }
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...{ coins: 0, gear: { ...BARE }, done: 0, seals: Array(10).fill(0) as number[], doors: [], tries: 0, best: 0, back: null, run: null, told: [] }, ...ctx.save.get<Partial<Memory>>('road', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('road', memory(ctx)); }
export function park(ctx: Ctx, run: Run | null): void { memory(ctx).run = run; keep(ctx); }
export function buy(ctx: Ctx, what: Ware): boolean { const m = memory(ctx), cost = PRICE[what][m.gear[what]]; if (cost === undefined || cost > m.coins) return false; m.coins -= cost; m.gear[what]++; keep(ctx); return true; }
export function once(ctx: Ctx, what: string): boolean { const m = memory(ctx); if (m.told.includes(what)) return false; m.told.push(what); keep(ctx); return true; }
export function open(ctx: Ctx, door: number): boolean { const m = memory(ctx); if (m.doors.includes(door)) return false; m.doors.push(door); keep(ctx); return true; }
