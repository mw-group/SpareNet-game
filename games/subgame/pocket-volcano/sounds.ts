// The sounds of the island; sound-make.py computes them.
import type { Ctx } from '../../../engine/api/core';

const NAMES = 'sea day night breath tick zone burp1 burp2 burp3 bubble1 bubble2 bang splash thud plop sigh hop come pair lost full bell bite dig lamp page tap move nope'.split(' ').concat(Array.from({ length: 14 }, (_v, i) => 'r' + i));
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
