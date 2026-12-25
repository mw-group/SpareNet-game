// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/seven-salt-pans.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['tap.wav', 'nope.wav', 'tick.wav', 'sea.wav', 'wind.wav', 'rain.wav', 'crackle.wav', 'rake.wav', 'heap.wav', 'gate.wav', 'roof.wav', 'drain.wav', 'coins.wav', 'cart.wav', 'page.wav', 'build.wav', 'morning.mp3'];
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n.split('.')[0], 'sfx/' + n]));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
