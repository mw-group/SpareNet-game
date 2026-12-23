// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/toybox-golf.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  wall1: 'sfx/wall1.wav',
  wall2: 'sfx/wall2.wav',
  wall3: 'sfx/wall3.wav',
  wall4: 'sfx/wall4.wav',
  drum1: 'sfx/drum1.wav',
  drum2: 'sfx/drum2.wav',
  wet: 'sfx/wet.wav',
  honey: 'sfx/honey.wav',
  cling: 'sfx/cling.wav',
  stick: 'sfx/stick.wav',
  dry: 'sfx/dry.wav',
  magnet: 'sfx/magnet.wav',
  door: 'sfx/door.mp3',
  pipe: 'sfx/pipe.mp3',
  pit: 'sfx/pit.mp3',
  cup: 'sfx/cup.mp3',
  star: 'sfx/star.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  toys: 'sfx/toys.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { hit: 3, wall: 4, drum: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
