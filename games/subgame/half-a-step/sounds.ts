// The sounds of the halls; sound-make.py computes them. What each one is for stands in art-tool/sound/briefs/half-a-step.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['tap', 'move', 'nope', 'step', 'slide', 'lift', 'air', 'cross', 'slip', 'part', 'gasp', 'block', 'fan', 'hit', 'learn', 'tag', 'write', 'seal', 'breaths', 'air0', 'air1', 'air2', 'air3', 'air4'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** The air of a hall. There is no music: it falls silent when a sword goes up, and at the last point one hears two people breathe. */
export interface Air { level(k: number): void; last(on: boolean): void; stop(): void }
export function hush(ctx: Ctx, hall: number): Air {
  const loud = 0.5, room = ctx.audio.loop('air' + hall, { volume: loud }), lungs = ctx.audio.loop('breaths', { volume: 0 }); let want = 1, now = 1, near = false, b = 0, alive = true;
  ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { if (!alive) return; now += (want - now) * Math.min(1, dt * (want < now ? 18 : 2.5)); room.volume = loud * now; b += ((near ? 0.4 : 0) - b) * Math.min(1, dt * 2); lungs.volume = b; } });
  return { level: (k) => { want = k; }, last: (on) => { near = on; }, stop: () => { if (!alive) return; alive = false; room.stop(0.4); lungs.stop(0.4); } };
}
