// Middle engine API: core (version 0, under review)
//
// The core is what every game uses. Features that belong to one kind of game live in
// type modules next to this file (platformer.ts, grid.ts, ...). A module depends on the
// core only, never on another module. A game may use several modules.
//
// Rules:
// 1. Game code may import only from engine/api. It never touches the base engine (Cocos etc.).
// 2. These files hold only types and thin entry functions. No base-engine types appear here,
//    so they stay unchanged when the base engine is swapped.
// 3. Coordinates: pixels at the design resolution, origin at the screen centre, x right, y up.
//    Angles are in degrees, counter-clockwise positive.
// 4. Time is in seconds.

// ───────── Entry ─────────

/** A game is one GameDef. A game file writes `export default defineGame({...})`. */
export interface GameDef {
  /**
   * Design resolution and orientation. The engine scales and letterboxes on desktop, tablet and phone.
   *
   * `fill: true` lets the picture reach the edges of a screen of another shape instead of leaving black bars:
   * nothing is stretched, the player simply sees more around the design screen. A phone is longer than 16:9, so a
   * 540×960 game sees up to 540×1260 there, and up to 720×960 on a tablet (the picture grows to between 4:3 and
   * 21:9; beyond that the bars come back). The design screen stays in the middle and is always seen whole, so the
   * game itself is laid out for it as before. What a game with `fill` has to do: draw its background over the whole
   * of `ctx.screen.full`, and keep everything a player must see or press inside the design screen. Screen-fixed UI
   * (`ctx.ui`), the on-screen controls and the camera's bounds follow the real edges by themselves and keep out of
   * notches and home bars. The 3D stage fills the same: more of the world is seen to the sides on a longer screen, and
   * on a taller one the camera opens so that nothing the design screen showed is lost.
   */
  screen: { width: number; height: number; orientation: 'landscape' | 'portrait' | 'any'; fill?: boolean };
  /**
   * The rate, in Hz, at which the page keeps its sounds once they are unpacked; without it the device's own (44100
   * or 48000). A lower rate takes less memory in the same measure (a third less at 32000 than at 48000) and loses
   * what lies above half of it, which few sound effects have. Between 22050 and 48000, written here as a plain
   * number: the build reads it from the source, because the page must know it before the game starts. It holds for
   * everything the game plays. A browser that cannot do it keeps its own rate.
   */
  soundRate?: number;
  /**
   * With true, `rate` of `ctx.audio.play` is followed: 2 is an octave higher and half as long. Without it `rate`
   * does nothing there, as it always was, so that a game that names one sounds the same as before.
   * `ctx.audio.loop` follows its rate in every game.
   */
  soundPitch?: boolean;
  /**
   * `fade` and `join` of ctx.audio.music do what they say. Off by default: `fade` was in the interface before the engine
   * did anything with it, and a game that wrote it then keeps the hard change it was heard with.
   */
  musicFade?: boolean;
  /** Assets used by the game, referenced by name. The engine loads them and shows progress. */
  assets: AssetList;
  /** Actions used by the game. A game knows action names only, never physical keys. */
  actions: Record<string, ActionDef>;
  /** Scene table. */
  scenes: Record<string, SceneDef>;
  /** Name of the first scene. */
  start: string;
  /**
   * The scene, or scenes, that are the game's title screen; the first scene when left out. In the phone app a
   * player can leave a game only there and while it is paused, so that a swipe in the middle of play never ends
   * it. A game whose first scene is something else (a language choice, an opening) names its title scene here.
   */
  title?: string | string[];
}

export function defineGame(def: GameDef): GameDef {
  return def;
}

// ───────── Assets ─────────

