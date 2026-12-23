// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/clockwork-chick.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  select: 'sfx/select.wav',
  jump1: 'sfx/jump1.wav',
  jump2: 'sfx/jump2.wav',
  jump3: 'sfx/jump3.wav',
  land1: 'sfx/land1.wav',
  land2: 'sfx/land2.wav',
  land3: 'sfx/land3.wav',
  pound: 'sfx/pound.wav',
  stomp1: 'sfx/stomp1.wav',
  stomp2: 'sfx/stomp2.wav',
  flip: 'sfx/flip.wav',
  spin: 'sfx/spin.wav',
  gear1: 'sfx/gear1.wav',
  gear2: 'sfx/gear2.wav',
  hurt: 'sfx/hurt.wav',
  crate1: 'sfx/crate1.wav',
  crate2: 'sfx/crate2.wav',
  paper: 'sfx/paper.wav',
  roll: 'sfx/roll.wav',
  wings: 'sfx/wings.mp3',
  key: 'sfx/key.mp3',
  heart: 'sfx/heart.mp3',
  boing: 'sfx/boing.mp3',
  sweeper1: 'sfx/sweeper1.mp3',
  sweeper2: 'sfx/sweeper2.mp3',
  clock: 'sfx/clock.mp3',
  win: 'sfx/win.mp3',
  fail: 'sfx/fail.mp3',
};
export const MUSIC: Record<string, string> = {
  shelf: 'sfx/shelf.mp3',
  belt: 'sfx/belt.mp3',
  tower: 'sfx/tower.mp3',
  chase: 'sfx/chase.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { jump: 3, land: 3, stomp: 2, gear: 2, crate: 2, sweeper: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
