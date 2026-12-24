// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/everyone-chips-in.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['bead', 'bell', 'build', 'chime', 'coin', 'coins', 'door', 'nope', 'pop', 'sigh', 'tap', 'water', 'wind'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, 'sfx/' + n + '.wav']));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
