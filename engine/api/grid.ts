// Middle engine API: grid module (version 0, under review)
//
// Board games on a grid: match-3, 2048, sliding puzzles, Sokoban-like games.
// Adds a board of cells, swipe input, match finding and falling to the core.

import type { Actor, Ctx, Off, Vec2 } from './core';

/** Start the module for the current scene. Call it in the scene's `enter`. */
export function grid<T>(ctx: Ctx, opts: GridOpts): Board<T> {
  return ctx.use<Board<T>>('grid', opts);
}

export interface GridOpts {
  cols: number;
  rows: number;
  /** Size of one cell in pixels. */
  cell: number;
  /** Centre of the board in world coordinates. Default {x: 0, y: 0}. */
  center?: Vec2;
}

export interface Cell { col: number; row: number }
export type Dir = 'up' | 'down' | 'left' | 'right';

/** A board holding one value of type T (or nothing) per cell. Row 0 is the top row. */
export interface Board<T> {
  readonly cols: number;
  readonly rows: number;
  get(col: number, row: number): T | null;
  set(col: number, row: number, value: T | null): void;
  inside(col: number, row: number): boolean;
  /** Exchange the contents of two cells. */
  swap(a: Cell, b: Cell): void;
  /** All cells, row by row. */
  cells(): Cell[];
  /** Cells that hold nothing. */
  empty(): Cell[];
  /** The neighbouring cell in a direction, or null at the edge. */
  next(cell: Cell, dir: Dir): Cell | null;
  /** Straight runs of at least `min` equal cells (rows and columns). `same` decides equality; default is ===. */
  matches(min: number, same?: (a: T, b: T) => boolean): Cell[][];
  /** Let contents fall into empty cells below them. Returns every move made, for animation. */
  fall(): { from: Cell; to: Cell }[];
  /** Cell coordinates → world coordinates (cell centre). */
  toWorld(col: number, row: number): Vec2;
  /** World coordinates → cell, or null when outside the board. */
  toCell(x: number, y: number): Cell | null;
  /** Move an actor to a cell's centre over `seconds` (0 jumps there at once). */
  place(actor: Actor, cell: Cell, seconds?: number): Promise<void>;
  /** Called when the player swipes anywhere on the screen (keyboard arrows count too). */
  onSwipe(fn: (dir: Dir) => void): Off;
  /** Called when the player taps a cell. */
  onTapCell(fn: (cell: Cell) => void): Off;
  /** Called when the player drags from one cell to a neighbouring one (the match-3 gesture). */
  onDragCell(fn: (from: Cell, to: Cell) => void): Off;
}
