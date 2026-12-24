// What is kept between two visits: stars, fish, tools, and who lives in the pond.

import type { Ctx } from '../../../engine/api/core';
import { BROODS, FISH, GATES, POND, TOOLS, type Brood, type Duck, type Kind } from './rules';

export interface Saved { v: 1; days: Record<number, number>; pond: Record<number, Duck[]>; fish: number; tools: string[]; rains: Record<number, number>; told: string[]; daily: number; dailyBest: number; streak: number; own: { mom: Duck; ducks: Duck[]; kind: Kind[]; want: Duck[] } | null }
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, days: {}, pond: {}, fish: 0, tools: [], rains: {}, told: [], daily: 0, dailyBest: 0, streak: 0, own: null, ...ctx.save.get<Partial<Saved>>('pond', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('pond', state); }
/** One star for sending them off, one more for the fewest days. */
export const starsOf = (g: Saved, id: number): number => (g.days[id] === undefined ? 0 : g.days[id] <= BROODS[id - 1].days ? 2 : 1);
export const stars = (g: Saved): number => BROODS.reduce((a, b) => a + starsOf(g, b.id), 0);
export const gate = (id: number): number => { const pair = Math.floor((id - 1) / 2); return pair ? GATES[pair - 1] : 0; };
export const open = (g: Saved, id: number): boolean => g.days[id] !== undefined || stars(g) >= gate(id);
export const wholeLine = (g: Saved): boolean => stars(g) >= GATES[11];
export const current = (g: Saved): number => BROODS.find((b) => g.days[b.id] === undefined && open(g, b.id))?.id ?? BROODS.find((b) => starsOf(g, b.id) < 2)?.id ?? 24;
export const has = (g: Saved, tool: string): boolean => g.tools.includes(tool);
export function finish(ctx: Ctx, g: Saved, b: Brood, days: number, left: Duck[]): number { const was = starsOf(g, b.id); g.days[b.id] = Math.min(g.days[b.id] ?? 99, days); g.pond[b.id] = left; const got = (starsOf(g, b.id) - was) * FISH; g.fish += got; save(ctx); return got; }
export function buy(ctx: Ctx, g: Saved, id: string): boolean { const cost = [...TOOLS, ...POND].find((t) => t[0] === id)![1]; if (g.fish < cost || has(g, id)) return false; g.fish -= cost; g.tools.push(id); save(ctx); return true; }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
/** The number of the day, the same for everybody on earth. */
export const dayNumber = (): number => Math.floor(Date.now() / 86400000);
