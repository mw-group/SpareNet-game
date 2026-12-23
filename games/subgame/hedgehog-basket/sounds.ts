// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/hedgehog-basket.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  leaf1: 'sfx/leaf1.wav',
  leaf2: 'sfx/leaf2.wav',
  leaf3: 'sfx/leaf3.wav',
  leaf4: 'sfx/leaf4.wav',
  pick1: 'sfx/pick1.wav',
  pick2: 'sfx/pick2.wav',
  sign1: 'sfx/sign1.wav',
  sign2: 'sfx/sign2.wav',
  unsign: 'sfx/unsign.wav',
  sweep: 'sfx/sweep.mp3',
  ouch: 'sfx/ouch.mp3',
  hint: 'sfx/hint.mp3',
  star: 'sfx/star.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  forest: 'sfx/forest.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { leaf: 4, pick: 2, sign: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
