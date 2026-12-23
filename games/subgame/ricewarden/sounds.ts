// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/ricewarden.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  no: 'sfx/no.wav',
  gateup1: 'sfx/gateup1.wav',
  gateup2: 'sfx/gateup2.wav',
  gateup3: 'sfx/gateup3.wav',
  gatedown1: 'sfx/gatedown1.wav',
  gatedown2: 'sfx/gatedown2.wav',
  gatedown3: 'sfx/gatedown3.wav',
  jam: 'sfx/jam.wav',
  splash1: 'sfx/splash1.wav',
  splash2: 'sfx/splash2.wav',
  splash3: 'sfx/splash3.wav',
  splash4: 'sfx/splash4.wav',
  shot1: 'sfx/shot1.wav',
  shot2: 'sfx/shot2.wav',
  shot3: 'sfx/shot3.wav',
  quack1: 'sfx/quack1.wav',
  quack2: 'sfx/quack2.wav',
  quack3: 'sfx/quack3.wav',
  washed1: 'sfx/washed1.wav',
  washed2: 'sfx/washed2.wav',
  washed3: 'sfx/washed3.wav',
  washed4: 'sfx/washed4.wav',
  washed5: 'sfx/washed5.wav',
  beaten1: 'sfx/beaten1.wav',
  beaten2: 'sfx/beaten2.wav',
  beaten3: 'sfx/beaten3.wav',
  beaten4: 'sfx/beaten4.wav',
  eat1: 'sfx/eat1.wav',
  eat2: 'sfx/eat2.wav',
  eat3: 'sfx/eat3.wav',
  sell: 'sfx/sell.wav',
  star: 'sfx/star.wav',
  knock1: 'sfx/knock1.mp3',
  knock2: 'sfx/knock2.mp3',
  knock3: 'sfx/knock3.mp3',
  build: 'sfx/build.mp3',
  better: 'sfx/better.mp3',
  wither: 'sfx/wither.mp3',
  wave: 'sfx/wave.mp3',
  clear: 'sfx/clear.mp3',
  won: 'sfx/won.mp3',
  lost: 'sfx/lost.mp3',
};
export const MUSIC: Record<string, string> = {
  calm: 'sfx/calm.mp3',
  busy: 'sfx/busy.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'gateup': 3, 'gatedown': 3, 'splash': 4, 'shot': 3, 'knock': 3, 'quack': 3, 'washed': 5, 'beaten': 4, 'eat': 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
