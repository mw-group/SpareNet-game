// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/night-porter.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  'step-carpet1': 'sfx/step-carpet1.wav',
  'step-carpet2': 'sfx/step-carpet2.wav',
  'step-carpet3': 'sfx/step-carpet3.wav',
  'step-carpet4': 'sfx/step-carpet4.wav',
  'step-carpet5': 'sfx/step-carpet5.wav',
  'step-wood1': 'sfx/step-wood1.wav',
  'step-wood2': 'sfx/step-wood2.wav',
  'step-wood3': 'sfx/step-wood3.wav',
  'step-wood4': 'sfx/step-wood4.wav',
  'step-wood5': 'sfx/step-wood5.wav',
  'step-tile1': 'sfx/step-tile1.wav',
  'step-tile2': 'sfx/step-tile2.wav',
  'step-tile3': 'sfx/step-tile3.wav',
  'step-tile4': 'sfx/step-tile4.wav',
  switch: 'sfx/switch.wav',
  blow: 'sfx/blow.wav',
  page: 'sfx/page.wav',
  radio: 'sfx/radio.wav',
  wind: 'sfx/wind.wav',
  hearth: 'sfx/hearth.wav',
  ticks: 'sfx/ticks.wav',
  'door-open1': 'sfx/door-open1.mp3',
  'door-open2': 'sfx/door-open2.mp3',
  'door-shut1': 'sfx/door-shut1.mp3',
  'door-shut2': 'sfx/door-shut2.mp3',
  cloth: 'sfx/cloth.mp3',
  wood1: 'sfx/wood1.mp3',
  wood2: 'sfx/wood2.mp3',
  bolt: 'sfx/bolt.mp3',
  clock: 'sfx/clock.mp3',
  fire: 'sfx/fire.mp3',
  find: 'sfx/find.mp3',
  home: 'sfx/home.mp3',
  right: 'sfx/right.mp3',
  wrong: 'sfx/wrong.mp3',
  bell: 'sfx/bell.mp3',
  chime: 'sfx/chime.mp3',
  phone: 'sfx/phone.mp3',
  line: 'sfx/line.mp3',
  knock1: 'sfx/knock1.mp3',
  knock2: 'sfx/knock2.mp3',
  lift: 'sfx/lift.mp3',
  gate: 'sfx/gate.mp3',
  guest: 'sfx/guest.mp3',
  creak1: 'sfx/creak1.mp3',
  creak2: 'sfx/creak2.mp3',
  creak3: 'sfx/creak3.mp3',
  creak4: 'sfx/creak4.mp3',
  piano1: 'sfx/piano1.mp3',
  piano2: 'sfx/piano2.mp3',
  ball: 'sfx/ball.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  house: 'sfx/house.mp3',
  near: 'sfx/near.mp3',
  lobby: 'sfx/lobby.mp3',
  dawn: 'sfx/dawn.mp3',
  stay: 'sfx/stay.mp3',
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { 'step-carpet': 5, 'step-wood': 5, 'step-tile': 4, 'door-open': 2, 'door-shut': 2, 'wood': 2, 'knock': 2, 'creak': 4, 'piano': 2 };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
