// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/four-sizes.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['tap.wav', 'nope.wav', 'air.wav', 'bees.wav', 'rub.wav', 'put.wav', 'granted.mp3', 'grow.mp3', 'open.wav', 'drain.wav', 'drip.wav', 'change.wav', 'splash.wav', 'hop.wav', 'whoosh.wav', 'purr.mp3', 'mud.wav', 'plank.wav', 'stone.wav', 'soft.wav'];
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n.split('.')[0], 'sfx/' + n]));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
