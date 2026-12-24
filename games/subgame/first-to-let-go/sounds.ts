// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  // The radio in the kitchen: the same song, but its loudness follows the jar.
  radio: 'sfx/song.mp3',
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  press: 'sfx/press.wav',
  candy1: 'sfx/candy1.wav',
  candy2: 'sfx/candy2.wav',
  candy3: 'sfx/candy3.wav',
  let: 'sfx/let.wav',
  good: 'sfx/good.wav',
  bad: 'sfx/bad.wav',
  theirs: 'sfx/theirs.wav',
  nobody: 'sfx/nobody.mp3',
  card: 'sfx/card.wav',
  door: 'sfx/door.mp3',
  back: 'sfx/back.mp3',
  won: 'sfx/won.mp3',
  lost: 'sfx/lost.mp3',
  spoon: 'sfx/spoon.mp3',
  buy: 'sfx/buy.wav',
  talk1: 'sfx/talk1.wav',
  talk2: 'sfx/talk2.wav',
  talk3: 'sfx/talk3.wav',
};
export const MUSIC: Record<string, string> = {
  song: 'sfx/song.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { candy: 3, talk: 3 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
