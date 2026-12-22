// Middle engine API: physics layer (version 0, under review)
//
// Real rigid-body physics for the flat world: things fall, stack, roll, bounce, push each other and hang on joints.
// It is the ground the general layer (engine/api/kit.ts) stands on, and games may use it directly.
//
// All numbers are in the game's own units: pixels, pixels per second, degrees. y is up.
// An actor gets a body; from then on the body moves the actor. Set `actor.x` or `actor.y` yourself and the body
// jumps there (a teleport); to move it the physical way change its velocity or push it.
// The older type modules (platformer, shooter, grid, ...) do their own simple collision and do not need this layer.
// A game that uses physics is built with the 2D physics part of the base engine; other games stay small.

import type { Actor, Ctx, Off, Rect, Vec2 } from './core';

/** Start the layer for the current scene. Call it in the scene's `enter`. */
export function physics(ctx: Ctx, opts?: PhysicsOpts): Physics {
  return ctx.use<Physics>('physics', opts);
}

export interface PhysicsOpts {
  /** Pull on every moving body, in pixels per second squared. Default { x: 0, y: -1500 }. Use { x: 0, y: 0 } for a top-down game. */
  gravity?: Vec2;
  /** Pairs of groups that pass through each other, e.g. [['player', 'pickup'], ['enemy', 'enemy']]. */
  ignore?: [string, string][];
}

export type BodyShape =
  | { kind: 'rect'; width: number; height: number }
  | { kind: 'circle'; radius: number }
  /** Corners in order, counter-clockwise, relative to the actor's centre. Must be convex, at most 8 corners. */
  | { kind: 'polygon'; points: Vec2[] };

export interface BodyDef {
  /**
   * 'moving': pushed around by gravity, hits and joints. The default.
   * 'fixed': never moves: ground, walls.
   * 'driven': moved by game code (set the actor's x, y, angle each frame); it carries and pushes moving bodies but nothing pushes it: lifts, doors.
   */
  kind?: 'moving' | 'fixed' | 'driven';
  /** Default: the actor's hit area, else the size of its appearance. */
  shape?: BodyShape;
  /** Weight per area; only the relation between bodies matters. Default 1. */
  density?: number;
  /** 0 slides like ice, 1 grips. Default 0.3. */
  friction?: number;
  /** 0 does not bounce, 1 bounces back to the same height. Default 0. */
  bounce?: number;
  /** Nothing collides with it, but touches are still reported: trigger zones, pickups. */
  sensor?: boolean;
  /** Keep it upright. Default false. */
  fixedAngle?: boolean;
  /** For small fast things, so they never fly through thin walls. Costs speed; default false. */
  fast?: boolean;
  /** How quickly it loses speed and spin on its own (air, water). Default 0. */
  drag?: number;
  spinDrag?: number;
  /** How much gravity pulls it: 0 floats, 1 normal, -1 rises. Default 1. */
  gravity?: number;
  /** Name used by `ignore` and by ray filters. Default 'default'. */
  group?: string;
}

export interface Touch {
  /** A point where the two bodies meet. */
  x: number; y: number;
  /** Direction from the other body to this one, length 1. ny > 0.5 means this body stands on the other. */
  nx: number; ny: number;
}

export interface Body {
  readonly actor: Actor;
  readonly group: string;
  kind: 'moving' | 'fixed' | 'driven';
  /** Velocity in pixels per second. */
  vx: number;
  vy: number;
  /** Turning speed in degrees per second, counter-clockwise. */
  spin: number;
  readonly mass: number;
  /** Add to the velocity at once, whatever the mass: a jump, a knock-back, a throw. */
  push(vx: number, vy: number): void;
  /** Speed it up steadily; call every frame while it lasts. In pixels per second squared, whatever the mass: an engine, wind. */
  accelerate(ax: number, ay: number): void;
  /** Add to the turning speed, in degrees per second. */
  twist(spin: number): void;
  /** Bodies it touches right now. */
  readonly touching: readonly Body[];
  /** Called when it starts to touch another body. */
  onTouch(fn: (other: Body, touch: Touch) => void): Off;
  /** Called when it stops touching another body. */
  onLeave(fn: (other: Body) => void): Off;
  sensor: boolean;
  gravity: number;
  /** Take the body away; the actor stays. Killing the actor removes its body too. */
  remove(): void;
}

export interface Joint { remove(): void }
/** A pin with a motor: change how fast it turns, in degrees per second. */
export interface Pin extends Joint { speed: number }

export interface RayHit {
  body: Body;
  x: number; y: number;
  /** Direction the surface faces at that point, length 1. */
  nx: number; ny: number;
  /** Distance from the start of the ray. */
  distance: number;
}

export interface Physics {
  gravity: Vec2;
  /** Give an actor a body. An actor has at most one. */
  body(actor: Actor, def?: BodyDef): Body;
  bodyOf(actor: Actor): Body | null;
  /** An invisible fixed block: ground, walls, ledges. x and y are its centre. */
  wall(x: number, y: number, width: number, height: number, def?: Pick<BodyDef, 'friction' | 'bounce' | 'group' | 'sensor'>): Body;
  /** Four walls around an area, so nothing leaves it. */
  fence(area: Rect, def?: Pick<BodyDef, 'friction' | 'bounce' | 'group'>): Body[];

  /**
   * Pin two bodies together at a point of the world so they turn around it: wheels, doors, pendulums, chains. `b` null pins to the world.
   * `min` and `max` limit how far `a` may turn against `b`, in degrees counter-clockwise, counted from the pose at the moment of pinning.
   * A motor's `speed` is the turning of `b` seen from `a`, in degrees per second counter-clockwise.
   */
  pin(a: Body, b: Body | null, at: Vec2, opts?: { min?: number; max?: number; motor?: { speed: number; power: number } }): Pin;
  /** Keep two bodies at most `length` apart (default: as far as they are now), like a rope. */
  rope(a: Body, b: Body, opts?: { length?: number }): Joint;
  /** Pull two bodies toward a distance like a spring. `stiffness` in swings per second (default 4), `damping` 0 to 1 (default 0.5). */
  spring(a: Body, b: Body, opts?: { length?: number; stiffness?: number; damping?: number }): Joint;
  /** Glue two bodies together as they are now. */
  weld(a: Body, b: Body): Joint;

  /** The first body a straight line meets, or null. `groups` limits what can be met. */
  ray(from: Vec2, to: Vec2, opts?: { groups?: string[]; skip?: Body }): RayHit | null;
  /** Bodies whose shape covers a point. */
  at(x: number, y: number): Body[];
  /** Bodies whose bounding box overlaps an area. */
  inRect(area: Rect): Body[];
}
