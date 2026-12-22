// Middle engine API: physics for the 3D stage (version 0, under review)
//
// Real rigid bodies for things on a 3D stage (engine/api/stage3d.ts): they fall, stack, roll and push each other.
// On top of it come the two general pieces every 3D game asks for: a character that walks and jumps, and a camera
// that follows it. Units, axes and angles are those of the stage: y is up, z is forward, one unit is about a metre.
// A thing gets a body; from then on the body moves the thing. Set the thing's x, y or z yourself and the body
// jumps there. Only things without a parent can have a body.

import type { Ctx, Off } from './core';
import type { Stage3D, Thing, Vec3 } from './stage3d';

/** Start the layer for a stage. Call it in the scene's `enter`, after stage3d(). */
export function physics3d(ctx: Ctx, stage: Stage3D, opts?: Physics3DOpts): Physics3D {
  return ctx.use<Physics3D>('physics3d', { ...opts, stage });
}

export interface Physics3DOpts {
  /** Downward pull in units per second squared. Default 20 (stronger than the real 9.8: games feel better so). */
  gravity?: number;
}

export type Shape3D =
  | { kind: 'box'; size: [number, number, number] }
  | { kind: 'sphere'; radius: number }
  /** Stands along y; `height` is the whole height, round ends included. */
  | { kind: 'capsule'; radius: number; height: number };

export interface Body3DDef {
  /** 'moving': pushed by gravity and hits. 'fixed': never moves. 'driven': moved by game code, carries and pushes moving bodies. Default 'moving'. */
  kind?: 'moving' | 'fixed' | 'driven';
  shape: Shape3D;
  /** Centre of the shape, relative to the thing. Default 0, 0, 0. */
  offset?: [number, number, number];
  /** Default 1. Only the relation between bodies matters. */
  mass?: number;
  /**
   * 0 slides like ice, 1 grips. When two bodies meet, their values are multiplied (bounce too).
   * Defaults: 0.6 for moving bodies, 1 for fixed ones, so against floors and walls the moving body's own value counts.
   */
  friction?: number;
  /** 0 does not bounce, 1 bounces back to the same height. Default 0 for moving bodies, 1 for fixed ones. */
  bounce?: number;
  /** Nothing collides with it, but touches are still reported. */
  sensor?: boolean;
  /** Keep it upright. Default false. */
  fixedAngle?: boolean;
  /** How quickly it loses speed and spin on its own. Default 0. */
  drag?: number;
  /** How much gravity pulls it: 0 floats, 1 normal. Default 1. */
  gravity?: number;
}

export interface Touch3D {
  /** A point where the two bodies meet. */
  x: number; y: number; z: number;
  /** Direction from the other body to this one, length 1. ny > 0.5 means this body stands on the other. */
  nx: number; ny: number; nz: number;
}

export interface Body3D {
  readonly thing: Thing;
  kind: 'moving' | 'fixed' | 'driven';
  /** Velocity in units per second. */
  vx: number; vy: number; vz: number;
  /** Add to the velocity at once, whatever the mass. */
  push(vx: number, vy: number, vz: number): void;
  /** Speed it up steadily; call every frame while it lasts. Units per second squared, whatever the mass. */
  accelerate(ax: number, ay: number, az: number): void;
  /** Bodies it touches right now. */
  readonly touching: readonly Body3D[];
  onTouch(fn: (other: Body3D, touch: Touch3D) => void): Off;
  onLeave(fn: (other: Body3D) => void): Off;
  /** Take the body away; the thing stays. Removing the thing removes its body too. */
  remove(): void;
}

export interface RayHit3D {
  body: Body3D;
  x: number; y: number; z: number;
  nx: number; ny: number; nz: number;
  distance: number;
}

export interface Character3DOpts {
  /** Top speed in units per second. */
  speed: number;
  /** Height of a jump in units. Default 0: cannot jump. */
  jump?: number;
  /** Size of its capsule. Defaults: radius 0.4, height 1.8. The thing's origin is at its feet. */
  radius?: number;
  height?: number;
  /** Seconds to reach top speed and to stop. Default 0.1; three times as long in the air. */
  response?: number;
  /** Turn the thing to face the way it walks. Default true. */
  turn?: boolean;
}

export interface Character3D {
  readonly thing: Thing;
  readonly body: Body3D;
  /** Where it wants to go on the ground, each from -1 to 1: x right, z forward. Call every frame. */
  move(x: number, z: number): void;
  /** Ask for a jump. Returns true when it happens now; an early press is remembered for a moment. */
  jump(): boolean;
  readonly grounded: boolean;
  /** Throw it and take control away for some seconds. */
  knock(vx: number, vy: number, vz: number, seconds?: number): void;
  speed: number;
}

export interface Physics3D {
  /** Downward pull, units per second squared. */
  gravity: number;
  /** Give a thing a body. */
  body(thing: Thing, def: Body3DDef): Body3D;
  bodyOf(thing: Thing): Body3D | null;
  /** An endless flat floor at this height. */
  floor(y?: number, def?: Pick<Body3DDef, 'friction' | 'bounce'>): Body3D;
  /** An invisible fixed box: walls, ledges, trigger areas (with sensor). */
  block(centre: Vec3, size: [number, number, number], def?: Pick<Body3DDef, 'friction' | 'bounce' | 'sensor'>): Body3D;
  /** The first body a straight line meets, or null. */
  ray(from: Vec3, to: Vec3, opts?: { skip?: Body3D }): RayHit3D | null;
  /** Push every moving body near a point away from it: `power` units per second at the centre, fading to 0 at `radius`. */
  blast(at: Vec3, radius: number, power: number, opts?: { skip?: Body3D }): { body: Body3D; strength: number }[];

  /** Make a thing a character that game code steers. */
  character(thing: Thing, opts: Character3DOpts): Character3D;
  /**
   * Let the stage's view follow a thing from behind and above. Returns a function that stops it.
   * `distance` behind (default 8), `height` above (default 4), `ease` seconds to catch up (default 0.25),
   * `turn`: swing round behind the thing as it turns (default false: the view keeps looking along z).
   */
  follow(thing: Thing, opts?: { distance?: number; height?: number; ease?: number; turn?: boolean; lookUp?: number }): () => void;
}
