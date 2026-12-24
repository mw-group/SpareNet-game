// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/under-the-wood.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['bead', 'dig', 'drop', 'earth', 'grow', 'leaf', 'nope', 'page', 'rain', 'reel', 'rise', 'sapling', 'tap'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, 'sfx/' + n + '.wav']));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
