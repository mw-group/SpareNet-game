// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  lift: 'sfx/lift.wav',
  put: 'sfx/put.wav',
  drop: 'sfx/drop.wav',
  slide: 'sfx/slide.wav',
  join1: 'sfx/join1.wav',
  join2: 'sfx/join2.wav',
  join3: 'sfx/join3.wav',
  cut: 'sfx/cut.mp3',
  sew: 'sfx/sew.wav',
  say1: 'sfx/say1.wav',
  say2: 'sfx/say2.wav',
  say3: 'sfx/say3.wav',
  buy: 'sfx/buy.wav',
  won: 'sfx/won.mp3',
  lost: 'sfx/lost.mp3',
  star: 'sfx/star.mp3',
};
export const MUSIC: Record<string, string> = {
  song: 'sfx/song.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { join: 3, say: 3 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
