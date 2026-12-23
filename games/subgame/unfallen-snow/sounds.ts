// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/unfallen-snow.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  move: 'sfx/move.wav',
  nope: 'sfx/nope.wav',
  page1: 'sfx/page1.wav',
  page2: 'sfx/page2.wav',
  page3: 'sfx/page3.wav',
  coin: 'sfx/coin.wav',
  wear: 'sfx/wear.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  hit4: 'sfx/hit4.wav',
  smash1: 'sfx/smash1.wav',
  smash2: 'sfx/smash2.wav',
  hurt1: 'sfx/hurt1.wav',
  hurt2: 'sfx/hurt2.wav',
  hurt3: 'sfx/hurt3.wav',
  block1: 'sfx/block1.wav',
  block2: 'sfx/block2.wav',
  guard: 'sfx/guard.wav',
  knot: 'sfx/knot.wav',
  ring: 'sfx/ring.mp3',
  fray: 'sfx/fray.mp3',
  door: 'sfx/door.mp3',
  untie: 'sfx/untie.mp3',
  thread: 'sfx/thread.mp3',
  got: 'sfx/got.mp3',
  join: 'sfx/join.mp3',
  memory: 'sfx/memory.mp3',
  chapter: 'sfx/chapter.mp3',
  meet: 'sfx/meet.mp3',
  mend: 'sfx/mend.mp3',
  vow: 'sfx/vow.mp3',
  kept: 'sfx/kept.mp3',
  broken: 'sfx/broken.mp3',
  foevow: 'sfx/foevow.mp3',
  down: 'sfx/down.mp3',
  calm: 'sfx/calm.mp3',
  won: 'sfx/won.mp3',
  level: 'sfx/level.mp3',
  lost: 'sfx/lost.mp3',
  snowpress: 'sfx/snowpress.mp3',
  cordtight: 'sfx/cordtight.mp3',
  flake: 'sfx/flake.mp3',
  lift: 'sfx/lift.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  home: 'sfx/home.mp3',
  uneasy: 'sfx/uneasy.mp3',
  road: 'sfx/road.mp3',
  fight: 'sfx/fight.mp3',
  boss: 'sfx/boss.mp3',
  town: 'sfx/town.mp3',
  still: 'sfx/still.mp3',
  city: 'sfx/city.mp3',
  mountain: 'sfx/mountain.mp3',
  last: 'sfx/last.mp3',
  firstsnow: 'sfx/firstsnow.mp3',
  hut: 'sfx/hut.mp3',
  rope: 'sfx/rope.mp3',
  tomorrow: 'sfx/tomorrow.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'page': 3, 'hit': 4, 'smash': 2, 'hurt': 3, 'block': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
