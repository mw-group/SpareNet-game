// The sounds are borrowed from other games for now (borrowed.md); what each one is for stands in ../art-tool/sound/briefs.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = { tap: 'sfx/tap.wav', dip: 'sfx/dip.wav', lift: 'sfx/lift.wav', peg1: 'sfx/peg1.wav', peg2: 'sfx/peg2.wav', bell: 'sfx/bell.mp3', pop1: 'sfx/pop1.wav', pop2: 'sfx/pop2.wav', pop3: 'sfx/pop3.wav', blow: 'sfx/blow.wav', near: 'sfx/near.wav', done: 'sfx/done.mp3' };
export const MUSIC: Record<string, string> = { afternoon: 'sfx/afternoon.mp3' };
const SEVERAL: Record<string, number> = { peg: 2, pop: 3 };
let calls = 0;
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { const n = SEVERAL[name]; ctx.audio.play(n ? name + ((calls++ % n) + 1) : name, options); }
