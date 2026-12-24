// Pull One Nail, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/pull-one-nail.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';

const WAV = ['tap', 'page', 'wind1', 'wind2', 'wind3', 'unwind', 'slip1', 'slip2', 'slip3', 'pull', 'fall', 'rise', 'nope'];
const MP3 = ['nail1', 'nail2', 'creak1', 'creak2', 'land', 'wrong', 'tick', 'piano1', 'piano2', 'win', 'gift', 'hint', 'end'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { stairwell: 'sfx/stairwell.mp3', evening: 'sfx/evening.mp3' };

const SEVERAL: Record<string, number> = { wind: 3, slip: 3, nail: 2, creak: 2, piano: 2 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
