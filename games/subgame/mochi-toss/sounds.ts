// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/mochi-toss.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  select: 'sfx/select.wav',
  move1: 'sfx/move1.wav',
  move2: 'sfx/move2.wav',
  throw1: 'sfx/throw1.wav',
  throw2: 'sfx/throw2.wav',
  stick1: 'sfx/stick1.wav',
  stick2: 'sfx/stick2.wav',
  stick3: 'sfx/stick3.wav',
  stick4: 'sfx/stick4.wav',
  creak2: 'sfx/creak2.wav',
  bump1: 'sfx/bump1.wav',
  bump2: 'sfx/bump2.wav',
  bump3: 'sfx/bump3.wav',
  undo: 'sfx/undo.wav',
  glue: 'sfx/glue.mp3',
  creak1: 'sfx/creak1.mp3',
  creak3: 'sfx/creak3.mp3',
  go: 'sfx/go.mp3',
  hint: 'sfx/hint.mp3',
  win: 'sfx/win.mp3',
  fail: 'sfx/fail.mp3',
};
export const MUSIC: Record<string, string> = {
  dusk: 'sfx/dusk.mp3',
  moon: 'sfx/moon.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { move: 2, throw: 2, stick: 4, creak: 3, bump: 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
