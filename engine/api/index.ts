// Middle engine API (version 0, under review)
//
// Rules:
// 1. Game code may import only from this file. It never touches the base engine (Cocos etc.).
// 2. This file holds only types and the entry function. No base-engine types appear here,
//    so it stays unchanged when the base engine is swapped.
// 3. Coordinates: pixels at the design resolution, origin at the screen centre, x right, y up.
//    Angles are in degrees, counter-clockwise positive.
// 4. Time is in seconds.

// ───────── Entry ─────────

/** A game is one GameDef. A game file writes `export default defineGame({...})`. */
export interface GameDef {
  /** Design resolution and orientation. The engine scales and letterboxes on desktop, tablet and phone. */
  screen: { width: number; height: number; orientation: 'landscape' | 'portrait' | 'any' };
  /** Assets used by the game, referenced by name. The engine loads them and shows progress. */
  assets: AssetList;
  /** Actions used by the game. A game knows action names only, never physical keys. */
  actions: Record<string, ActionDef>;
  /** Scene table. */
  scenes: Record<string, SceneDef>;
  /** Name of the first scene. */
  start: string;
}

export declare function defineGame(def: GameDef): GameDef;

// ───────── Assets ─────────

export interface AssetList {
  images?: Record<string, string>;                 // name → file path
  sheets?: Record<string, SheetDef>;               // sprite sheets for frame animation
  sounds?: Record<string, string>;                 // short sound effects
  music?: Record<string, string>;                  // background music
  fonts?: Record<string, string>;
  data?: Record<string, string>;                   // JSON data (levels etc.)
}

export interface SheetDef {
  file: string;
  frameWidth: number;
  frameHeight: number;
  /** Animation name → frame indices and speed. */
  anims?: Record<string, { frames: number[]; fps: number; loop?: boolean }>;
}

// ───────── Scenes ─────────

export interface SceneDef {
  /** Called once on entering the scene; create actors and UI here. `data` is what goto passed. */
  enter(ctx: Ctx, data?: unknown): void;
  /** Called every frame. `dt` is the frame time in seconds (already clamped by the engine). */
  update?(ctx: Ctx, dt: number): void;
  /** Called on leaving the scene. The engine removes the scene's actors and timers itself. */
  leave?(ctx: Ctx): void;
}

/** Everything a game can use comes from here. */
export interface Ctx {
  readonly world: World;
  readonly input: Input;
  readonly audio: Audio;
  readonly ui: UI;
  readonly save: Save;
  readonly platform: Platform;
  readonly camera: Camera;
  readonly time: Time;
  readonly random: Random;
  readonly screen: { readonly width: number; readonly height: number };
  /** Switch to another scene. */
  goto(scene: string, data?: unknown): void;
  /** Read a JSON entry of assets.data. */
  data<T = unknown>(name: string): T;
}

// ───────── Actors ─────────

export interface World {
  /** Create an actor. */
  spawn(def: ActorDef): Actor;
  /** Find actors by tag. */
  find(tag: string): Actor[];
  /** Called when actors of the two tags touch. The returned function cancels it. */
  onHit(tagA: string, tagB: string, fn: (a: Actor, b: Actor) => void): Off;
  /** Gravity in pixels per second squared. Default {x: 0, y: 0}. */
  gravity: Vec2;
  /** Lay out a tile map from character rows. */
  tilemap(def: TilemapDef): Tilemap;
}

export interface ActorDef {
  x: number;
  y: number;
  /** Appearance, one of four. With none the actor is invisible (a trigger zone, for example). */
  image?: string;
  sheet?: { name: string; anim?: string };
  shape?: ShapeDef;
  text?: TextDef;
  /** Tags, used for lookup and collision groups. */
  tags?: string[];
  /** Collision body. Without one the actor takes no part in collisions. */
  body?: BodyDef;
  /** Draw order, higher is on top. Default 0. */
  layer?: number;
  /** Called every frame. */
  update?(self: Actor, dt: number): void;
}

