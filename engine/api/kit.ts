// Middle engine API: general layer (version 0, under review)
//
// Ready-made things that stand on the physics layer (engine/api/physics.ts) and that most games need whatever
// their type: a character that walks and jumps on real bodies, zones, pickups, things that break, moving platforms,
// thrown things, blasts, dragging with the finger. Each is a few lines of game code instead of a hundred.
//
// `kit(ctx)` starts the physics layer itself: use `kit.physics` for walls, bodies and joints, and do not call
// `physics(ctx)` in the same scene. Numbers are in pixels, seconds and degrees, as everywhere.

import type { Actor, ActorDef, Ctx, Rect, Vec2 } from './core';
import type { Body, BodyDef, Physics, PhysicsOpts, Touch } from './physics';

/** Start the layer for the current scene. Call it in the scene's `enter`. */
export function kit(ctx: Ctx, opts?: PhysicsOpts): Kit {
  return ctx.use<Kit>('kit', opts);
}

export interface CharacterOpts {
  /** 'side': seen from the side, gravity pulls down, it can jump. 'top': seen from above, moves in all directions. Default 'side'. */
  view?: 'side' | 'top';
  /** Top speed in pixels per second. */
  speed: number;
  /** Seconds to reach top speed and to stop. Default 0.08. In the air (side view) it takes three times as long. */
  response?: number;
  /** Height of a jump in pixels (side view). Default 0: cannot jump. */
  jump?: number;
  /** Extra jumps in the air. Default 0. */
  airJumps?: number;
  /** Seconds after walking off an edge in which a jump still works. Default 0.1. */
  coyote?: number;
  /** Seconds a jump pressed too early is remembered. Default 0.1. */
  buffer?: number;
  /** Options of its body. The angle is always fixed; friction defaults to 0 so it does not stick to walls. */
  body?: BodyDef;
}

export interface Character {
  readonly actor: Actor;
  readonly body: Body;
  /** Where it wants to go, each from -1 to 1; call every frame. Side view uses only x. */
  move(x: number, y?: number): void;
  /** Ask for a jump. Returns true when it happens now; an early press is remembered for a moment. */
  jump(): boolean;
  /** Stop rising now, for a lower jump when the button is let go early. */
  cutJump(): void;
  /** Standing on something (side view). */
  readonly grounded: boolean;
  /** The body it stands on, or null. */
  readonly ground: Body | null;
  /** -1 left, 1 right: the last direction it moved in. */
  readonly facing: -1 | 1;
  /** Throw it back and take control away for some seconds. */
  knock(vx: number, vy: number, seconds?: number): void;
  readonly stunned: boolean;
  speed: number;
}

export interface Zone {
  readonly body: Body;
  /** Bodies inside right now. */
  readonly inside: readonly Body[];
  remove(): void;
}

export interface Breakable {
  readonly body: Body;
  health: number;
  /** Take health away. Returns true when this broke it. */
  hurt(damage: number): boolean;
  readonly broken: boolean;
}

export interface Platform {
  readonly body: Body;
  /** Stop and go. */
  paused: boolean;
}

/** A character that walks by itself. */
export interface Walker {
  readonly character: Character;
  /** What it is doing: 'patrol' walking its beat, 'chase' going after its target, 'wait' standing. */
  readonly state: 'patrol' | 'chase' | 'wait';
  /** Stop and go. */
  paused: boolean;
}

/** A map of where a top-down character can walk, in square cells. */
export interface Paths {
  /** The way from one point to another around fixed bodies, as points to walk to in order; null when there is none. */
  find(from: Vec2, to: Vec2): Vec2[] | null;
  /** Whether a point is free to stand on. */
  free(x: number, y: number): boolean;
  /** Look at the fixed bodies again, after walls were added or removed. */
  refresh(): void;
}

export interface Car {
  readonly body: Body;
  readonly wheels: [Body, Body];
  /** -1 full speed backward to 1 full speed forward; call when it changes. */
  drive(power: number): void;
}

