// What is kept between two visits: the fullest bag of each jar, the sweets, the gifts, jars of one's own.

import type { Ctx } from '../../../engine/api/core';
import { BOTTOM, GATES, GIFTS, JARS, PAPER_COST, type Cell, type Gift } from './rules';

export interface Step extends Cell { got: number }
export interface Saved { v: 1; best: Record<number, number>; low: Record<number, number>; sugar: number; gifts: Gift[]; papers: number[]; paper: number; runs: Record<number, Step[]>; tries: Record<number, number>; told: string[]; own: { code: string; most: number; best: number }[]; draft: string }
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, best: {}, low: {}, sugar: 0, gifts: [], papers: [0], paper: 0, runs: {}, tries: {}, told: [], own: [], draft: '', ...ctx.save.get<Partial<Saved>>('shop', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('shop', state); }
/** One star for a bag that is full enough, one more for gold paper. */
export const starsOf = (g: Saved, id: number): number => { const n = g.best[id] ?? 0, t = JARS[id - 1]; return n >= t.gold ? 2 : n >= t.need ? 1 : 0; };
export const stars = (g: Saved): number => JARS.reduce((a, t) => a + starsOf(g, t.id), 0);
export const chapterOf = (id: number): number => Math.floor((id - 1) / 3);
export const gate = (chapter: number): number => (chapter ? GATES[chapter - 1] : 0);
export const open = (g: Saved, id: number): boolean => stars(g) >= gate(chapterOf(id)) || starsOf(g, id) > 0;
export const bottomOpen = (g: Saved): boolean => stars(g) >= BOTTOM;
export const current = (g: Saved): number => JARS.find((t) => !starsOf(g, t.id) && open(g, t.id))?.id ?? JARS.find((t) => starsOf(g, t.id) < 2 && open(g, t.id))?.id ?? 30;
export const has = (g: Saved, x: Gift): boolean => g.gifts.includes(x);
/** Every sweet of the fullest bag counts once; tells how many are new. */
export function finish(ctx: Ctx, g: Saved, id: number, packed: number, left: number): { sugar: number; record: boolean; low: boolean } {
  const t = JARS[id - 1], was = g.best[id] ?? 0, before = was >= t.need ? was : 0, ok = packed >= t.need, sugar = ok ? Math.max(0, packed - before) : 0; if (ok && packed > was) g.best[id] = packed; g.sugar += sugar;
  const low = left < (g.low[id] ?? 99); if (low) g.low[id] = left; save(ctx); return { sugar: sugar, record: ok && packed > was && was > 0, low: low };
}
export function give(ctx: Ctx, g: Saved, id: Gift): boolean { const cost = GIFTS.find((q) => q.id === id)!.cost; if (g.sugar < cost || has(g, id)) return false; g.sugar -= cost; g.gifts.push(id); save(ctx); return true; }
export function paper(ctx: Ctx, g: Saved, n: number): boolean { if (!g.papers.includes(n)) { if (g.sugar < PAPER_COST) return false; g.sugar -= PAPER_COST; g.papers.push(n); } g.paper = n; save(ctx); return true; }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