export interface AssetList {
  images?: Record<string, string>;                 // name → file path
  sheets?: Record<string, SheetDef>;               // sprite sheets for frame animation
  sounds?: Record<string, string>;                 // short sound effects
  music?: Record<string, string>;                  // background music
  /**
   * .ttf files; a text uses one through TextDef.font. One name may stand for a different file per language,
   * since no display font holds Japanese, Chinese and Latin letters alike:
   * `title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-ja.ttf' }`.
   * The file of the player's language is loaded; without one for it, `en`, then the first.
   */
  fonts?: Record<string, string | Record<string, string>>;
  data?: Record<string, string>;                   // JSON data (levels etc.)
  /** Models made in Blender, exported as .glb files. The 3D stage places them: see engine/api/stage3d. */
  models?: Record<string, string>;
  /**
   * Names of images, sheets, models and data that are NOT fetched before the game starts, because only one
   * scene needs them (a land, a rider). The scene that needs them fetches them itself: `await ctx.load([...])`.
   * Everything else is there when the first scene starts, except sound: sounds are fetched in the background
   * right after the start (a play() before a sound has arrived stays silent) and music when it is first played
   * (it begins as soon as it is there).
   */
  later?: string[];
  /**
   * Names of images that are only ever laid over models of the 3D stage (ModelLook.image, ground, relief.height), never shown
   * by an actor, a card or a button. The stage makes a copy of its own of such a picture, so without this its bytes go to the
   * graphics card twice, the first time for nothing. With it they go once; and all pictures of the game, those inside its
   * .glb files too, are unpacked beside the game and handed over one large one a frame, so that a land that comes in while
   * somebody walks does not hold up the picture. The stage's copy goes with the last model that wears it (stage.drop), and is
   * made again with the next one, for which the picture must be loaded as always. Default: none, and everything as before.
   */
  laid?: string[];
  /**
   * Ways of painting that only few games need: 'ground' for ModelLook.ground, 'relief' for ModelLook.relief, 'lit' for torches
   * and for model files with materials called *_veil or *_veilnear. The build adds what is named here.
   */
  effects?: ('ground' | 'relief' | 'lit')[];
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
  enter(ctx: Ctx, data?: unknown): void | Promise<void>;
  /** Called every frame. `dt` is the frame time in seconds (already clamped by the engine). */
  update?(ctx: Ctx, dt: number): void;
  /** Called on leaving the scene. The engine removes the scene's actors and timers itself. */
  leave?(ctx: Ctx): void;
  /**
   * On-screen touch controls shown in this scene: all of them (the default), none, or only the named
   * actions. A menu or a result screen usually wants 'none'.
   */
  controls?: 'all' | 'none' | string[];
}

/** Everything a game can use comes from here. */
export interface Ctx {
  readonly world: World;
  readonly input: Input;
  readonly audio: Audio;
  readonly ui: UI;
  readonly save: Save;
  readonly content: Content;
  readonly platform: Platform;
  readonly camera: Camera;
  readonly time: Time;
  readonly random: Random;
  readonly screen: {
    readonly width: number; readonly height: number;
    /**
     * What the player sees just now, in the same pixels as the design screen and round the same middle: the
     * design size, or more in one direction in a game with `screen.fill` on a screen of another shape. It changes
     * when the window does, so read it when you place things, not once at the start.
     */
    readonly full: { readonly width: number; readonly height: number };
    /** How much of each edge of `full` a notch, rounded corners or a home bar take, in the same pixels. All 0 without `screen.fill`: the picture then already keeps out of them. */
    readonly safe: { readonly top: number; readonly right: number; readonly bottom: number; readonly left: number };
  };
  /** Switch to another scene. */
  goto(scene: string, data?: unknown): void;
  /** Read a JSON entry of assets.data. */
  data<T = unknown>(name: string): T;
  /**
   * Fetch assets by name (those listed in assets.later, or sounds and music that must be ready at a certain
   * moment) and wait for them: `async enter(ctx) { await ctx.load(['land3', 'rider2']); ... }`.
   * Names that are already there cost nothing; a file that fails is reported and skipped, the promise still settles.
   * Show something while waiting: the screen is not blocked.
   */
  load(names: string[]): Promise<void>;
  /**
   * Let loaded files go again, to keep a long game small: names of assets.images, assets.models, assets.data,
   * assets.sounds and assets.music.
   * Nothing on screen may still use them (on the 3D stage, remove the things; the stage then drops what it
   * had prepared from the file, and throws if one still stands). A sound must not be running: music, a
   * repeating sound (audio.loop) or a song (audio.track) that is still heard makes this throw, so stop it first;
   * a short sound from audio.play that is still sounding plays to its end.
   * `ctx.load([name])` brings a file back. After a release audio.play stays silent until then; audio.music,
   * audio.loop and audio.track fetch their file again by themselves.
   */
  release(names: string[]): void;
  /** Start a type module for the current scene. Games call the module's own entry function instead (platformer(ctx), grid(ctx, ...)). */
  use<T>(module: string, opts?: unknown): T;
}

