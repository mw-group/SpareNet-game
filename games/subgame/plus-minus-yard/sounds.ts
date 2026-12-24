// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  plus1: 'sfx/plus1.wav',
  plus2: 'sfx/plus2.wav',
  minus1: 'sfx/minus1.wav',
  minus2: 'sfx/minus2.wav',
  fly1: 'sfx/fly1.wav',
  fly2: 'sfx/fly2.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  mid1: 'sfx/mid1.wav',
  mid2: 'sfx/mid2.wav',
  mid3: 'sfx/mid3.wav',
  big1: 'sfx/big1.wav',
  big2: 'sfx/big2.mp3',
  boing: 'sfx/boing.mp3',
  dead1: 'sfx/dead1.mp3',
  dead2: 'sfx/dead2.mp3',
  dead3: 'sfx/dead3.mp3',
  bigdead: 'sfx/bigdead.mp3',
  gate: 'sfx/gate.mp3',
  near: 'sfx/near.wav',
  spill: 'sfx/spill.mp3',
  flip: 'sfx/flip.mp3',
  earth: 'sfx/earth.mp3',
  steal: 'sfx/steal.mp3',
  wave: 'sfx/wave.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
  star: 'sfx/star.mp3',
  buy: 'sfx/buy.mp3',
};
export const MUSIC: Record<string, string> = { song: 'sfx/song.mp3', boss: 'sfx/boss.mp3' };

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { plus: 2, minus: 2, fly: 2, hit: 3, mid: 3, big: 2, dead: 3 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
