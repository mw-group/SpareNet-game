// All sounds are computed by sound-make.py.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'bell', 'bump', 'sneeze', 'fill', 'full', 'door', 'win', 'over', 'coin', 'buy', 'chalk', 'murmur', 'pair', 'glide', 'scrape', 'hum', 'cloth', 'hall'].map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
