// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  lift1: 'sfx/lift1.wav',
  lift2: 'sfx/lift2.wav',
  slide: 'sfx/slide.wav',
  drop: 'sfx/drop.wav',
  sew1: 'sfx/sew1.wav',
  sew2: 'sfx/sew2.wav',
  sew3: 'sfx/sew3.wav',
  wear1: 'sfx/wear1.wav',
  wear2: 'sfx/wear2.wav',
  wear3: 'sfx/wear3.wav',
  undo: 'sfx/undo.wav',
  snip: 'sfx/snip.mp3',
  glad: 'sfx/glad.mp3',
  say1: 'sfx/say1.wav',
  say2: 'sfx/say2.wav',
  say3: 'sfx/say3.wav',
  hook: 'sfx/hook.wav',
  bell: 'sfx/bell.mp3',
  buy: 'sfx/buy.wav',
  won: 'sfx/won.mp3',
  lost: 'sfx/lost.mp3',
  page: 'sfx/page.wav',
  door: 'sfx/door.mp3',
};
export const MUSIC: Record<string, string> = {
  song: 'sfx/song.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { lift: 2, sew: 3, wear: 3, say: 3 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
