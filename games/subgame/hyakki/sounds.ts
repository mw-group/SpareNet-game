// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/hyakki.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  shot1: 'sfx/shot1.wav',
  shot2: 'sfx/shot2.wav',
  shot3: 'sfx/shot3.wav',
  shot4: 'sfx/shot4.wav',
  hit1: 'sfx/hit1.wav',
  hit2: 'sfx/hit2.wav',
  hit3: 'sfx/hit3.wav',
  hit4: 'sfx/hit4.wav',
  kill1: 'sfx/kill1.wav',
  kill2: 'sfx/kill2.wav',
  kill3: 'sfx/kill3.wav',
  kill4: 'sfx/kill4.wav',
  soul1: 'sfx/soul1.wav',
  soul2: 'sfx/soul2.wav',
  soul3: 'sfx/soul3.wav',
  soul4: 'sfx/soul4.wav',
  soul5: 'sfx/soul5.wav',
  tap: 'sfx/tap.wav',
  pick: 'sfx/pick.mp3',
  level: 'sfx/level.mp3',
  heal: 'sfx/heal.mp3',
  hurt: 'sfx/hurt.mp3',
  thunder: 'sfx/thunder.mp3',
  boss: 'sfx/boss.mp3',
  charge: 'sfx/charge.mp3',
  swell: 'sfx/swell.mp3',
  dawn: 'sfx/dawn.mp3',
  over: 'sfx/over.mp3',
  kindle: 'sfx/kindle.mp3',
  gate: 'sfx/gate.mp3',
  splash: 'sfx/splash.mp3',
  crash: 'sfx/crash.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  night1: 'sfx/night1.mp3',
  night2: 'sfx/night2.mp3',
  night3: 'sfx/night3.mp3',
  night4: 'sfx/night4.mp3',
  battle: 'sfx/battle.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { shot: 4, hit: 4, kill: 4 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
