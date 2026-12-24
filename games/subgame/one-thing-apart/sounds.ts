// One Thing Apart, the sounds. The notes of the band (n-*) are worked out by notes.mjs, the rest is borrowed: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/one-thing-apart.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';

const WAV = ['tap', 'page', 'lift', 'put1', 'put2', 'nope', 'cut', 'coin', 'n-drum', 'n-flute', 'n-squeeze', 'n-bass', 'n-snare', 'n-dog', 'n-bird', 'n-cat'];
export const SOUNDS: Record<string, string> = { cheer: 'sfx/cheer.mp3', buy: 'sfx/buy.mp3' };
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
export const MUSIC: Record<string, string> = { festival: 'sfx/festival.mp3' };

let last = 0;
/** Plays an effect; 'put' alternates between its two takes. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  if (name === 'put') { last = 1 - last; name += last + 1; }
  ctx.audio.play(name, options);
}
let playing = '';
/** The town's music; it is silent while a parade plays its own tune. */
export function music(ctx: Ctx, on = true): void {
  const want = on ? 'festival' : '';
  if (playing === want) return;
  playing = want;
  if (on) ctx.audio.music('festival', { volume: 0.32, fade: 1.4 }); else ctx.audio.music(null, { fade: 0.5 });
}
