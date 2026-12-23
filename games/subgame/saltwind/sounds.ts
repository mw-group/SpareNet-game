// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/saltwind.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  engine: 'sfx/engine.wav',
  wind: 'sfx/wind.wav',
  rain: 'sfx/rain.wav',
  radio1: 'sfx/radio1.wav',
  radio2: 'sfx/radio2.wav',
  stall: 'sfx/stall.wav',
  chirp1: 'sfx/chirp1.wav',
  chirp2: 'sfx/chirp2.wav',
  ring: 'sfx/ring.mp3',
  flaps: 'sfx/flaps.mp3',
  thump: 'sfx/thump.mp3',
  step: 'sfx/step.mp3',
  stop: 'sfx/stop.mp3',
  drop: 'sfx/drop.mp3',
  chute: 'sfx/chute.mp3',
  balloon: 'sfx/balloon.mp3',
  splash: 'sfx/splash.mp3',
  crash: 'sfx/crash.mp3',
  boom: 'sfx/boom.mp3',
  star: 'sfx/star.mp3',
  win: 'sfx/win.mp3',
  oh: 'sfx/oh.mp3',
};
export const MUSIC: Record<string, string> = {
  club: 'sfx/club.mp3',
  sky: 'sfx/sky.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { radio: 2, chirp: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
