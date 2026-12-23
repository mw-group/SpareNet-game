// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/here-comes-the-rain.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  no: 'sfx/no.wav',
  build: 'sfx/build.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  hit4: 'sfx/hit4.wav',
  dry1: 'sfx/dry1.wav',
  dry2: 'sfx/dry2.wav',
  dry3: 'sfx/dry3.wav',
  dry4: 'sfx/dry4.wav',
  coin1: 'sfx/coin1.wav',
  coin2: 'sfx/coin2.wav',
  coin3: 'sfx/coin3.wav',
  gate: 'sfx/gate.wav',
  upgrade: 'sfx/upgrade.mp3',
  sell: 'sfx/sell.mp3',
  heat1: 'sfx/heat1.mp3',
  heat2: 'sfx/heat2.mp3',
  blow1: 'sfx/blow1.mp3',
  blow2: 'sfx/blow2.mp3',
  wet: 'sfx/wet.mp3',
  shower: 'sfx/shower.mp3',
  thunder: 'sfx/thunder.mp3',
  meow: 'sfx/meow.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  attic: 'sfx/attic.mp3',
  roof: 'sfx/roof.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { hit: 4, heat: 2, blow: 2, dry: 4, coin: 3 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
