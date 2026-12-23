// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/bramblepost.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  'step-grass1': 'sfx/step-grass1.wav',
  'step-grass2': 'sfx/step-grass2.wav',
  'step-grass3': 'sfx/step-grass3.wav',
  'step-grass4': 'sfx/step-grass4.wav',
  'step-stone1': 'sfx/step-stone1.wav',
  'step-stone2': 'sfx/step-stone2.wav',
  'step-stone3': 'sfx/step-stone3.wav',
  'step-stone4': 'sfx/step-stone4.wav',
  jump1: 'sfx/jump1.wav',
  jump2: 'sfx/jump2.wav',
  land1: 'sfx/land1.wav',
  land2: 'sfx/land2.wav',
  thump: 'sfx/thump.wav',
  grip1: 'sfx/grip1.wav',
  grip2: 'sfx/grip2.wav',
  grip3: 'sfx/grip3.wav',
  open: 'sfx/open.wav',
  fold: 'sfx/fold.wav',
  stroke1: 'sfx/stroke1.wav',
  stroke2: 'sfx/stroke2.wav',
  swing1: 'sfx/swing1.wav',
  swing2: 'sfx/swing2.wav',
  swing3: 'sfx/swing3.wav',
  great1: 'sfx/great1.wav',
  great2: 'sfx/great2.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  hit4: 'sfx/hit4.wav',
  smash1: 'sfx/smash1.wav',
  smash2: 'sfx/smash2.wav',
  bark1: 'sfx/bark1.wav',
  bark2: 'sfx/bark2.wav',
  full: 'sfx/full.wav',
  notice1: 'sfx/notice1.wav',
  notice2: 'sfx/notice2.wav',
  wind1: 'sfx/wind1.wav',
  wind2: 'sfx/wind2.wav',
  slam: 'sfx/slam.wav',
  dodge1: 'sfx/dodge1.wav',
  dodge2: 'sfx/dodge2.wav',
  hurt1: 'sfx/hurt1.wav',
  hurt2: 'sfx/hurt2.wav',
  stamp1: 'sfx/stamp1.wav',
  stamp2: 'sfx/stamp2.wav',
  bird1: 'sfx/bird1.wav',
  bird2: 'sfx/bird2.wav',
  page: 'sfx/page.wav',
  talk1: 'sfx/talk1.wav',
  talk2: 'sfx/talk2.wav',
  talk3: 'sfx/talk3.wav',
  air: 'sfx/air.mp3',
  splash: 'sfx/splash.mp3',
  crack: 'sfx/crack.mp3',
  fall1: 'sfx/fall1.mp3',
  fall2: 'sfx/fall2.mp3',
  groan: 'sfx/groan.mp3',
  fine: 'sfx/fine.mp3',
  down: 'sfx/down.mp3',
  horn1: 'sfx/horn1.mp3',
  horn2: 'sfx/horn2.mp3',
  bell1: 'sfx/bell1.mp3',
  bell2: 'sfx/bell2.mp3',
  bell3: 'sfx/bell3.mp3',
  gate: 'sfx/gate.mp3',
  chest: 'sfx/chest.mp3',
  find: 'sfx/find.mp3',
  letter: 'sfx/letter.mp3',
  catch: 'sfx/catch.mp3',
  rest: 'sfx/rest.mp3',
  healed: 'sfx/healed.mp3',
  sharp: 'sfx/sharp.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  meadow: 'sfx/meadow.mp3',
  night: 'sfx/night.mp3',
  village: 'sfx/village.mp3',
  fight: 'sfx/fight.mp3',
  ruin: 'sfx/ruin.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'step-grass': 4, 'step-stone': 4, 'jump': 2, 'land': 2, 'grip': 3, 'stroke': 2, 'swing': 3, 'great': 2, 'hit': 4, 'smash': 2, 'bark': 2, 'fall': 2, 'notice': 2, 'wind': 2, 'dodge': 2, 'hurt': 2, 'horn': 2, 'bell': 3, 'stamp': 2, 'bird': 2, 'talk': 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
