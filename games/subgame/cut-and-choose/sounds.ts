// You Cut, I Choose, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/cut-and-choose.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'nope', 'line', 'cut', 'plop', 'slide', 'bite1', 'bite2', 'bite3', 'yum', 'meh', 'spoon', 'page'], MP3 = ['win', 'lost', 'both', 'buy', 'reveal'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { kitchen: 'sfx/kitchen.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let playing = '';
export function music(ctx: Ctx): void { if (playing === 'kitchen') return; playing = 'kitchen'; ctx.audio.music('kitchen', { volume: 0.34, fade: 1 }); }
