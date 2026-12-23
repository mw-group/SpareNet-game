// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/lantern-drums.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  skin1: 'sfx/skin1.wav',
  skin2: 'sfx/skin2.wav',
  skin3: 'sfx/skin3.wav',
  rim1: 'sfx/rim1.wav',
  rim2: 'sfx/rim2.wav',
  rim3: 'sfx/rim3.wav',
  both: 'sfx/both.wav',
  glow1: 'sfx/glow1.wav',
  glow2: 'sfx/glow2.wav',
  glow3: 'sfx/glow3.wav',
  slip1: 'sfx/slip1.wav',
  slip2: 'sfx/slip2.wav',
  streak: 'sfx/streak.wav',
  tick: 'sfx/tick.wav',
  tap: 'sfx/tap.wav',
  choose: 'sfx/choose.wav',
  lamp1: 'sfx/lamp1.wav',
  lamp2: 'sfx/lamp2.wav',
  lamp3: 'sfx/lamp3.wav',
  finish: 'sfx/finish.mp3',
};
export const MUSIC: Record<string, string> = {
  firstlight: 'sfx/firstlight.mp3',
  evening: 'sfx/evening.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'skin': 3, 'rim': 3, 'glow': 3, 'slip': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
