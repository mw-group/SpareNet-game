// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/glass-acre.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  earth: 'sfx/earth.wav',
  sand: 'sfx/sand.wav',
  stone: 'sfx/stone.wav',
  water: 'sfx/water.wav',
  rain: 'sfx/rain.wav',
  dig1: 'sfx/dig1.wav',
  dig2: 'sfx/dig2.wav',
  dig3: 'sfx/dig3.wav',
  dig4: 'sfx/dig4.wav',
  seed1: 'sfx/seed1.wav',
  seed2: 'sfx/seed2.wav',
  seed3: 'sfx/seed3.wav',
  seed4: 'sfx/seed4.wav',
  sprout1: 'sfx/sprout1.wav',
  sprout2: 'sfx/sprout2.wav',
  sprout3: 'sfx/sprout3.wav',
  sprout4: 'sfx/sprout4.wav',
  no: 'sfx/no.wav',
  back: 'sfx/back.wav',
  page: 'sfx/page.wav',
  build1: 'sfx/build1.mp3',
  build2: 'sfx/build2.mp3',
  came1: 'sfx/came1.mp3',
  came2: 'sfx/came2.mp3',
  came3: 'sfx/came3.mp3',
  new: 'sfx/new.mp3',
  evening: 'sfx/evening.mp3',
};
export const MUSIC: Record<string, string> = {
  day: 'sfx/day.mp3',
  night: 'sfx/night.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'dig': 4, 'seed': 4, 'sprout': 4, 'build': 2, 'came': 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
