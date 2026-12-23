// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/sumlight.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  swing1: 'sfx/swing1.wav',
  swing2: 'sfx/swing2.wav',
  swing3: 'sfx/swing3.wav',
  throw1: 'sfx/throw1.wav',
  throw2: 'sfx/throw2.wav',
  throw3: 'sfx/throw3.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  clink: 'sfx/clink.wav',
  pop1: 'sfx/pop1.wav',
  pop2: 'sfx/pop2.wav',
  pop3: 'sfx/pop3.wav',
  spawn1: 'sfx/spawn1.wav',
  spawn2: 'sfx/spawn2.wav',
  split: 'sfx/split.wav',
  shoot1: 'sfx/shoot1.wav',
  shoot2: 'sfx/shoot2.wav',
  land: 'sfx/land.wav',
  ouch: 'sfx/ouch.wav',
  dodge: 'sfx/dodge.wav',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  step4: 'sfx/step4.wav',
  jump: 'sfx/jump.wav',
  pot1: 'sfx/pot1.wav',
  pot2: 'sfx/pot2.wav',
  spark1: 'sfx/spark1.wav',
  spark2: 'sfx/spark2.wav',
  spark3: 'sfx/spark3.wav',
  open: 'sfx/open.wav',
  door: 'sfx/door.wav',
  tap: 'sfx/tap.wav',
  move: 'sfx/move.wav',
  heal: 'sfx/heal.mp3',
  light: 'sfx/light.mp3',
  right: 'sfx/right.mp3',
  wrong: 'sfx/wrong.mp3',
  prize: 'sfx/prize.mp3',
  break: 'sfx/break.mp3',
  beam: 'sfx/beam.mp3',
  write: 'sfx/write.mp3',
  clear: 'sfx/clear.mp3',
  bossIn: 'sfx/bossIn.mp3',
  bossDown: 'sfx/bossDown.mp3',
  fall: 'sfx/fall.mp3',
  win: 'sfx/win.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  floor0: 'sfx/floor0.mp3',
  floor1: 'sfx/floor1.mp3',
  floor2: 'sfx/floor2.mp3',
  floor3: 'sfx/floor3.mp3',
  floor4: 'sfx/floor4.mp3',
  boss: 'sfx/boss.mp3',
  ending: 'sfx/ending.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'swing': 3, 'throw': 3, 'hit': 3, 'pop': 3, 'spawn': 2, 'shoot': 2, 'step': 4, 'pot': 2, 'spark': 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
