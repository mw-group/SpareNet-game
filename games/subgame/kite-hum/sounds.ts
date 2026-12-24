// The sounds of the hill; sound-make.py computes them. What each one is for stands in art-tool/sound/briefs/kite-hum.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['tap', 'move', 'nope', 'back', 'buy', 'voice', 'wind', 'far', 'pluck', 'closed', 'open', 'ring', 'breath', 'whistle', 'chime', 'bell', 'geese', 'end', 'write', 'air0', 'air1', 'air2', 'air3'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** The eight steps as half tones above the lowest, C D E G A C D E; between them the voice slides. */
const TONES = [0, 2, 4, 7, 9, 12, 14, 16];
/** How fast the voice (recorded on G) has to run for a height. */
export function rateOf(h: number): number { const k = Math.max(1, Math.min(8, h)) - 1, i = Math.min(6, Math.floor(k)), t = h < 1 ? (h - 1) * 2 : h > 8 ? 16 + (h - 8) * 2 : TONES[i] + (TONES[i + 1] - TONES[i]) * (k - i); return Math.pow(2, (t - 7) / 12); }
