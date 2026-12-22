// Middle engine API: platformer module (version 0, under review)
//
// Side-view games with gravity: run, jump, land on platforms.
// Adds gravity, solid blocking, ground checks, one-way platforms and tile maps to the core.

import type { Actor, ActorDef, Ctx, Vec2 } from './core';

/** Start the module for the current scene. Call it in the scene's `enter`. */
export function platformer(ctx: Ctx, opts?: PlatformerOpts): Platformer {
  return ctx.use<Platformer>('platformer', opts);
}

export interface PlatformerOpts {
  /** Gravity in pixels per second squared. Default {x: 0, y: -1800}. */
  gravity?: Vec2;
}

export interface Platformer {
  gravity: Vec2;
  /** Make an actor a moving body: it falls, is blocked by walls and can stand on them. */
  mover(actor: Actor, opts?: MoverOpts): Mover;
  /** Make an actor a fixed wall or floor that blocks movers. */
  wall(actor: Actor, opts?: WallOpts): void;
  /** Lay out a level from character rows. Cells may be walls, movers or plain actors. */
  tilemap(def: TilemapDef): Tilemap;
}

export interface MoverOpts {
  /** Multiplier for gravity. Default 1. */
  gravityScale?: number;
  /** Bounce, 0 to 1. Default 0. */
  bounce?: number;
  /** Seconds after walking off a ledge during which a jump still counts as grounded. Default 0.08. */
  coyoteTime?: number;
}

export interface Mover {
  readonly actor: Actor;
  /** Whether the actor stands on a wall (coyote time included). */
  readonly grounded: boolean;
  /** Whether the actor touches a wall on that side. */
  readonly touching: { readonly left: boolean; readonly right: boolean; readonly up: boolean };
  /** Jump with the given upward speed if grounded. Returns whether the jump happened. */
  jump(speed: number): boolean;
}

export interface WallOpts {
  /** One-way platform: movers pass through from below and land on top. Default false. */
  oneWay?: boolean;
}

export interface TilemapDef {
  /** Size of one cell in pixels. */
  tile: number;
  /** One string per row, one character per cell. */
  rows: string[];
  /** Character → what is created in that cell (the engine fills in the position). A space means empty. */
  legend: Record<string, TileDef>;
  /** Position of the map's top-left corner. By default the map is centred. */
  x?: number;
  y?: number;
}

export type TileDef = Omit<ActorDef, 'x' | 'y'> & {
  /** What the cell becomes. 'wall' and 'oneWay' block movers, 'mover' falls and is blocked, 'none' is a plain actor. Default 'none'. */
  role?: 'wall' | 'oneWay' | 'mover' | 'none';
};

export interface Tilemap {
  readonly cols: number;
  readonly rows: number;
  /** Cell coordinates → world coordinates (cell centre). */
  toWorld(col: number, row: number): Vec2;
  /** World coordinates → cell coordinates. */
  toCell(x: number, y: number): { col: number; row: number };
  /** The mover created for the first cell with this legend character, if its role is 'mover'. */
  mover(char: string): Mover | null;
}
