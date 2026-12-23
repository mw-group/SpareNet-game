// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/bathhouse-rally.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  hit4: 'sfx/hit4.wav',
  brush1: 'sfx/brush1.wav',
  brush2: 'sfx/brush2.wav',
  brush3: 'sfx/brush3.wav',
  smash1: 'sfx/smash1.wav',
  smash2: 'sfx/smash2.wav',
  bounce1: 'sfx/bounce1.wav',
  bounce2: 'sfx/bounce2.wav',
  bounce3: 'sfx/bounce3.wav',
  bounce4: 'sfx/bounce4.wav',
  net1: 'sfx/net1.wav',
  net2: 'sfx/net2.wav',
  edge: 'sfx/edge.wav',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  step4: 'sfx/step4.wav',
  whoosh: 'sfx/whoosh.wav',
  toss: 'sfx/toss.wav',
  perfect1: 'sfx/perfect1.wav',
  perfect2: 'sfx/perfect2.wav',
  perfect3: 'sfx/perfect3.wav',
  floor1: 'sfx/floor1.mp3',
  floor2: 'sfx/floor2.mp3',
  point: 'sfx/point.mp3',
  lost: 'sfx/lost.mp3',
  rally: 'sfx/rally.mp3',
  match: 'sfx/match.mp3',
  win: 'sfx/win.mp3',
  end: 'sfx/end.mp3',
};
export const MUSIC: Record<string, string> = {
  lobby: 'sfx/lobby.mp3',
  warm: 'sfx/warm.mp3',
  deep: 'sfx/deep.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'hit': 4, 'brush': 3, 'smash': 2, 'bounce': 4, 'net': 2, 'floor': 2, 'step': 4 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
