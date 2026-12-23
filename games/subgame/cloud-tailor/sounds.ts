// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/cloud-tailor.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  cloth1: 'sfx/cloth1.wav',
  cloth2: 'sfx/cloth2.wav',
  cloth3: 'sfx/cloth3.wav',
  cloth4: 'sfx/cloth4.wav',
  wear1: 'sfx/wear1.wav',
  wear2: 'sfx/wear2.wav',
  wear3: 'sfx/wear3.wav',
  off: 'sfx/off.wav',
  word1: 'sfx/word1.wav',
  word2: 'sfx/word2.wav',
  word3: 'sfx/word3.wav',
  button: 'sfx/button.wav',
  glad: 'sfx/glad.mp3',
  lift: 'sfx/lift.mp3',
  photo: 'sfx/photo.mp3',
  gift: 'sfx/gift.mp3',
};
export const MUSIC: Record<string, string> = {
  shop: 'sfx/shop.mp3',
  out: 'sfx/out.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'cloth': 4, 'wear': 3, 'word': 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
