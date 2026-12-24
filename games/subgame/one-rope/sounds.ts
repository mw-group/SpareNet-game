// All sounds are computed by sound-make.py; what each one is for stands in ../art-tool/sound/briefs/one-rope.json.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries(['ring1', 'ring2', 'ring3', 'ring4', 'ring5', 'tick1', 'tick2', 'tick3', 'tick4', 'tick5', 'pull', 'hold', 'tap', 'dove', 'window', 'done', 'lost', 'wind'].map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
