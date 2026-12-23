// Spider: what is remembered of the games played, apart for one, two and four suits.
import type { Ctx } from '../../../engine/api/core';
import type { Saved } from './game';

export interface Record1 { played: number; won: number; time: number; moves: number; row: number; bestRow: number; /** The last game is not finished yet. */ open: boolean }
const NONE: Record1 = { played: 0, won: 0, time: 0, moves: 0, row: 0, bestRow: 0, open: false };
const KEY = 'spider.records';

export const records = (ctx: Ctx): Record<number, Record1> => {
  const all = ctx.save.get<Record<number, Partial<Record1>>>(KEY, {});
  return { 1: { ...NONE, ...all[1] }, 2: { ...NONE, ...all[2] }, 4: { ...NONE, ...all[4] } };
};

/** The first move of a game: it counts as played, and one that was left unfinished before ends the row of wins. */
export function begun(ctx: Ctx, saved: Saved): void {
  const all = records(ctx), r = all[saved.suits];
  saved.counted = true;
  if (r.open) r.row = 0;
  r.open = true; r.played++;
  ctx.save.set(KEY, all);
}

export interface Result { time: number; moves: number; bestTime: number; bestMoves: number; newTime: boolean; newMoves: boolean; row: number }
export function solved(ctx: Ctx, saved: Saved): Result {
  const all = records(ctx), r = all[saved.suits], time = Math.max(1, Math.round(saved.time)), moves = saved.moves.length;
  const newTime = !r.time || time < r.time, newMoves = !r.moves || moves < r.moves;
  if (!saved.counted) r.played++;
  r.won++; r.row++; r.open = false;
  r.bestRow = Math.max(r.bestRow, r.row);
  if (newTime) r.time = time;
  if (newMoves) r.moves = moves;
  ctx.save.set(KEY, all);
  return { time, moves, bestTime: r.time, bestMoves: r.moves, newTime, newMoves, row: r.row };
}
