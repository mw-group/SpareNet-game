// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/karakuri-clash.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  swing1: 'sfx/swing1.wav',
  swing2: 'sfx/swing2.wav',
  swing3: 'sfx/swing3.wav',
  whoosh1: 'sfx/whoosh1.wav',
  whoosh2: 'sfx/whoosh2.wav',
  light1: 'sfx/light1.wav',
  light2: 'sfx/light2.wav',
  light3: 'sfx/light3.wav',
  light4: 'sfx/light4.wav',
  heavy1: 'sfx/heavy1.wav',
  heavy2: 'sfx/heavy2.wav',
  heavy3: 'sfx/heavy3.wav',
  big1: 'sfx/big1.wav',
  big2: 'sfx/big2.wav',
  guard1: 'sfx/guard1.wav',
  guard2: 'sfx/guard2.wav',
  guard3: 'sfx/guard3.wav',
  jump1: 'sfx/jump1.wav',
  jump2: 'sfx/jump2.wav',
  land1: 'sfx/land1.wav',
  land2: 'sfx/land2.wav',
  dash: 'sfx/dash.wav',
  grab: 'sfx/grab.wav',
  shot1: 'sfx/shot1.wav',
  shot2: 'sfx/shot2.wav',
  slam: 'sfx/slam.mp3',
  burst: 'sfx/burst.mp3',
  super: 'sfx/super.mp3',
  gong: 'sfx/gong.mp3',
  ko: 'sfx/ko.mp3',
  clap: 'sfx/clap.mp3',
  win: 'sfx/win.mp3',
  lose: 'sfx/lose.mp3',
};
export const MUSIC: Record<string, string> = {
  song: 'sfx/song.mp3',
  battle: 'sfx/battle.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { swing: 3, whoosh: 2, light: 4, heavy: 3, big: 2, guard: 3, jump: 2, land: 2, shot: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
