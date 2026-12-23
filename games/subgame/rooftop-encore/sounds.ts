// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/rooftop-encore.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  press1: 'sfx/press1.wav',
  press2: 'sfx/press2.wav',
  press3: 'sfx/press3.wav',
  press4: 'sfx/press4.wav',
  press5: 'sfx/press5.wav',
  press6: 'sfx/press6.wav',
  press7: 'sfx/press7.wav',
  press8: 'sfx/press8.wav',
  slip: 'sfx/slip.wav',
  good: 'sfx/good.wav',
  fair: 'sfx/fair.wav',
  miss: 'sfx/miss.wav',
  count: 'sfx/count.wav',
  pick: 'sfx/pick.wav',
  okay: 'sfx/okay.wav',
  back: 'sfx/back.wav',
  perfect1: 'sfx/perfect1.mp3',
  perfect2: 'sfx/perfect2.mp3',
  perfect3: 'sfx/perfect3.mp3',
  streak1: 'sfx/streak1.mp3',
  streak2: 'sfx/streak2.mp3',
  streak3: 'sfx/streak3.mp3',
  streak4: 'sfx/streak4.mp3',
  cheer1: 'sfx/cheer1.mp3',
  cheer2: 'sfx/cheer2.mp3',
  finish: 'sfx/finish.mp3',
  star: 'sfx/star.mp3',
};
export const MUSIC: Record<string, string> = {
  skyline: 'sfx/skyline.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'press': 8, 'perfect': 3, 'streak': 4, 'cheer': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
