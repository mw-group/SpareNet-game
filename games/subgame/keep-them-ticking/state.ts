// What is kept between two visits: nights, coins of the shop, what stands in it, and how well each clock is known.

import type { Ctx } from '../../../engine/api/core';
import { GOODS, IDS, medal, NIGHTS, share, type Good, type Id, type Night } from './rules';

export interface Saved { v: 1; best: number[]; box: number; have: Good[]; hits: Partial<Record<Id, number>>; delay: number; told: number[]; ended: boolean; long: number; own: Id[]; mouse: boolean; chalk: number; most: number }
let state: Saved | null = null;
export function load(ctx: Ctx): Saved { return (state ??= { v: 1, best: NIGHTS.map(() => 0), box: 0, have: [], hits: {}, delay: 0, told: [], ended: false, long: 0, own: [], mouse: false, chalk: 0, most: 0, ...ctx.save.get<Partial<Saved>>('shop', {}) }); }
export function save(ctx: Ctx): void { if (state) ctx.save.set('shop', state); }
export const has = (s: Saved, g: Good): boolean => s.have.includes(g);
export const won = (s: Saved, i: number): boolean => s.best[i] >= NIGHTS[i].goal;
export const open = (s: Saved, i: number): boolean => i === 0 || won(s, i - 1) || won(s, i);
export const medalOf = (s: Saved, i: number): number => medal(s.best[i], NIGHTS[i].goal);
/** The night to play next. */
export const current = (s: Saved): number => { const i = s.best.findIndex((_, n) => !won(s, n)); return i < 0 ? 29 : i; };
/** Every clock that has come in by now. */
export const met = (s: Saved): Id[] => IDS.filter((id) => (s.hits[id] ?? 0) > 0 || NIGHTS.some((n, i) => open(s, i) && n.come.includes(id)));
export function buy(ctx: Ctx, s: Saved, g: Good): boolean {
  const i = GOODS.findIndex((v) => v.id === g);
  if (has(s, g) || s.box < GOODS[i].cost) return false;
  s.box -= GOODS[i].cost; s.have.push(g); save(ctx); return true;
}
/** After a night: what the shop gets. `i` is -1 for the long night and a night of one's own, which bring half. */
export function settle(ctx: Ctx, s: Saved, n: Night, i: number): { add: number; ok: boolean; first: boolean } {
  for (const h of n.all) s.hits[h.id] = (s.hits[h.id] ?? 0) + h.hits;
  s.most = Math.max(s.most, n.best);
  const ok = i >= 0 && n.stops < 3 && n.coins >= NIGHTS[i].goal, first = ok && !won(s, i), add = i >= 0 ? share(n.coins, i + 1, ok) : Math.floor(n.coins / 16);
  if (ok) s.best[i] = Math.max(s.best[i], n.coins);
  s.box += add; save(ctx);
  return { add: add, ok: ok, first: first };
}
