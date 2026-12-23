// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/magpie-bridge.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  move1: 'sfx/move1.wav',
  move2: 'sfx/move2.wav',
  move3: 'sfx/move3.wav',
  turn1: 'sfx/turn1.wav',
  turn2: 'sfx/turn2.wav',
  turn3: 'sfx/turn3.wav',
  land1: 'sfx/land1.wav',
  land2: 'sfx/land2.wav',
  land3: 'sfx/land3.wav',
  drop: 'sfx/drop.wav',
  bridge1: 'sfx/bridge1.mp3',
  bridge2: 'sfx/bridge2.mp3',
  bridge3: 'sfx/bridge3.mp3',
  bridge4: 'sfx/bridge4.mp3',
  birds: 'sfx/birds.mp3',
  cloud: 'sfx/cloud.mp3',
  moon: 'sfx/moon.mp3',
  faster: 'sfx/faster.mp3',
  star1: 'sfx/star1.mp3',
  star2: 'sfx/star2.mp3',
  star3: 'sfx/star3.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  river: 'sfx/river.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { move: 3, turn: 3, land: 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
