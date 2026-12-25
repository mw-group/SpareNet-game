// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  pull: 'sfx/pull.wav',
  tugme: 'sfx/tugme.wav',
  drip: 'sfx/drip.wav',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  salt: 'sfx/salt.wav',
  hammer: 'sfx/hammer.mp3',
  bell: 'sfx/bell.wav',
  gust: 'sfx/gust.wav',
  fall: 'sfx/fall.mp3',
  cart: 'sfx/cart.mp3',
  splash: 'sfx/splash.wav',
  cloth: 'sfx/cloth.mp3',
  haul: 'sfx/haul.mp3',
  free: 'sfx/free.wav',
  lost: 'sfx/lost.mp3',
  dim: 'sfx/dim.wav',
  out: 'sfx/out.mp3',
  found: 'sfx/found.mp3',
  glad: 'sfx/glad.mp3',
  air: 'sfx/air.wav',
  air2: 'sfx/air2.wav',
  page: 'sfx/page.wav',
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  well: 'sfx/well.mp3',
  end: 'sfx/end.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { step: 3, air: 1 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
