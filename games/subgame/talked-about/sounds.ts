// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/talked-about.json.
import type { Ctx } from '../../../engine/api/core';
import { loudest, type Name } from './rules';

const NAMES = ['clap', 'coin', 'crowd', 'disc', 'door', 'knead', 'nope', 'page', 'pop', 'spoon', 'step', 'tap', 'tuba', 'whistle'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, 'sfx/' + n + '.wav']));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }

/** Each town greets with its own little tune, in half tones; -99 is a rest. Played on what is loudest in your name: strength tuba, kindness whistle, skill spoons. */
const TUNES = [[0, 4, 7, 4], [0, 0, 7, 5, 4], [7, 5, 4, 2, 0], [0, 3, 7, 3, 10], [0, 2, 4, 7, 9], [4, 4, 0, 4, 7, 7], [0, 5, 0, 5, 9], [7, -99, 4, -99, 0], [0, 4, 7, 12, 7, 12], [0, 4, 7, 12, 16, 12, 19]];
export async function greet(ctx: Ctx, wait: (seconds: number) => Promise<void>, town: number, n: Name): Promise<void> {
  const k = loudest(n); if (k < 0) return;
  const bad = n[k] < 0, name = ['tuba', 'whistle', 'spoon'][k], base = [0.75, 0.8, 0.9][k] * (bad ? 0.62 : 1);
  for (const v of TUNES[town]) { if (v > -99) hear(ctx, name, { volume: (bad ? 0.26 : 0.4) * (town === 7 ? 0.5 : 1), rate: base * 2 ** (v / 12) }); await wait(bad ? 0.27 : 0.19); }
}
