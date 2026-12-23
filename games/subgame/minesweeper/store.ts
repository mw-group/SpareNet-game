// What is remembered between games: settings, best times and the game that was left.
import type { Ctx } from '../../../engine/api/core';
import { SIZES, sane, type Kept, type Size } from './rules';

/** `tips` holds one bit for each thing that was already explained. */
export interface Settings { pure: boolean; ask: boolean; left: boolean; music: boolean; own: Size; tips: number }
export interface Tally { played: number; won: number; streak: number; longest: number; best: number; total: number }
export interface Left { kind: number; time: number; field: Kept }
const PLAIN: Settings = { pure: true, ask: false, left: false, music: true, own: { w: 20, h: 14, mines: 45 }, tips: 0 };
export function settings(ctx: Ctx): Settings { const s = { ...PLAIN, ...ctx.save.get<Partial<Settings>>('minesweeper.settings', {}) }; return { ...s, own: sane(s.own) }; }
export function setSettings(ctx: Ctx, s: Settings): void { ctx.save.set('minesweeper.settings', s); }
/** One tally for each of the three sizes; own sizes have none. */
export function tallies(ctx: Ctx): Tally[] { const all = ctx.save.get<Partial<Tally>[]>('minesweeper.records', []); return SIZES.map((_, i) => ({ played: 0, won: 0, streak: 0, longest: 0, best: 0, total: 0, ...all[i] })); }
/** Adds a finished game and tells whether it was faster than all before. */
export function record(ctx: Ctx, kind: number, won: boolean, seconds: number): boolean {
  const all = tallies(ctx), r = all[kind];
  if (!r) return false;
  const best = won && (!r.best || seconds < r.best);
  r.played++;
  if (won) { r.won++; r.streak++; r.longest = Math.max(r.longest, r.streak); r.total += seconds; if (best) r.best = seconds; } else r.streak = 0;
  ctx.save.set('minesweeper.records', all);
  return best;
}
export function left(ctx: Ctx): Left | null { return ctx.save.get<Left | null>('minesweeper.left', null); }
export function setLeft(ctx: Ctx, l: Left | null): void { ctx.save.set('minesweeper.left', l); }
/** Seconds with one digit behind the point, never rounded up. */
export function clock(s: number): string { return (Math.floor(s * 10) / 10).toFixed(1); }
