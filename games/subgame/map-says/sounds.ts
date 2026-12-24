// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/map-says.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['home.wav', 'nod.wav', 'nope.wav', 'page.wav', 'pour.wav', 'rise.wav', 'scratch.wav', 'scribble.wav', 'stamp.wav', 'star.mp3', 'tap.wav', 'win.mp3', ...[0, 1, 2, 3, 4].flatMap((i) => [`step${i}a.wav`, `step${i}b.wav`])];
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n.slice(0, -4), 'sfx/' + n]));
export const MUSIC: Record<string, string> = { map: 'sfx/map.mp3' };

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** Everybody has steps of their own; four people walk four lines of one little tune. */
const TUNE = [[1, 1.12, 1.26, 1.12], [0.75, 0.84, 0.75, 1], [1.26, 1.5, 1.26, 1.12], [1.12, 1, 0.94, 1], [1.5, 1.26, 1.5, 1.68]];
export function stride(ctx: Ctx, who: number, n: number): void { ctx.audio.play(`step${who}${n % 2 ? 'b' : 'a'}`, { volume: 0.55, rate: TUNE[who][n % 4] }); }
