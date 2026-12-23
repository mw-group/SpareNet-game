// What is heard. Names of the files: ../art-tool/sound/briefs/glass-acre.json. Until a sound exists it is simply not listed here.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = {};
export const MUSIC: Record<string, string> = {};
export const hear = (ctx: Ctx, name: string, volume = 1): void => { if (SOUNDS[name]) ctx.audio.play(name, { volume }); };
