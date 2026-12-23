// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/paper-boats.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  ready: 'sfx/ready.wav',
  row1: 'sfx/row1.wav',
  row2: 'sfx/row2.wav',
  row3: 'sfx/row3.wav',
  row4: 'sfx/row4.wav',
  pad1: 'sfx/pad1.wav',
  pad2: 'sfx/pad2.wav',
  knock1: 'sfx/knock1.wav',
  knock2: 'sfx/knock2.wav',
  knock3: 'sfx/knock3.wav',
  knock4: 'sfx/knock4.wav',
  quack1: 'sfx/quack1.wav',
  quack2: 'sfx/quack2.wav',
  quack3: 'sfx/quack3.wav',
  up: 'sfx/up.wav',
  down: 'sfx/down.wav',
  go: 'sfx/go.mp3',
  bump1: 'sfx/bump1.mp3',
  bump2: 'sfx/bump2.mp3',
  bump3: 'sfx/bump3.mp3',
  splash1: 'sfx/splash1.mp3',
  splash2: 'sfx/splash2.mp3',
  glide: 'sfx/glide.mp3',
  dry: 'sfx/dry.mp3',
  win: 'sfx/win.mp3',
  end: 'sfx/end.mp3',
};
export const MUSIC: Record<string, string> = {
  garden: 'sfx/garden.mp3',
  stream: 'sfx/stream.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { row: 4, bump: 3, splash: 2, pad: 2, knock: 4, quack: 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
