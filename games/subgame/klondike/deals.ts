// Which of the first deals can be won. The answers were worked out by check-deals.mjs and are kept on the platform (content/deals.ts).
import type { Ctx } from '../../../engine/api/core';

/** Two bits a deal (0 open, 1 can be won, 2 cannot), three deals a character, for one and for three cards at a time. */
export interface Deals { count: number; one: string; three: string }

let deals: Deals | null = null;
/** Fetches the answers; `known` says 'unknown' before that. */
export async function openDeals(ctx: Ctx): Promise<Deals> { return (deals = await ctx.content.get<Deals>('deals')); }

/** 'yes', 'no' or 'unknown' for deal `n`, turning `step` cards at a time. */
export function known(n: number, step: number): 'yes' | 'no' | 'unknown' {
  if (!deals || n < 1 || n > deals.count) return 'unknown';
  const v = ((step === 3 ? deals.three : deals.one).charCodeAt(Math.floor((n - 1) / 3)) - 48) >> (2 * ((n - 1) % 3));
  return (['unknown', 'yes', 'no'] as const)[v & 3];
}
