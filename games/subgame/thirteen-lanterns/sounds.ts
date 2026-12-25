// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  night: 'sfx/night.mp3',
  rain: 'sfx/rain.wav',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  voice: 'sfx/voice.wav',
  sweet: 'sfx/sweet.wav',
  crunch: 'sfx/crunch.wav',
  gust: 'sfx/gust.wav',
  water: 'sfx/water.wav',
  wood: 'sfx/wood.wav',
  squash: 'sfx/squash.wav',
  bark: 'sfx/bark.wav',
  whine: 'sfx/whine.wav',
  bell: 'sfx/bell.mp3',
  schoolbell: 'sfx/schoolbell.mp3',
  lampup: 'sfx/lampup.mp3',
  page: 'sfx/page.wav',
  coin: 'sfx/coin.wav',
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  found: 'sfx/found.mp3',
  low: 'sfx/low.mp3',
  sob: 'sfx/sob.wav',
  door: 'sfx/door.mp3',
  morning: 'sfx/morning.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  calm: 'sfx/calm.mp3',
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
