// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/answer-isle.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  page: 'sfx/page.wav',
  talk1: 'sfx/talk1.wav',
  talk2: 'sfx/talk2.wav',
  talk3: 'sfx/talk3.wav',
  talk4: 'sfx/talk4.wav',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  step4: 'sfx/step4.wav',
  pick1: 'sfx/pick1.wav',
  pick2: 'sfx/pick2.wav',
  pick3: 'sfx/pick3.wav',
  plant1: 'sfx/plant1.wav',
  plant2: 'sfx/plant2.wav',
  plant3: 'sfx/plant3.wav',
  reap1: 'sfx/reap1.wav',
  reap2: 'sfx/reap2.wav',
  reap3: 'sfx/reap3.wav',
  coin: 'sfx/coin.wav',
  dip: 'sfx/dip.wav',
  hook: 'sfx/hook.wav',
  tug1: 'sfx/tug1.wav',
  tug2: 'sfx/tug2.wav',
  tug3: 'sfx/tug3.wav',
  waves: 'sfx/waves.wav',
  water1: 'sfx/water1.mp3',
  water2: 'sfx/water2.mp3',
  cast: 'sfx/cast.mp3',
  catch: 'sfx/catch.mp3',
  slip: 'sfx/slip.mp3',
  build: 'sfx/build.mp3',
  done: 'sfx/done.mp3',
  heart: 'sfx/heart.mp3',
  tide: 'sfx/tide.mp3',
  ferry: 'sfx/ferry.mp3',
  answer1: 'sfx/answer1.mp3',
  answer2: 'sfx/answer2.mp3',
  answer3: 'sfx/answer3.mp3',
  answer4: 'sfx/answer4.mp3',
  answer5: 'sfx/answer5.mp3',
  answer6: 'sfx/answer6.mp3',
  answer7: 'sfx/answer7.mp3',
  answer8: 'sfx/answer8.mp3',
  bell: 'sfx/bell.mp3',
};
export const MUSIC: Record<string, string> = {
  isle: 'sfx/isle.mp3',
  title: 'sfx/title.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'talk': 4, 'step': 4, 'pick': 3, 'plant': 3, 'water': 2, 'reap': 3, 'tug': 3, 'answer': 8 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
