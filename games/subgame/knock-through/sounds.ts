// The sounds of the inn; sound-make.py computes them. What each one is for stands in art-tool/sound/briefs/knock-through.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['tap', 'move', 'nope', 'crack', 'crumble', 'trowel', 'bell', 'come', 'coin', 'lamps', 'morning', 'page', 'gift', 'cheer', 'short', 'knocks', 'waves', 'rain', 'song'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
export interface Loop { loud(v: number): void; stop(): void }
/** A loop whose loudness glides to what is asked of it. */
export function loop(ctx: Ctx, name: string, loud: number): Loop { const a = ctx.audio.loop(name, { volume: loud }); let want = loud, now = loud, alive = true; ctx.world.spawn({ x: 0, y: 0, update: (_s, dt) => { if (!alive) return; now += (want - now) * Math.min(1, dt * 3); a.volume = now; } }); return { loud: (v) => { want = v; }, stop: () => { if (!alive) return; alive = false; a.stop(0.4); } }; }
