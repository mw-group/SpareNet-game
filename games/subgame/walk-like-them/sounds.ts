// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  away: 'sfx/away.wav',
  bell: 'sfx/bell.mp3',
  bow: 'sfx/bow.wav',
  buy: 'sfx/buy.wav',
  call: 'sfx/call.wav',
  chain: 'sfx/chain.wav',
  drum: 'sfx/drum.wav',
  lift: 'sfx/lift.wav',
  look: 'sfx/look.mp3',
  nope: 'sfx/nope.wav',
  other: 'sfx/other.wav',
  page: 'sfx/page.wav',
  petal: 'sfx/petal.wav',
  rice: 'sfx/rice.wav',
  right: 'sfx/right.wav',
  say: 'sfx/say.wav',
  sit: 'sfx/sit.wav',
  sneeze: 'sfx/sneeze.wav',
  song: 'sfx/song.wav',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  tap: 'sfx/tap.wav',
  turn: 'sfx/turn.wav',
  water: 'sfx/water.wav',
  won: 'sfx/won.mp3',
};
export const MUSIC: Record<string, string> = { home: 'sfx/home.mp3' };

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { step: 3 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
