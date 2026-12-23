// Middle engine API: drawing module (version 0, under review)
//
// A board the player draws on with a finger or the mouse, stroke by stroke: for draw-and-guess games,
// signatures, marking a map. A stroke is a small piece of data (a colour, a width, whole-number points),
// so it is cheap to keep, to save and to send to other players:
//
//   const board = sketch(ctx, { x: 0, y: 20, width: 560, height: 360 });
//   board.pen = { color: '#222222', width: 6 };                    // this player may draw
//   board.onStroke((s) => room.send('stroke', s));                  // a finished stroke goes to everyone
//   room.on('stroke', (s, from) => { if (!from.me) board.add(s as Stroke); });
//   ctx.time.every(0.1, () => { if (board.live) room.share(board.live); });           // the stroke in progress
//   room.onShare((s, from) => board.preview(from.seat, s as Stroke | null));
//
// Call sketch(ctx, def) in a scene's `enter`; a scene may have several boards.

import type { Color, Ctx, Off } from './core';

/** Start a board in the current scene. */
export function sketch(ctx: Ctx, def: SketchDef): Sketch {
  return ctx.use<Sketch>('sketch', def);
}

export interface SketchDef {
  /** Middle of the board in world coordinates, and its size. */
  x: number; y: number; width: number; height: number;
  /** Colour of the paper; without it the board is see-through. */
  paper?: Color;
  layer?: number;
}

/** One stroke. `p` holds x0, y0, x1, y1, ... as whole numbers, measured from the middle of the board, y upward. */
export interface Stroke { c: string; w: number; p: number[] }

export interface Sketch {
  /** With a pen the player draws inside the board; null (the start value) means looking only. */
  pen: { color: string; width: number } | null;
  /** The finished strokes, oldest first. Plain data: save it, send it, give it back with `set`. */
  readonly strokes: readonly Stroke[];
  /** The stroke the player is drawing right now, or null. It grows from frame to frame. */
  readonly live: Stroke | null;
  /** Add a finished stroke that came from elsewhere (another player, a save). */
  add(stroke: Stroke): void;
  /** Replace everything on the board. */
  set(strokes: Stroke[]): void;
  /** Show someone else's stroke in progress, by any key (a seat number); null takes it away. It is not kept. */
  preview(who: number | string, stroke: Stroke | null): void;
  /** Take the newest finished stroke away and return it. */
  undo(): Stroke | undefined;
  clear(): void;
  /** Called when the player has finished a stroke (the finger was lifted, or the stroke grew very long and was cut). */
  onStroke(fn: (stroke: Stroke) => void): Off;
}