export interface Actor {
  x: number;
  y: number;
  angle: number;
  scaleX: number;
  scaleY: number;
  alpha: number;
  visible: boolean;
  layer: number;
  /** Velocity in pixels per second. With a body the engine moves the actor by velocity and gravity and resolves blocking. */
  vx: number;
  vy: number;
  readonly tags: readonly string[];
  readonly alive: boolean;
  /** Whether the actor stands on something solid (for platformers). */
  readonly grounded: boolean;
  /** Data the game attaches itself (health, score value etc.). */
  state: Record<string, unknown>;
  play(anim: string): void;
  setImage(name: string): void;
  setText(text: string): void;
  has(tag: string): boolean;
  /** Destroy the actor. */
  kill(): void;
  /** Called when this actor is clicked or touched. */
  onTap(fn: () => void): Off;
  /** Tween: move the given properties to their targets within `seconds`. */
  tween(to: Partial<Pick<Actor, 'x' | 'y' | 'angle' | 'scaleX' | 'scaleY' | 'alpha'>>, seconds: number, ease?: Ease): Promise<void>;
}

export type ShapeDef =
  | { kind: 'rect'; width: number; height: number; color: Color; radius?: number }
  | { kind: 'circle'; radius: number; color: Color };

export interface TextDef {
  text: string;
  size: number;
  color?: Color;
  font?: string;
  align?: 'left' | 'center' | 'right';
}

export interface BodyDef {
  /** solid: blocks others and is blocked (walls, ground, player). sensor: only reports contact, never blocks (coins, bullets). */
  kind: 'solid' | 'sensor';
  /** Collision shape. Defaults to the size of the appearance. */
  shape?: { kind: 'rect'; width: number; height: number } | { kind: 'circle'; radius: number };
  /** Never moves (ground, walls). Default false. */
  fixed?: boolean;
  /** Multiplier for gravity. Default 1. */
  gravityScale?: number;
  /** Bounce, 0 to 1. Default 0. */
  bounce?: number;
}

export interface TilemapDef {
  /** Size of one cell in pixels. */
  tile: number;
  /** One string per row, one character per cell. */
  rows: string[];
  /** Character → the actor created in that cell (the engine fills in the position). A space means empty. */
  legend: Record<string, Omit<ActorDef, 'x' | 'y'>>;
  /** Position of the map's top-left corner. By default the map is centred. */
  x?: number;
  y?: number;
}

export interface Tilemap {
  readonly cols: number;
  readonly rows: number;
  /** Cell coordinates → world coordinates (cell centre). */
  toWorld(col: number, row: number): Vec2;
  /** World coordinates → cell coordinates. */
  toCell(x: number, y: number): { col: number; row: number };
}

// ───────── Input ─────────
// A game declares actions; the engine connects keyboard, mouse, gamepad and on-screen
// touch controls to them. On phones the engine draws the virtual controls and the player
// can reposition them in the settings. Game code is not involved.

export type ActionDef =
  /** A button, such as jump or fire. */
  | { kind: 'button'; label: string; keys?: Key[] }
  /** A direction, such as movement. Arrow keys / WASD on desktop, a virtual stick on phones. */
  | { kind: 'stick'; label: string; keys?: 'arrows' | 'wasd' | 'both'; axes?: 'both' | 'horizontal' | 'vertical' };

/** A KeyboardEvent.code value, for example 'Space', 'KeyZ', 'Enter'. */
export type Key = string;

export interface Input {
  /** Whether the button is held now. */
  down(action: string): boolean;
  /** Whether the button went down in this frame. */
  pressed(action: string): boolean;
  /** Whether the button was released in this frame. */
  released(action: string): boolean;
  /** Direction; x and y are each between -1 and 1. */
  stick(action: string): Vec2;
  /** Pointer (mouse or first finger) position and state in world coordinates. For tap games. */
  readonly pointer: { readonly x: number; readonly y: number; readonly down: boolean; readonly pressed: boolean };
  /** Swipe gesture (match games, 2048 and the like). */
  onSwipe(fn: (dir: 'up' | 'down' | 'left' | 'right') => void): Off;
}

// ───────── Audio ─────────

export interface Audio {
  play(sound: string, opts?: { volume?: number; rate?: number }): void;
  music(name: string | null, opts?: { volume?: number; fade?: number }): void;
  // Master volume and mute belong to the platform's settings screen, not to the game.
}

