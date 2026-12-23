// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/snowball-run.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  wood1: 'sfx/wood1.wav',
  wood2: 'sfx/wood2.wav',
  wood3: 'sfx/wood3.wav',
  dent1: 'sfx/dent1.wav',
  dent2: 'sfx/dent2.wav',
  bell1: 'sfx/bell1.mp3',
  bell2: 'sfx/bell2.mp3',
  bell3: 'sfx/bell3.mp3',
  bell4: 'sfx/bell4.mp3',
  bell5: 'sfx/bell5.mp3',
  bell6: 'sfx/bell6.mp3',
  gold: 'sfx/gold.mp3',
  ice1: 'sfx/ice1.mp3',
  ice2: 'sfx/ice2.mp3',
  burst: 'sfx/burst.mp3',
  grow: 'sfx/grow.mp3',
  star: 'sfx/star.mp3',
  arrive: 'sfx/arrive.mp3',
  win: 'sfx/win.mp3',
  odd: 'sfx/odd.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  hut: 'sfx/hut.mp3',
  slope: 'sfx/slope.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { wood: 3, ice: 2, dent: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
