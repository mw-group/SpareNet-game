// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/six-sided-town.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  step4: 'sfx/step4.wav',
  push1: 'sfx/push1.wav',
  push2: 'sfx/push2.wav',
  push3: 'sfx/push3.wav',
  push4: 'sfx/push4.wav',
  bump1: 'sfx/bump1.wav',
  bump2: 'sfx/bump2.wav',
  bump3: 'sfx/bump3.wav',
  undo: 'sfx/undo.wav',
  over1: 'sfx/over1.mp3',
  over2: 'sfx/over2.mp3',
  over3: 'sfx/over3.mp3',
  slide: 'sfx/slide.mp3',
  splash: 'sfx/splash.mp3',
  open: 'sfx/open.mp3',
  shut: 'sfx/shut.mp3',
  home: 'sfx/home.mp3',
  win: 'sfx/win.mp3',
};
export const MUSIC: Record<string, string> = {
  town: 'sfx/town.mp3',
  sky: 'sfx/sky.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { step: 4, over: 3, push: 4, bump: 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
