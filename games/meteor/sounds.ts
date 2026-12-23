// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/meteor.json.
import type { Ctx } from '../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  catch1: 'sfx/catch1.wav',
  catch2: 'sfx/catch2.wav',
  catch3: 'sfx/catch3.wav',
  comet: 'sfx/comet.wav',
  'gift-end': 'sfx/gift-end.wav',
  dash1: 'sfx/dash1.wav',
  dash2: 'sfx/dash2.wav',
  through: 'sfx/through.wav',
  land1: 'sfx/land1.wav',
  land2: 'sfx/land2.wav',
  land3: 'sfx/land3.wav',
  ice: 'sfx/ice.wav',
  hurt: 'sfx/hurt.wav',
  block: 'sfx/block.wav',
  drop1: 'sfx/drop1.wav',
  drop2: 'sfx/drop2.wav',
  link1: 'sfx/link1.mp3',
  link2: 'sfx/link2.mp3',
  heart: 'sfx/heart.mp3',
  gift: 'sfx/gift.mp3',
  'land-big1': 'sfx/land-big1.mp3',
  'land-big2': 'sfx/land-big2.mp3',
  fire: 'sfx/fire.mp3',
  warn: 'sfx/warn.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
  best: 'sfx/best.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  night: 'sfx/night.mp3',
  shower: 'sfx/shower.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'catch': 3, 'link': 2, 'dash': 2, 'land': 3, 'land-big': 2, 'drop': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
