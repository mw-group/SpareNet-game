// The sounds of the quilt; sound-make.py computes them.
import type { Ctx } from '../../../engine/api/core';

const NAMES = 'close pull sew1 sew2 sew3 sew4 sew5 good more cut wax join roll ouch bump slack thimble come wave waved coin bounce tooth steam boil wake steal shoo nibble puff rise dive half late hemmed ring otherway fold won lost buy tap move nope reel seam bed1 bed2 bed3 bed4 big'.split(' ');
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
