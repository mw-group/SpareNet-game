// What is kept between two visits: nights done with the fewest steps, the common purse, the cupboard, pyjamas, this week's house.

import type { Ctx } from '../../../engine/api/core';
import { BARE, SHOP, weekly, type Kit, type Night } from './rules';

export const PYJAMA = 15;
/** `best`: how high he came at most in each night, -1 before it was kept. `wears`: pyjamas of the four. */
export interface Saved { v: 1; at: number; best: number[]; lost: number[]; coins: number; kit: Kit; owns: number[]; wears: number[]; people: number; told: string[]; week: number; weekBest: number; weeks: number; ended: boolean }
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, at: 0, best: Array(24).fill(-1) as number[], lost: Array(24).fill(0) as number[], coins: 0, kit: { ...BARE }, owns: [0, 1, 2, 3], wears: [0, 1, 2, 3], people: 1, told: [], week: 0, weekBest: -1, weeks: 0, ended: false, ...ctx.save.get<Partial<Saved>>('house', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('house', state); }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
export function buy(ctx: Ctx, g: Saved, i: number): boolean { const s = SHOP[i], n = g.kit[s.id]; if (n >= 2 || g.coins < s.cost[n]) return false; g.coins -= s.cost[n]; g.kit[s.id]++; save(ctx); return true; }
export function thisWeek(): number { const d = new Date(); return Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000 + 3) / 7); }
let made: { week: number; night: Night } | null = null;
export function weekNight(ctx: Ctx, g: Saved): Night { const w = thisWeek(); if (g.week !== w) { g.week = w; g.weekBest = -1; save(ctx); } if (made?.week !== w) made = { week: w, night: weekly(w) }; return made.night; }
