// The sounds are borrowed from other games for now (borrowed.md); what each one is for stands in ../art-tool/sound/briefs.
import type { Ctx } from '../../../engine/api/core';
const file = (n: string): [string, string] => [n.split('.')[0], `sfx/${n}`];
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap.wav', 'row1.wav', 'row2.wav', 'row3.wav', 'row4.wav', 'home1.wav', 'home2.wav', 'home3.wav', 'lamp.mp3', 'snore.wav', 'wake.mp3', 'bump.wav', 'splash.mp3', 'horn.mp3', 'shell.mp3', 'dawn.mp3', 'buy.wav', 'mirror.mp3', 'sea.wav'].map(file));
export const MUSIC: Record<string, string> = { night: 'sfx/night.mp3' };
const SEVERAL: Record<string, number> = { row: 4, home: 3 };
let calls = 0;
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { const n = SEVERAL[name]; ctx.audio.play(n ? name + ((calls++ % n) + 1) : name, options); }
