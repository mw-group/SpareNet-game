// Nine Trays High, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/nine-trays.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'nope', 'page', 'coin', 'clack1', 'clack2', 'clack3', 'kerb', 'plank', 'bump', 'catch', 'push', 'splash', 'meow', 'bell'], MP3 = ['win', 'lost', 'buy', 'go', 'grand', 'slurp'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { road: 'sfx/road.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let playing = '';
export function music(ctx: Ctx): void { if (playing === 'road') return; playing = 'road'; ctx.audio.music('road', { volume: 0.32, fade: 1 }); }
