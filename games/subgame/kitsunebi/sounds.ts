// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/kitsunebi.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  select: 'sfx/select.wav',
  jump1: 'sfx/jump1.wav',
  jump2: 'sfx/jump2.wav',
  jump3: 'sfx/jump3.wav',
  land1: 'sfx/land1.wav',
  land2: 'sfx/land2.wav',
  land3: 'sfx/land3.wav',
  fly1: 'sfx/fly1.wav',
  fly2: 'sfx/fly2.wav',
  fly3: 'sfx/fly3.wav',
  fly4: 'sfx/fly4.wav',
  fly5: 'sfx/fly5.wav',
  stomp1: 'sfx/stomp1.wav',
  stomp2: 'sfx/stomp2.wav',
  hurt: 'sfx/hurt.wav',
  leap1: 'sfx/leap1.mp3',
  leap2: 'sfx/leap2.mp3',
  drum1: 'sfx/drum1.mp3',
  drum2: 'sfx/drum2.mp3',
  lamp: 'sfx/lamp.mp3',
  mask: 'sfx/mask.mp3',
  goal: 'sfx/goal.mp3',
  fail: 'sfx/fail.mp3',
};
export const MUSIC: Record<string, string> = {
  festival: 'sfx/festival.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { jump: 3, land: 3, leap: 2, stomp: 2, drum: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
