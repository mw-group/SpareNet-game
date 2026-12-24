// All sounds are computed by sound-make.py.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'shaft0', 'shaft1', 'shaft2', 'shaft3', 'foot0', 'foot1', 'foot2', 'foot3', 'foot4', 'foot5', 'dye', 'shuttle', 'beat', 'done', 'snip', 'page', 'hum', 'morning'].map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
