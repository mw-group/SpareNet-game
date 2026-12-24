// Most sounds are computed by sound-make.py; the mew is borrowed, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = { ...Object.fromEntries(['tap', 'lift', 'put', 'slip', 'take', 'card', 'cool', 'sigh', 'gust', 'done', 'lost', 'coin', 'page', 'turn', 'cicada', 'purr'].map((n) => [n, `sfx/${n}.wav`])), meow: 'sfx/meow.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
