// Middle engine API: defence module (version 0, under review)
//
// Tower defence and anything like it: walkers that follow a road, towers that pick a walker in range and
// shoot at it. Money, lives, build menus and the waves' contents stay in game code; this module moves the
// walkers, aims and fires the towers, and reports what happened.

import type { Actor, ActorDef, Ctx, Vec2 } from './core';

/** Start the module for the current scene. Call it in the scene's `enter`. */
export function defense(ctx: Ctx, opts?: DefenseOpts): Defense {
  return ctx.use<Defense>('defense', opts);
}

export interface DefenseOpts {
  /** A walker reached the end of its road. It is removed after this call. */
  onLeak?(walker: Walker): void;
  /** A walker's health reached 0. It is removed after this call. `by` is null when game code hurt it. */
  onKill?(walker: Walker, by: Tower | null): void;
}

export interface WalkerDef extends ActorDef {
  /** Name of the road it follows. x and y of the definition are ignored: it starts at the road's first point. */
  road: string;
  /** Pixels per second. */
  speed: number;
  health: number;
  /** Turn the appearance to face the way it walks. Default false. */
  face?: boolean;
  /** Anything the game wants to keep with it: a reward, a kind. */
  data?: unknown;
}

export interface Walker {
  readonly actor: Actor;
  readonly road: string;
  health: number;
  readonly maxHealth: number;
  speed: number;
  /** Distance walked along the road, in pixels. */
  readonly walked: number;
  /** 0 at the start of the road, 1 at its end. */
  readonly progress: number;
  readonly alive: boolean;
  readonly data: unknown;
  /** Take health away. Returns true when this killed it. */
  hurt(damage: number, by?: Tower): boolean;
  /** Walk at `factor` of the normal speed for some seconds. The strongest slow-down wins. */
  slow(factor: number, seconds: number): void;
}

export interface TowerDef extends ActorDef {
  /** How far it reaches, in pixels. */
  range: number;
  /** Seconds between shots. */
  cooldown: number;
  damage: number;
  /** Which walker in range it picks. Default 'first': the one furthest along its road. */
  aim?: 'first' | 'last' | 'near' | 'strong' | 'weak';
  /**
   * What flies to the walker. Without it the hit lands at once.
   * A shot follows its walker and cannot miss; when the walker is gone first, the shot vanishes.
   */
  shot?: Omit<ActorDef, 'x' | 'y'> & { speed: number };
  /** Walkers within this many pixels of the one hit are hurt too. */
  splash?: number;
  /** Slow every walker that is hurt. */
  slow?: { factor: number; seconds: number };
  /** Turn the tower's appearance to the walker it shoots at. Default false. */
  face?: boolean;
  /** Sound played at each shot (a name from assets.sounds). */
  sound?: string;
  /** Called for each shot, for a flash or a recoil. */
  onFire?(tower: Tower, at: Walker): void;
}

export interface Tower {
  readonly actor: Actor;
  /** These can change while the game runs: an upgrade is `tower.damage *= 2`. */
  range: number;
  cooldown: number;
  damage: number;
  aim: 'first' | 'last' | 'near' | 'strong' | 'weak';
  /** Shots fired and walkers killed so far. */
  readonly shots: number;
  readonly kills: number;
  /** Take the tower off the field. */
  remove(): void;
}

export interface Defense {
  /** Lay a road through these points. Walkers go from the first to the last. */
  road(name: string, points: Vec2[]): void;
  /** Length of a road in pixels. */
  length(road: string): number;
  /** The place on a road after `distance` pixels. */
  pointAt(road: string, distance: number): Vec2;
  /** Send one walker down its road. */
  send(def: WalkerDef): Walker;
  /** Build a tower. */
  tower(def: TowerDef): Tower;
  /** Walkers on the field, furthest along first. */
  readonly walkers: readonly Walker[];
  readonly towers: readonly Tower[];
  /** Distance from a point to the nearest road, to keep towers off the roads. Infinity without roads. */
  distanceToRoad(x: number, y: number): number;
  /** The walker of an actor, or null: for taps and for the game's own hits. */
  walkerOf(actor: Actor): Walker | null;
}
