// What is remembered: grain, bowls, pages, the places that are mended, thrift seals, years in a row, and a season left half way.
import type { Ctx } from '../../../engine/api/core';
import { BOWLS, mineAt, PAGES } from './lands';
import type { Past, State } from './rules';

export interface Run { part: number; year?: number; s: State; past: Past[] }
export interface Memory { grain: number; bowls: number; pages: number; done: number[]; seals: number[]; streak: number; best: number; yearSeed: number; told: string[]; run: Run | null }
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...{ grain: 0, bowls: 0, pages: 0, done: [], seals: [], streak: 0, best: 0, yearSeed: 1 + Math.floor(Math.random() * 1e6), told: [], run: null }, ...ctx.save.get<Partial<Memory>>('valley', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('valley', memory(ctx)); }
export const reached = (m: Memory): number => { let n = 0; while (n < 12 && m.done.includes(n)) n++; return n; };
export const myRice = (m: Memory): number => mineAt(m.bowls);
export function buy(ctx: Ctx, what: 'bowls' | 'pages'): boolean { const m = memory(ctx), cost = (what === 'bowls' ? BOWLS : PAGES)[m[what]]; if (cost === undefined || cost > m.grain) return false; m.grain -= cost; m[what]++; keep(ctx); return true; }
/** Something said only once in a lifetime. */
export function once(ctx: Ctx, what: string): boolean { const m = memory(ctx); if (m.told.includes(what)) return false; m.told.push(what); keep(ctx); return true; }
