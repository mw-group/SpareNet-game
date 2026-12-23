// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/swell-supper.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  take1: 'sfx/take1.wav',
  take2: 'sfx/take2.wav',
  take3: 'sfx/take3.wav',
  put1: 'sfx/put1.wav',
  put2: 'sfx/put2.wav',
  put3: 'sfx/put3.wav',
  plate1: 'sfx/plate1.wav',
  plate2: 'sfx/plate2.wav',
  onto1: 'sfx/onto1.wav',
  onto2: 'sfx/onto2.wav',
  chop1: 'sfx/chop1.wav',
  chop2: 'sfx/chop2.wav',
  chop3: 'sfx/chop3.wav',
  chop4: 'sfx/chop4.wav',
  cut: 'sfx/cut.wav',
  scrub1: 'sfx/scrub1.wav',
  scrub2: 'sfx/scrub2.wav',
  scrub3: 'sfx/scrub3.wav',
  clean: 'sfx/clean.wav',
  dunk: 'sfx/dunk.wav',
  boil: 'sfx/boil.wav',
  pot: 'sfx/pot.wav',
  pan: 'sfx/pan.wav',
  bin: 'sfx/bin.wav',
  back: 'sfx/back.wav',
  slip1: 'sfx/slip1.wav',
  slip2: 'sfx/slip2.wav',
  slip3: 'sfx/slip3.wav',
  no: 'sfx/no.wav',
  count: 'sfx/count.wav',
  fry: 'sfx/fry.mp3',
  done: 'sfx/done.mp3',
  smoke: 'sfx/smoke.mp3',
  burnt: 'sfx/burnt.mp3',
  order: 'sfx/order.mp3',
  serve1: 'sfx/serve1.mp3',
  serve2: 'sfx/serve2.mp3',
  missed: 'sfx/missed.mp3',
  lean1: 'sfx/lean1.mp3',
  lean2: 'sfx/lean2.mp3',
  fall: 'sfx/fall.mp3',
  catch: 'sfx/catch.mp3',
  roll1: 'sfx/roll1.mp3',
  roll2: 'sfx/roll2.mp3',
  start: 'sfx/start.mp3',
  star: 'sfx/star.mp3',
  win: 'sfx/win.mp3',
  end: 'sfx/end.mp3',
};
export const MUSIC: Record<string, string> = {
  lobby: 'sfx/lobby.mp3',
  cook: 'sfx/cook.mp3',
  late: 'sfx/late.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'take': 3, 'put': 3, 'plate': 2, 'onto': 2, 'chop': 4, 'scrub': 3, 'serve': 2, 'lean': 2, 'slip': 3, 'roll': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
