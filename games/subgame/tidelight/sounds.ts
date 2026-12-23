// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/tidelight.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  light1: 'sfx/light1.wav',
  light2: 'sfx/light2.wav',
  light3: 'sfx/light3.wav',
  light4: 'sfx/light4.wav',
  light5: 'sfx/light5.wav',
  light6: 'sfx/light6.wav',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  step4: 'sfx/step4.wav',
  jump1: 'sfx/jump1.wav',
  jump2: 'sfx/jump2.wav',
  slide: 'sfx/slide.wav',
  hit: 'sfx/hit.wav',
  pop: 'sfx/pop.wav',
  tap: 'sfx/tap.wav',
  splash: 'sfx/splash.mp3',
  gift: 'sfx/gift.mp3',
  ready: 'sfx/ready.mp3',
  lamp: 'sfx/lamp.mp3',
  goal: 'sfx/goal.mp3',
  wave: 'sfx/wave.mp3',
};
export const MUSIC: Record<string, string> = {
  shore: 'sfx/shore.mp3',
  run: 'sfx/run.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { step: 4, jump: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
