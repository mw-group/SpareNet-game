// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/more-or-less.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  crayon: 'sfx/crayon.wav',
  pop1: 'sfx/pop1.wav',
  pop2: 'sfx/pop2.wav',
  close: 'sfx/close.wav',
  other: 'sfx/other.wav',
  tick: 'sfx/tick.wav',
  wipe: 'sfx/wipe.wav',
  undo: 'sfx/undo.wav',
  heart: 'sfx/heart.wav',
  join: 'sfx/join.wav',
  right: 'sfx/right.mp3',
  turn: 'sfx/turn.mp3',
  over: 'sfx/over.mp3',
  all: 'sfx/all.mp3',
  win: 'sfx/win.mp3',
};
export const MUSIC: Record<string, string> = {
  kitchen: 'sfx/kitchen.mp3',
  scribble: 'sfx/scribble.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'pop': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
