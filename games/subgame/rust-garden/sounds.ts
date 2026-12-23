// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/rust-garden.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  select: 'sfx/select.wav',
  pea1: 'sfx/pea1.wav',
  pea2: 'sfx/pea2.wav',
  pea3: 'sfx/pea3.wav',
  pea4: 'sfx/pea4.wav',
  pollen1: 'sfx/pollen1.wav',
  pollen2: 'sfx/pollen2.wav',
  pollen3: 'sfx/pollen3.wav',
  walnut1: 'sfx/walnut1.wav',
  walnut2: 'sfx/walnut2.wav',
  walnut3: 'sfx/walnut3.wav',
  vine1: 'sfx/vine1.wav',
  vine2: 'sfx/vine2.wav',
  vine3: 'sfx/vine3.wav',
  clank1: 'sfx/clank1.wav',
  clank2: 'sfx/clank2.wav',
  clank3: 'sfx/clank3.wav',
  clank4: 'sfx/clank4.wav',
  enemyshot1: 'sfx/enemyshot1.wav',
  enemyshot2: 'sfx/enemyshot2.wav',
  hurt: 'sfx/hurt.wav',
  jump1: 'sfx/jump1.wav',
  jump2: 'sfx/jump2.wav',
  land1: 'sfx/land1.wav',
  land2: 'sfx/land2.wav',
  boom1: 'sfx/boom1.mp3',
  boom2: 'sfx/boom2.mp3',
  boom3: 'sfx/boom3.mp3',
  bigboom: 'sfx/bigboom.mp3',
  pickup: 'sfx/pickup.mp3',
  heart: 'sfx/heart.mp3',
  flag: 'sfx/flag.mp3',
  saw: 'sfx/saw.mp3',
  steam1: 'sfx/steam1.mp3',
  steam2: 'sfx/steam2.mp3',
  alarm: 'sfx/alarm.mp3',
  win: 'sfx/win.mp3',
  fail: 'sfx/fail.mp3',
};
export const MUSIC: Record<string, string> = {
  garden: 'sfx/garden.mp3',
  boiler: 'sfx/boiler.mp3',
  boss: 'sfx/boss.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { pea: 4, pollen: 3, walnut: 3, vine: 3, clank: 4, boom: 3, enemyshot: 2, jump: 2, land: 2, steam: 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
