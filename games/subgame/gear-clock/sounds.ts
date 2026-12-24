// The Gear and Clock Shop, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/gear-clock.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'tick', 'coin', 'nope', 'buy', 'seat', 'lift', 'gap', 'ding', 'chime', 'grand', 'all', 'stop', 'wind', 'page', 'cloth', 'win'], MP3 = ['key'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { shop: 'sfx/shop.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let playing = '';
export function music(ctx: Ctx): void { if (playing === 'shop') return; playing = 'shop'; ctx.audio.music('shop', { volume: 0.26, fade: 1.5 }); }
