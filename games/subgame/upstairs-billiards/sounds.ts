// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/upstairs-billiards.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  chalk1: 'sfx/chalk1.wav',
  chalk2: 'sfx/chalk2.wav',
  'cue-soft1': 'sfx/cue-soft1.wav',
  'cue-soft2': 'sfx/cue-soft2.wav',
  'cue-mid1': 'sfx/cue-mid1.wav',
  'cue-mid2': 'sfx/cue-mid2.wav',
  'cue-mid3': 'sfx/cue-mid3.wav',
  'cue-hard1': 'sfx/cue-hard1.wav',
  'cue-hard2': 'sfx/cue-hard2.wav',
  'ball-soft1': 'sfx/ball-soft1.wav',
  'ball-soft2': 'sfx/ball-soft2.wav',
  'ball-soft3': 'sfx/ball-soft3.wav',
  'ball-mid1': 'sfx/ball-mid1.wav',
  'ball-mid2': 'sfx/ball-mid2.wav',
  'ball-mid3': 'sfx/ball-mid3.wav',
  'ball-mid4': 'sfx/ball-mid4.wav',
  'ball-hard1': 'sfx/ball-hard1.wav',
  'ball-hard2': 'sfx/ball-hard2.wav',
  'ball-hard3': 'sfx/ball-hard3.wav',
  'cushion-soft1': 'sfx/cushion-soft1.wav',
  'cushion-soft2': 'sfx/cushion-soft2.wav',
  'cushion-hard1': 'sfx/cushion-hard1.wav',
  'cushion-hard2': 'sfx/cushion-hard2.wav',
  'cushion-hard3': 'sfx/cushion-hard3.wav',
  place1: 'sfx/place1.wav',
  place2: 'sfx/place2.wav',
  call: 'sfx/call.wav',
  late: 'sfx/late.wav',
  star1: 'sfx/star1.wav',
  star2: 'sfx/star2.wav',
  star3: 'sfx/star3.wav',
  break: 'sfx/break.mp3',
  'pocket-soft1': 'sfx/pocket-soft1.mp3',
  'pocket-soft2': 'sfx/pocket-soft2.mp3',
  'pocket-hard1': 'sfx/pocket-hard1.mp3',
  'pocket-hard2': 'sfx/pocket-hard2.mp3',
  'pocket-hard3': 'sfx/pocket-hard3.mp3',
  scratch: 'sfx/scratch.mp3',
  foul: 'sfx/foul.mp3',
  rack: 'sfx/rack.mp3',
  turn: 'sfx/turn.mp3',
  good: 'sfx/good.mp3',
  frame: 'sfx/frame.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
  solved: 'sfx/solved.mp3',
  join: 'sfx/join.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  room: 'sfx/room.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { chalk: 2, 'cue-soft': 2, 'cue-mid': 3, 'cue-hard': 2, 'ball-soft': 3, 'ball-mid': 4, 'ball-hard': 3, 'cushion-soft': 2, 'cushion-hard': 3, 'pocket-soft': 2, 'pocket-hard': 3, place: 2, star: 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
