// All sounds are computed by sound-make.py.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'no', 'step', 'thin', 'rock', 'lift', 'home', 'whistle', 'slide', 'pole', 'won', 'dark', 'coins', 'hush', 'fire'].map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
