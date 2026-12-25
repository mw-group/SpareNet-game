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
  /** Most great lanterns lit, by "song/level", only for the menu. The best scores are kept by the platform. */
  lit: Record<string, number>;
}
const FRESH: Saved = { offset: 0, speed: 1, level: 0, pair: [0, 0], song: 0, played: 0, lit: {} };
export const load = (ctx: Ctx): Saved => ({ ...FRESH, ...ctx.save.get<Partial<Saved>>('drums', {}) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('drums', s);