// ───────── UI ─────────
// Things fixed to the screen that do not follow the camera. Positions use a nine-point
// anchor plus an offset and automatically avoid phone notches and the virtual controls.

export type Anchor = 'top-left' | 'top' | 'top-right' | 'left' | 'center' | 'right' | 'bottom-left' | 'bottom' | 'bottom-right';

export interface UI {
  text(def: { anchor: Anchor; dx?: number; dy?: number } & TextDef): UIText;
  button(def: { anchor: Anchor; dx?: number; dy?: number; label: string; onTap: () => void }): UIItem;
  bar(def: { anchor: Anchor; dx?: number; dy?: number; width: number; height: number; color: Color; value: number }): UIBar;
  /** A centred dialog with one to three buttons. Resolves to the index the player chose. The game is paused until then. */
  dialog(def: { title: string; text?: string; buttons: string[] }): Promise<number>;
}

export interface UIItem { visible: boolean; remove(): void }
export interface UIText extends UIItem { set(text: string): void }
/** `value` is between 0 and 1. */
export interface UIBar extends UIItem { set(value: number): void }

// ───────── Camera ─────────

export interface Camera {
  x: number;
  y: number;
  zoom: number;
  /** Follow an actor. `bounds` is the area the camera may not leave. */
  follow(actor: Actor | null, opts?: { lerp?: number; bounds?: Rect }): void;
  shake(strength: number, seconds: number): void;
}

// ───────── Time and random ─────────

export interface Time {
  /** Seconds since the current scene was entered. */
  readonly now: number;
  after(seconds: number, fn: () => void): Off;
  every(seconds: number, fn: () => void): Off;
  wait(seconds: number): Promise<void>;
  /** Time scale: 1 is normal, 0 is paused. */
  scale: number;
}

export interface Random {
  /** 0 to 1. */
  next(): number;
  /** Both ends inclusive. */
  int(min: number, max: number): number;
  range(min: number, max: number): number;
  pick<T>(list: readonly T[]): T;
  shuffle<T>(list: T[]): T[];
  chance(p: number): boolean;
}

// ───────── Save ─────────
// One save per player per game. Stored on the device when not signed in, on the platform when signed in.

export interface Save {
  get<T>(key: string, fallback: T): T;
  set(key: string, value: unknown): void;
}

// ───────── Platform ─────────
// Ads, payment and ranking are polymorphic: AdSense / Stripe on the web, AdMob / in-app
// purchase inside the apps, empty implementations in exported projects. Game code never changes.

export interface Platform {
  readonly ads: Ads;
  readonly pay: Pay;
  readonly rank: Rank;
  /** Tell the platform how far the game has progressed; used for statistics and automatic playtests. */
  event(name: 'level_start' | 'level_end' | 'game_over' | string, data?: Record<string, unknown>): void;
  /** Current language, for example 'ja', 'en', 'zh'. */
  readonly lang: string;
}

export interface Ads {
  /** Call at a natural pause (level cleared, after death). The platform decides whether to show an ad. The game is paused and muted meanwhile. */
  break(): Promise<void>;
  /** Rewarded ad. Resolves to true when watched to the end, false when skipped or unavailable. */
  reward(): Promise<boolean>;
  /** Whether a rewarded ad is available now (to decide whether to show a "watch an ad to revive" button). */
  readonly rewardReady: boolean;
}

export interface Pay {
  /** Products are configured on the creation platform and bought here by id. Resolves to true on success. */
  buy(productId: string): Promise<boolean>;
  /** Whether the player already owns a one-time product. */
  owns(productId: string): boolean;
}

export interface Rank {
  /** Submit a score. Without `board` the default board is used. */
  submit(score: number, board?: string): void;
  /** Open the platform's ranking screen. */
  show(board?: string): void;
}

// ───────── Small types ─────────

export interface Vec2 { x: number; y: number }
export interface Rect { x: number; y: number; width: number; height: number }
/** '#rrggbb' or '#rrggbbaa' */
export type Color = string;
export type Ease = 'linear' | 'in' | 'out' | 'in-out' | 'back' | 'bounce';
/** Call it to cancel. */
export type Off = () => void;
