// A second file of the same game, to check that a game may be split into several files.
import type { Ctx } from '../../engine/api/core';
import { more } from './parts/more';

export const TITLE = 'multi';

export function label(ctx: Ctx): void {
  ctx.ui.text({ anchor: 'bottom', dy: 24, text: `${TITLE} ${more()}`, size: 18 });
}
