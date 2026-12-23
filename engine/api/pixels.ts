// Middle engine API: a picture the game paints itself, cell by cell (version 0, under review)
//
// For worlds made of many small cells that change every frame (sand, water, fire, a light map), which sprites
// and shapes cannot show. The game owns a block of bytes, changes it as it likes and says when to show it:
//
//   const p = pixels(ctx, { x: 0, y: 0, width: 1120, height: 560, cols: 560, rows: 280, layer: 5 });
//   p.data[(row * 560 + col) * 4 + 0] = 230;   // red; then green, blue, alpha. Row 0 is the top row.
//   p.paint();                                  // sends the bytes to the screen
//
// Call pixels(ctx, def) in a scene's `enter`; a scene may have several (ground, light). They end with the scene.

import type { Actor, Ctx } from './core';

/** Start a painted picture in the current scene. */
export function pixels(ctx: Ctx, def: PixelsDef): Pixels {
  return ctx.use<Pixels>('pixels', def);
}

export interface PixelsDef {
  /** Middle of the picture in world coordinates, and the size it is shown at. */
  x: number; y: number; width: number; height: number;
  /** How many cells it has across and down. At most 2048 each. */
  cols: number; rows: number;
  layer?: number;
  /** true blends neighbouring cells when the picture is shown larger; false (the start value) keeps hard squares. */
  smooth?: boolean;
}

export interface Pixels {
  readonly cols: number;
  readonly rows: number;
  /**
   * The cells: four bytes each (red, green, blue, alpha; alpha 0 is see-through), row after row from the top.
   * Always the same array; it starts all zero.
   */
  readonly data: Uint8Array;
  /** Shows the present content of `data`. Costs one upload of the whole picture, so call it at most once a frame, and only when something changed. */
  paint(): void;
  /** The actor that shows the picture: move it, scale it, fade it, hide it as any other. */
  readonly actor: Actor;
  x: number; y: number; scale: number; alpha: number; visible: boolean;
}
