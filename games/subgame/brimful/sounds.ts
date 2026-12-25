// The sounds of the wet town; sound-make.py computes them.
import type { Ctx } from '../../../engine/api/core';

const NAMES = 'drip jump land open swing hit hit2 clang splash nothing dead ouch down shelter coin item press broke curtain hiss off on ring bolt wind act breath gush kick won buy tap move nope rain rain2 calm gale birds'.split(' ');
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** Each mark of the craft opens the umbrella with another sound; 0 is the ordinary one. */
export const RATE = [1, 0.7, 1.35, 0.85, 1.55, 0.6, 1.2, 0.78, 1.75, 0.92, 2];
