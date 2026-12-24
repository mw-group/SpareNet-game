// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/boxes-in-boxes.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['buy.wav', 'clack1.wav', 'clack2.wav', 'clack3.wav', 'drop1.wav', 'drop2.wav', 'give.mp3', 'lamp.wav', 'lift.wav', 'meow.mp3', 'nope.wav', 'page.wav', 'purr.mp3', 'star.mp3', 'stick.wav', 'tap.wav', 'tear.wav', 'undo.wav', 'win.mp3'];
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n.slice(0, -4), 'sfx/' + n]));
export const MUSIC: Record<string, string> = { shop: 'sfx/shop.mp3' };

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** Every number closes with its own pitch: five is low, one is bright. */
const PITCH = [1, 1.5, 1.26, 1.12, 0.94, 0.75];
export function clack(ctx: Ctx, size: number, volume = 0.7): void { ctx.audio.play('clack' + (size > 3 ? 1 : size > 1 ? 2 : 3), { rate: PITCH[size], volume: volume }); }
