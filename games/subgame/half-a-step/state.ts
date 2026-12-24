// What is kept between two visits: won tags, red seals, what is written on the backs, the coin of the game (tags) and the steps.

import type { Ctx } from '../../../engine/api/core';
import { prize, SKILLS } from './rules';

export interface Saved { v: 1; best: Record<number, 1 | 2>; lost: Record<number, number>; coins: number; skills: string[]; told: string[]; rows: number[]; ended: boolean }
/** What a match brought. `line`: the number of the sentence newly written on the back of his tag. */
export interface Won { coins: number; win: boolean; first: boolean; red: boolean; line: number }
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, best: {}, lost: {}, coins: 0, skills: [], told: [], rows: Array.from({ length: 10 }, () => 0), ended: false, ...ctx.save.get<Partial<Saved>>('tags', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('tags', state); }
export const count = (g: Saved): number => Object.keys(g.best).length;
export const reds = (g: Saved): number => Object.values(g.best).filter((v) => v === 2).length;
/** One may pass over somebody and come back later; the teacher waits until all the others are beaten. */
export const open = (g: Saved, id: number): boolean => !!g.best[id] || (id === 30 ? count(g) >= 29 : id <= count(g) + 2);
export const current = (g: Saved): number => { for (let i = 1; i <= 30; i++) if (!g.best[i] && open(g, i)) return i; for (let i = 1; i <= 30; i++) if (g.best[i] !== 2) return i; return 30; };
export function prizeFor(ctx: Ctx, g: Saved, id: number, mine: number, his: number): Won {
  const win = mine > his, first = win && !g.best[id], red = win && his === 0; let coins = 5, line = 0;
  if (win) { coins = (first ? prize(id) : 5) + (his <= 1 ? 5 : 0) + (red ? 5 : 0); g.best[id] = red || g.best[id] === 2 ? 2 : 1; } else { const n = (g.lost[id] ?? 0) + 1; if (n <= 2) line = n; g.lost[id] = n; }
  g.coins += coins; save(ctx); return { coins: coins, win: win, first: first, red: red, line: line };
}
export function learn(ctx: Ctx, g: Saved, id: string): boolean { const cost = SKILLS.find((k) => k[0] === id)![1]; if (g.coins < cost || g.skills.includes(id)) return false; g.coins -= cost; g.skills.push(id); save(ctx); return true; }
/** True once for every word of advice. */
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
export const rowOpen = (g: Saved, i: number, need: number): boolean => i === 0 || (g.rows[i - 1] ?? 0) >= need;
