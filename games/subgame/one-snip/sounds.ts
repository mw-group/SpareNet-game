// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/one-snip.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['fold.wav', 'hang.wav', 'lamp.wav', 'nope.wav', 'open1.wav', 'open2.wav', 'open3.wav', 'page.wav', 'pencil.wav', 'scrap.wav', 'snip.mp3', 'star.mp3', 'tap.wav', 'win.mp3'];
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n.slice(0, -4), 'sfx/' + n]));
export const MUSIC: Record<string, string> = { snow: 'sfx/snow.mp3' };

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
