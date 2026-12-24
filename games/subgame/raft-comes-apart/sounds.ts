// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/raft-comes-apart.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['bell', 'brook', 'cane', 'chop', 'crack', 'creak', 'hop', 'knock', 'nope', 'page', 'push', 'reed', 'river', 'rub', 'swell', 'tap', 'undo', 'wood'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, 'sfx/' + n + '.wav']));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }

/** The tune of each river, in half tones, one note for each guest in the order they wait along the water. */
const TUNES = [[0, 4, 7, 9, 7, 12], [7, 9, 12, 9, 7, 4, 7, 2, 4, 2, 0], [12, 9, 7, 4, 2, 0], [0, 2, 4, 7, 4, 2, 4, 7, 9, 12, 9, 7, 4, 0], [7, 7, 9, 12, 16, 14, 12, 9, 7, 12], [0, 4, 7, 12, 11, 9, 7, 4, 5, 9, 12, 16, 14, 11, 12, 12]];
export function note(ctx: Ctx, river: number, guest: number): void { ctx.audio.play('bell', { volume: 0.7, rate: 2 ** ((TUNES[river][guest] - 6) / 12) }); }
