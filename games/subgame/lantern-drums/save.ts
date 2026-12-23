// What the game remembers between visits.
import type { Ctx } from '../../../engine/api/core';

export interface Saved {
  /** Seconds the player hears later than the clock of the browser says, set in the timing test. */
  offset: number;
  speed: number;
  /** Difficulty chosen last: alone, and for the two of a pair. */
  level: number;
  pair: number[];
  song: number;
  played: number;
  /** Best results by "song/level". */
  best: Record<string, { score: number; light: number; greats: number }>;
}
const FRESH: Saved = { offset: 0, speed: 1, level: 0, pair: [0, 0], song: 0, played: 0, best: {} };
export const load = (ctx: Ctx): Saved => ({ ...FRESH, ...ctx.save.get<Partial<Saved>>('drums', {}) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('drums', s);