export interface Kit {
  readonly physics: Physics;

  /** Make an actor a character that game code steers. */
  character(actor: Actor, opts: CharacterOpts): Character;

  /** An invisible area that reports what enters and leaves it: goals, pits, doors, checkpoints. */
  zone(area: Rect, opts: { groups?: string[]; onEnter?(body: Body): void; onLeave?(body: Body): void }): Zone;

  /** Something that is taken when a body of the given groups touches it; the actor is then removed. */
  pickup(actor: Actor, opts: { by: string[]; onTake(taker: Body): void; /** Fly toward a taker that is this close. */ magnet?: number }): Body;

  /**
   * Something that takes damage and breaks: crates, blocks, glass.
   * With `impact`, hits hurt it by themselves: damage = (speed of the hit - impact.from) * impact.scale.
   */
  breakable(actor: Actor, opts: {
    health: number;
    body?: BodyDef;
    impact?: { from: number; scale?: number };
    /** Small pieces that fly off and vanish when it breaks. */
    pieces?: { count: number; color: string; size?: number };
    onBreak?(self: Breakable): void;
  }): Breakable;

  /** A platform that travels between points and carries what stands on it. It starts at the actor's place. */
  platform(actor: Actor, opts: { to: Vec2[]; speed: number; /** Seconds to rest at each point. Default 0. */ wait?: number; /** 'back': there and back again. 'round': on to the first point. 'once': stop at the last. Default 'back'. */ mode?: 'back' | 'round' | 'once'; body?: BodyDef }): Platform;

  /**
   * Throw something: arrows, grenades, balls. It flies as a real body.
   * `onHit` is called for each body it touches; the thrown thing is removed after the first, unless onHit returns false.
   */
  launch(def: ActorDef & {
    vx: number; vy: number;
    body?: BodyDef;
    /** Seconds until it vanishes on its own. Default 5. */
    life?: number;
    /** The thrower: never hit. */
    skip?: Body;
    onHit?(other: Body, touch: Touch, self: Body): boolean | void;
  }): Body;

  /** Push every moving body near a point away from it: `power` pixels per second at the centre, fading to 0 at `radius`. Returns the bodies reached, with how strongly (0 to 1). */
  blast(x: number, y: number, radius: number, power: number, opts?: { skip?: Body; groups?: string[] }): { body: Body; strength: number }[];

  /**
   * Let a side-view character walk a beat by itself: it turns round at walls, at edges it would fall off, and at
   * the ends of `range` (x from, x to) when one is given. With `chase`, it goes after that actor while it sees it
   * within `sight` pixels (nothing fixed in between) and returns to its beat when it lost it for `forget` seconds.
   */
  patrol(character: Character, opts?: { range?: [number, number]; chase?: Actor; sight?: number; forget?: number; onSee?(): void; onLose?(): void }): Walker;

  /** Work out where a top-down character can walk: cells of `cell` pixels inside `area` that no fixed body covers. */
  paths(area: Rect, cell: number): Paths;

  /** A hanging bridge of planks between two points; it sags and swings under what walks on it. Returns the planks. */
  bridge(from: Vec2, to: Vec2, opts: { planks: number; thickness?: number; color: string; sag?: number }): Body[];

  /** A small car: a body on two motor wheels. `x`, `y` is the middle of the body. */
  car(x: number, y: number, opts: { width: number; height: number; wheel: number; color: string; wheelColor: string; /** Top turning speed of the wheels in degrees per second, default 720. */ speed?: number; /** Strength of the motors; by default enough for a steep slope. */ power?: number; group?: string }): Car;

  /** Let the player grab moving bodies with the pointer and drag or fling them. Returns a function that turns it off. */
  drag(opts?: { groups?: string[]; /** How hard the body follows the finger, default 12. */ pull?: number; onGrab?(body: Body): void; onRelease?(body: Body): void }): () => void;
}
