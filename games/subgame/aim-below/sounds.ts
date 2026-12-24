// The sounds of Aim Below. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/aim-below.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = { tap: 'sfx/tap.wav', move: 'sfx/move.wav', nope: 'sfx/nope.wav', throw: 'sfx/throw.wav', water: 'sfx/water.wav', mud: 'sfx/mud.wav', stone: 'sfx/stone.wav', lit: 'sfx/lit.mp3', all: 'sfx/all.mp3', none: 'sfx/none.mp3', keep: 'sfx/keep.mp3' };
export const MUSIC: Record<string, string> = { lake: 'sfx/lake.mp3', river: 'sfx/river.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
