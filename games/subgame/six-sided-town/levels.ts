// What a town is, its stars and points, and the way into it. The towns themselves are kept by the platform: content/towns.ts.
import type { Ctx } from '../../../engine/api/core';
import type { Level } from './rules';

/** `answer` is one of the shortest ways to do it, each figure one of the six directions in NORMALS. */
export interface TownDef extends Level { answer: string }

/** Most steps for three and for two stars, when `least` steps are the fewest. */
export const marks = (least: number): [number, number] => [least + Math.max(2, Math.round(least * 0.15)), least + Math.max(5, Math.round(least * 0.6))];
export function starsFor(least: number, steps: number): number { const [three, two] = marks(least); return steps <= three ? 3 : steps <= two ? 2 : 1; }
/** Points for the ranking: 100 for the fewest steps. */
export const pointsFor = (least: number, steps: number): number => Math.round((least / steps) * 100);

export interface Visit { level: number; town: TownDef; help: boolean }
let opening = false;
/** Fetches town `level`, counted from 0, and goes there. */
export async function openTown(ctx: Ctx, level: number, help = false): Promise<void> {
  if (opening) return;
  opening = true;
  try { ctx.goto('play', { level, town: await ctx.content.get<TownDef>('towns', level), help } satisfies Visit); } finally { opening = false; }
}
