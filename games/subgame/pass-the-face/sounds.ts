// Pass the Face On, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/pass-the-face.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'nope', 'page', 'coin', 'swap1', 'swap2', 'swap3', 'ring', 'tick', 'umbrella', 'land'], MP3 = ['win', 'lost', 'buy', 'open', 'grand'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { station: 'sfx/station.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let playing = '';
export function music(ctx: Ctx): void { if (playing === 'station') return; playing = 'station'; ctx.audio.music('station', { volume: 0.32, fade: 1 }); }
