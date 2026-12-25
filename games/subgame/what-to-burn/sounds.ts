// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  fire: 'sfx/fire.wav',
  wind: 'sfx/wind.wav',
  knock: 'sfx/knock.mp3',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  creak: 'sfx/creak.mp3',
  shut: 'sfx/shut.mp3',
  burn: 'sfx/burn.wav',
  wood: 'sfx/wood.mp3',
  sing: 'sfx/sing.mp3',
  nod: 'sfx/nod.wav',
  took: 'sfx/took.wav',
  gust: 'sfx/gust.wav',
  say: 'sfx/say.wav',
  shiver: 'sfx/shiver.wav',
  calm: 'sfx/calm.mp3',
  dark: 'sfx/dark.wav',
  light: 'sfx/light.mp3',
  out: 'sfx/out.mp3',
  snow: 'sfx/snow.wav',
  chop: 'sfx/chop.mp3',
  page: 'sfx/page.wav',
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  dawn: 'sfx/dawn.mp3',
  title: 'sfx/title.mp3',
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