// ───────── Actors ─────────

export interface World {
  /** Create an actor. */
  spawn(def: ActorDef): Actor;
  /** Find actors by tag. */
  find(tag: string): Actor[];
  /** Called when the hit areas of actors with the two tags start to overlap. The returned function cancels it. */
  onHit(tagA: string, tagB: string, fn: (a: Actor, b: Actor) => void): Off;
}

export interface ActorDef {
  x: number;
  y: number;
  /** Appearance, one of four. With none the actor is invisible (a trigger zone, for example). */
  image?: string;
  sheet?: { name: string; anim?: string };
  /** Display size of the image or sheet frame in pixels. Without it the picture shows at its own size. */
  size?: { width: number; height: number };
  shape?: ShapeDef;
  text?: TextDef;
  /** Tags, used for lookup and collision groups. */
  tags?: string[];
  /** Hit area for overlap checks (onHit). `true` uses the size of the appearance. Without one the actor is never hit. */
  hit?: true | HitShape;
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
  /** Velocity in pixels per second. The core moves the actor by it every frame. Blocking and gravity come from type modules. */
  vx: number;
  vy: number;
  /** Size of the appearance (or of the hit area when there is no appearance), in pixels. */
  readonly width: number;
  readonly height: number;
  readonly tags: readonly string[];
  readonly alive: boolean;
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
  /** Name of an entry in assets.fonts. Without it the device's own font is used. */
  font?: string;
  align?: 'left' | 'center' | 'right';
  /** Break lines so the text is never wider than this many pixels. Without it the text stays on the lines it was given. */
  width?: number;
  /** A line round every letter, in pixels. Makes text readable on any background and gives titles weight. */
  outline?: { color: Color; width: number };
  /** A shadow under the text. `dy` is positive upwards, so a shadow below has a negative dy. Default 0, -3, no blur. */
  shadow?: { color: Color; dx?: number; dy?: number; blur?: number };
  /** Two colours running from the top of the letters to the bottom. Replaces `color`. For titles and big numbers. */
  gradient?: [Color, Color];
  bold?: boolean;
  italic?: boolean;
  /** Extra space between letters in pixels. */
  spacing?: number;
}

export type HitShape = { kind: 'rect'; width: number; height: number } | { kind: 'circle'; radius: number };

// ───────── Input ─────────
// A game declares actions; the engine connects keyboard, mouse, gamepad and on-screen
// touch controls to them. On phones the engine draws the virtual controls and the player
// can reposition them in the settings. Game code is not involved.

export type ActionDef =
  /** A button, such as jump or fire. */
  | { kind: 'button'; label: string; keys?: Key[]; player?: 1 | 2 | 3 | 4 }
  /** A direction, such as movement. Arrow keys / WASD on desktop, a virtual stick on phones. */
  | { kind: 'stick'; label: string; keys?: 'arrows' | 'wasd' | 'both' | 'none'; axes?: 'both' | 'horizontal' | 'vertical'; player?: 1 | 2 | 3 | 4 };
// Two players at one screen: give the second player's actions `player: 2`. They then read the second gamepad
// (the first player's read the first), and on the keyboard each side has its own keys, for example 'wasd' against
// 'arrows'. Touch controls are drawn for player 1 only: on a phone the second fighter is the game's own.
// Up to four players: `player: 3` and `player: 4` read the third and fourth gamepad. The keyboard has room for two
// people at most, so give the others' sticks `keys: 'none'` and their buttons no keys; `ctx.input.pads` tells
// how many gamepads are connected (the first connected one is player 1's, and so on).

