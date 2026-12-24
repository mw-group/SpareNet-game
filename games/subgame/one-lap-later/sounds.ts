// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  shoot1: 'sfx/shoot1.wav',
  shoot2: 'sfx/shoot2.wav',
  shoot3: 'sfx/shoot3.wav',
  hot: 'sfx/hot.wav',
  red: 'sfx/red.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  pop1: 'sfx/pop1.wav',
  pop2: 'sfx/pop2.wav',
  pop3: 'sfx/pop3.wav',
  pop4: 'sfx/pop4.wav',
  clang: 'sfx/clang.wav',
  gulp: 'sfx/gulp.wav',
  crack: 'sfx/crack.mp3',
  jump1: 'sfx/jump1.wav',
  jump2: 'sfx/jump2.wav',
  thump: 'sfx/thump.wav',
  near: 'sfx/near.wav',
  ouch1: 'sfx/ouch1.wav',
  ouch2: 'sfx/ouch2.wav',
  ouch3: 'sfx/ouch3.wav',
  eaten: 'sfx/eaten.mp3',
  catch1: 'sfx/catch1.wav',
  catch2: 'sfx/catch2.wav',
  plop: 'sfx/plop.wav',
  heal: 'sfx/heal.mp3',
  wave: 'sfx/wave.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
  badge: 'sfx/badge.mp3',
  buy: 'sfx/buy.wav',
  bigdead: 'sfx/bigdead.mp3',
  split: 'sfx/split.wav',
  change: 'sfx/change.mp3',
};
export const MUSIC: Record<string, string> = {
  song: 'sfx/song.mp3',
  boss: 'sfx/boss.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { shoot: 3, hit: 3, pop: 4, jump: 2, ouch: 3, catch: 2 };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
