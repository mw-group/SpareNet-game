// Last One Lays the Road, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/last-lays-road.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'nope', 'page', 'coin', 'clack1', 'clack2', 'clack3', 'hat', 'yours', 'count', 'go', 'hop', 'land', 'bump', 'door', 'thud', 'splash', 'spring', 'tunnel', 'creak', 'mud', 'star', 'swing', 'motor'], MP3 = ['win', 'lost', 'buy', 'lap', 'lastlap', 'grand'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { drum: 'sfx/drum.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let playing = '';
export function music(ctx: Ctx): void { if (playing === 'drum') return; playing = 'drum'; ctx.audio.music('drum', { volume: 0.3, fade: 1 }); }
