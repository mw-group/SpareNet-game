// What is remembered: thanks, gear, the hills with their lamps, who sits by the fire, and a day left in the middle.
import type { Ctx } from '../../../engine/api/core';
import { PRICE, type Ware } from './hills';
import { BARE, type Gear, type Plan, type State } from './slope';

export interface Run { mode: 'story' | 'snow' | 'one'; n: number; seed: number; plan: Plan; state: State; best: number }
export interface Memory { coins: number; gear: Gear; done: number; lamps: number[]; tries: number[]; saved: number[]; snow: { count: number; same: number }; one: { count: number; same: number }; run: Run | null }
let now: Memory | null = null;
const row = (n: number): number[] => Array(n).fill(0) as number[];
export function memory(ctx: Ctx): Memory { return (now ??= { ...{ coins: 0, gear: { ...BARE }, done: 0, lamps: row(15), tries: row(15), saved: row(15), snow: { count: 0, same: 0 }, one: { count: 0, same: 0 }, run: null }, ...ctx.save.get<Partial<Memory>>('slope', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('slope', memory(ctx)); }
export function park(ctx: Ctx, run: Run | null): void { memory(ctx).run = run; keep(ctx); }
export function buy(ctx: Ctx, what: Ware): boolean { const m = memory(ctx), cost = PRICE[what][m.gear[what]]; if (cost === undefined || cost > m.coins) return false; m.coins -= cost; m.gear[what]++; keep(ctx); return true; }
