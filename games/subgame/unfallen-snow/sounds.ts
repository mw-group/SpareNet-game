// A stand-in until art-tool/sound/install.mjs has written the real one: the game is silent.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = {};
export const MUSIC: Record<string, string> = {};
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  if (SOUNDS[name]) ctx.audio.play(name, options);
}
