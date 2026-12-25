// All sounds are computed by sound-make.py.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'no', 'bark', 'go', 'stop', 'soup', 'paw', 'lead', 'sleep', 'up', 'call', 'fox', 'pass', 'sit', 'arrive', 'won', 'late', 'coin', 'hard', 'soft', 'fire', 'wind', 'night'].map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
