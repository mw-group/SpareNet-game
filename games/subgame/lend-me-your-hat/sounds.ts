// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/lend-me-your-hat.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['tap', 'pop', 'swap', 'nope', 'drum', 'step', 'chime', 'cheer', 'coin', 'wake', 'paper'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, 'sfx/' + n + '.wav']));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
