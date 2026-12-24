// Just Warm Enough, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/just-warm-enough.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';

const WAV = ['tap', 'page', 'lift', 'put1', 'put2', 'ice', 'gulp1', 'gulp2', 'push', 'nope', 'coin'];
const MP3 = ['pour1', 'pour2', 'stove', 'grow', 'win', 'buy'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { night: 'sfx/night.mp3', dawn: 'sfx/dawn.mp3' };

const SEVERAL: Record<string, number> = { put: 2, pour: 2, gulp: 2 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
