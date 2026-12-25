// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tram: 'sfx/tram.wav',
  clock: 'sfx/clock.wav',
  water: 'sfx/water.wav',
  drip: 'sfx/drip.wav',
  dip: 'sfx/dip.wav',
  lift: 'sfx/lift.mp3',
  hang: 'sfx/hang.mp3',
  clip: 'sfx/clip.wav',
  page: 'sfx/page.wav',
  dark: 'sfx/dark.mp3',
  foot1: 'sfx/foot1.wav',
  foot2: 'sfx/foot2.wav',
  foot3: 'sfx/foot3.wav',
  click: 'sfx/click.wav',
  phone: 'sfx/phone.mp3',
  chair: 'sfx/chair.mp3',
  coin: 'sfx/coin.wav',
  glad: 'sfx/glad.mp3',
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  end: 'sfx/end.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { foot: 3 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
