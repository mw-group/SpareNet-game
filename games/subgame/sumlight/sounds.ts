// Sounds and music of the game; written by art-tool/sound/install.mjs once they are made.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {};
export const MUSIC: Record<string, string> = {};
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
