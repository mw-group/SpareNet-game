// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/red-pencil.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  page1: 'sfx/page1.wav',
  page2: 'sfx/page2.wav',
  page3: 'sfx/page3.wav',
  page4: 'sfx/page4.wav',
  note1: 'sfx/note1.mp3',
  note2: 'sfx/note2.mp3',
  door1: 'sfx/door1.mp3',
  door2: 'sfx/door2.mp3',
  strike: 'sfx/strike.mp3',
  wrong: 'sfx/wrong.mp3',
  solved: 'sfx/solved.mp3',
};
export const MUSIC: Record<string, string> = {
  inn: 'sfx/inn.mp3',
  dawn: 'sfx/dawn.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'page': 4, 'note': 2, 'door': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
