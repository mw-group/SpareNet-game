// What is remembered: wages, gear, how far the nights have come, their lamps, how often each village was saved, and a night
// that was left in the middle.
import type { Ctx } from '../../../engine/api/core';
import { BARE, type Gear, type State } from './river';
import { level, OTHER, PRICE, type Ware } from './nights';

export interface Run { mode: 'story' | 'other'; n: number; seed: number; state: State; gear: Gear }
export interface Other { seed: number; k: number; coins: number; gear: Gear; saved: number }
export interface Memory { coins: number; gear: Gear; done: number; lamps: number[]; tries: number[]; helps: number[]; other: Other | null; bestOther: number; bestLocked: number; run: Run | null }
let now: Memory | null = null;
const row = (n: number): number[] => Array(n).fill(0) as number[];
export function memory(ctx: Ctx): Memory { return (now ??= { ...{ coins: 0, gear: { ...BARE }, done: 0, lamps: row(12), tries: row(12), helps: row(13), other: null, bestOther: 0, bestLocked: 0, run: null }, ...ctx.save.get<Partial<Memory>>('watch', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('watch', memory(ctx)); }
export function park(ctx: Ctx, run: Run | null): void { memory(ctx).run = run; keep(ctx); }
export function fresh(ctx: Ctx): Other { const m = memory(ctx); m.other = { seed: 1 + Math.floor(Math.random() * 1e6), k: 0, coins: OTHER.start, gear: { ...BARE }, saved: 0 }; keep(ctx); return m.other; }
export function buy(ctx: Ctx, what: Ware, purse: { coins: number; gear: Gear }): boolean { const cost = PRICE[what][level(purse.gear, what)]; if (cost === undefined || cost > purse.coins) return false; purse.coins -= cost; purse.gear[what]++; keep(ctx); return true; }
