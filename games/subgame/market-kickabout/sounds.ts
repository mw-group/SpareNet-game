// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/market-kickabout.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  pass1: 'sfx/pass1.wav',
  pass2: 'sfx/pass2.wav',
  pass3: 'sfx/pass3.wav',
  lob1: 'sfx/lob1.wav',
  lob2: 'sfx/lob2.wav',
  'shot-soft1': 'sfx/shot-soft1.wav',
  'shot-soft2': 'sfx/shot-soft2.wav',
  'shot-hard1': 'sfx/shot-hard1.wav',
  'shot-hard2': 'sfx/shot-hard2.wav',
  'shot-hard3': 'sfx/shot-hard3.wav',
  dribble1: 'sfx/dribble1.wav',
  dribble2: 'sfx/dribble2.wav',
  dribble3: 'sfx/dribble3.wav',
  dribble4: 'sfx/dribble4.wav',
  bounce1: 'sfx/bounce1.wav',
  bounce2: 'sfx/bounce2.wav',
  bounce3: 'sfx/bounce3.wav',
  'board-soft1': 'sfx/board-soft1.wav',
  'board-soft2': 'sfx/board-soft2.wav',
  'board-soft3': 'sfx/board-soft3.wav',
  'board-hard1': 'sfx/board-hard1.wav',
  'board-hard2': 'sfx/board-hard2.wav',
  'board-hard3': 'sfx/board-hard3.wav',
  net: 'sfx/net.wav',
  take1: 'sfx/take1.wav',
  take2: 'sfx/take2.wav',
  win1: 'sfx/win1.wav',
  win2: 'sfx/win2.wav',
  fall1: 'sfx/fall1.wav',
  fall2: 'sfx/fall2.wav',
  catch1: 'sfx/catch1.wav',
  catch2: 'sfx/catch2.wav',
  parry1: 'sfx/parry1.wav',
  parry2: 'sfx/parry2.wav',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  step4: 'sfx/step4.wav',
  ready: 'sfx/ready.wav',
  late: 'sfx/late.wav',
  count: 'sfx/count.wav',
  market: 'sfx/market.wav',
  crowd: 'sfx/crowd.wav',
  post1: 'sfx/post1.mp3',
  post2: 'sfx/post2.mp3',
  slide1: 'sfx/slide1.mp3',
  slide2: 'sfx/slide2.mp3',
  whistle: 'sfx/whistle.mp3',
  goal1: 'sfx/goal1.mp3',
  goal2: 'sfx/goal2.mp3',
  conceded: 'sfx/conceded.mp3',
  golden: 'sfx/golden.mp3',
  end: 'sfx/end.mp3',
  victory: 'sfx/victory.mp3',
  defeat: 'sfx/defeat.mp3',
  draw: 'sfx/draw.mp3',
  join: 'sfx/join.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  match: 'sfx/match.mp3',
  last: 'sfx/last.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'pass': 3, 'lob': 2, 'shot-soft': 2, 'shot-hard': 3, 'dribble': 4, 'bounce': 3, 'board-soft': 3, 'board-hard': 3, 'post': 2, 'take': 2, 'win': 2, 'slide': 2, 'fall': 2, 'catch': 2, 'parry': 2, 'step': 4, 'goal': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
