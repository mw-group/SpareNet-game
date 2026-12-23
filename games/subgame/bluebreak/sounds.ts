// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/bluebreak.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  shot1: 'sfx/shot1.wav',
  shot2: 'sfx/shot2.wav',
  shot3: 'sfx/shot3.wav',
  shot4: 'sfx/shot4.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  hit4: 'sfx/hit4.wav',
  pop1: 'sfx/pop1.wav',
  pop2: 'sfx/pop2.wav',
  pop3: 'sfx/pop3.wav',
  pop4: 'sfx/pop4.wav',
  spray1: 'sfx/spray1.wav',
  spray2: 'sfx/spray2.wav',
  spray3: 'sfx/spray3.wav',
  graze1: 'sfx/graze1.wav',
  graze2: 'sfx/graze2.wav',
  graze3: 'sfx/graze3.wav',
  sun1: 'sfx/sun1.wav',
  sun2: 'sfx/sun2.wav',
  sun3: 'sfx/sun3.wav',
  power: 'sfx/power.wav',
  crash1: 'sfx/crash1.mp3',
  crash2: 'sfx/crash2.mp3',
  gift: 'sfx/gift.mp3',
  bomb: 'sfx/bomb.mp3',
  ouch: 'sfx/ouch.mp3',
  warn: 'sfx/warn.mp3',
  shift: 'sfx/shift.mp3',
  fall: 'sfx/fall.mp3',
  clear: 'sfx/clear.mp3',
  over: 'sfx/over.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  sky1: 'sfx/sky1.mp3',
  sky2: 'sfx/sky2.mp3',
  sky3: 'sfx/sky3.mp3',
  sky4: 'sfx/sky4.mp3',
  boss: 'sfx/boss.mp3',
  last: 'sfx/last.mp3',
  blue: 'sfx/blue.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'shot': 4, 'hit': 4, 'pop': 4, 'crash': 2, 'spray': 3, 'graze': 3, 'sun': 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
