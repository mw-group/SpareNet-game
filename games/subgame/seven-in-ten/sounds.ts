// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/seven-in-ten.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['bean0.wav', 'bean1.wav', 'bird.wav', 'buy.wav', 'crickets.wav', 'drip1.wav', 'drip2.wav', 'drip3.wav', 'knock1.wav', 'knock2.wav', 'knock3.wav', 'nope.wav', 'page.wav', 'rain1.wav', 'rain2.wav', 'rain3.wav', 'sift.wav', 'tap.wav', 'win.mp3'];
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n.slice(0, -4), 'sfx/' + n]));
export const MUSIC: Record<string, string> = { evening: 'sfx/evening.mp3' };

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
