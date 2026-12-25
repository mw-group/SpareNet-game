// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  sstone: 'sfx/sstone.wav',
  srain: 'sfx/srain.wav',
  sneedle: 'sfx/sneedle.wav',
  sbell: 'sfx/sbell.mp3',
  sbird: 'sfx/sbird.wav',
  sfire: 'sfx/sfire.wav',
  sdoor: 'sfx/sdoor.wav',
  smirror: 'sfx/smirror.wav',
  hit: 'sfx/hit.wav',
  word: 'sfx/word.wav',
  ouch: 'sfx/ouch.wav',
  roll: 'sfx/roll.wav',
  page: 'sfx/page.wav',
  bite: 'sfx/bite.wav',
  wave: 'sfx/wave.wav',
  block: 'sfx/block.wav',
  cross: 'sfx/cross.wav',
  glad: 'sfx/glad.mp3',
  lost: 'sfx/lost.mp3',
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  talk: 'sfx/talk.wav',
  take: 'sfx/take.wav',
  drop: 'sfx/drop.wav',
  hook: 'sfx/hook.wav',
  buy: 'sfx/buy.wav',
};
export const MUSIC: Record<string, string> = {
  desk: 'sfx/desk.mp3',
  play: 'sfx/play.mp3',
  boss: 'sfx/boss.mp3',
};

/** Sounds that come often exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = {  };
const last: Record<string, number> = {};
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, volume = 1, rate = 1): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, { volume, rate });
}
