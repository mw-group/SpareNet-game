// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/lost-tower.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  page: 'sfx/page.wav',
  step1: 'sfx/step1.wav',
  step2: 'sfx/step2.wav',
  step3: 'sfx/step3.wav',
  step4: 'sfx/step4.wav',
  nope: 'sfx/nope.wav',
  locked: 'sfx/locked.wav',
  strike1: 'sfx/strike1.wav',
  strike2: 'sfx/strike2.wav',
  strike3: 'sfx/strike3.wav',
  strike4: 'sfx/strike4.wav',
  finish1: 'sfx/finish1.wav',
  finish2: 'sfx/finish2.wav',
  ouch1: 'sfx/ouch1.wav',
  ouch2: 'sfx/ouch2.wav',
  ouch3: 'sfx/ouch3.wav',
  block1: 'sfx/block1.wav',
  block2: 'sfx/block2.wav',
  key: 'sfx/key.wav',
  gem: 'sfx/gem.wav',
  drink: 'sfx/drink.wav',
  buy: 'sfx/buy.wav',
  undo: 'sfx/undo.wav',
  home1: 'sfx/home1.mp3',
  home2: 'sfx/home2.mp3',
  treasure: 'sfx/treasure.mp3',
  door: 'sfx/door.mp3',
  crumble: 'sfx/crumble.mp3',
  stairs: 'sfx/stairs.mp3',
  fly: 'sfx/fly.mp3',
  letter: 'sfx/letter.mp3',
  victory: 'sfx/victory.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  cellar: 'sfx/cellar.mp3',
  loft: 'sfx/loft.mp3',
  books: 'sfx/books.mp3',
  clocks: 'sfx/clocks.mp3',
  hoard: 'sfx/hoard.mp3',
  home: 'sfx/home.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'step': 4, 'strike': 4, 'finish': 2, 'ouch': 3, 'block': 2, 'home': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
