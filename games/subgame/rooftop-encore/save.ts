// What the game remembers between visits.
import type { Ctx } from '../../../engine/api/core';

export interface Saved {
  /** Seconds the player hears later than the clock of the browser says, set in the timing test. */
  offset: number;
  level: number;
  song: number;
  played: number;
  /** Best results by "song/level". */
  best: Record<string, { score: number; stars: number }>;
}
const FRESH: Saved = { offset: 0, level: 0, song: 0, played: 0, best: {} };
export const load = (ctx: Ctx): Saved => ({ ...FRESH, ...ctx.save.get<Partial<Saved>>('encore', {}) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('encore', s);
