// All sounds are computed by sound-make.py.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'no', 'hook', 'bolt', 'ratchet', 'still', 'full', 'set', 'done', 'spill', 'bump', 'whistle', 'horn', 'buy', 'storey', 'pot', 'lever', 'light', 'hey', 'hoo', 'ho', 'sea', 'gale', 'creak', 'motor', 'calm'].map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
