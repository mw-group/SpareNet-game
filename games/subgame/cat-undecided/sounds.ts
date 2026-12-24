// The Cat Has Not Decided, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/cat-undecided.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';

const WAV = ['tap', 'card', 'page', 'off', 'tail1', 'tail2', 'tail3', 'slip', 'purr', 'sigh', 'fish', 'nope'];
const MP3 = ['door', 'find', 'meow'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { lobby: 'sfx/lobby.mp3', evening: 'sfx/evening.mp3' };

const last: Record<string, number> = {};
/** Plays an effect; of the tails never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  if (name === 'tail') { last.tail = ((last.tail ?? 0) + 1) % 3; name += last.tail + 1; }
  ctx.audio.play(name, options);
}
/** Yes goes up, no goes down; every cat has its own height. */
export const meow = (ctx: Ctx, cat: number, yes: boolean): void => { ctx.audio.play('meow', { rate: [0.92, 1.2, 0.76, 1, 1.12][cat] * (yes ? 1.12 : 0.86), volume: 0.8 }); };
let playing = '';
export function music(ctx: Ctx, name = 'lobby'): void {
  if (playing === name) return;
  playing = name;
  ctx.audio.music(name, { volume: 0.42, fade: 1.4 });
}
