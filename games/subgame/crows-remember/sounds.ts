// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/crows-remember.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['tap.wav', 'wear.wav', 'off.wav', 'chirp.wav', 'caw.wav', 'eat.wav', 'sleep.wav', 'harvest.wav', 'coin.wav', 'page.wav', 'nope.wav', 'fly.mp3', 'gift.mp3', 'morning.mp3', 'cheer.wav'];
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n.split('.')[0], 'sfx/' + n]));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
