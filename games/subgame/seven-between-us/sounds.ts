// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  pick1: 'sfx/pick1.wav',
  pick2: 'sfx/pick2.wav',
  pop1: 'sfx/pop1.wav',
  pop2: 'sfx/pop2.wav',
  pop3: 'sfx/pop3.wav',
  hat1: 'sfx/hat1.wav',
  hat2: 'sfx/hat2.wav',
  hat3: 'sfx/hat3.wav',
  boing: 'sfx/boing.mp3',
  ouch1: 'sfx/ouch1.wav',
  ouch2: 'sfx/ouch2.wav',
  tock1: 'sfx/tock1.wav',
  tock2: 'sfx/tock2.wav',
  tock3: 'sfx/tock3.wav',
  brim: 'sfx/brim.wav',
  spur: 'sfx/spur.wav',
  shield: 'sfx/shield.wav',
  step: 'sfx/step.wav',
  roll1: 'sfx/roll1.wav',
  roll2: 'sfx/roll2.wav',
  catch: 'sfx/catch.mp3',
  fall: 'sfx/fall.wav',
  look: 'sfx/look.wav',
  bray: 'sfx/bray.mp3',
  bell: 'sfx/bell.mp3',
  train: 'sfx/train.mp3',
  spill: 'sfx/spill.wav',
  street: 'sfx/street.mp3',
  won: 'sfx/won.mp3',
  lost: 'sfx/lost.mp3',
  buy: 'sfx/buy.wav',
  badge: 'sfx/badge.mp3',
};
export const MUSIC: Record<string, string> = {
  song: 'sfx/song.mp3',
  fast: 'sfx/fast.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { pick: 2, pop: 3, hat: 3, ouch: 2, tock: 3, roll: 2 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
