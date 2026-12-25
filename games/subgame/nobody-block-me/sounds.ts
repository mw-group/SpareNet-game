// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  street: 'sfx/street.wav',
  crowd: 'sfx/crowd.wav',
  shutter: 'sfx/shutter.wav',
  squeeze: 'sfx/squeeze.wav',
  breath: 'sfx/breath.mp3',
  whistle: 'sfx/whistle.wav',
  wood: 'sfx/wood.wav',
  murmur: 'sfx/murmur.wav',
  paper: 'sfx/paper.wav',
  stamp: 'sfx/stamp.wav',
  ding: 'sfx/ding.wav',
  coin: 'sfx/coin.wav',
  cloth: 'sfx/cloth.wav',
  glad: 'sfx/glad.mp3',
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  end: 'sfx/end.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { step: 3 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
