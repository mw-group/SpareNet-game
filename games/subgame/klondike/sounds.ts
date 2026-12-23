// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/klondike.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  lift1: 'sfx/lift1.wav',
  lift2: 'sfx/lift2.wav',
  lift3: 'sfx/lift3.wav',
  place1: 'sfx/place1.wav',
  place2: 'sfx/place2.wav',
  place3: 'sfx/place3.wav',
  place4: 'sfx/place4.wav',
  flip1: 'sfx/flip1.wav',
  flip2: 'sfx/flip2.wav',
  flip3: 'sfx/flip3.wav',
  draw1: 'sfx/draw1.wav',
  draw2: 'sfx/draw2.wav',
  draw3: 'sfx/draw3.wav',
  home: 'sfx/home.wav',
  nope: 'sfx/nope.wav',
  undo: 'sfx/undo.wav',
  hint: 'sfx/hint.wav',
  recycle: 'sfx/recycle.mp3',
  deal: 'sfx/deal.mp3',
  win: 'sfx/win.mp3',
};
export const MUSIC: Record<string, string> = {
  evening: 'sfx/evening.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'lift': 3, 'place': 4, 'flip': 3, 'draw': 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
