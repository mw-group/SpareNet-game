// What is remembered: bottle caps, what lies in the basket, stars and bells, pages of the notes, and a picnic left half way.
import type { Ctx } from '../../../engine/api/core';
import { BARE, type Kit, type State } from './colony';
import { PRICE, type Tool } from './meadow';

export interface Run { n: number; word: string; s: State; wave: number }
export interface Memory { caps: number; kit: Kit; done: number; stars: number[]; bells: number[]; tricks: number[]; leaf: number[]; best: number; bestWord: string; word: string; told: string[]; run: Run | null; opened: number }
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...{ caps: 0, kit: { ...BARE }, done: 0, stars: Array(15).fill(0) as number[], bells: [], tricks: [], leaf: Array(15).fill(-1) as number[], best: 0, bestWord: '', word: '', told: [], run: null, opened: 0 }, ...ctx.save.get<Partial<Memory>>('basket', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('basket', memory(ctx)); }
/** Puts a running picnic away; smells are rounded, nobody can smell the difference. */
export function park(ctx: Ctx, run: Run | null): void { const r = (l: number[]): number[] => l.map((v) => Math.round(v * 100) / 100); memory(ctx).run = run && { ...run, s: { ...run.s, smell: r(run.s.smell), mine: r(run.s.mine), damp: r(run.s.damp), heat: r(run.s.heat), heatMine: r(run.s.heatMine) } }; keep(ctx); }
export function buy(ctx: Ctx, what: Tool): boolean { const m = memory(ctx), cost = (PRICE[what] as readonly number[])[m.kit[what]]; if (cost === undefined || cost > m.caps) return false; m.caps -= cost; m.kit[what]++; keep(ctx); return true; }
export function once(ctx: Ctx, what: string): boolean { const m = memory(ctx); if (m.told.includes(what)) return false; m.told.push(what); keep(ctx); return true; }
export function learn(ctx: Ctx, i: number): boolean { const m = memory(ctx); if (m.tricks.includes(i)) return false; m.tricks.push(i); keep(ctx); return true; }
export const clock = (s: number): string => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
