// For which of the first deals a way to win is known. Worked out by check-deals.mjs and kept on the platform (content/deals.ts).
import type { Ctx } from '../../../engine/api/core';

/** One bit a deal, four deals a letter from A to P, for each number of suits. */
export interface Deals { count: number; good: Record<number, string> }

let deals: Deals | null = null;
/** Fetches the answers; `known` says 'unknown' before that. */
export async function openDeals(ctx: Ctx): Promise<Deals> { return (deals = await ctx.content.get<Deals>('deals')); }

/** 'yes' when a way to win deal `n` with so many suits is known. */
export function known(n: number, suits: number): 'yes' | 'unknown' {
  return deals && n > 0 && n <= deals.count && ((deals.good[suits].charCodeAt((n - 1) >> 2) - 65) >> ((n - 1) & 3)) & 1 ? 'yes' : 'unknown';
}
