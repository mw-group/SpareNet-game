// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/rumble-alley.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  drop1: 'sfx/drop1.wav',
  drop2: 'sfx/drop2.wav',
  drop3: 'sfx/drop3.wav',
  roll: 'sfx/roll.wav',
  pin1: 'sfx/pin1.wav',
  pin2: 'sfx/pin2.wav',
  pin3: 'sfx/pin3.wav',
  pin4: 'sfx/pin4.wav',
  pin5: 'sfx/pin5.wav',
  turn: 'sfx/turn.mp3',
  gutter1: 'sfx/gutter1.mp3',
  gutter2: 'sfx/gutter2.mp3',
  crash1: 'sfx/crash1.mp3',
  crash2: 'sfx/crash2.mp3',
  crash3: 'sfx/crash3.mp3',
  thud1: 'sfx/thud1.mp3',
  thud2: 'sfx/thud2.mp3',
  sweep: 'sfx/sweep.mp3',
  set: 'sfx/set.mp3',
  strike: 'sfx/strike.mp3',
  more1: 'sfx/more1.mp3',
  more2: 'sfx/more2.mp3',
  more3: 'sfx/more3.mp3',
  spare: 'sfx/spare.mp3',
  open: 'sfx/open.mp3',
  split: 'sfx/split.mp3',
  win: 'sfx/win.mp3',
  end: 'sfx/end.mp3',
};
export const MUSIC: Record<string, string> = {
  lobby: 'sfx/lobby.mp3',
  warm: 'sfx/warm.mp3',
  night: 'sfx/night.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { drop: 3, gutter: 2, pin: 5, crash: 3, thud: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
