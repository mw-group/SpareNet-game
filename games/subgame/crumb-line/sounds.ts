// All sounds are computed by sound-make.py.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'spread', 'rub', 'ink', 'dip', 'leaf', 'crumb', 'fed', 'full', 'giggle', 'road', 'page', 'slow', 'quick', 'few', 'rain', 'rush', 'queen', 'murmur', 'win', 'lose', 'buy', 'march', 'wind', 'noon'].map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
