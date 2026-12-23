// Stands in until the sounds are made; art-tool/sound/install.mjs writes this file anew.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {};
export const MUSIC: Record<string, string> = {};

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  if (SOUNDS[name]) ctx.audio.play(name, options);
}
