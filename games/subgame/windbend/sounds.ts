// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/windbend.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  engine: 'sfx/engine.wav',
  wind: 'sfx/wind.wav',
  tyre: 'sfx/tyre.wav',
  gravel: 'sfx/gravel.wav',
  rain: 'sfx/rain.wav',
  gear: 'sfx/gear.wav',
  count: 'sfx/count.wav',
  jump: 'sfx/jump.wav',
  land1: 'sfx/land1.wav',
  land2: 'sfx/land2.wav',
  touch1: 'sfx/touch1.wav',
  touch2: 'sfx/touch2.wav',
  wall1: 'sfx/wall1.wav',
  wall2: 'sfx/wall2.wav',
  pass1: 'sfx/pass1.wav',
  pass2: 'sfx/pass2.wav',
  go: 'sfx/go.mp3',
  burst: 'sfx/burst.mp3',
  draft: 'sfx/draft.mp3',
  stunt: 'sfx/stunt.mp3',
  crash: 'sfx/crash.mp3',
  up: 'sfx/up.mp3',
  lap: 'sfx/lap.mp3',
  last: 'sfx/last.mp3',
  win: 'sfx/win.mp3',
  done: 'sfx/done.mp3',
  join: 'sfx/join.mp3',
};
export const MUSIC: Record<string, string> = {
  garage: 'sfx/garage.mp3',
  sun: 'sfx/sun.mp3',
  mist: 'sfx/mist.mp3',
  night: 'sfx/night.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { land: 2, touch: 2, wall: 2, pass: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
