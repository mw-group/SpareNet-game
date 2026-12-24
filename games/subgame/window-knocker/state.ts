// What is kept between two visits: streets done, few knocks, coins, what hangs on the pole, today's early round, one's own street.

import type { Ctx } from '../../../engine/api/core';
import { COSTS, dice, early, LEVELS, PRETTY, type Kind, type Level, type Street } from './rules';

export interface Early { day: number; at: number; taps: number }
export interface Own { r: number; c: number; k: number[]; t: Kind[] }
/** `best`: fewest knocks of each street, 0 when it was never awake. `tip`: colours of 49 cells, -1 is empty. */
export interface Saved { v: 1; at: number; best: number[]; lost: number[]; coins: number; paid: number; things: string[]; ribbon: number; hat: number; own: boolean; tip: number[]; ownTip: boolean; told: string[]; early: Early; rounds: number; mine: Own | null; ended: boolean }
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, at: 0, best: Array(20).fill(0) as number[], lost: Array(20).fill(0) as number[], coins: 0, paid: 0, things: [], ribbon: -1, hat: -1, own: false, tip: Array(49).fill(-1) as number[], ownTip: false, told: [], early: { day: 0, at: 0, taps: 0 }, rounds: 0, mine: null, ended: false, ...ctx.save.get<Partial<Saved>>('pole', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('pole', state); }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
export const whistles = (g: Saved): number => LEVELS.filter((l, i) => g.best[i] && g.best[i] <= l.gold).length;
/** The pole head for the next street is put on as soon as it is reached; the neighbours add what the purse lacks. Coins given, or -1. */
export function newTip(ctx: Ctx, g: Saved): number { const q = Math.min(4, g.at >> 2); if (q <= g.paid) return -1; g.paid = q; const c = Math.min(g.coins, COSTS[q]); g.coins -= c; save(ctx); return c; }
export const tipOf = (g: Saved, level: number): string => (g.ownTip ? 'own' : 'tip' + level);
export const today = (): number => { const d = new Date(); return Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000); };
export function round(ctx: Ctx, g: Saved): Early { const d = today(); if (g.early.day !== d) { g.early = { day: d, at: 0, taps: 0 }; save(ctx); } return g.early; }
const seen: Record<string, Level> = {};
export const earlyLevel = (e: Early): Level => (seen[e.day + '/' + e.at] ??= early(e.day, Math.min(4, e.at)));
export function buy(ctx: Ctx, g: Saved, what: string, cost = PRETTY): boolean { if (g.things.includes(what) || g.coins < cost) return false; g.coins -= cost; g.things.push(what); save(ctx); return true; }
/** Who lives behind each window: never the same neighbour twice in a row. */
export function folk(s: Street, seed: number): number[] { const d = Math.floor(dice(seed + 5)() * 8); return s.t.map((t, i) => (t === 'D' ? 8 : t === 'L' ? 9 : t === 'B' ? 10 : (d + (i % s.c) * 3 + Math.floor(i / s.c) * 5) % 8)); }
