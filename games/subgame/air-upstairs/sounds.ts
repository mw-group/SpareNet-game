// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/air-upstairs.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['bell.wav', 'got.mp3', 'gull.wav', 'nope.wav', 'open.mp3', 'pour.wav', 'reed.wav', 'rise.wav', 'rope.mp3', 'scoop.wav', 'shell.wav', 'shut.mp3', 'slosh.wav', 'step.wav', 'swim.wav', 'tap.wav', 'under.wav', 'undo.wav', 'win.mp3'];
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n.slice(0, -4), 'sfx/' + n]));
export const MUSIC: Record<string, string> = { quay: 'sfx/quay.mp3', deep: 'sfx/deep.mp3' };

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