/**
 * A KeyboardEvent.code value, for example 'Space', 'KeyZ', 'Enter'. Also the mouse: 'Mouse0' (left button),
 * 'Mouse1' (middle), 'Mouse2' (right), and 'WheelUp' / 'WheelDown', which are pressed for one frame per notch.
 */
export type Key = string;

/** How strong a shake of the device is. */
export type Strength = 'light' | 'medium' | 'heavy';

export interface Input {
  /**
   * A short shake in the player's hand, for a hit, a landing, a wrong move: `ctx.input.vibrate('medium')`.
   * Felt in the app, in a phone's browser that can do it, and on a gamepad with motors; nothing happens elsewhere
   * or when the player has switched it off in the settings, so call it without asking. 'light' when left out.
   * Keep it rare: shakes closer than 0.04 s together are dropped.
   */
  vibrate(strength?: Strength): void;
  /** Whether the button is held now. */
  down(action: string): boolean;
  /** Whether the button went down in this frame. */
  pressed(action: string): boolean;
  /** Whether the button was released in this frame. */
  released(action: string): boolean;
  /**
   * How many seconds ago the press of this frame really happened: a key or a touch arrives somewhere between
   * two frames, and a game that judges timing (rhythm, reaction) wants that moment, not the frame's.
   * `if (input.pressed('hit')) judge(song.time - input.age('hit'))`. Without a name: the newest finger or
   * mouse press. 0 when nothing was pressed in this frame, and for gamepads, whose moment the browser does not tell.
   */
  age(action?: string): number;
  /** Direction; x and y are each between -1 and 1. */
  stick(action: string): Vec2;
  /**
   * Looking around in first person. `capture(true)` asks for it: on a computer the mouse is then caught at the
   * player's next click (the cursor hides and can move without end; Esc frees it), on a phone a finger dragged
   * anywhere outside the touch controls turns the view, and a gamepad's right stick always does unless the game
   * has a second stick action. The engine frees the mouse by itself in dialogs, on pause and when the scene ends.
   */
  capture(on: boolean): void;
  /** True while the mouse is caught. It turns false when the player presses Esc: a good moment to pause. Always false on phones. */
  readonly captured: boolean;
  /** How far to turn the view in this frame, in degrees: x to the right, y upward. Zero while nothing is captured and no stick is pushed. */
  readonly look: Vec2;
  /** Pointer (mouse or first finger) position and state in world coordinates. For tap games. */
  readonly pointer: { readonly x: number; readonly y: number; readonly down: boolean; readonly pressed: boolean };
  /**
   * Every finger on the screen, in world coordinates, for games where several fingers play at once (two people
   * at one phone): `for (const f of ctx.input.pointers) if (f.pressed) serve(f.y > 0 ? top : bottom);`
   * `id` stays the same from touching down to lifting. `pressed` is true in the frame the finger came down.
   * A lifted (or cancelled) finger is listed once more with `down` false, then it is gone. The mouse counts as
   * one finger and is listed only around a click. Fingers on the on-screen controls are left out. The list is
   * a new one in every frame: read it, do not keep it.
   */
  readonly pointers: readonly Finger[];
  /**
   * What the player used last, so that help texts can name the right thing ("Press Space" / "Tap" / "Press A"):
   * 'touch' for fingers on a touch screen, 'pad' for a gamepad, 'keys' for keyboard and mouse.
   * Starts as 'touch' on a device with a touch screen, otherwise as 'keys'. Read it when you draw the help; it can change at any time.
   */
  readonly device: 'keys' | 'touch' | 'pad';
  /**
   * Change the on-screen touch controls in the middle of a scene: all of them, none, or only the named
   * actions. For a map, a shop or a talk that opens over the play: `ctx.input.controls('none')` on opening,
   * `ctx.input.controls('all')` on closing. A button held by a finger when it goes away counts as released in the next frame. The next
   * scene starts with its own `controls` again. Keyboard and gamepad are not touched by this.
   */
  controls(which: 'all' | 'none' | string[]): void;
  /** How many gamepads are connected right now, 0 to 4. A gamepad counts once one of its buttons was pressed (browsers hide it until then). */
  readonly pads: number;
}

