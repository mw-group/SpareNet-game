// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/small-weather.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  move: 'sfx/move.wav',
  nope: 'sfx/nope.wav',
  page1: 'sfx/page1.wav',
  page2: 'sfx/page2.wav',
  page3: 'sfx/page3.wav',
  poke1: 'sfx/poke1.wav',
  poke2: 'sfx/poke2.wav',
  poke3: 'sfx/poke3.wav',
  eat1: 'sfx/eat1.wav',
  eat2: 'sfx/eat2.wav',
  eat3: 'sfx/eat3.wav',
  catch1: 'sfx/catch1.wav',
  catch2: 'sfx/catch2.wav',
  catch3: 'sfx/catch3.wav',
  purr1: 'sfx/purr1.mp3',
  purr2: 'sfx/purr2.mp3',
  pling: 'sfx/pling.mp3',
  granted: 'sfx/granted.mp3',
  keep: 'sfx/keep.mp3',
  night: 'sfx/night.mp3',
  morning: 'sfx/morning.mp3',
  grow: 'sfx/grow.mp3',
  form: 'sfx/form.mp3',
  wind: 'sfx/wind.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  home: 'sfx/home.mp3',
  walk: 'sfx/walk.mp3',
  last: 'sfx/last.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'page': 3, 'poke': 3, 'purr': 2, 'eat': 3, 'catch': 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
