// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/blotter-rally.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  motor: 'sfx/motor.wav',
  skid: 'sfx/skid.wav',
  rough: 'sfx/rough.wav',
  count: 'sfx/count.wav',
  hop: 'sfx/hop.wav',
  land1: 'sfx/land1.wav',
  land2: 'sfx/land2.wav',
  charge1: 'sfx/charge1.wav',
  charge2: 'sfx/charge2.wav',
  charge3: 'sfx/charge3.wav',
  bump1: 'sfx/bump1.wav',
  bump2: 'sfx/bump2.wav',
  bump3: 'sfx/bump3.wav',
  wall1: 'sfx/wall1.wav',
  wall2: 'sfx/wall2.wav',
  parcel: 'sfx/parcel.wav',
  got: 'sfx/got.wav',
  eraser: 'sfx/eraser.wav',
  note: 'sfx/note.wav',
  ink: 'sfx/ink.wav',
  clip: 'sfx/clip.wav',
  bubble: 'sfx/bubble.wav',
  pop: 'sfx/pop.wav',
  score: 'sfx/score.wav',
  pass: 'sfx/pass.wav',
  join: 'sfx/join.wav',
  go: 'sfx/go.mp3',
  burst: 'sfx/burst.mp3',
  plane: 'sfx/plane.mp3',
  band: 'sfx/band.mp3',
  key: 'sfx/key.mp3',
  hit: 'sfx/hit.mp3',
  lap: 'sfx/lap.mp3',
  last: 'sfx/last.mp3',
  win: 'sfx/win.mp3',
  done: 'sfx/done.mp3',
};
export const MUSIC: Record<string, string> = {
  drawer: 'sfx/drawer.mp3',
  morning: 'sfx/morning.mp3',
  journey: 'sfx/journey.mp3',
  midnight: 'sfx/midnight.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'land': 2, 'bump': 3, 'wall': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
