// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/minesweeper.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  open1: 'sfx/open1.wav',
  open2: 'sfx/open2.wav',
  open3: 'sfx/open3.wav',
  open4: 'sfx/open4.wav',
  open5: 'sfx/open5.wav',
  open6: 'sfx/open6.wav',
  flag1: 'sfx/flag1.wav',
  flag2: 'sfx/flag2.wav',
  flag3: 'sfx/flag3.wav',
  flag4: 'sfx/flag4.wav',
  unflag1: 'sfx/unflag1.wav',
  unflag2: 'sfx/unflag2.wav',
  no: 'sfx/no.wav',
  reveal1: 'sfx/reveal1.wav',
  reveal2: 'sfx/reveal2.wav',
  reveal3: 'sfx/reveal3.wav',
  reveal4: 'sfx/reveal4.wav',
  hint: 'sfx/hint.wav',
  area1: 'sfx/area1.mp3',
  area2: 'sfx/area2.mp3',
  area3: 'sfx/area3.mp3',
  lost: 'sfx/lost.mp3',
  won: 'sfx/won.mp3',
  best: 'sfx/best.mp3',
};
export const MUSIC: Record<string, string> = {
  quiet: 'sfx/quiet.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'open': 6, 'area': 3, 'flag': 4, 'unflag': 2, 'reveal': 4 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
