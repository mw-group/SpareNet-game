// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/dew-dye.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  shoot1: 'sfx/shoot1.wav',
  shoot2: 'sfx/shoot2.wav',
  shoot3: 'sfx/shoot3.wav',
  stick1: 'sfx/stick1.wav',
  stick2: 'sfx/stick2.wav',
  stick3: 'sfx/stick3.wav',
  bounce1: 'sfx/bounce1.wav',
  bounce2: 'sfx/bounce2.wav',
  dye1: 'sfx/dye1.wav',
  dye2: 'sfx/dye2.wav',
  pop1: 'sfx/pop1.wav',
  pop2: 'sfx/pop2.wav',
  pop3: 'sfx/pop3.wav',
  pop4: 'sfx/pop4.wav',
  swap: 'sfx/swap.wav',
  fall: 'sfx/fall.mp3',
  wake: 'sfx/wake.mp3',
  star: 'sfx/star.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  morning: 'sfx/morning.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { shoot: 3, stick: 3, bounce: 2, dye: 2, pop: 4 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
