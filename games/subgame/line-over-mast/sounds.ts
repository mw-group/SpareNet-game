// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  wind: 'sfx/wind.wav',
  sea: 'sfx/sea.wav',
  fire: 'sfx/fire.mp3',
  fly: 'sfx/fly.wav',
  hook: 'sfx/hook.wav',
  splash: 'sfx/splash.wav',
  load: 'sfx/load.wav',
  ready: 'sfx/ready.wav',
  creak: 'sfx/creak.mp3',
  click: 'sfx/click.wav',
  surf: 'sfx/surf.wav',
  snap: 'sfx/snap.wav',
  home: 'sfx/home.wav',
  swish: 'sfx/swish.wav',
  bell: 'sfx/bell.wav',
  glad: 'sfx/glad.mp3',
  talk: 'sfx/talk.wav',
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  page: 'sfx/page.wav',
  buy: 'sfx/buy.wav',
};
export const MUSIC: Record<string, string> = {
  home: 'sfx/home.mp3',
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