export interface Finger { readonly id: number; readonly x: number; readonly y: number; readonly down: boolean; readonly pressed: boolean }

// ───────── Audio ─────────

/** A song that is playing through ctx.audio.track. */
export interface Track {
  /**
   * Seconds of the song the player HEARS in this frame (the delay of the sound output is already taken off).
   * It moves evenly, never goes back, and is negative in the short moment before the song begins
   * (and -1 while the file is still on its way).
   */
  readonly time: number;
  /** Length of the song in seconds, 0 while it is loading. */
  readonly length: number;
  readonly state: 'loading' | 'playing' | 'ended';
  volume: number;
  stop(fade?: number): void;
}

/** How a place answers a sound. */
export interface Echo {
  /** Seconds until nothing is left of a sound: 0.4 a small room, 2 a hall of stone, 3 a well. */
  seconds: number;
  /** Hz above which the echo is dull; it grows duller as it dies. 1500 muffled, 3500 stone, 6000 iron. Default 3500. */
  bright?: number;
  /** How loud it is beside the sound itself, 0 to 4. */
  level: number;
  /** Seconds before it begins, up to 0.2: the far wall of a wide place. Default 0. */
  wait?: number;
}

export interface Audio {
  /** Plays a sound once. `rate` (0.25 to 4) is its pitch and speed, only in a game with `GameDef.soundPitch`. `echo` (0 to 1, default 1) is how much of it goes into the echo of the place. */
  play(sound: string, opts?: { volume?: number; rate?: number; echo?: number }): void;
  /**
   * The echo of the place the player is in, for the sounds of `play`; `null` for none. Until a game calls this there is
   * none and nothing of it is made. It changes over `fade` seconds (default 1.5), and what still rings in the old place
   * rings out there. Music, `loop` and `track` stay as they are. On a device played with fingers it is at most a second
   * long and the same on both sides. It ends with the scene.
   */
  echo(place: Echo | null, fade?: number): void;
  /**
   * The music, which repeats until other music or `null` is asked for. In a game with `GameDef.musicFade`: with `fade` the piece before goes out over so many
   * seconds while the new one comes in, and plays on until the new one has been fetched; without it the piece before stops
   * at once. The piece that plays already is not begun again when it is asked for with `fade`: only its volume moves. `join` lets the new piece begin at the place where the one before is, for pieces that share their bars.
   */
  music(name: string | null, opts?: { volume?: number; fade?: number; join?: boolean }): void;
  /**
   * Starts a sound that repeats without a gap until it is stopped, and can be changed while it runs:
   * `const e = ctx.audio.loop('engine'); e.rate = 1.4; e.volume = 0.6; e.stop();`
   * It stands still while the game is paused and ends with the scene. At most 8 run at once.
   * Use a WAV file: an MP3 carries a short silence at its ends, which is heard as a gap.
   */
  loop(sound: string, opts?: { volume?: number; rate?: number }): Loop;
  /**
   * Plays a song once and tells exactly where it is, for games that judge the player against the music:
   * `const song = ctx.audio.track('stage1', { trim: true }); ... const beat = (song.time - offset) / secondsPerBeat;`
   * `name` is an entry of assets.music or assets.sounds; MP3 is fine. It does not repeat.
   * It starts about 0.1 s after it is ready, stands still while the game is paused and goes on exactly there,
   * and ends with the scene. Read `time` every frame instead of adding up frame times: frames can be long, the song is not.
   */
  track(name: string, opts?: { volume?: number; from?: number; trim?: boolean }): Track;
  // How loud music and sound effects are belongs to the platform's settings screen, not to the game: `music` and
  // `track` follow the player's music setting, `play` and `loop` the one for sound effects.
}

/** A running sound from `audio.loop`. */
export interface Loop {
  /** 0 to 1. */
  volume: number;
  /** Speed and pitch together: 1 as recorded, 2 an octave up. 0.25 to 4. */
  rate: number;
  /** True once the sound is actually sounding (it has to be read first). */
  readonly playing: boolean;
  /** Fades out over `fade` seconds (0.08 if left out) and ends. */
  stop(fade?: number): void;
}

