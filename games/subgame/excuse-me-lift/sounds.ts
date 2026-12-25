// Excuse Me, My Floor, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/excuse-me-lift.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'nope', 'page', 'coin', 'ding', 'shut', 'call', 'aside', 'bump', 'vase', 'step', 'beat', 'bucket', 'wake', 'full', 'bark', 'sofa', 'lady'], MP3 = ['open', 'done', 'wrong', 'missed', 'rush', 'win', 'lost', 'buy', 'grand'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { hum: 'sfx/hum.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let playing = '';
export function music(ctx: Ctx): void { if (playing === 'hum') return; playing = 'hum'; ctx.audio.music('hum', { volume: 0.26, fade: 1 }); }
