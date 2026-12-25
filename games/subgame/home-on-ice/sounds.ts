// All sounds are computed by sound-make.py.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'no', 'stone', 'splash', 'freeze', 'sink', 'move', 'build', 'find', 'fish', 'wood', 'storm', 'night', 'dawn', 'pot', 'seal', 'bird', 'won', 'late', 'home', 'sea', 'gulls', 'gale', 'fire', 'table', 'calm'].map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
