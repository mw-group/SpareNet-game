// The sounds of the houses; sound-make.py computes them.
import type { Ctx } from '../../../engine/api/core';

const NAMES = 'put open pass clack slam jump land step shove hit block caught again rattle out whistle stuck gone brick bricked edge lord home wash cool steam burn ball bat bonk throw goal friend cat quiet stamp turn dark fake stolen trip back nope buy tap move won lost run1 run2 run3 run4 calm'.split(' ');
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
