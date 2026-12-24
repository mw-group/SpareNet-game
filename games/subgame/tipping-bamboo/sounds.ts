// The sounds of the garden; sound-make.py computes them. What each one is for stands in art-tool/sound/briefs/tipping-bamboo.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['tap', 'move', 'nope', 'place', 'lift', 'knock1', 'knock2', 'knock3', 'bowl', 'drip1', 'drip2', 'drip3', 'pour1', 'pour2', 'solved', 'grow', 'day', 'night'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
const SEVERAL: Record<string, number> = { knock: 3, drip: 3, pour: 2 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
