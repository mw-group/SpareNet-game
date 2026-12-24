// Big Bubble, Little Bubble, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/big-bubble.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';

const WAV = ['note', 'bubble', 'pop', 'drift', 'sigh', 'tap', 'page', 'nope', 'frog', 'splash', 'drop'];
const MP3 = ['win', 'buy'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { lake: 'sfx/lake.mp3', moon: 'sfx/moon.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** Every size has its note: one to eight make a scale. */
export const tone = (ctx: Ctx, size: number, volume = 0.6): void => { ctx.audio.play('note', { rate: 0.75 * 2 ** ([0, 2, 4, 5, 7, 9, 11, 12][Math.min(8, size) - 1] / 12), volume: volume }); };
let playing = '';
export function music(ctx: Ctx, name = 'lake'): void {
  if (playing === name) return;
  playing = name;
  ctx.audio.music(name, { volume: 0.4, fade: 1.4 });
}
