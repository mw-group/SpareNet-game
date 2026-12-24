// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  lift1: 'sfx/lift1.wav',
  lift2: 'sfx/lift2.wav',
  down1: 'sfx/down1.wav',
  down2: 'sfx/down2.wav',
  drop1: 'sfx/drop1.wav',
  drop2: 'sfx/drop2.wav',
  in: 'sfx/in.wav',
  home: 'sfx/home.wav',
  wrong: 'sfx/wrong.wav',
  grass1: 'sfx/grass1.wav',
  grass2: 'sfx/grass2.wav',
  hole: 'sfx/hole.wav',
  meow: 'sfx/meow.mp3',
  soap: 'sfx/soap.wav',
  rain: 'sfx/rain.wav',
  wind: 'sfx/wind.wav',
  bell: 'sfx/bell.mp3',
  won: 'sfx/won.mp3',
  lost: 'sfx/lost.mp3',
  gold: 'sfx/gold.mp3',
  buy: 'sfx/buy.wav',
  talk1: 'sfx/talk1.wav',
  talk2: 'sfx/talk2.wav',
  talk3: 'sfx/talk3.wav',
  again: 'sfx/again.wav',
};
export const MUSIC: Record<string, string> = {
  song: 'sfx/song.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { lift: 2, down: 2, drop: 2, grass: 2, talk: 3 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
