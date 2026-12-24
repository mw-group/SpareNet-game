// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  pull: 'sfx/pull.wav',
  zero: 'sfx/zero.wav',
  flip: 'sfx/flip.wav',
  ask: 'sfx/ask.wav',
  say1: 'sfx/say1.wav',
  say2: 'sfx/say2.wav',
  say3: 'sfx/say3.wav',
  type: 'sfx/type.wav',
  press: 'sfx/press.mp3',
  fine: 'sfx/fine.mp3',
  hm: 'sfx/hm.mp3',
  step: 'sfx/step.wav',
  huh: 'sfx/huh.wav',
  won: 'sfx/won.mp3',
  lost: 'sfx/lost.mp3',
  ink: 'sfx/ink.wav',
};
export const MUSIC: Record<string, string> = {
  song: 'sfx/song.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { say: 3 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
