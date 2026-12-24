// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/fewer-roads.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['tap', 'nope', 'sign1', 'sign2', 'unsign', 'page1', 'page2', 'star', 'win', 'snip', 'whistle', 'horn1', 'horn2', 'quack1', 'quack2', 'signal1', 'signal2', 'bell1', 'bell2', 'squeak1', 'squeak2', 'ferry', 'boing'];
const LONG = new Set(['star', 'win', 'snip', 'whistle', 'horn1', 'horn2', 'bell1', 'bell2', 'ferry', 'boing']);
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n, `sfx/${n}.${LONG.has(n) ? 'mp3' : 'wav'}`]));
export const MUSIC: Record<string, string> = { town: 'sfx/town.mp3' };

const SEVERAL: Record<string, number> = { sign: 2, page: 2, horn: 2, quack: 2, signal: 2, bell: 2, squeak: 2 };
const last: Record<string, number> = {};
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
/** Every quarter of the town has horns of its own. */
const HORNS: [string, number, number][][] = [
  [['horn', 1.5, 0.3]], [['quack', 1, 0.4]], [['signal', 0.9, 0.35]], [['bell', 1, 0.4]], [['squeak', 1.1, 0.35]], [['ferry', 1.7, 0.3]], [['boing', 1.2, 0.35]],
  [['horn', 1, 0.3], ['quack', 1.3, 0.35], ['bell', 0.8, 0.35], ['squeak', 0.8, 0.3]], [['horn', 1.8, 0.3], ['boing', 1, 0.3]],
];
export function honk(ctx: Ctx, quarter: number): void {
  const [name, rate, volume] = ctx.random.pick(HORNS[quarter]);
  hear(ctx, name, { rate: rate * ctx.random.range(0.88, 1.14), volume: volume * ctx.random.range(0.5, 1) });
}
