// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/ebb-court.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  sea: 'sfx/sea.wav',
  pass1: 'sfx/pass1.wav',
  pass2: 'sfx/pass2.wav',
  pass3: 'sfx/pass3.wav',
  set1: 'sfx/set1.wav',
  set2: 'sfx/set2.wav',
  set3: 'sfx/set3.wav',
  spike1: 'sfx/spike1.wav',
  spike2: 'sfx/spike2.wav',
  spike3: 'sfx/spike3.wav',
  serve: 'sfx/serve.wav',
  toss: 'sfx/toss.wav',
  block1: 'sfx/block1.wav',
  block2: 'sfx/block2.wav',
  net: 'sfx/net.wav',
  sand1: 'sfx/sand1.wav',
  sand2: 'sfx/sand2.wav',
  sand3: 'sfx/sand3.wav',
  jump1: 'sfx/jump1.wav',
  jump2: 'sfx/jump2.wav',
  perfect: 'sfx/perfect.wav',
  dive1: 'sfx/dive1.mp3',
  dive2: 'sfx/dive2.mp3',
  point: 'sfx/point.mp3',
  lost: 'sfx/lost.mp3',
  match: 'sfx/match.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
  join: 'sfx/join.mp3',
};
export const MUSIC: Record<string, string> = {
  beach: 'sfx/beach.mp3',
  day: 'sfx/day.mp3',
  dusk: 'sfx/dusk.mp3',
  night: 'sfx/night.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'pass': 3, 'set': 3, 'spike': 3, 'block': 2, 'sand': 3, 'jump': 2, 'dive': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