// ───────── UI ─────────
// Things fixed to the screen that do not follow the camera. Positions use a nine-point
// anchor plus an offset and automatically avoid phone notches and the virtual controls.

export type Anchor = 'top-left' | 'top' | 'top-right' | 'left' | 'center' | 'right' | 'bottom-left' | 'bottom' | 'bottom-right';

export interface UI {
  text(def: { anchor: Anchor; dx?: number; dy?: number } & TextDef): UIText;
  button(def: { anchor: Anchor; dx?: number; dy?: number; label: string; onTap: () => void }): UIItem;
  bar(def: { anchor: Anchor; dx?: number; dy?: number; width: number; height: number; color: Color; value: number }): UIBar;
  /**
   * A centred dialog with one to three buttons. Resolves to the index the player chose. The game is paused until then.
   * By keyboard: arrows or W and S choose, Enter or Space confirm; by gamepad: the d-pad and A. `back` is the button
   * that Escape (the pad's B or Start) stands for, for example "Resume" or "Cancel"; a dialog with one button needs none.
   */
  dialog(def: { title: string; text?: string; buttons: string[]; back?: number }): Promise<number>;
  /**
   * A field the player types into: a name, a guess, a chat line. It is the device's own text field laid over
   * the game, so Chinese and Japanese input methods and the phone's keyboard work as everywhere else.
   * `onEnter` runs when the player confirms with Enter (or the keyboard's send key), not while an input method
   * is still composing. While the field has the cursor, the keys typed do not reach the game's actions.
   * It ends with the scene. `const guess = ctx.ui.input({ anchor: 'bottom', dy: 40, width: 360, onEnter: (t) => { send(t); guess.value = ''; } });`
   */
  input(def: InputDef): UIInput;
}

