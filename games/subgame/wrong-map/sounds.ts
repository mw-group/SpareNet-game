// One of Us Has the Wrong Map, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/wrong-map.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'nope', 'page', 'coin', 'slip', 'pencil', 'flag', 'step', 'seal', 'lamp', 'pour', 'splash'], MP3 = ['open', 'bell', 'win', 'lost', 'buy', 'grand', 'self'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { fog: 'sfx/fog.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let playing = '';
export function music(ctx: Ctx): void { if (playing === 'fog') return; playing = 'fog'; ctx.audio.music('fog', { volume: 0.3, fade: 1 }); }
