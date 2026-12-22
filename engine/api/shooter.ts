// Middle engine API: shooter module (version 0, under review)
//
// Games where things shoot at each other: top-down shooters, vertical and side-scrolling shoot-'em-ups,
// run-and-gun (together with the platformer module), tower defence turrets.
// Adds bullets, weapons with a fire rate, health and damage, and timed enemy waves to the core.
// Movement of ships and enemies stays ordinary actor code (vx, vy, update).

import type { Actor, ActorDef, Ctx, Rect } from './core';

/** Start the module for the current scene. Call it in the scene's `enter`. */
export function shooter(ctx: Ctx, opts?: ShooterOpts): Shooter {
  return ctx.use<Shooter>('shooter', opts);
}

export interface ShooterOpts {
  /**
   * Bullets that leave this area are removed. By default the area is what the camera shows plus a
   * margin of 100 pixels, and it follows the camera.
   */
  bounds?: Rect;
}

export interface Shooter {
  /** Fire one bullet. */
  fire(def: BulletDef): Actor;
  /** Fire `count` bullets spread evenly over `arc` degrees around the bullet's angle. */
  spread(def: BulletDef & { count: number; arc: number }): Actor[];
  /** A weapon: remembers what it shoots and how often it may. */
  weapon(def: WeaponDef): Weapon;
  /** Give an actor health. Bullets whose tags include one of `hurtBy` damage it. */
  target(actor: Actor, opts: TargetOpts): Target;
  /** The target made for an actor, if any. */
  targetOf(actor: Actor): Target | null;
  /** Run a list of timed spawns. Times are seconds from the call. */
  waves(list: WaveDef[]): Waves;
  /** Number of bullets alive now. */
  readonly bullets: number;
}

/** A bullet is an actor: give it an image, sheet or shape like any other. */
export type BulletDef = Omit<ActorDef, 'hit' | 'update'> & {
  /** Direction of flight in degrees: 0 is right, 90 is up. */
  angle: number;
  /** Pixels per second. */
  speed: number;
  /** Health taken from a target. Default 1. */
  damage?: number;
  /** Seconds until the bullet disappears by itself. Default 4. */
  life?: number;
  /** How many targets the bullet passes through before it stops. Default 0. */
  pierce?: number;
  /** Radius of the hit circle. By default half the smaller side of the appearance. */
  radius?: number;
  /** Pull in pixels per second squared, for example {x: 0, y: -900} for a lobbed shot. */
  gravity?: { x: number; y: number };
  /** Steer toward the nearest living target with this tag, turning at most `turn` degrees per second. */
  homing?: { tag: string; turn: number };
  /** Turn the picture to face the flight direction. Default true. */
  face?: boolean;
  /** Called when the bullet hits a target, before the damage is applied. */
  onHit?(bullet: Actor, target: Target): void;
};

export type WeaponDef = Omit<BulletDef, 'x' | 'y' | 'angle'> & {
  /** Seconds between shots. */
  cooldown: number;
  /** Bullets per shot. Default 1. */
  count?: number;
  /** Degrees the bullets of one shot are spread over. Default 0. */
  arc?: number;
  /** Random error per bullet in degrees, to either side. Default 0. */
  jitter?: number;
  /** Sound played on each shot. */
  sound?: string;
};

export interface Weapon {
  /** Whether enough time has passed since the last shot. */
  readonly ready: boolean;
  /** Shoot from this place in this direction if the weapon is ready. Returns whether it shot. Safe to call every frame while a button is held. */
  trigger(x: number, y: number, angle: number): boolean;
  /** Change the weapon, for example after a power-up. */
  set(change: Partial<WeaponDef>): void;
}

export interface TargetOpts {
  health: number;
  /** Bullet tags that damage this target, for example ['player-shot']. */
  hurtBy: string[];
  /** Seconds after a hit during which further hits are ignored. Default 0. */
  mercy?: number;
  /** Called after health was taken and the target is still alive. */
  onHurt?(target: Target, damage: number): void;
  /** Called when health reaches zero. By default the actor is destroyed; return false to keep it (for a death animation). */
  onDeath?(target: Target): boolean | void;
}

export interface Target {
  readonly actor: Actor;
  health: number;
  readonly maxHealth: number;
  readonly alive: boolean;
  /** Whether hits are being ignored right now (mercy time). */
  readonly safe: boolean;
  /** Take health directly, for example on touching an enemy. Respects mercy time. Returns whether it counted. */
  hurt(damage: number): boolean;
  heal(amount: number): void;
}

export interface WaveDef {
  /** Seconds after waves() was called. */
  at: number;
  /** How many times `spawn` is called. Default 1. */
  count?: number;
  /** Seconds between those calls. Default 0. */
  gap?: number;
  /** Create one enemy. `index` counts from 0 within this wave. */
  spawn(index: number): void;
}

export interface Waves {
  /** Whether every spawn of every wave has happened. */
  readonly done: boolean;
  /** Seconds since the waves started. */
  readonly time: number;
  stop(): void;
}
