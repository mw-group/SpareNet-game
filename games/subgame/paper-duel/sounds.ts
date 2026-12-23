// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/paper-duel.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  draw1: 'sfx/draw1.wav',
  draw2: 'sfx/draw2.wav',
  draw3: 'sfx/draw3.wav',
  draw4: 'sfx/draw4.wav',
  pick1: 'sfx/pick1.wav',
  pick2: 'sfx/pick2.wav',
  play1: 'sfx/play1.wav',
  play2: 'sfx/play2.wav',
  fold1: 'sfx/fold1.wav',
  fold2: 'sfx/fold2.wav',
  crease: 'sfx/crease.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  hit4: 'sfx/hit4.wav',
  smash: 'sfx/smash.wav',
  hurt: 'sfx/hurt.wav',
  block1: 'sfx/block1.wav',
  block2: 'sfx/block2.wav',
  guard: 'sfx/guard.wav',
  stick: 'sfx/stick.wav',
  cut: 'sfx/cut.wav',
  soak: 'sfx/soak.wav',
  tear: 'sfx/tear.wav',
  mend: 'sfx/mend.mp3',
  blow: 'sfx/blow.mp3',
  grow: 'sfx/grow.mp3',
  turn: 'sfx/turn.mp3',
  win: 'sfx/win.mp3',
  clear: 'sfx/clear.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  desk: 'sfx/desk.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { draw: 4, pick: 2, play: 2, fold: 2, hit: 4, block: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
