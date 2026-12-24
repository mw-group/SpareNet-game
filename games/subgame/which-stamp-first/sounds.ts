// Which Stamp Went First, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/which-stamp-first.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';

const WAV = ['tap', 'page', 'pick1', 'pick2', 'knock1', 'knock2', 'knock3', 'knock4', 'peel', 'corner', 'nope', 'date'];
const MP3 = ['win', 'buy'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { desk: 'sfx/desk.mp3', dawn: 'sfx/dawn.mp3' };

const SEVERAL: Record<string, number> = { pick: 2 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
/** Every shape knocks on the wood in its own pitch: stamping one after the other makes a little tune. */
const STEP = [0, 7, 9, 4, 2, 12, 5, 14, -3, 11, 16, 19];
export const knock = (ctx: Ctx, shape: number): void => { ctx.audio.play('knock' + (shape % 4 + 1), { rate: 0.8 * Math.pow(2, STEP[shape] / 12), volume: 0.9 }); };
