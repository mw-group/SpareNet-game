// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/tide-cards.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  take1: 'sfx/take1.wav',
  take2: 'sfx/take2.wav',
  take3: 'sfx/take3.wav',
  turn1: 'sfx/turn1.wav',
  turn2: 'sfx/turn2.wav',
  undo: 'sfx/undo.wav',
  splash: 'sfx/splash.wav',
  up1: 'sfx/up1.mp3',
  up2: 'sfx/up2.mp3',
  down1: 'sfx/down1.mp3',
  down2: 'sfx/down2.mp3',
  bucket: 'sfx/bucket.mp3',
  star: 'sfx/star.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  beach: 'sfx/beach.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { take: 3, turn: 2, up: 2, down: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
