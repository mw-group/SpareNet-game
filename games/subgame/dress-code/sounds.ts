// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/dress-code.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['tap', 'cloth', 'step', 'knock', 'nod', 'shake', 'door', 'star', 'coin', 'paper', 'nope'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, 'sfx/' + n + (n === 'knock' || n === 'nod' ? '.mp3' : '.wav')]));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
