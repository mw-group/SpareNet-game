// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/hot-water-downhill.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['tap.wav', 'nope.wav', 'wind.wav', 'bubbles.wav', 'pail.wav', 'carry.wav', 'pour.wav', 'paper.wav', 'chime.wav', 'build.wav', 'morning.mp3', 'night.mp3', 'granted.mp3', 'use0.wav', 'use1.wav', 'use2.wav', 'use3.wav', 'use4.wav', 'use5.wav', 'use6.wav', 'use7.wav', 'use8.wav', 'use9.wav'];
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n.split('.')[0], 'sfx/' + n]));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