export interface InputDef {
  anchor: Anchor; dx?: number; dy?: number;
  /** Size in the game's points; height defaults to 44. */
  width: number; height?: number;
  /** Text size, default 22. */
  size?: number;
  /** Shown in grey while the field is empty. */
  placeholder?: string;
  /** The most characters it takes, default 60. */
  max?: number;
  value?: string;
  color?: Color; background?: Color;
  onEnter?: (text: string) => void;
  onChange?: (text: string) => void;
}
export interface UIInput extends UIItem {
  value: string;
  /** Put the cursor into the field (on a phone the keyboard opens only when this follows a tap). */
  focus(): void;
  blur(): void;
  /** True while the cursor is in the field. */
  readonly focused: boolean;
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

// ───────── Content ─────────
// Levels, maps, questions, chapters and tables that the platform keeps for the game instead of the game's own
// files: put them into the game's folder under content/, one file per set, as plain data
// (`export default [ ... ]`; see tools/content.mjs for `index`, `limits`, `batch`, `open`).
// The game asks for an entry when it needs it and hands in how it ended; the platform decides what opens next.
// While an answer is on its way the platform shows its own waiting screen, and tries again by itself when the
// connection fails: a promise from here settles only when the answer is there, so write no error handling.

/** How an entry ended. `rank` is what goes to the ranking (leave it out when this result is not ranked). */
export interface Outcome { won: boolean; score?: number; rank?: number; board?: string }
/** What the platform made of a result: whether it counts, and where the player stands now. */
export interface Verdict { ok: boolean; reached: number; best: number }

export interface Content {
  /** How many entries the set has. Known from the start, for menus. */
  count(set: string): number;
  /** What the set's `index` says about entry `i` (a name, a picture key...), or null. Known from the start. */
  info<T = unknown>(set: string, i: number): T | null;
  /** The last entry that is open: entries 0 to reached(set) may be played. In a set with `open = 'all'` that is the last one. */
  reached(set: string): number;
  /** How many entries of the set the player has got past. With `open = 'groups'` whole groups count: done / batch groups are cleared. */
  done(set: string): number;
  /** Whether entry `i` may be played now. */
  open(set: string, i: number): boolean;
  /** Whether entry `i` has been won. */
  won(set: string, i: number): boolean;
  /** The best score the platform holds for entry `i`, 0 when there is none. */
  best(set: string, i: number): number;
  /**
   * Entry `i` of a list (`await ctx.content.get<Level>('levels', 3)`), or a whole piece (`get<Prices>('prices')`).
   * While the answer takes longer than a moment the platform's waiting screen covers the game and the game stands still;
   * without a connection that screen offers to try again. The promise never fails for want of an answer.
   *
   * `{ quiet: true }` is for fetching ahead in the middle of play (the next part of a map while the player fights):
   * nothing is shown and the game goes on. The question is put once; without an answer within ten seconds, or without a
   * connection, the promise FAILS, and the game tries again a few seconds later by itself. What has arrived once is kept,
   * so a later plain `get` of the same entry answers at once. Use the plain form wherever the player must wait anyway.
   */
  get<T = unknown>(set: string, i?: number, opts?: { quiet?: boolean }): Promise<T>;
  /** Hand in how entry `i` ended. After it, reached(), done() and best() tell the new state. */
  result(set: string, i: number, outcome: Outcome): Promise<Verdict>;
}

// ───────── Platform ─────────
// Ads, payment and ranking are polymorphic: AdSense / Stripe on the web, AdMob / in-app
// purchase inside the apps, empty implementations in exported projects. Game code never changes.

export interface Platform {
  readonly ads: Ads;
  readonly pay: Pay;
  readonly rank: Rank;
  /**
   * Tells the platform about a moment of the game, for statistics and automatic playtests: a level begun or ended,
   * a game over, a choice the player made. `name` is short, in small letters with underscores; `data` holds a few
   * short texts, numbers or yes/no values (at most eight, longer texts are cut), never anything about the person
   * playing. Opening, loading time, scene changes, time played and faults are noted by the engine itself.
   */
  event(name: 'level_start' | 'level_end' | 'game_over' | string, data?: Record<string, unknown>): void;
  /** Current language, for example 'ja', 'en', 'zh'. */
  readonly lang: string;
  /**
   * A picture of the game for the player to keep: the next frame as it is drawn, without the on-screen controls
   * and without text fields. `rect` is a part of the screen in screen coordinates (0, 0 is the middle, x and y
   * the lower left corner of the part), the whole screen without one. `name` becomes the file's name. On phones
   * the share sheet opens (save, send); elsewhere the picture is downloaded. Resolves to false when the player
   * closes the share sheet or the picture could not be made. Call it from a tap or a key press.
   */
  photo(opts?: { rect?: Rect; name?: string }): Promise<boolean>;
  /**
   * Says that the player may leave the game now, although play is not over: call it with true when the game's own
   * pause sheet opens and with false when it closes. (The engine already knows about the title scene and about
   * `ctx.ui.dialog`; this is for a pause the game draws itself.) It falls back to false at every change of scene.
   * In the phone app a swipe closes the game only when leaving is allowed.
   */
  mayLeave(on: boolean): void;
}

export interface Ads {
  /** Call at a natural pause (level cleared, after death). The platform decides whether to show an ad. The game is paused and muted meanwhile. */
  break(): Promise<void>;
  /** Rewarded ad. Resolves to true when watched to the end, false when skipped or unavailable. */
  reward(): Promise<boolean>;
  /** Whether a rewarded ad is available now (to decide whether to show a "watch an ad to revive" button). */
  readonly rewardReady: boolean;
  /**
   * A strip of advertising above or below the game's picture, when the game wants one: `banner('bottom')`, `banner('top')`,
   * and `banner('none')` to take it away. It stays through changes of scene until the game says otherwise. The strip never
   * covers the game: the picture gets that much smaller and is fitted again, so call it at a quiet moment (a menu, a result
   * screen), not in the middle of play. Only the Nendory phone app shows it; on a web page the places around the game are the
   * site's and this does nothing. Subscribers see none. Nothing is told back: there may be no ad to show.
   */
  banner(where: 'top' | 'bottom' | 'none'): void;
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
