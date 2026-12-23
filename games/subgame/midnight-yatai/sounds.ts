// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/midnight-yatai.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  swap1: 'sfx/swap1.wav',
  swap2: 'sfx/swap2.wav',
  swap3: 'sfx/swap3.wav',
  land1: 'sfx/land1.wav',
  land2: 'sfx/land2.wav',
  land3: 'sfx/land3.wav',
  land4: 'sfx/land4.wav',
  match1: 'sfx/match1.wav',
  match2: 'sfx/match2.wav',
  match3: 'sfx/match3.wav',
  match4: 'sfx/match4.wav',
  match5: 'sfx/match5.wav',
  collect1: 'sfx/collect1.wav',
  collect2: 'sfx/collect2.wav',
  collect3: 'sfx/collect3.wav',
  skewer: 'sfx/skewer.wav',
  ice1: 'sfx/ice1.wav',
  ice2: 'sfx/ice2.wav',
  crate1: 'sfx/crate1.wav',
  crate2: 'sfx/crate2.wav',
  match6: 'sfx/match6.mp3',
  special: 'sfx/special.mp3',
  ember: 'sfx/ember.mp3',
  pot: 'sfx/pot.mp3',
  goal: 'sfx/goal.mp3',
  serve: 'sfx/serve.mp3',
  shuffle: 'sfx/shuffle.mp3',
  star1: 'sfx/star1.mp3',
  star2: 'sfx/star2.mp3',
  star3: 'sfx/star3.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  night: 'sfx/night.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { swap: 3, land: 4, collect: 3, ice: 2, crate: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
