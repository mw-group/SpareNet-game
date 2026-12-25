// The sounds are borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  tap: 'sfx/tap.wav',
  nope: 'sfx/nope.wav',
  snip: 'sfx/snip.mp3',
  silk: 'sfx/silk.wav',
  velvet: 'sfx/velvet.mp3',
  chain: 'sfx/chain.wav',
  count: 'sfx/count.wav',
  right: 'sfx/right.wav',
  soft: 'sfx/soft.wav',
  land: 'sfx/land.wav',
  clap: 'sfx/clap.wav',
  coin: 'sfx/coin.wav',
  curtain: 'sfx/curtain.wav',
  glad: 'sfx/glad.mp3',
};
export const MUSIC: Record<string, string> = {
  title: 'sfx/title.mp3',
  piano: 'sfx/piano.mp3',
  band: 'sfx/band.mp3',
  end: 'sfx/end.mp3',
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
