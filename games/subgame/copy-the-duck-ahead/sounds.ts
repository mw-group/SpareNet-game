// The sounds of the water side; sound-make.py computes them. What each one is for stands in art-tool/sound/briefs/copy-the-duck-ahead.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['tap', 'move', 'nope', 'pat', 'lift', 'drop', 'quack', 'mother', 'learn', 'basket', 'star', 'fish', 'buy', 'rain', 'splash', 'done', 'page', 'walk', 'water'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** Clarinet and plucked strings at walking speed, over water. */
export function tune(ctx: Ctx, loud = 0.34): { quiet(on: boolean): void; stop(): void } { const a = ctx.audio.loop('walk', { volume: loud }), b = ctx.audio.loop('water', { volume: 0.22 }); let want = 1, now = 1, alive = true; ctx.world.spawn({ x: 0, y: 0, update: (_s, dt) => { if (!alive) return; now += (want - now) * Math.min(1, dt * 6); a.volume = loud * now; } }); return { quiet: (on) => { want = on ? 0.25 : 1; }, stop: () => { if (!alive) return; alive = false; a.stop(0.4); b.stop(0.4); } }; }
