// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/train-yard.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  switch1: 'sfx/switch1.wav',
  switch2: 'sfx/switch2.wav',
  switch3: 'sfx/switch3.wav',
  red: 'sfx/red.wav',
  green: 'sfx/green.wav',
  waggon1: 'sfx/waggon1.wav',
  waggon2: 'sfx/waggon2.wav',
  waggon3: 'sfx/waggon3.wav',
  clock: 'sfx/clock.wav',
  train1: 'sfx/train1.mp3',
  train2: 'sfx/train2.mp3',
  train3: 'sfx/train3.mp3',
  home: 'sfx/home.mp3',
  wrong: 'sfx/wrong.mp3',
  crash: 'sfx/crash.mp3',
  star: 'sfx/star.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  yard: 'sfx/yard.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { switch: 3, train: 3, waggon: 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
