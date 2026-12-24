// All sounds are computed by sound-make.py.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'slide', 'cut', 'flip', 'shut', 'jam', 'hm', 'yes', 'stitch0', 'stitch1', 'stitch2', 'done', 'page', 'pencil', 'room'].map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
