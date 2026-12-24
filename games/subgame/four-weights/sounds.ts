// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  say1: 'sfx/say1.wav',
  say2: 'sfx/say2.wav',
  say3: 'sfx/say3.wav',
  iron: 'sfx/iron.wav',
  drop: 'sfx/drop.wav',
  gate: 'sfx/gate.mp3',
  step: 'sfx/step.wav',
  rice: 'sfx/rice.wav',
  still: 'sfx/still.wav',
  glad: 'sfx/glad.mp3',
  coin: 'sfx/coin.wav',
  page: 'sfx/page.wav',
  tick: 'sfx/tick.wav',
  won: 'sfx/won.mp3',
  lost: 'sfx/lost.mp3',
  buy: 'sfx/buy.wav',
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
