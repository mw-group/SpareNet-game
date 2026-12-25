// All sounds are computed by sound-make.py.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'bowl', 'back', 'cloth', 'win', 'aw', 'pour', 'step', 'lift', 'drop', 'hum', 'snore', 'built', 'over', 'grain', 'snow', 'talk', 'morning', 'wind'].map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
