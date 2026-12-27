// Cocos implementation of the middle engine core.
// Everything that touches the base engine lives under engine/cocos. Games never import this.

import {
  AudioClip, AudioSource, BufferAsset, Color, Component, Graphics, HorizontalTextAlignment, Input, JsonAsset, KeyCode, Label, Node,
  Rect as CcRect, ResolutionPolicy, Size, screen, settings, ImageAsset, Sprite, SpriteFrame, TTFFont, Texture2D, UIOpacity, UITransform, Vec2 as CcVec2, game, input, resources, view, assetManager,
  type EventKeyboard, type EventTouch, EffectAsset, director, Director, isValid,
} from 'cc';
import { Sender } from './live';
import type {
  ActionDef, Actor, ActorDef, Anchor, Camera, Content, Ctx, Ease, Finger, GameDef, HitShape, InputDef, Off, Rect, SceneDef, TextDef,
  UIBar, UIInput, UIItem, UIText, Vec2,
} from '../api/core';
import { Bindings } from './bindings';
import { parseGlb, type GlbModel } from './glb';
import { Controls } from './controls';
import { decoded, Loops } from './loops';
import { canVibrate, vibrate } from './vibrate';
import { adsOff } from './ads';
import { createPlatform } from './platform';
import { Analytics } from './analytics';
import { Gate } from './gate';

/** A type module instance living for one scene. */
export interface ModuleInstance {
  api: unknown;
  /** Runs after the game's own updates and before the core moves actors. */
  update?(dt: number): void;
  /** Runs every frame with real time, also while the game is paused or its clock stands still. */
  frame?(rawDt: number): void;
  /** Runs when the scene the instance was made for ends. */
  end?(): void;
}
export type ModuleFactory = (rt: Runtime, opts: unknown) => ModuleInstance;

const moduleFactories: Record<string, ModuleFactory> = {};
export function registerModule(name: string, factory: ModuleFactory): void {
  moduleFactories[name] = factory;
}
/** Whether a module is part of this build. */
export function hasModule(name: string): boolean { return name in moduleFactories; }

const MAX_DT = 1 / 30;
/** Degrees of turning per pixel of mouse travel, per screen unit of finger travel, and per second of a fully pushed stick. */
/** The kinds of asset a game lists, as they are named in its `assets`. */
/**
 * Phones cut into the screen: a notch or an island at the top, round corners, a bar at the bottom. Where the game's
 * page reaches under them, the whole picture is fitted into the part that is free, so that nothing a player reads
 * or presses lies there. The browser says how much each edge takes (it says nothing when the page is not laid under
 * them, which is the usual case); a page around the game can say it with the `safe_area` message instead.
 *
 * The base engine must itself know the smaller size: it sizes the picture and places every press by it. So the
 * game's frame is given that size through the base engine (padding around it would only squeeze what is shown and
 * leave every press beside its place). That is only possible in a build whose frame is not tied to the window
 * (tools/build.mjs sets that); in any other build nothing is done and the game fills the window as before.
 *
 * A game that fills the screen (`screen.fill`) is not fitted into the free part: its picture reaches under the
 * notch as a native game's does, and the edges are kept here, in CSS pixels, for the runtime to keep the UI and the
 * controls out of them.
 */
let safeProbe: HTMLElement | null = null;
let fillsScreen = false;
const safeEdges = { top: 0, right: 0, bottom: 0, left: 0 };
function keepInSafeArea(): void {
  if (typeof document === 'undefined' || settings.querySettings('screen', 'exactFitScreen') !== false) return;
  const frame = document.getElementById('GameDiv');
  if (!frame) return;
  if (!safeProbe) {
    // An element nobody sees carries the four edges as its padding, so the browser works the lengths out.
    const side = (name: string): string => `var(--mw-safe-${name}, env(safe-area-inset-${name}, 0px))`;
    safeProbe = document.createElement('div');
    safeProbe.style.cssText = `position: fixed; left: 0; top: 0; width: 0; height: 0; visibility: hidden; pointer-events: none; padding: ${side('top')} ${side('right')} ${side('bottom')} ${side('left')};`;
    document.body.appendChild(safeProbe);
    document.body.style.background = '#000';
    window.addEventListener('resize', keepInSafeArea);
  }
  const at = getComputedStyle(safeProbe);
  const edge = (name: string): number => Math.max(0, parseFloat(at.getPropertyValue('padding-' + name)) || 0);
  safeEdges.top = edge('top'); safeEdges.right = edge('right'); safeEdges.bottom = edge('bottom'); safeEdges.left = edge('left');
  const left = fillsScreen ? 0 : edge('left'), top = fillsScreen ? 0 : edge('top');
  const width = Math.max(1, window.innerWidth - (fillsScreen ? 0 : left + edge('right'))), height = Math.max(1, window.innerHeight - (fillsScreen ? 0 : top + edge('bottom')));
  frame.style.position = 'fixed';
  frame.style.left = left + 'px';
  frame.style.top = top + 'px';
  frame.style.margin = '0';
  const dpr = screen.devicePixelRatio;
  screen.windowSize = new Size(width * dpr, height * dpr);
}

/** The share of its volume the music keeps while the game is paused. */
/**
 * Tells the page's loading screen (engine/loading, put into every built game) how far the game's files are, 0 to 1.
 * At 1 the screen fades away. A page without that screen ignores it.
 */
function tellLoading(part: number): void {
  try { (globalThis as { __mwLoading?: (part: number) => void }).__mwLoading?.(part); } catch { /* the loading screen is not the game's business */ }
}
const PAUSE_MUSIC = 0.35;
/** How long a dialog ignores keys after it opens. */
const DIALOG_WAIT_MS = 300;
const DIALOG_KEYS: Record<string, 'up' | 'down' | 'ok' | 'back'> = {
  ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', Enter: 'ok', NumpadEnter: 'ok', Space: 'ok', Escape: 'back',
};
const TURN_HINT: Record<string, string> = {
  en: 'Turn your phone sideways for a bigger picture.',
  ja: 'スマホを横向きにすると、大きな画面で遊べます。',
  zh: '把手机横过来，画面会更大。',
};
const ASSET_KINDS = ['effects', 'images', 'sheets', 'sounds', 'music', 'fonts', 'data', 'models'];
const MOUSE_DEGREES = 0.12;
const TOUCH_DEGREES = 0.22;
const STICK_DEGREES = { x: 170, y: 110 };
/** Mouse buttons and the wheel count as keys: 'Mouse0' (left), 'Mouse1' (middle), 'Mouse2' (right), 'WheelUp', 'WheelDown'. */
const MOUSE_KEYS: Record<string, number> = { Mouse0: 900000, Mouse1: 900001, Mouse2: 900002, WheelUp: 900010, WheelDown: 900011 };

/**
 * Evens out the time between frames. The screen shows frames at an even pace, but the time measured between them
 * wavers by a millisecond or so, and movement stepped with that time judders: a runner at 300 pixels a second went
 * 4.5 to 5.5 pixels a frame (measured). So each frame is counted as a whole number of screen refreshes, and the
 * small error left over is paid back a little every frame, so game time never drifts from real time.
 */
class FrameClock {
  private recent: number[] = [];
  private period = 0;
  private owed = 0;
  private static readonly RATES = [240, 165, 144, 120, 90, 75, 60, 50, 30];

  step(raw: number): number {
    if (!(raw > 0)) return 0;
    this.recent.push(raw);
    if (this.recent.length > 30) this.recent.shift();
    if (this.recent.length < 10) return raw;
    if (this.recent.length % 10 === 0 || this.period === 0) {
      const middle = [...this.recent].sort((a, b) => a - b)[this.recent.length >> 1];
      const rate = FrameClock.RATES.find((r) => Math.abs(middle * r - 1) < 0.06);
      this.period = rate ? 1 / rate : middle;
    }
    const whole = Math.round(raw / this.period);
    // A real stall (a hidden tab, a long load) is passed on as it is and nothing is owed for it.
    if (whole < 1 || whole > 4) { this.owed = 0; return raw; }
    let out = whole * this.period;
    this.owed += raw - out;
    const back = Math.max(-0.02 * this.period, Math.min(0.02 * this.period, this.owed * 0.05));
    out += back; this.owed -= back;
    return out;
  }
}

export function parseColor(c: string | undefined, fallback = '#ffffff'): Color {
  return new Color().fromHEX(c ?? fallback);
}

const EASES: Record<Ease, (t: number) => number> = {
  linear: (t) => t,
  in: (t) => t * t,
  out: (t) => 1 - (1 - t) * (1 - t),
  'in-out': (t) => (t < 0.5 ? 2 * t * t : 1 - 2 * (1 - t) * (1 - t)),
  back: (t) => 1 + 2.70158 * Math.pow(t - 1, 3) + 1.70158 * Math.pow(t - 1, 2),
  bounce: (t) => {
    const n = 7.5625, d = 2.75;
    if (t < 1 / d) return n * t * t;
    if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75;
    if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375;
    return n * (t -= 2.625 / d) * t + 0.984375;
  },
};

type TweenProp = 'x' | 'y' | 'angle' | 'scaleX' | 'scaleY' | 'alpha';
interface Tween { actor: ActorImpl; from: Partial<Record<TweenProp, number>>; to: Partial<Record<TweenProp, number>>; t: number; dur: number; ease: (t: number) => number; done: () => void }
interface Timer { at: number; every: number; fn: () => void; dead: boolean }
interface HitRule { a: string; b: string; fn: (a: Actor, b: Actor) => void; live: Set<string>; dead: boolean }

let nextActorId = 1;

export class ActorImpl implements Actor {
  readonly id = nextActorId++;
  readonly node: Node;
  vx = 0;
  vy = 0;
  state: Record<string, unknown> = {};
  alive = true;
  /** Set by a module that moves this actor itself; the core then skips its own velocity step. */
  external = false;
  hit: HitShape | null = null;
  updateFn?: (self: Actor, dt: number) => void;
  private _tags: string[];
  private _layer = 0;
  private _w = 0;
  private _h = 0;
  private taps: (() => void)[] = [];
  /** Sprite sheet shown by this actor and the animation running on it. */
  private sheet: string | null = null;
  private anim: { frames: number[]; fps: number; loop: boolean; at: number } | null = null;
  /** Display size asked for by the game; null shows pictures at their own size. */
  private fit: { width: number; height: number } | null = null;

  constructor(private rt: Runtime, def: ActorDef) {
    this.node = new Node('actor');
    this.node.layer = rt.root.layer;
    this.node.addComponent(UITransform);
    this.node.setPosition(def.x, def.y, 0);
    this._tags = def.tags ? [...def.tags] : [];
    this._layer = def.layer ?? 0;
    this.updateFn = def.update;
    this.fit = def.size ?? null;
    if (def.shape) this.drawShape(def.shape);
    else if (def.text) this.makeText(def.text);
    else if (def.image) this.setImage(def.image);
    else if (def.sheet) { this.setImage(def.sheet.name); if (def.sheet.anim) this.play(def.sheet.anim); }
    if (def.hit === true) this.hit = { kind: 'rect', width: this._w, height: this._h };
    else if (def.hit) {
      this.hit = def.hit;
      if (!this._w) { this._w = def.hit.kind === 'rect' ? def.hit.width : def.hit.radius * 2; this._h = def.hit.kind === 'rect' ? def.hit.height : def.hit.radius * 2; }
    }
  }

  private setSize(w: number, h: number) {
    this._w = w; this._h = h;
    this.node.getComponent(UITransform)!.setContentSize(w, h);
    if (this.hit && this.hit.kind === 'rect' && this.hit.width === 0) this.hit = { kind: 'rect', width: w, height: h };
  }

  private drawShape(s: NonNullable<ActorDef['shape']>) {
    const g = this.node.addComponent(Graphics);
    g.fillColor = parseColor(s.color);
    if (s.kind === 'rect') {
      if (s.radius) g.roundRect(-s.width / 2, -s.height / 2, s.width, s.height, s.radius);
      else g.rect(-s.width / 2, -s.height / 2, s.width, s.height);
      this.setSize(s.width, s.height);
    } else {
      g.circle(0, 0, s.radius);
      this.setSize(s.radius * 2, s.radius * 2);
    }
    g.fill();
  }

  private makeText(t: TextDef) {
    const label = this.node.addComponent(Label);
    applyText(label, t);
    label.updateRenderData(true);
    const size = this.node.getComponent(UITransform)!.contentSize;
    this._w = size.width; this._h = size.height;
  }

  get x() { return this.node.position.x; }
  set x(v: number) { this.node.setPosition(v, this.node.position.y, 0); }
  get y() { return this.node.position.y; }
  set y(v: number) { this.node.setPosition(this.node.position.x, v, 0); }
  get angle() { return this.node.angle; }
  set angle(v: number) { this.node.angle = v; }
  get scaleX() { return this.node.scale.x; }
  set scaleX(v: number) { this.node.setScale(v, this.node.scale.y, 1); }
  get scaleY() { return this.node.scale.y; }
  set scaleY(v: number) { this.node.setScale(this.node.scale.x, v, 1); }
  get alpha() { return (this.node.getComponent(UIOpacity)?.opacity ?? 255) / 255; }
  set alpha(v: number) { (this.node.getComponent(UIOpacity) ?? this.node.addComponent(UIOpacity)).opacity = Math.round(Math.max(0, Math.min(1, v)) * 255); }
  get visible() { return this.node.active; }
  set visible(v: boolean) { this.node.active = v; }
  get layer() { return this._layer; }
  set layer(v: number) { this._layer = v; this.rt.orderDirty = true; }
  get width() { return this._w; }
  get height() { return this._h; }
  get tags(): readonly string[] { return this._tags; }

  play(anim: string): void {
    const def = this.sheet ? this.rt.def.assets.sheets?.[this.sheet]?.anims?.[anim] : undefined;
    if (!def || def.frames.length === 0) { this.anim = null; return; }
    this.anim = { frames: def.frames, fps: def.fps, loop: def.loop ?? true, at: 0 };
    this.showFrame(def.frames[0]);
  }

  /** Advance the running animation. Called by the runtime every frame. */
  animate(dt: number): void {
    const a = this.anim;
    if (!a) return;
    const before = Math.floor(a.at * a.fps);
    a.at += dt;
    let i = Math.floor(a.at * a.fps);
    if (i === before) return;
    if (i >= a.frames.length) {
      if (a.loop) i %= a.frames.length;
      else { i = a.frames.length - 1; this.anim = null; }
    }
    this.showFrame(a.frames[i]);
  }

  private showFrame(index: number) {
    const frames = this.sheet ? this.rt.sheets[this.sheet] : undefined;
    const frame = frames?.[index];
    if (frame) this.show(frame);
  }

  /** The picture or sheet shown now, by name. */
  imageName: string | null = null;

  setImage(name: string): void {
    this.anim = null;
    this.imageName = name;
    const frames = this.rt.sheets[name];
    const frame = frames ? frames[0] : this.rt.images[name];
    this.sheet = frames ? name : null;
    // All assets are loaded before the first scene, so a missing entry means a missing or misspelt file.
    if (frame) this.show(frame);
    else if (!this._w) this.placeholder(name);
  }

  /** Takes the picture off the actor; its size stays. */
  clearImage() {
    const sprite = this.node.getChildByName('image')?.getComponent(Sprite);
    if (sprite) sprite.spriteFrame = null;
  }

  private show(frame: SpriteFrame) {
    this.node.getComponent(Graphics)?.clear();
    // A node can hold one renderer only, and a placeholder may already have taken it, so the image goes on a child.
    let holder = this.node.getChildByName('image');
    if (!holder) {
      holder = new Node('image');
      holder.layer = this.node.layer;
      holder.addComponent(UITransform);
      const sprite = holder.addComponent(Sprite);
      sprite.sizeMode = Sprite.SizeMode.RAW;
      // The importer cuts the empty margin off a picture. Drawing the whole picture, margin included,
      // keeps it the size and place the artist made it; otherwise the visible part is stretched over it.
      sprite.trim = false;
      this.node.addChild(holder);
    }
    const w = frame.originalSize.width, h = frame.originalSize.height;
    const want = this.fit ?? shownSize.get(frame);
    const fw = want && w > 0 && h > 0 ? want.width : w, fh = want && w > 0 && h > 0 ? want.height : h;
    // How many screen pixels one pixel of the picture gets; below a half, a smaller copy looks better.
    const shown = w > 0 ? (fw / w) * view.getScaleX() : 1;
    const use = halved(frame, shown > 0 && shown <= 0.5 ? Math.floor(Math.log2(1 / shown)) : 0);
    holder.getComponent(Sprite)!.spriteFrame = use.frame;
    const uw = use.frame.originalSize.width, uh = use.frame.originalSize.height;
    holder.setScale(uw > 0 ? fw / uw : 1, uh > 0 ? fh / uh : 1, 1);
    this.setSize(fw, fh);
  }

  private placeholder(name: string) {
    const g = this.node.getComponent(Graphics) ?? this.node.addComponent(Graphics);
    let hue = 0;
    for (let i = 0; i < name.length; i++) hue = (hue * 31 + name.charCodeAt(i)) % 360;
    // A fixed colour per name, so the same missing image always looks the same.
    const k = (n: number) => { const t = (n + hue / 60) % 6; return Math.round(255 * (0.95 - 0.57 * Math.max(0, Math.min(t, 4 - t, 1)))); };
    g.fillColor = new Color(k(5), k(3), k(1), 255);
    g.roundRect(-20, -20, 40, 40, 6);
    g.fill();
    this.setSize(40, 40);
  }

  setText(text: string): void {
    const label = this.node.getComponent(Label);
    if (label) label.string = text;
  }

  has(tag: string): boolean { return this._tags.indexOf(tag) >= 0; }

  kill(): void {
    if (!this.alive) return;
    this.alive = false;
    this.node.destroy();
  }

  onTap(fn: () => void): Off {
    this.taps.push(fn);
    return () => { const i = this.taps.indexOf(fn); if (i >= 0) this.taps.splice(i, 1); };
  }

  fireTap(): boolean {
    if (!this.taps.length) return false;
    for (const fn of [...this.taps]) fn();
    return true;
  }

  contains(x: number, y: number): boolean {
    return Math.abs(x - this.x) <= (this._w * Math.abs(this.scaleX)) / 2 && Math.abs(y - this.y) <= (this._h * Math.abs(this.scaleY)) / 2;
  }

  tween(to: Partial<Record<TweenProp, number>>, seconds: number, ease: Ease = 'out'): Promise<void> {
    return new Promise((done) => {
      const from: Partial<Record<TweenProp, number>> = {};
      for (const k of Object.keys(to) as TweenProp[]) from[k] = this[k];
      this.rt.tweens.push({ actor: this, from, to, t: 0, dur: Math.max(seconds, 0.0001), ease: EASES[ease], done });
    });
  }
}

/** Fonts the game listed in assets.fonts, by name. Filled while the game loads. */
const fonts: Record<string, TTFFont> = {};

/**
 * Two-colour text. The engine draws a text white onto a picture of its own and shows that picture on one
 * rectangle; giving the rectangle's upper and lower corners different colours makes the letters run from one
 * colour to the other. The engine sets the corners white whenever it rebuilds the text, so they are painted
 * again after each rebuild.
 */
type Toned = Label & { mwTone?: [Color, Color] | null; mwToned?: boolean };
function tone(label: Toned, colors: [Color, Color] | null): void {
  label.mwTone = colors;
  if (colors && !label.mwToned) {
    label.mwToned = true;
    label.updateRenderData = function (this: Toned, force?: boolean) {
      Label.prototype.updateRenderData.call(this, force);
      paintTone(this);
    };
  }
  if (label.mwToned) paintTone(label);
}
function paintTone(label: Toned): void {
  const data = label.renderData;
  const vb = data?.chunk?.vb;
  if (!data || !vb || data.dataLength < 4) return;
  const stride = data.floatStride;
  const [top, bottom] = label.mwTone ?? [Color.WHITE, Color.WHITE];
  // Corners 0 and 1 are the lower ones, 2 and 3 the upper ones; the colour starts at the sixth number of a corner.
  for (let i = 0; i < 4; i++) {
    const c = i < 2 ? bottom : top, at = i * stride + 5;
    vb[at] = c.r / 255; vb[at + 1] = c.g / 255; vb[at + 2] = c.b / 255; vb[at + 3] = c.a / 255;
  }
}

export function applyText(label: Label, t: TextDef): void {
  // A font name the game did not list (or whose file failed to load) falls back to the device's own font.
  const font = t.font ? fonts[t.font] : undefined;
  label.useSystemFont = !font;
  if (font) label.font = font;
  label.string = t.text;
  label.fontSize = t.size;
  label.lineHeight = Math.round(t.size * 1.2);
  label.color = t.gradient ? Color.WHITE : parseColor(t.color);
  label.isBold = !!t.bold;
  label.isItalic = !!t.italic;
  label.spacingX = t.spacing ?? 0;
  label.enableOutline = !!t.outline && t.outline.width > 0;
  if (t.outline) { label.outlineColor = parseColor(t.outline.color); label.outlineWidth = t.outline.width; }
  label.enableShadow = !!t.shadow;
  if (t.shadow) {
    label.shadowColor = parseColor(t.shadow.color);
    label.shadowOffset = new CcVec2(t.shadow.dx ?? 0, t.shadow.dy ?? -3);
    label.shadowBlur = t.shadow.blur ?? 0;
  }
  tone(label, t.gradient ? [parseColor(t.gradient[0]), parseColor(t.gradient[1])] : null);
  if (t.width) {
    // Wrapped text keeps the given width and grows in height.
    label.overflow = Label.Overflow.RESIZE_HEIGHT;
    label.enableWrapText = true;
    const tr = label.node.getComponent(UITransform)!;
    tr.setContentSize(t.width, tr.contentSize.height);
  }
  label.horizontalAlign = t.align === 'left' ? HorizontalTextAlignment.LEFT : t.align === 'right' ? HorizontalTextAlignment.RIGHT : HorizontalTextAlignment.CENTER;
}

/**
 * Pictures are stored larger than they are shown (three times, for sharp phone screens). Shrunk in one go by the
 * graphics card they look jagged on an ordinary screen, and this build targets WebGL 1, which cannot prepare smaller
 * copies of pictures of any size by itself. So the copies are made here: each is half the one before, and a picture
 * is drawn from the smallest copy that still has at least as many pixels as the screen shows.
 * Only whole pictures: in the small copies of a sprite sheet neighbouring frames would run into each other.
 */
const wholePictures = new WeakSet<SpriteFrame>();
/** Pictures made from pixels that are shown at another size than their pixels: the size an actor gives them when it asks for none. */
export const shownSize = new WeakMap<SpriteFrame, { width: number; height: number }>();
const smaller = new WeakMap<SpriteFrame, (SpriteFrame | null)[]>();
const MAX_HALVINGS = 3;

/** `frame` halved `times` times, or the nearest copy that could be made. */
function halved(frame: SpriteFrame, times: number): { frame: SpriteFrame; times: number } {
  if (times <= 0 || !wholePictures.has(frame) || typeof document === 'undefined') return { frame, times: 0 };
  let list = smaller.get(frame);
  if (!list) smaller.set(frame, (list = []));
  let last = frame, done = 0;
  for (let i = 0; i < Math.min(times, MAX_HALVINGS); i++) {
    if (list[i] === undefined) {
      list[i] = null;
      try {
        const source = (last.texture as Texture2D).image?.data as CanvasImageSource | null | undefined;
        const w = Math.round(last.originalSize.width / 2), h = Math.round(last.originalSize.height / 2);
        if (source && w >= 8 && h >= 8) {
          const canvas = document.createElement('canvas');
          canvas.width = w; canvas.height = h;
          const pen = canvas.getContext('2d')!;
          pen.imageSmoothingEnabled = true;
          pen.imageSmoothingQuality = 'high';
          pen.drawImage(source, 0, 0, w, h);
          const texture = new Texture2D();
          texture.image = new ImageAsset(canvas);
          const copy = new SpriteFrame();
          copy.texture = texture;
          list[i] = copy;
        }
      } catch { /* A picture that cannot be read back is simply drawn from the original. */ }
    }
    const copy = list[i];
    if (!copy) break;
    last = copy; done = i + 1;
  }
  return { frame: last, times: done };
}

/** Whether the hit areas of two actors overlap. Both must have one. */
export function overlap(a: ActorImpl, b: ActorImpl): boolean {
  const ha = a.hit!, hb = b.hit!;
  const aw = (ha.kind === 'rect' ? ha.width : ha.radius * 2) * Math.abs(a.scaleX), ah = (ha.kind === 'rect' ? ha.height : ha.radius * 2) * Math.abs(a.scaleY);
  const bw = (hb.kind === 'rect' ? hb.width : hb.radius * 2) * Math.abs(b.scaleX), bh = (hb.kind === 'rect' ? hb.height : hb.radius * 2) * Math.abs(b.scaleY);
  if (ha.kind === 'circle' && hb.kind === 'circle') {
    const dx = a.x - b.x, dy = a.y - b.y, r = aw / 2 + bw / 2;
    return dx * dx + dy * dy < r * r;
  }
  return Math.abs(a.x - b.x) * 2 < aw + bw && Math.abs(a.y - b.y) * 2 < ah + bh;
}

function mulberry32(seed: number) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const ANCHORS: Record<Anchor, [number, number]> = {
  'top-left': [-1, 1], top: [0, 1], 'top-right': [1, 1],
  left: [-1, 0], center: [0, 0], right: [1, 0],
  'bottom-left': [-1, -1], bottom: [0, -1], 'bottom-right': [1, -1],
};

export class Runtime {
  readonly world: Node;
  readonly hud: Node;
  readonly controls: Controls;
  readonly bindings: Bindings;
  readonly ctx: Ctx;
  actors: ActorImpl[] = [];
  tweens: Tween[] = [];
  orderDirty = false;
  paused = false;

  private scene: SceneDef | null = null;
  private pending: { name: string; data?: unknown } | null = null;
  private modules: ModuleInstance[] = [];
  private timers: Timer[] = [];
  private hits: HitRule[] = [];
  private clock = 0;
  private timeScale = 1;
  private cam = { x: 0, y: 0, zoom: 1, target: null as ActorImpl | null, lerp: 1, bounds: null as Rect | null, shake: 0, shakeLeft: 0 };
  private rand = mulberry32(Date.now());
  private audio: AudioSource;
  private music: AudioSource;
  private musicVolume = 1;
  /** How much of its volume the music keeps: it plays on during a pause, but softer. Moves there over a moment. */
  private musicShare = 1;
  /** How far the music has come in, 0 to 1, and in how many seconds it does; and the pieces on their way out, each in a player of its own. */
  private musicIn = 1;
  private musicFade = 0;
  /** The piece that plays was asked for again at another volume: where that goes, how much of it in a second, and where it is now. */
  private musicMove: { to: number; speed: number; now: number } | null = null;
  private leaving: { player: AudioSource; volume: number; left: number; long: number }[] = [];
  private spare: AudioSource[] = [];
  private clips: Record<string, AudioClip | null> = {};
  /** How to fetch each asset, by "kind:name"; `fetched` holds those that are there, `fetching` who waits for one on its way. */
  private loaders = new Map<string, (next: (ok?: boolean) => void) => void>();
  private fetched = new Set<string>();
  private fetching = new Map<string, (() => void)[]>();
  /** How to let a fetched asset go again, by "kind:name": only for the kinds ctx.release frees. */
  /** Ways of painting that are not in every game (assets.effects). */
  readonly effects: Record<string, EffectAsset> = {};
  private controlsNode!: Node;
  /** Showing this game live to those who watch (engine/cocos/live.ts). Idle until the page switches it on. */
  live!: Sender;

  /**
   * The picture of the next frame as a PNG, without the on-screen controls: `rect` in screen coordinates
   * (0, 0 is the middle, x and y its lower left corner), the whole screen without one. Null when it cannot be read.
   */
  snapshot(rect?: Rect): Promise<Blob | null> {
    return new Promise((done) => {
      const canvas = game.canvas;
      if (!canvas || typeof document === 'undefined') { done(null); return; }
      const shown = this.controlsNode.active;
      this.controlsNode.active = false;
      // The drawing is only safe to read in the moment after it was made.
      director.once(Director.EVENT_AFTER_DRAW, () => {
        this.controlsNode.active = shown;
        try {
          const { width, height } = this.def.screen;
          const k = Math.min(canvas.width / width, canvas.height / height);
          const r = rect ?? { x: -width / 2, y: -height / 2, width, height };
          const x0 = Math.max(-width / 2, r.x), y0 = Math.max(-height / 2, r.y), x1 = Math.min(width / 2, r.x + r.width), y1 = Math.min(height / 2, r.y + r.height);
          const w = Math.round((x1 - x0) * k), h = Math.round((y1 - y0) * k);
          if (!(w >= 1 && h >= 1)) { done(null); return; }
          const out = document.createElement('canvas');
          out.width = w; out.height = h;
          out.getContext('2d')!.drawImage(canvas, Math.round(canvas.width / 2 + x0 * k), Math.round(canvas.height / 2 - y1 * k), w, h, 0, 0, w, h);
          out.toBlob((blob) => done(blob), 'image/png');
        } catch { done(null); }
      });
    });
  }

  /** The next frame as it is drawn, all of `full`, scaled to width x height and without the on-screen controls. Null when it cannot be read. */
  still(width: number, height: number): Promise<{ width: number; height: number; data: Uint8ClampedArray } | null> {
    return new Promise((done) => {
      const canvas = game.canvas;
      if (!canvas || typeof document === 'undefined') { done(null); return; }
      const shown = this.controlsNode.active;
      this.controlsNode.active = false;
      // As in snapshot: only safe to read in the moment after it was made.
      director.once(Director.EVENT_AFTER_DRAW, () => {
        this.controlsNode.active = shown;
        try {
          const k = Math.min(canvas.width / this.def.screen.width, canvas.height / this.def.screen.height);
          const w = Math.min(canvas.width, this.full.width * k), h = Math.min(canvas.height, this.full.height * k);
          const out = document.createElement('canvas');
          out.width = width; out.height = height;
          const pen = out.getContext('2d', { willReadFrequently: true })!;
          pen.imageSmoothingQuality = 'high';
          pen.drawImage(canvas, (canvas.width - w) / 2, (canvas.height - h) / 2, w, h, 0, 0, width, height);
          done({ width, height, data: pen.getImageData(0, 0, width, height).data });
        } catch { done(null); }
      });
    });
  }

  private unloaders = new Map<string, () => void>();
  /** Modules that keep something made from a file are told before the file goes. A throw stops the release. */
  readonly releasing = new Set<(name: string) => void>();
  /** The music the game asked for last; it may still be on its way. */
  private musicWanted: string | null = null;
  private loops = new Loops();
  /** Loaded assets by the names the game gave them. Filled before the first scene starts. */
  images: Record<string, SpriteFrame> = {};
  /** Pictures that are only laid over models (assets.laid): unpacked, but not on the graphics card. */
  laid: Record<string, ImageAsset> = {};
  /** Whether the game says so of this picture, loaded or not. */
  isLaid(name: string): boolean { return !!this.def.assets.laid?.includes(name); }
  /** Large pictures that wait for their frame, and whether one goes in the next. */
  private queue: (() => void)[] = [];
  /** One picture a frame goes to the graphics card; before the first scene, when nothing moves yet, all at once. */
  private inTurn(send: () => void) {
    if (this.shownFrames === 0) { send(); return; }
    this.queue.push(send); if (this.queue.length > 1) return;
    const next = (): void => { try { this.queue[0](); } finally { this.queue.shift(); if (this.queue.length) requestAnimationFrame(next); } };
    requestAnimationFrame(next);
  }
  sheets: Record<string, SpriteFrame[]> = {};
  /** Models read from .glb files, and for each the pictures packed into its file (null where one could not be read). */
  models: Record<string, GlbModel> = {};
  modelPictures: Record<string, (Texture2D | null)[]> = {};
  private json: Record<string, unknown> = {};
  /** 0 to 1 while assets load, 1 when the game runs. */
  loaded = 0;
  /** Frames drawn since the first scene was entered, counted up to two. */
  private shownFrames = 0;
  /** Statistics of play; see analytics.ts. */
  readonly analytics = new Analytics();
  /** What the platform decides and keeps while the game runs: who plays, and a signed-in player's saves; see gate.ts. */
  readonly gate = new Gate();
  private pointer = { x: 0, y: 0, down: false, pressed: false, raw: null as Vec2 | null, justDown: false };
  /** Every finger that is on the screen and not on a control, by its id; `fingers` is what the game reads in this frame. */
  private touches = new Map<number, { raw: Vec2; down: boolean; fresh: boolean }>();
  private fingers: Finger[] = [];
  /** What the player used last; set properly once the controls know whether there is a touch screen. */
  private device: 'keys' | 'touch' | 'pad' = 'keys';
  private keysDown = new Set<number>();
  private keysPressed = new Set<number>();
  /** When each key last went down and when a finger or the mouse last did, on the clock of performance.now(). */
  private pressAt = new Map<number, number>();
  private touchAt = 0;
  private keysReleased = new Set<number>();

  /** Done when the files the game needs at its start are there. */
  private firstDone!: () => void;
  readonly first = new Promise<void>((done) => { this.firstDone = done; });

  /**
   * With `watch` the game itself never starts: the page shows somebody else playing (live.ts), and this runtime
   * only holds the game's files for the parts of the picture that are built from them by name.
   */
  constructor(readonly root: Node, readonly def: GameDef, watch = false) {
    fillsScreen = !!def.screen.fill;
    this.full = { width: def.screen.width, height: def.screen.height };
    keepInSafeArea();
    view.setDesignResolutionSize(def.screen.width, def.screen.height, ResolutionPolicy.SHOW_ALL);
    this.world = this.child(root, 'world');
    this.hud = this.child(root, 'hud');
    this.audio = root.addComponent(AudioSource);
    this.music = root.addComponent(AudioSource);
    this.music.loop = true;
    this.bindings = new Bindings(def);
    this.controlsNode = this.child(root, 'controls');
    this.controls = new Controls(this.controlsNode, def, def.screen);
    if (this.controls.enabled) this.device = 'touch';
    this.bars = this.child(this.root, 'bars').addComponent(Graphics);
    // The player's own buttons and the bars that frame this screen are not part of the picture others watch.
    this.live = new Sender(this.root, () => [this.controlsNode, this.bars.node], (watching, id) => {
      try { if (window.parent !== window) window.parent.postMessage({ mw: 'live_state', watching, id }, '*'); } catch { /* not embedded */ }
    });
    this.measure(true);
    if (watch) this.controlsNode.active = false;
    else { this.bindInput(); this.bindHost(); }
    this.ctx = this.makeCtx();
    // The first scene waits for the files and for the platform's answer, so that saves are there when it reads them.
    this.loadAssets(() => { this.firstDone(); if (!watch) void this.gate.ready.then(() => { this.pending = { name: def.start }; }); });
  }

  /** Fetch one asset unless it is there or on its way already; `then` runs when it is there (or has failed). */
  private fetch(key: string, then: () => void = () => {}) {
    if (this.fetched.has(key)) { then(); return; }
    const waiting = this.fetching.get(key);
    if (waiting) { waiting.push(then); return; }
    const job = this.loaders.get(key);
    if (!job) { then(); return; }
    const list = [then];
    this.fetching.set(key, list);
    // A file that failed is not remembered as there: the next one who asks tries again (a song after the network came back).
    job((ok) => { this.fetching.delete(key); if (ok !== false) this.fetched.add(key); for (const fn of list) fn(); });
  }

  /** ctx.load: every asset of these names, whatever its kind. */
  private release(names: string[]): void {
    for (const name of names) {
      const keys = ['models:' + name, 'images:' + name, 'data:' + name, 'sounds:' + name, 'music:' + name].filter((key) => this.loaders.has(key));
      if (keys.length === 0) { console.error(`[mw] release: the game lists no picture, model, data, sound or music named "${name}" (other kinds stay loaded)`); continue; }
      for (const key of keys) {
        if (this.fetching.has(key)) { console.error(`[mw] release: "${name}" is still on its way; let it arrive first`); continue; }
        if (!this.fetched.has(key)) continue;
        // A sound that is still heard as music, as a repeating sound or as a song is in use, like a model that still stands.
        const sound = this.clips[key];
        if (sound && ((this.music.clip === sound && this.music.playing) || this.loops.uses(sound.nativeUrl))) throw new Error(`[mw] release: "${name}" is still playing; stop it first`);
        for (const tell of this.releasing) tell(name);
        this.fetched.delete(key);
        this.unloaders.get(key)?.();
      }
    }
  }

  /** Whether the game lists a file of this name. */
  knows(name: string): boolean { return ASSET_KINDS.some((kind) => this.loaders.has(kind + ':' + name)); }
  /** Fetch files by name; names the game does not list are passed over. */
  fetchNames(names: string[]): Promise<void> { return this.loadNames(names.filter((name) => this.knows(name))); }

  private loadNames(names: string[]): Promise<void> {
    const keys: string[] = [];
    for (const name of names) {
      const found = ASSET_KINDS.map((kind) => kind + ':' + name).filter((key) => this.loaders.has(key));
      if (found.length === 0) console.error(`[mw] ctx.load: the game lists no asset named "${name}"`);
      keys.push(...found);
    }
    return new Promise((resolve) => {
      let left = keys.length;
      if (left === 0) { resolve(); return; }
      for (const key of keys) this.fetch(key, () => { if (--left === 0) resolve(); });
    });
  }

  /**
   * Fetch what the first scene needs, then call `done`. A file that fails is reported and skipped.
   * Left for later: what the game lists in assets.later (ctx.load fetches it), music (fetched when first
   * played) and sounds (fetched in the background as soon as `done` has run).
   */
  private loadAssets(done: () => void) {
    const a = this.def.assets;
    const bare = (file: string) => file.replace(/\.[a-z0-9]+$/i, '');
    const add = (kind: string, name: string, job: (next: (ok?: boolean) => void) => void) => this.loaders.set(kind + ':' + name, job);
    const failed = (kind: string, name: string, file: string) => console.error(`[mw] ${kind} "${name}" could not be loaded from ${file}`);

    for (const name of a.effects ?? []) add('effects', name, (next) => {
      resources.load('effects/' + name, EffectAsset, (err, effect) => { if (err) failed('effect', name, 'engine/effects'); else this.effects[name] = effect; next(); });
    });
    // With this the browser unpacks pictures beside the game, not in the frame that first uses them.
    const laid = new Set(a.laid ?? []), aside = laid.size > 0 && typeof createImageBitmap === 'function';
    if (aside) assetManager.allowImageBitmap = true;
    for (const [name, file] of Object.entries(a.images ?? {})) add('images', name, (next) => {
      if (laid.has(name)) { resources.load(bare(file), ImageAsset, (err, image) => { if (err) failed('image', name, file); else this.laid[name] = image; next(); }); return; }
      resources.load(bare(file) + '/spriteFrame', SpriteFrame, (err, frame) => {
        if (err) failed('image', name, file); else { wholePictures.add(frame); this.images[name] = frame; }
        next();
      });
    });
    for (const [name, sheet] of Object.entries(a.sheets ?? {})) add('sheets', name, (next) => {
      resources.load(bare(sheet.file) + '/spriteFrame', SpriteFrame, (err, whole) => {
        if (err) failed('sheet', name, sheet.file);
        else {
          // Cut the sheet into frames, left to right and top to bottom.
          const tex = whole.texture;
          const cols = Math.max(1, Math.floor(tex.width / sheet.frameWidth));
          const rows = Math.max(1, Math.floor(tex.height / sheet.frameHeight));
          const frames: SpriteFrame[] = [];
          for (let i = 0; i < cols * rows; i++) {
            const f = new SpriteFrame();
            f.texture = tex;
            f.rect = new CcRect((i % cols) * sheet.frameWidth, Math.floor(i / cols) * sheet.frameHeight, sheet.frameWidth, sheet.frameHeight);
            f.originalSize = new Size(sheet.frameWidth, sheet.frameHeight);
            frames.push(f);
          }
          this.sheets[name] = frames;
        }
        next();
      });
    });
    for (const kind of ['sounds', 'music'] as const) {
      for (const [name, file] of Object.entries(a[kind] ?? {})) add(kind, name, (next) => {
        resources.load(bare(file), AudioClip, (err, clip) => {
          if (err) failed(kind, name, file);
          this.clips[kind + ':' + name] = err ? null : clip;
          next(!err);
        });
      });
    }
    for (const kind of ['sounds', 'music'] as const) {
      for (const [name, file] of Object.entries(a[kind] ?? {})) this.unloaders.set(kind + ':' + name, () => {
        const key = kind + ':' + name, clip = this.clips[key];
        delete this.clips[key];
        if (clip) {
          if (this.music.clip === clip) { this.music.stop(); this.music.clip = null; }
          for (const old of this.leaving) if (old.player.clip === clip) old.left = 0;
          this.fadeMusic(0);
          // Repeating sounds and songs keep their own decoded copy.
          this.loops.drop(clip.nativeUrl);
        }
        resources.release(bare(file), AudioClip);
      });
    }
    const lang = typeof navigator !== 'undefined' ? navigator.language.slice(0, 2) : 'en';
    for (const [name, entry] of Object.entries(a.fonts ?? {})) add('fonts', name, (next) => {
      const file = typeof entry === 'string' ? entry : entry[lang] ?? entry.en ?? Object.values(entry)[0];
      if (!file) { next(); return; }
      resources.load(bare(file), TTFFont, (err, font) => {
        if (err) failed('font', name, file); else fonts[name] = font;
        next();
      });
    });
    for (const [name, file] of Object.entries(a.data ?? {})) add('data', name, (next) => {
      resources.load(bare(file), JsonAsset, (err, asset) => {
        if (err) failed('data', name, file); else this.json[name] = asset.json;
        next();
      });
    });
    for (const [name, file] of Object.entries(a.data ?? {})) this.unloaders.set('data:' + name, () => {
      delete this.json[name];
      resources.release(bare(file), JsonAsset);
    });
    for (const [name, file] of Object.entries(a.images ?? {})) this.unloaders.set('images:' + name, () => {
      if (laid.has(name)) { delete this.laid[name]; resources.release(bare(file), ImageAsset); return; }
      delete this.images[name];
      resources.release(bare(file) + '/spriteFrame', SpriteFrame);
    });
    for (const [name, file] of Object.entries(a.models ?? {})) this.unloaders.set('models:' + name, () => {
      delete this.models[name];
      for (const t of this.modelPictures[name] ?? []) t?.destroy();
      delete this.modelPictures[name];
      resources.release(file.replace(/\.glb$/i, '-glb'), BufferAsset);
    });

    for (const [name, file] of Object.entries(a.models ?? {})) add('models', name, (next) => {
      // The build stores a .glb file as plain bytes under this name, so that the base engine does not import it itself.
      resources.load(file.replace(/\.glb$/i, '-glb'), BufferAsset, (err, asset) => {
        if (err) { failed('model', name, file); next(); return; }
        let model: GlbModel;
        try { model = parseGlb(asset.buffer(), file); } catch (e) { console.error('[mw] ' + (e as Error).message); next(); return; }
        this.models[name] = model;
        const pictures: (Texture2D | null)[] = (this.modelPictures[name] = model.images.map(() => null));
        let open = model.images.length;
        if (open === 0) { next(); return; }
        model.images.forEach((im, i) => {
          const blob = new Blob([im.bytes as BlobPart], { type: im.mime });
          const take = (picture: HTMLImageElement | ImageBitmap): void => {
            const t = new Texture2D();
            // Sizes that are powers of two get smaller copies for the distance; the build draws with WebGL 1, where others cannot.
            const pow = (v: number) => (v & (v - 1)) === 0;
            if (pow(picture.width) && pow(picture.height)) t.setMipFilter(Texture2D.Filter.LINEAR);
            t.image = new ImageAsset(picture);
            t.setFilters(Texture2D.Filter.LINEAR, Texture2D.Filter.LINEAR);
            pictures[i] = t;
          };
          const bad = (): void => console.error(`[mw] a picture inside model "${name}" could not be read`);
          if (aside) {
            const settle = () => { if (--open === 0) next(); };
            createImageBitmap(blob, { premultiplyAlpha: 'none' }).then((picture) => this.inTurn(() => { take(picture); settle(); }), () => { bad(); settle(); });
            return;
          }
          const url = URL.createObjectURL(blob), picture = new Image();
          const settle = () => { URL.revokeObjectURL(url); if (--open === 0) next(); };
          picture.onload = () => { take(picture); settle(); };
          picture.onerror = () => { bad(); settle(); };
          picture.src = url;
        });
      });
    });

    const later = new Set(a.later ?? []);
    const kindOf = (key: string) => key.slice(0, key.indexOf(':')), nameOf = (key: string) => key.slice(key.indexOf(':') + 1);
    const first = [...this.loaders.keys()].filter((key) => kindOf(key) !== 'sounds' && kindOf(key) !== 'music' && !(later.has(nameOf(key)) && kindOf(key) !== 'fonts'));
    const begin = () => {
      this.loaded = 1;
      done();
      // Sounds come in behind the first scene; one that is played before it has arrived stays silent.
      for (const key of this.loaders.keys()) if (kindOf(key) === 'sounds' && !later.has(nameOf(key))) this.fetch(key);
    };
    if (first.length === 0) { begin(); return; }
    let left = first.length;
    for (const key of first) this.fetch(key, () => {
      left--;
      this.loaded = 1 - left / first.length;
      // The page's loading screen follows the files; it is taken away once the first scene has been drawn (see update).
      if (left > 0) tellLoading(this.loaded);
      if (left === 0) begin();
    });
  }

  /**
   * On a window wider or taller than the design screen the canvas shows more than the game was made for.
   * Black bars on top of everything hide that extra area, so nothing outside the design screen is ever seen.
   */
  private frameBars() {
    const g = this.bars;
    const w = this.full.width / 2, h = this.full.height / 2, far = 8000;
    g.clear();
    g.fillColor = parseColor('#000000');
    g.rect(-far, -far, far - w, far * 2);
    g.rect(w, -far, far - w, far * 2);
    g.rect(-w, h, w * 2, far - h);
    g.rect(-w, -far, w * 2, far - h);
    g.fill();
  }

  private bars!: Graphics;
  /** What the player sees, in design pixels round the same middle: the design screen, or more of it in a game that fills the screen. */
  full: { width: number; height: number };
  /** The part of each edge of `full` that a notch or a home bar takes, in design pixels. Only a game that fills the screen has any. */
  safe = { top: 0, right: 0, bottom: 0, left: 0 };
  private measured = '';

  /**
   * Work out how much is seen. The design screen is fitted into the window whole, as always; a game that fills the
   * screen is then shown more in the direction the window has left over, up to a shape between 4:3 and 21:9, so a
   * very odd window still gets bars instead of a picture nobody planned for. Everything that hangs on the edges
   * (bars, screen-fixed UI, controls) is placed again when the result changes.
   */
  private measure(force = false): void {
    const { width: W, height: H } = this.def.screen;
    const frame = view.getFrameSize();
    let fw = W, fh = H;
    const edges = { top: 0, right: 0, bottom: 0, left: 0 };
    if (this.def.screen.fill && frame.width > 0 && frame.height > 0) {
      const k = Math.min(frame.width / W, frame.height / H);
      const long = Math.max(W, H), short = Math.min(W, H);
      const most = (side: number) => (side === long ? Math.max(long, (short * 21) / 9) : Math.max(short, (long * 3) / 4));
      const seenW = frame.width / k, seenH = frame.height / k;
      fw = Math.min(seenW, most(W)); fh = Math.min(seenH, most(H));
      // The edges are known in CSS pixels of the window; the part of them that lies beside the picture takes nothing away.
      const css = typeof window !== 'undefined' && window.innerWidth > 0 ? Math.min(window.innerWidth / W, window.innerHeight / H) : 0;
      if (css > 0) {
        const sideGap = (seenW - fw) / 2, endGap = (seenH - fh) / 2;
        edges.left = Math.max(0, safeEdges.left / css - sideGap); edges.right = Math.max(0, safeEdges.right / css - sideGap);
        edges.top = Math.max(0, safeEdges.top / css - endGap); edges.bottom = Math.max(0, safeEdges.bottom / css - endGap);
      }
    }
    const key = [fw, fh, edges.top, edges.right, edges.bottom, edges.left].map((v) => Math.round(v * 10)).join(',');
    if (!force && key === this.measured) return;
    this.measured = key;
    this.full = { width: fw, height: fh };
    this.safe = edges;
    this.frameBars();
    this.controls.fit({ left: (fw - W) / 2 - edges.left, right: (fw - W) / 2 - edges.right, bottom: (fh - H) / 2 - edges.bottom, top: (fh - H) / 2 - edges.top });
    for (const p of this.placed) if (isValid(p.node, true)) { const at = this.anchored(p.ax, p.ay); p.node.setPosition(at.x + p.dx, at.y + p.dy, 0); }
    for (const f of this.fields) { const at = this.anchored(f.ax, f.ay); f.x = at.x + f.dx - (f.ax * f.w) / 2; f.y = at.y + f.dy - (f.ay * f.h) / 2; }
    for (const again of this.onMeasure) again();
  }
  /** Things of the current scene that are drawn again when the seen size changes (the shade of a dialog). */
  private onMeasure: (() => void)[] = [];
  /** Screen-fixed items of the current scene and the edge each hangs on. */
  private placed: { node: Node; ax: number; ay: number; dx: number; dy: number }[] = [];
  /** Where an anchor lies: on the edge of what is seen, inside the notch and the home bar. */
  private anchored(ax: number, ay: number): Vec2 {
    const w = this.full.width / 2, h = this.full.height / 2, s = this.safe;
    return { x: ax < 0 ? -w + s.left : ax > 0 ? w - s.right : (s.left - s.right) / 2, y: ay < 0 ? -h + s.bottom : ay > 0 ? h - s.top : (s.bottom - s.top) / 2 };
  }

  /** Requests from the page around the game: arranging the on-screen controls. */
  private bindHost() {
    if (typeof window === 'undefined') return;
    let pausedBefore = false;
    // Whether advertising is off for this player is asked once; a page that does not know the question stays silent.
    try { if (window.parent !== window) window.parent.postMessage({ mw: 'ads_ask' }, '*'); } catch { /* not embedded */ }
    window.addEventListener('message', (e: MessageEvent) => {
      if (e.source !== window.parent || typeof e.data !== 'object' || !e.data) return;
      const type = (e.data as { mw?: unknown }).mw;
      if (type === 'ads_off') { adsOff(!!(e.data as { on?: unknown }).on); return; }
      // The player switched showing the game live on (the page hands over the key) or off.
      if (type === 'live') { const key = (e.data as { key?: unknown }).key; this.live.set(typeof key === 'string' && key ? key : null); return; }
      if (type === 'controls_edit') {
        const on = !!(e.data as { on?: unknown }).on;
        if (on === this.controls.editing) return;
        // The game stands still while the player arranges the controls.
        if (on) { pausedBefore = this.paused; this.paused = true; } else this.paused = pausedBefore;
        this.controls.edit(on);
      } else if (type === 'controls_reset') this.controls.reset();
      // The page's settings panel: it asks what the game's actions are and changes keys, gamepad buttons and volume.
      else if (type === 'settings_get') this.tellSettings();
      else if (type === 'pause') { const on = !!(e.data as { on?: unknown }).on; if (on !== this.hostPaused) { this.hostPaused = on; if (on) { pausedBefore = this.paused; this.paused = true; } else this.paused = pausedBefore; } }
      else if (type === 'keys_set') { const d = e.data as { action?: unknown; keys?: unknown }; if (typeof d.action === 'string' && Array.isArray(d.keys)) this.bindings.setKeys(d.action, d.keys as string[]); this.tellSettings(); }
      else if (type === 'pad_set') { const d = e.data as { action?: unknown; button?: unknown }; if (typeof d.action === 'string' && typeof d.button === 'number') this.bindings.setPad(d.action, d.button); this.tellSettings(); }
      // A page that lays the game under a notch or a home bar says how much of each edge is taken, in CSS pixels.
      else if (type === 'safe_area') {
        const d = e.data as Record<string, unknown>;
        for (const side of ['top', 'right', 'bottom', 'left']) {
          const v = Number(d[side]);
          if (Number.isFinite(v)) document.documentElement.style.setProperty('--mw-safe-' + side, Math.max(0, Math.min(200, v)) + 'px');
        }
        keepInSafeArea();
      }
      else if (type === 'pad_listen') this.padListen = !!(e.data as { on?: unknown }).on;
      else if (type === 'keys_reset') { this.bindings.reset(); this.tellSettings(); }
      else if (type === 'volume_set') { const v = Number((e.data as { value?: unknown }).value); if (Number.isFinite(v)) { this.bindings.setPrefs({ music: v, sound: v }); this.tuneMusic(); this.loops.levels(this.bindings.sound, this.bindings.music); } }
      // Music and sound effects apart, and whether the device may shake. One pulse answers the switch, so the player feels what it does.
      else if (type === 'sound_set') {
        const d = e.data as { music?: unknown; sound?: unknown; vibrate?: unknown };
        const was = this.bindings.vibrate;
        this.bindings.setPrefs({ music: typeof d.music === 'number' ? d.music : undefined, sound: typeof d.sound === 'number' ? d.sound : undefined, vibrate: typeof d.vibrate === 'boolean' ? d.vibrate : undefined });
        this.tuneMusic(); this.loops.levels(this.bindings.sound, this.bindings.music);
        if (!was && this.bindings.vibrate) vibrate('medium');
        this.tellSettings();
      }
    });
  }

  child(parent: Node, name: string): Node {
    const n = new Node(name);
    n.layer = parent.layer;
    n.addComponent(UITransform);
    parent.addChild(n);
    return n;
  }

  // ───── input ─────

  private bindInput() {
    input.on(Input.EventType.KEY_DOWN, (e: EventKeyboard) => { if (!this.keysDown.has(e.keyCode)) this.keysPressed.add(e.keyCode); this.keysDown.add(e.keyCode); this.device = 'keys'; });
    input.on(Input.EventType.KEY_UP, (e: EventKeyboard) => { this.keysDown.delete(e.keyCode); this.keysReleased.add(e.keyCode); });
    const ui = (e: EventTouch): Vec2 => {
      const p = e.getUILocation();
      return { x: p.x - this.def.screen.width / 2, y: p.y - this.def.screen.height / 2 };
    };
    // Looking around. A caught mouse reports movement only; fingers turn the view by how far they travel.
    if (typeof document !== 'undefined') {
      // Capture phase: the engine's own canvas handler stops propagation, so a bubbling listener never sees a caught mouse move.
      window.addEventListener('mousemove', (e) => {
        if (document.pointerLockElement !== game.canvas) return;
        this.lookSum.x += e.movementX * MOUSE_DEGREES; this.lookSum.y -= e.movementY * MOUSE_DEGREES;
      }, true);
      // The browser hands the mouse over only in answer to a click.
      game.canvas?.addEventListener('mousedown', () => this.retake());
      // A key will do as well, so closing a menu with the keyboard does not leave the pointer outside. Asked from inside the
      // browser's own event: a frame later it may no longer count as the player's doing. Escape is the browser's key for letting go.
      // A held key keeps asking too: for a second after Escape the browser refuses, and the player is often walking by then.
      window.addEventListener('keydown', (e) => { if (e.code !== 'Escape') this.retake(); }, true);
      const press = (k: number) => { if (!this.keysDown.has(k)) this.keysPressed.add(k); this.keysDown.add(k); };
      // The engine hands key and touch events over at the next frame; the browser's own events carry the true moment.
      window.addEventListener('keydown', (e) => { if (!e.repeat) this.pressAt.set(toKeyCode(e.code), e.timeStamp); }, true);
      window.addEventListener('keydown', (e) => {
        if (!this.modalKeys || e.repeat) return;
        const what = DIALOG_KEYS[e.code];
        if (what) { this.modalQueue.push(what); e.preventDefault(); }
      }, true);
      window.addEventListener('mousedown', (e) => { this.pressAt.set(900000 + e.button, e.timeStamp); this.touchAt = e.timeStamp; }, true);
      window.addEventListener('touchstart', (e) => { this.touchAt = e.timeStamp; }, { capture: true, passive: true });
      const lift = (k: number) => { if (this.keysDown.delete(k)) this.keysReleased.add(k); };
      game.canvas?.addEventListener('mousedown', (e) => { if (e.button <= 2) press(900000 + e.button); });
      // Let go anywhere counts, also outside the picture.
      // Capture phase: the engine's own canvas handler stops propagation, so a bubbling listener never fires.
      window.addEventListener('mouseup', (e) => { if (e.button <= 2) lift(900000 + e.button); }, true);
      // The right button is a key of the game here, not a menu.
      game.canvas?.addEventListener('contextmenu', (e) => e.preventDefault());
      // One notch of the wheel is a key that goes down and up within the frame.
      game.canvas?.addEventListener('wheel', (e) => { const k = e.deltaY < 0 ? MOUSE_KEYS.WheelUp : MOUSE_KEYS.WheelDown; this.keysPressed.add(k); this.keysReleased.add(k); if (this.captured) e.preventDefault(); }, { passive: false });
      document.addEventListener('pointerlockchange', () => { this.captured = document.pointerLockElement === game.canvas; });
    }
    input.on(Input.EventType.TOUCH_START, (e: EventTouch) => {
      const p = ui(e);
      // The engine reports a mouse click as a touch too: without a touch screen it is the mouse.
      this.device = this.controls.enabled ? 'touch' : 'keys';
      if (this.controls.touchStart(e.getID() ?? 0, p)) return;
      this.lookTouch.set(e.getID() ?? 0, p);
      this.touches.set(e.getID() ?? 0, { raw: p, down: true, fresh: true });
      this.pointer.raw = p; this.pointer.down = true; this.pointer.justDown = true;
    });
    input.on(Input.EventType.TOUCH_MOVE, (e: EventTouch) => {
      const p = ui(e);
      if (this.controls.touchMove(e.getID() ?? 0, p)) return;
      const was = this.lookTouch.get(e.getID() ?? 0);
      // A finger turns the view; a mouse dragged with its button down does not (it is caught instead).
      if (was && this.wantLook && this.controls.enabled && !this.paused) { this.lookSum.x += (p.x - was.x) * TOUCH_DEGREES; this.lookSum.y += (p.y - was.y) * TOUCH_DEGREES; }
      if (was) this.lookTouch.set(e.getID() ?? 0, p);
      const finger = this.touches.get(e.getID() ?? 0);
      if (finger) finger.raw = p;
      this.pointer.raw = p;
    });
    const end = (e: EventTouch) => {
      this.lookTouch.delete(e.getID() ?? 0);
      if (this.controls.touchEnd(e.getID() ?? 0)) return;
      const finger = this.touches.get(e.getID() ?? 0);
      if (finger) finger.down = false;
      this.pointer.down = false;
    };
    input.on(Input.EventType.TOUCH_END, end);
    input.on(Input.EventType.TOUCH_CANCEL, end);
  }

  // ───── looking around ─────
  private wantLook = false;
  captured = false;
  private lookSum = { x: 0, y: 0 };
  private lookNow = { x: 0, y: 0 };
  private lookTouch = new Map<number, Vec2>();
  private lockMouse(on: boolean) {
    if (typeof document === 'undefined') return;
    try {
      if (on) (game.canvas?.requestPointerLock() as unknown as Promise<void> | undefined)?.catch?.(() => { /* refused: the next click asks again */ });
      else if (document.pointerLockElement) document.exitPointerLock();
    } catch { /* a browser without it: fingers and the gamepad still work */ }
  }
  /** Takes the mouse when the game wants it and nothing is in the way. A browser that refuses is asked again at the next key or click. */
  private retake() {
    if (!this.wantLook || this.paused || this.modal || this.device !== 'keys' || typeof document === 'undefined') return;
    if (document.pointerLockElement || !document.hasFocus() || !window.matchMedia?.('(pointer: fine)').matches) return;
    this.lockMouse(true);
  }
  /** A pause or a dialog stood in the way last frame. */
  private heldBack = false;
  setCapture(on: boolean) {
    this.wantLook = on;
    if (on) this.retake(); else this.lockMouse(false);
  }

  /** While the settings panel waits for "press the button you want", newly pressed gamepad buttons are reported to it. */
  private padListen = false;
  private hostPaused = false;

  private adHeld: { paused: boolean; music: boolean } | null = null;
  /** An advertisement covers the game: it stands still and is silent until the ad is over. */
  holdForAd(on: boolean): void {
    if (on === !!this.adHeld) return;
    if (on) {
      this.adHeld = { paused: this.paused, music: this.music.playing };
      this.paused = true;
      this.music.pause();
      for (const old of this.leaving) old.left = 0;
      this.fadeMusic(0);
    } else {
      const was = this.adHeld!;
      this.adHeld = null;
      this.paused = was.paused;
      if (was.music) this.music.play();
    }
  }
  private padSeen: string | null = null;
  /**
   * Says to what holds the game whether the player may leave now: on the title screen, while paused or asked
   * something, and before the first scene is there. The phone app lets a swipe close the game only then. It goes
   * to the page around the game and to the app's own channel, and only when it changes.
   */
  private leaveSaid: boolean | null = null;
  /** Set by the game through ctx.platform.mayLeave while its own pause sheet is open. */
  leaveAsked = false;
  private tellLeave() {
    const titles = this.def.title === undefined ? [this.def.start] : typeof this.def.title === 'string' ? [this.def.title] : this.def.title;
    const ok = this.sceneName === '' || titles.includes(this.sceneName) || this.paused || !!this.modal || this.leaveAsked;
    if (ok === this.leaveSaid) return;
    this.leaveSaid = ok;
    const message = { mw: 'leave', data: { ok, scene: this.sceneName } };
    try { if (window.parent !== window) window.parent.postMessage(message, '*'); } catch { /* not embedded */ }
    try { (window as { NendoryShell?: { postMessage(text: string): void } }).NendoryShell?.postMessage(JSON.stringify(message)); } catch { /* not in the app */ }
  }
  private tellSettings() {
    try { if (window.parent !== window) window.parent.postMessage({ mw: 'settings', data: { ...this.bindings.describe(), canVibrate: canVibrate() } }, '*'); } catch { /* not embedded */ }
  }

  private keyCodes(def: ActionDef): number[] {
    if (!def || def.kind !== 'button') return [];
    const name = Object.keys(this.def.actions).find((n) => this.def.actions[n] === def);
    return (name ? this.bindings.keys(name) : def.keys ?? []).map(toKeyCode).filter((k) => k >= 0);
  }

  private anyKey(codes: number[], set: Set<number>): boolean {
    for (const c of codes) if (set.has(c)) return true;
    return false;
  }

  private pressAge(name?: string): number {
    if (typeof performance === 'undefined') return 0;
    const since = (at: number) => Math.max(0, Math.min(0.25, (performance.now() - at) / 1000));
    if (name === undefined) return this.pointer.pressed && this.touchAt ? since(this.touchAt) : 0;
    const def = this.def.actions[name];
    if (!def) return 0;
    for (const code of this.keyCodes(def)) if (this.keysPressed.has(code) && this.pressAt.has(code)) return since(this.pressAt.get(code)!);
    return this.controls.pressed(name) && this.touchAt ? since(this.touchAt) : 0;
  }

  /** Whether a key (KeyboardEvent.code) went down in this frame. For modules. */
  keyPressed(code: string): boolean {
    return this.keysPressed.has(toKeyCode(code));
  }

  private stick(name: string): Vec2 {
    const def = this.def.actions[name];
    if (!def || def.kind !== 'stick') return { x: 0, y: 0 };
    const keys = def.keys ?? 'both', axes = def.axes ?? 'both';
    const k = this.keysDown;
    const arrows = keys === 'arrows' || keys === 'both', wasd = keys === 'wasd' || keys === 'both';
    let x = 0, y = 0;
    if ((arrows && k.has(KeyCode.ARROW_LEFT)) || (wasd && k.has(KeyCode.KEY_A))) x -= 1;
    if ((arrows && k.has(KeyCode.ARROW_RIGHT)) || (wasd && k.has(KeyCode.KEY_D))) x += 1;
    if ((arrows && k.has(KeyCode.ARROW_DOWN)) || (wasd && k.has(KeyCode.KEY_S))) y -= 1;
    if ((arrows && k.has(KeyCode.ARROW_UP)) || (wasd && k.has(KeyCode.KEY_W))) y += 1;
    const pad = this.bindings.padStick(name);
    if (pad.x || pad.y) { x = pad.x; y = pad.y; }
    const v = this.controls.stick(name);
    if (v.x || v.y) { x = v.x; y = v.y; }
    if (axes === 'horizontal') y = 0;
    if (axes === 'vertical') x = 0;
    return { x, y };
  }

  // ───── ctx ─────

  private makeCtx(): Ctx {
    const rt = this;
    const def = this.def;
    const platform = createPlatform(this);
    const save = {
      get<T>(key: string, fallback: T): T {
        const raw = rt.gate.raw(key);
        if (raw == null) return fallback;
        try { return JSON.parse(raw) as T; } catch { return fallback; }
      },
      set(key: string, value: unknown) { rt.gate.write(key, JSON.stringify(value)); },
    };
    this.gate.hold = (on) => rt.holdForAd(on);
    const content: Content = {
      count: (set) => rt.gate.count(set),
      info: <T,>(set: string, i: number) => rt.gate.info(set, i) as T | null,
      reached: (set) => rt.gate.reached(set),
      done: (set) => rt.gate.done(set),
      open: (set, i) => i >= 0 && i <= rt.gate.reached(set) && i < rt.gate.count(set),
      won: (set, i) => rt.gate.won(set, i),
      best: (set, i) => rt.gate.best(set, i),
      get: <T,>(set: string, i?: number, opts?: { quiet?: boolean }) => rt.gate.get(set, i, !!opts?.quiet) as Promise<T>,
      result: (set, i, outcome) => rt.gate.result(set, i, outcome),
    };
    const camera: Camera = {
      get x() { return rt.cam.x; }, set x(v) { rt.cam.x = v; },
      get y() { return rt.cam.y; }, set y(v) { rt.cam.y = v; },
      get zoom() { return rt.cam.zoom; }, set zoom(v) { rt.cam.zoom = v; },
      follow(actor, opts) { rt.cam.target = actor as ActorImpl | null; rt.cam.lerp = opts?.lerp ?? 1; rt.cam.bounds = opts?.bounds ?? null; },
      shake(strength, seconds) { rt.cam.shake = strength; rt.cam.shakeLeft = seconds; },
    };
    return {
      screen: { width: def.screen.width, height: def.screen.height, get full() { return rt.full; }, get safe() { return rt.safe; } },
      world: {
        spawn: (d) => rt.spawn(d),
        find: (tag) => rt.actors.filter((a) => a.alive && a.has(tag)),
        onHit: (a, b, fn) => {
          const rule: HitRule = { a, b, fn, live: new Set(), dead: false };
          rt.hits.push(rule);
          return () => { rule.dead = true; };
        },
      },
      input: {
        down: (n) => rt.controls.down(n) || rt.bindings.padDown(n) || rt.anyKey(rt.keyCodes(def.actions[n]), rt.keysDown),
        pressed: (n) => rt.controls.pressed(n) || rt.bindings.padPressed(n) || rt.anyKey(rt.keyCodes(def.actions[n]), rt.keysPressed),
        released: (n) => rt.controls.released(n) || rt.bindings.padReleased(n) || rt.anyKey(rt.keyCodes(def.actions[n]), rt.keysReleased),
        stick: (n) => rt.stick(n),
        get pointer() { return rt.pointer; },
        get pointers() { return rt.fingers; },
        age: (n) => rt.pressAge(n),
        controls: (which) => rt.controls.show(which, true),
        get device() { return rt.device; },
        get pads() { return rt.bindings.padCount; },
        capture: (on) => rt.setCapture(on),
        get captured() { return rt.captured; },
        get look() { return rt.lookNow; },
        vibrate: (strength) => { if (rt.bindings.vibrate) vibrate(strength ?? 'light'); },
      },
      audio: {
        play: (name, opts) => rt.clip('sounds', name, (c) => { if (!rt.ownShot(c, opts)) rt.audio.playOneShot(c, (opts?.volume ?? 1) * rt.bindings.sound); rt.live.sound(c, opts?.volume ?? 1); }),
        echo: (place, fade) => { rt.loops.levels(rt.bindings.sound, rt.bindings.music); rt.loops.echo(place, fade); },
        music: (name, opts) => {
          if (rt.def.musicFade && opts?.fade && opts.fade > 0) { rt.crossTo(name, opts.fade, opts.volume ?? 1, !!opts.join); return; }
          rt.musicIn = 1;
          rt.music.stop();
          rt.musicWanted = name;
          if (!name) { rt.live.song(null, 0); return; }
          // Music is fetched when it is first asked for and begins when it is there, unless the game has asked for other music by then.
          rt.fetch('music:' + name, () => {
            if (rt.musicWanted !== name) return;
            rt.clip('music', name, (c) => { rt.music.clip = c; rt.musicVolume = opts?.volume ?? 1; rt.tuneMusic(); rt.music.play(); rt.live.song(c, rt.musicVolume); });
          });
        },
        loop: (name, opts) => {
          rt.loops.levels(rt.bindings.sound, rt.bindings.music);
          const key = 'sounds:' + name;
          if (!rt.loaders.has(key)) return rt.loops.start(null, opts);
          return rt.loops.start(new Promise<string | null>((ready) => rt.fetch(key, () => ready(rt.clips[key]?.nativeUrl || null))), opts);
        },
        track: (name, opts) => {
          rt.loops.levels(rt.bindings.sound, rt.bindings.music);
          const key = rt.loaders.has('music:' + name) ? 'music:' + name : 'sounds:' + name;
          if (!rt.loaders.has(key)) { console.error(`[mw] audio.track: the game lists no music or sound named "${name}"`); return rt.loops.song(null); }
          return rt.loops.song(new Promise<string | null>((ready) => rt.fetch(key, () => ready(rt.clips[key]?.nativeUrl || null))), opts);
        },
      },
      ui: {
        text: (d) => rt.uiText(d),
        button: (d) => rt.uiButton(d),
        bar: (d) => rt.uiBar(d),
        input: (d) => rt.uiInput(d),
        dialog: (d) => rt.dialog(d),
      },
      save,
      content,
      platform,
      camera,
      time: {
        get now() { return rt.clock; },
        after: (s, fn) => rt.timer(s, 0, fn),
        every: (s, fn) => rt.timer(s, s, fn),
        wait: (s) => new Promise<void>((done) => { rt.timer(s, 0, done); }),
        get scale() { return rt.timeScale; }, set scale(v) { rt.timeScale = Math.max(0, v); },
      },
      random: {
        next: () => rt.rand(),
        int: (min, max) => min + Math.floor(rt.rand() * (max - min + 1)),
        range: (min, max) => min + rt.rand() * (max - min),
        pick: (list) => list[Math.floor(rt.rand() * list.length)],
        shuffle: (list) => { for (let i = list.length - 1; i > 0; i--) { const j = Math.floor(rt.rand() * (i + 1)); [list[i], list[j]] = [list[j], list[i]]; } return list; },
        chance: (p) => rt.rand() < p,
      },
      goto: (scene, data) => { rt.pending = { name: scene, data }; },
      load: (names) => rt.loadNames(names),
      release: (names) => rt.release(names),
      data: <T>(name: string) => {
        if (!(name in rt.json)) throw new Error(`assets.data has no entry "${name}" (or its file failed to load)`);
        return rt.json[name] as T;
      },
      use: <T>(name: string, opts?: unknown) => {
        const factory = moduleFactories[name];
        if (!factory) throw new Error(`Module "${name}" is not part of this build`);
        const inst = factory(rt, opts);
        rt.modules.push(inst);
        return inst.api as T;
      },
    };
  }

  /** A picture was made anew, replaced or taken away: the actors that show it show the present one. */
  imageChanged(name: string) {
    for (const a of this.actors) if (a.alive && a.imageName === name) { if (this.images[name]) a.setImage(name); else a.clearImage(); }
  }

  spawn(def: ActorDef): ActorImpl {
    const a = new ActorImpl(this, def);
    this.world.addChild(a.node);
    this.actors.push(a);
    this.orderDirty = true;
    return a;
  }

  private timer(at: number, every: number, fn: () => void): Off {
    const t: Timer = { at: this.clock + at, every, fn, dead: false };
    this.timers.push(t);
    return () => { t.dead = true; };
  }

  private tuneMusic() {
    const all = this.bindings.music * this.musicShare;
    this.music.volume = this.musicVolume * Math.sin(this.musicIn * Math.PI / 2) * all;
    for (const old of this.leaving) old.player.volume = old.volume * Math.sin(old.left / old.long * Math.PI / 2) * all;
  }

  /** Other music, or none, over `fade` seconds. What plays now plays on until the new piece is there. */
  private crossTo(name: string | null, fade: number, volume: number, join: boolean): void {
    this.musicWanted = name;
    if (!name) { this.musicOut(fade); this.live.song(null, 0); return; }
    this.fetch('music:' + name, () => {
      if (this.musicWanted !== name) return;
      // The piece that plays already plays on. One that is on its way out is not in `music` any more, so it does begin again.
      if (this.music.playing && this.music.clip && this.music.clip === this.clips['music:' + name]) {
        this.musicMove = volume === this.musicVolume ? null : { to: volume, speed: Math.abs(volume - this.musicVolume) / fade, now: this.musicVolume };
        this.live.song(this.music.clip, volume);
        return;
      }
      const clip = this.clips['music:' + name], long = clip ? clip.getDuration() : 0, at = join && this.music.playing && long > 0 ? this.music.currentTime % long : 0;
      this.musicOut(fade);
      if (!clip) return;
      this.music.clip = clip;
      this.musicVolume = volume;
      this.musicIn = 0;
      this.musicFade = fade;
      this.tuneMusic();
      if (at > 0) this.music.currentTime = at;
      this.music.play();
      this.live.song(clip, volume);
    });
  }

  /** The piece that plays goes out by itself; `music` is an empty player afterwards. */
  private musicOut(fade: number): void {
    this.musicMove = null;
    const player = this.music;
    if (!player.clip || !player.playing) { player.stop(); return; }
    this.leaving.push({ player, volume: this.musicVolume * Math.sin(this.musicIn * Math.PI / 2), left: fade, long: fade });
    // Two on their way out are enough: of three the softest ends now.
    if (this.leaving.length > 2) {
      const soft = this.leaving.reduce((a, b) => (b.volume * b.left / b.long < a.volume * a.left / a.long ? b : a));
      soft.left = 0;
      this.fadeMusic(0);
    }
    this.music = this.spare.pop() ?? this.audio.node.addComponent(AudioSource);
    this.music.loop = true;
    this.music.volume = 0;
  }
  private hush(player: AudioSource): void { player.stop(); player.clip = null; this.spare.push(player); }

  /** One frame of what comes in and goes out. */
  private fadeMusic(dt: number): void {
    if (this.musicIn >= 1 && this.leaving.length === 0 && !this.musicMove) return;
    const move = this.musicMove;
    if (move) {
      // Another piece has set a volume of its own since then: this move is over.
      if (this.musicVolume !== move.now) this.musicMove = null;
      else {
        const step = move.speed * dt, left = move.to - move.now;
        this.musicVolume = move.now = Math.abs(left) <= step ? move.to : move.now + Math.sign(left) * step;
        if (move.now === move.to) this.musicMove = null;
      }
    }
    if (this.musicIn < 1) this.musicIn = Math.min(1, this.musicIn + dt / this.musicFade);
    for (const old of this.leaving) old.left -= dt;
    for (const old of this.leaving) if (old.left <= 0) this.hush(old.player);
    this.leaving = this.leaving.filter((old) => old.left > 0);
    this.tuneMusic();
  }

  private clip(kind: 'sounds' | 'music', name: string, use: (c: AudioClip) => void) {
    const c = this.clips[kind + ':' + name];
    if (c) use(c);
  }

  /** Plays a one-shot sound without Cocos, in a game that asks for what Cocos cannot do. False: Cocos is to play it. */
  private ownShot(c: AudioClip, opts?: { volume?: number; rate?: number; echo?: number }): boolean {
    const pitch = !!this.def.soundPitch;
    if (!pitch && !this.loops.echoes) return false;
    const buffer = decoded(c);
    if (!buffer) {
      if (!this.toldShot) console.warn('[mw] audio.play: the decoded sound was not found in the clip of this Cocos version; Cocos plays the sounds, without pitch and echo');
      this.toldShot = true;
      return false;
    }
    this.loops.levels(this.bindings.sound, this.bindings.music);
    return this.loops.once(buffer, opts?.volume ?? 1, pitch ? opts?.rate ?? 1 : 1, opts?.echo ?? 1);
  }
  private toldShot = false;

  // ───── UI ─────

  /** Text fields of the current scene: real fields of the page, laid over the canvas and kept in place every frame. */
  private fields: { el: HTMLInputElement; x: number; y: number; w: number; h: number; size: number; ax: number; ay: number; dx: number; dy: number }[] = [];

  private uiInput(d: InputDef): UIInput {
    const [ax, ay] = ANCHORS[d.anchor];
    const w = d.width, h = d.height ?? 44;
    // The same rule as for other items: the field grows away from the screen edge it is anchored to.
    const edge = this.anchored(ax, ay), dx = d.dx ?? 0, dy = d.dy ?? 0;
    const x = edge.x + dx - (ax * w) / 2, y = edge.y + dy - (ay * h) / 2;
    const el = document.createElement('input');
    el.type = 'text';
    el.maxLength = d.max ?? 60;
    el.value = d.value ?? '';
    el.placeholder = d.placeholder ?? '';
    el.autocomplete = 'off';
    el.spellcheck = false;
    el.enterKeyHint = 'send';
    Object.assign(el.style, {
      position: 'fixed', boxSizing: 'border-box', margin: '0', outline: 'none', border: '2px solid rgba(255,255,255,0.35)',
      color: d.color ?? '#ffffff', background: d.background ?? 'rgba(0,0,0,0.55)', fontFamily: 'inherit', textAlign: 'left', zIndex: '5',
    });
    // Keys typed into the field belong to the field: they must not move the hero or pause the game.
    const own = (e: Event) => e.stopPropagation();
    el.addEventListener('keydown', (e) => {
      e.stopPropagation();
      if (e.key === 'Enter' && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); d.onEnter?.(el.value); }
    });
    for (const type of ['keyup', 'keypress', 'mousedown', 'mouseup', 'touchstart', 'touchend', 'pointerdown', 'pointerup']) el.addEventListener(type, own);
    el.addEventListener('input', () => d.onChange?.(el.value));
    document.body.appendChild(el);
    const field = { el, x, y, w, h, size: d.size ?? 22, ax, ay, dx, dy };
    this.fields.push(field);
    this.placeFields();
    const rt = this;
    return {
      get value() { return el.value; }, set value(v: string) { el.value = v; },
      get visible() { return el.style.display !== 'none'; }, set visible(v: boolean) { el.style.display = v ? '' : 'none'; },
      get focused() { return document.activeElement === el; },
      focus() { el.focus(); }, blur() { el.blur(); },
      remove() { el.remove(); rt.fields = rt.fields.filter((f) => f !== field); },
    };
  }

  /** Keep every text field over its place in the picture, whatever the size of the window. */
  private placeFields() {
    if (this.fields.length === 0 || !game.canvas) return;
    const r = game.canvas.getBoundingClientRect(), all = view.getVisibleSize();
    // The picture is fitted into the window by the smaller of the two ratios, so the fields are too.
    const k = Math.min(r.width / all.width, r.height / all.height);
    for (const f of this.fields) {
      const s = f.el.style;
      // A dialog lies over everything of the game, so also over its fields.
      s.visibility = this.modal ? 'hidden' : '';
      s.left = `${r.left + r.width / 2 + (f.x - f.w / 2) * k}px`;
      s.top = `${r.top + r.height / 2 - (f.y + f.h / 2) * k}px`;
      s.width = `${f.w * k}px`; s.height = `${f.h * k}px`;
      s.fontSize = `${f.size * k}px`; s.borderRadius = `${10 * k}px`; s.padding = `0 ${12 * k}px`;
    }
  }

  /** A line under the picture on an upright phone when the game is made for a wide screen. Part of the page, not of the game's picture. */
  private turnHint: HTMLDivElement | null = null;

  private placeTurnHint() {
    if (typeof window === 'undefined' || !game.canvas) return;
    const { width, height } = this.def.screen;
    const wanted = width > height && window.innerHeight > window.innerWidth * 1.2 && navigator.maxTouchPoints > 0;
    if (!wanted) { if (this.turnHint) { this.turnHint.remove(); this.turnHint = null; } return; }
    if (!this.turnHint) {
      const el = this.turnHint = document.createElement('div');
      el.dataset.mwTurnHint = '';
      el.textContent = TURN_HINT[navigator.language.slice(0, 2)] ?? TURN_HINT.en;
      Object.assign(el.style, {
        position: 'fixed', left: '0', right: '0', textAlign: 'center', padding: '0 16px', pointerEvents: 'none', zIndex: '4',
        color: 'rgba(255,255,255,0.78)', fontFamily: 'inherit', fontSize: '14px', lineHeight: '1.5',
      });
      document.body.appendChild(el);
    }
    const r = game.canvas.getBoundingClientRect();
    const bottom = r.top + r.height / 2 + (height * Math.min(r.width / width, r.height / height)) / 2;
    const top = `${Math.round(Math.min(bottom + 14, window.innerHeight - 40))}px`;
    if (this.turnHint.style.top !== top) this.turnHint.style.top = top;
  }

  private uiNode(anchor: Anchor, dx = 0, dy = 0): Node {
    const n = this.child(this.hud, 'ui');
    const [ax, ay] = ANCHORS[anchor];
    const edge = this.anchored(ax, ay);
    n.setPosition(edge.x + dx, edge.y + dy, 0);
    this.placed.push({ node: n, ax, ay, dx, dy });
    // The item grows away from the screen edge it is anchored to.
    n.getComponent(UITransform)!.setAnchorPoint((ax + 1) / 2, (ay + 1) / 2);
    return n;
  }

  private uiItem(n: Node): UIItem {
    return { get visible() { return n.active; }, set visible(v) { n.active = v; }, remove() { n.destroy(); } };
  }

  private uiText(d: { anchor: Anchor; dx?: number; dy?: number } & TextDef): UIText {
    const n = this.uiNode(d.anchor, d.dx, d.dy);
    const label = n.addComponent(Label);
    applyText(label, d);
    return Object.assign(this.uiItem(n), { set(text: string) { label.string = text; } });
  }

  private uiButton(d: { anchor: Anchor; dx?: number; dy?: number; label: string; onTap: () => void }): UIItem {
    const n = this.uiNode(d.anchor, d.dx, d.dy);
    this.buttonLook(n, d.label, 200, 64);
    this.hudTaps.push({ node: n, fn: d.onTap });
    return this.uiItem(n);
  }

  /**
   * Set by the skin module for the current scene: the built-in dialog and buttons then take the game's own look
   * instead of the plain one. Each function dresses a node of the given size whose anchor is its middle.
   */
  look: { panel(n: Node, w: number, h: number): void; button(n: Node, text: string, w: number, h: number, primary: boolean): void; font?: string } | null = null;

  private buttonLook(n: Node, text: string, w: number, h: number, primary = false) {
    const tr = n.getComponent(UITransform)!;
    tr.setContentSize(w, h);
    if (this.look) {
      // The skin draws round the middle; a button anchored to a screen edge gets a holder there.
      const holder = this.child(n, 'skin');
      holder.setPosition(w * (0.5 - tr.anchorX), h * (0.5 - tr.anchorY), 0);
      this.look.button(holder, text, w, h, primary);
      return;
    }
    const g = n.addComponent(Graphics);
    g.fillColor = parseColor('#4f5bd5');
    g.roundRect(-w * tr.anchorX, -h * tr.anchorY, w, h, 12);
    g.fill();
    const t = this.child(n, 'label');
    t.setPosition(w * (0.5 - tr.anchorX), h * (0.5 - tr.anchorY), 0);
    applyText(t.addComponent(Label), { text, size: 26 });
  }

  private uiBar(d: { anchor: Anchor; dx?: number; dy?: number; width: number; height: number; color: string; value: number }): UIBar {
    const n = this.uiNode(d.anchor, d.dx, d.dy);
    const tr = n.getComponent(UITransform)!;
    tr.setContentSize(d.width, d.height);
    const g = n.addComponent(Graphics);
    const draw = (v: number) => {
      const x = -d.width * tr.anchorX, y = -d.height * tr.anchorY, r = Math.min(d.height / 2, 6);
      g.clear();
      g.fillColor = parseColor('#00000066');
      g.roundRect(x, y, d.width, d.height, r); g.fill();
      const w = d.width * Math.max(0, Math.min(1, v));
      if (w > 0) { g.fillColor = parseColor(d.color); g.roundRect(x, y, w, d.height, Math.min(r, w / 2)); g.fill(); }
    };
    draw(d.value);
    return Object.assign(this.uiItem(n), { set: draw });
  }

  private hudTaps: { node: Node; fn: () => void }[] = [];

  private dialog(d: { title: string; text?: string; buttons: string[]; back?: number }): Promise<number> {
    return new Promise((done) => {
      const { width, height } = this.def.screen;
      const wasPaused = this.paused;
      this.paused = true;
      const shade = this.child(this.hud, 'dialog');
      const g = shade.addComponent(Graphics);
      // The shade covers all that is seen, also when that changes while the dialog is open.
      const dim = () => { if (!isValid(shade, true)) return; g.clear(); g.fillColor = parseColor('#000000b0'); g.rect(-this.full.width / 2, -this.full.height / 2, this.full.width, this.full.height); g.fill(); };
      dim();
      this.onMeasure.push(dim);
      const w = Math.min(width - 48, 440), h = 150 + (d.text ? 44 : 0) + d.buttons.length * 76;
      const font = this.look?.font;
      if (this.look) this.look.panel(this.child(shade, 'panel'), w, h);
      else { g.fillColor = parseColor('#1d2030'); g.roundRect(-w / 2, -h / 2, w, h, 18); g.fill(); }
      let y = h / 2 - 60;
      const title = this.child(shade, 'title'); title.setPosition(0, y, 0);
      applyText(title.addComponent(Label), { text: d.title, size: 36, font, ...this.dialogText?.title });
      if (d.text) { y -= 52; const t = this.child(shade, 'text'); t.setPosition(0, y, 0); applyText(t.addComponent(Label), { text: d.text, size: 24, color: '#b8bdd0', font, ...this.dialogText?.text }); }
      y -= 30;
      const taps: { node: Node; fn: () => void }[] = [];
      d.buttons.forEach((text, i) => {
        y -= 76;
        const b = this.child(shade, 'button'); b.setPosition(0, y + 12, 0);
        this.buttonLook(b, text, w - 64, 60, i === 0);
        taps.push({ node: b, fn: () => { this.modal = null; this.modalKeys = null; shade.destroy(); this.paused = wasPaused; done(i); } });
      });
      // Keyboard and gamepad: a frame round the chosen button. It is there from the start unless the player uses a touch screen.
      const mark = this.child(shade, 'mark');
      const mg = mark.addComponent(Graphics);
      mg.lineWidth = 4; mg.strokeColor = parseColor('#ffd54a');
      mg.roundRect(-(w - 64) / 2 - 7, -37, w - 64 + 14, 74, 16); mg.stroke();
      const keys = {
        at: 0, shown: this.device !== 'touch', since: performance.now(), count: taps.length,
        back: d.back ?? (taps.length === 1 ? 0 : -1),
        show: () => { mark.active = keys.shown; const q = taps[keys.at].node.position; mark.setPosition(q.x, q.y, 0); },
        pick: (i: number) => taps[i].fn(),
      };
      keys.show();
      this.modal = taps;
      this.modalKeys = keys;
      this.modalQueue.length = 0;
    });
  }

  /** The open dialog as the keyboard and the gamepad see it. */
  private modalKeys: { at: number; shown: boolean; since: number; count: number; back: number; show(): void; pick(i: number): void } | null = null;
  /** Keys pressed while a dialog is open, in the order they came. */
  private modalQueue: ('up' | 'down' | 'ok' | 'back')[] = [];
  /** Frames in which key presses are kept from the game, so that the press that closed a dialog does nothing else. */
  private quiet = 0;

  /**
   * Runs at the end of a frame: the dialog's keys. Arrows, W and S or the d-pad choose, Enter, Space or the pad's A
   * confirm, Escape, the pad's B or Start pick the dialog's `back` button if it has one.
   */
  private dialogKeys() {
    const k = this.modalKeys;
    const pad = k ? this.bindings.padAnyPressed() : -1;
    if (pad === 12) this.modalQueue.push('up'); else if (pad === 13) this.modalQueue.push('down');
    else if (pad === 0) this.modalQueue.push('ok'); else if (pad === 1 || pad === 9) this.modalQueue.push('back');
    for (const what of this.modalQueue.splice(0)) {
      if (!k || this.modalKeys !== k) break;
      // A press that was meant for the game, made as the dialog opened, must not answer it.
      if (performance.now() - k.since < DIALOG_WAIT_MS) continue;
      if (what === 'back') { if (k.back >= 0 && k.back < k.count) { this.quiet = 2; k.pick(k.back); } continue; }
      if (!k.shown) { k.shown = true; k.show(); continue; }
      if (what === 'ok') { this.quiet = 2; k.pick(k.at); continue; }
      k.at = (k.at + (what === 'up' ? k.count - 1 : 1)) % k.count;
      k.show();
    }
  }

  /** Text styles for the dialog's title and message, from the skin. */
  dialogText: { title?: Partial<TextDef>; text?: Partial<TextDef> } | null = null;
  private modal: { node: Node; fn: () => void }[] | null = null;

  private tapHud(list: { node: Node; fn: () => void }[], p: Vec2): boolean {
    for (const t of list) {
      if (!t.node.isValid || !t.node.activeInHierarchy) continue;
      const tr = t.node.getComponent(UITransform)!;
      const wp = t.node.worldPosition, rp = this.root.worldPosition;
      const x = wp.x - rp.x, y = wp.y - rp.y;
      const left = x - tr.width * tr.anchorX, bottom = y - tr.height * tr.anchorY;
      if (p.x >= left && p.x <= left + tr.width && p.y >= bottom && p.y <= bottom + tr.height) { t.fn(); return true; }
    }
    return false;
  }

  // ───── frame ─────

  private enterPending() {
    const next = this.pending!;
    this.pending = null;
    if (this.scene?.leave) this.scene.leave(this.ctx);
    this.loops.stopAll();
    for (const m of this.modules) m.end?.();
    for (const a of this.actors) a.kill();
    this.actors = []; this.tweens = []; this.timers = []; this.hits = []; this.modules = []; this.hudTaps = []; this.placed = []; this.onMeasure = []; this.look = null; this.dialogText = null; this.setCapture(false); this.controls.dress(null);
    this.hud.destroyAllChildren();
    for (const f of this.fields) f.el.remove();
    this.fields = [];
    this.clock = 0; this.timeScale = 1;
    this.cam.x = 0; this.cam.y = 0; this.cam.zoom = 1; this.cam.target = null; this.cam.shakeLeft = 0;
    const scene = this.def.scenes[next.name];
    if (!scene) throw new Error(`Scene "${next.name}" does not exist`);
    this.scene = scene;
    this.sceneName = next.name;
    this.leaveAsked = false;
    this.controls.show(scene.controls ?? 'all');
    const r = scene.enter(this.ctx, next.data);
    if (r instanceof Promise) r.catch((e) => console.error('[mw] scene enter failed', e));
  }

  sceneName = '';

  private frames = new FrameClock();
  update(measured: number): void {
    if (this.pending) this.enterPending();
    const rawDt = this.frames.step(measured);

    this.bindings.poll();
    if (this.bindings.padActive()) this.device = 'pad';
    if (this.quiet > 0) { this.quiet--; this.keysPressed.clear(); }
    // Music plays on during a pause, at a third of its volume; an advertisement stops it by itself.
    const share = this.paused ? PAUSE_MUSIC : 1;
    if (this.musicShare !== share) {
      const step = rawDt * 2.5;
      this.musicShare = Math.abs(share - this.musicShare) <= step ? share : this.musicShare + Math.sign(share - this.musicShare) * step;
      this.tuneMusic();
    }
    this.fadeMusic(rawDt);
    // What turned the view since the last frame: mouse and fingers as they came, the stick by time.
    const stick = this.bindings.padLook();
    this.lookNow = this.paused ? { x: 0, y: 0 } : { x: this.lookSum.x + stick.x * STICK_DEGREES.x * rawDt, y: this.lookSum.y + stick.y * STICK_DEGREES.y * rawDt };
    this.lookSum = { x: 0, y: 0 };
    if (this.bindings.padName !== this.padSeen) { this.padSeen = this.bindings.padName; this.tellSettings(); }
    if (this.padListen) {
      const b = this.bindings.padAnyPressed();
      if (b >= 0) { try { window.parent.postMessage({ mw: 'pad_pressed', data: { button: b } }, '*'); } catch { /* not embedded */ } }
    }

    // Fingers: a lifted one is shown to the game once more, then forgotten.
    this.fingers = [];
    for (const [id, f] of this.touches) {
      this.fingers.push({ id, x: f.raw.x / this.cam.zoom + this.cam.x, y: f.raw.y / this.cam.zoom + this.cam.y, down: f.down, pressed: f.fresh });
      f.fresh = false;
      if (!f.down) this.touches.delete(id);
    }

    // Pointer: taps go to dialogs first, then HUD buttons, then actors, then the game.
    const p = this.pointer;
    p.pressed = false;
    if (p.raw) { p.x = p.raw.x / this.cam.zoom + this.cam.x; p.y = p.raw.y / this.cam.zoom + this.cam.y; }
    if (p.justDown && p.raw) {
      p.justDown = false;
      if (this.modal) this.tapHud(this.modal, p.raw);
      else if (!this.tapHud(this.hudTaps, p.raw)) {
        let taken = false;
        for (let i = this.actors.length - 1; i >= 0 && !taken; i--) {
          const a = this.actors[i];
          if (a.alive && a.visible && a.contains(p.x, p.y)) taken = a.fireTap();
        }
        p.pressed = true;
      }
    }

    this.loops.hold(this.paused);
    const dt = this.paused ? 0 : Math.min(rawDt, MAX_DT) * this.timeScale;
    if (dt > 0) {
      this.clock += dt;
      for (const t of this.timers) {
        if (t.dead || t.at > this.clock) continue;
        t.fn();
        if (t.every > 0) t.at += t.every; else t.dead = true;
      }
      this.timers = this.timers.filter((t) => !t.dead);

      this.scene?.update?.(this.ctx, dt);
      for (const a of this.actors) if (a.alive && a.updateFn) a.updateFn(a, dt);
      for (const a of this.actors) if (a.alive) a.animate(dt);
      for (const m of this.modules) m.update?.(dt);
      for (const a of this.actors) if (a.alive && !a.external && (a.vx || a.vy)) { a.x += a.vx * dt; a.y += a.vy * dt; }

      for (const tw of this.tweens) {
        tw.t = Math.min(1, tw.t + dt / tw.dur);
        if (tw.actor.alive) {
          const e = tw.ease(tw.t);
          for (const k of Object.keys(tw.to) as TweenProp[]) tw.actor[k] = tw.from[k]! + (tw.to[k]! - tw.from[k]!) * e;
        }
        if (tw.t >= 1) tw.done();
      }
      this.tweens = this.tweens.filter((tw) => tw.t < 1);

      this.checkHits();
    }
    if (!this.modal) for (const m of this.modules) m.frame?.(rawDt);
    if (this.actors.some((a) => !a.alive)) this.actors = this.actors.filter((a) => a.alive);

    if (this.orderDirty) {
      this.orderDirty = false;
      const sorted = [...this.actors].sort((a, b) => a.layer - b.layer || a.id - b.id);
      sorted.forEach((a, i) => a.node.setSiblingIndex(i));
    }

    // Camera: the world node moves opposite to the camera.
    const c = this.cam;
    if (c.target?.alive) {
      const k = c.lerp >= 1 ? 1 : 1 - Math.pow(1 - c.lerp, rawDt * 60);
      c.x += (c.target.x - c.x) * k; c.y += (c.target.y - c.y) * k;
    }
    if (c.bounds) {
      // All that is seen stays inside the bounds; a world narrower than that is held in the middle.
      const hw = this.full.width / 2 / c.zoom, hh = this.full.height / 2 / c.zoom, b = c.bounds;
      c.x = b.width < hw * 2 ? b.x + b.width / 2 : Math.max(b.x + hw, Math.min(b.x + b.width - hw, c.x));
      c.y = b.height < hh * 2 ? b.y + b.height / 2 : Math.max(b.y + hh, Math.min(b.y + b.height - hh, c.y));
    }
    let sx = 0, sy = 0;
    if (c.shakeLeft > 0) { c.shakeLeft -= rawDt; sx = (Math.random() * 2 - 1) * c.shake; sy = (Math.random() * 2 - 1) * c.shake; }
    this.world.setScale(c.zoom, c.zoom, 1);
    this.world.setPosition((-c.x + sx) * c.zoom, (-c.y + sy) * c.zoom, 0);

    this.keysPressed.clear();
    this.keysReleased.clear();
    // A dialog or a pause gives the mouse back; the player's next click on the game takes it again.
    if (this.captured && (this.paused || this.modal)) this.lockMouse(false);
    // The moment the pause or the dialog is gone, the mouse is asked for again.
    const held = this.paused || !!this.modal;
    if (this.heldBack && !held) this.retake();
    this.heldBack = held;
    this.dialogKeys();
    this.tellLeave();
    this.analytics.frame(rawDt, this.sceneName, this.loaded, this.paused);
    // Two frames after the first scene was entered its picture stands: only then does the loading screen go.
    if (this.loaded === 1 && this.sceneName && this.shownFrames < 2 && ++this.shownFrames === 2) tellLoading(1);
    this.measure();
    this.placeFields();
    this.placeTurnHint();
    this.controls.endFrame();
    this.live.tick();
  }

  private checkHits() {
    this.hits = this.hits.filter((h) => !h.dead);
    for (const rule of this.hits) {
      const as = this.actors.filter((a) => a.alive && a.hit && a.has(rule.a));
      const bs = this.actors.filter((a) => a.alive && a.hit && a.has(rule.b));
      const now = new Set<string>();
      for (const a of as) for (const b of bs) {
        if (a === b || !a.alive || !b.alive || !overlap(a, b)) continue;
        const key = a.id + ':' + b.id;
        now.add(key);
        if (!rule.live.has(key)) rule.fn(a, b);
      }
      rule.live = now;
    }
  }
}

function toKeyCode(code: string): number {
  if (code in MOUSE_KEYS) return MOUSE_KEYS[code];
  const K = KeyCode as unknown as Record<string, number>;
  let name = code;
  if (/^Key[A-Z]$/.test(code)) name = 'KEY_' + code.slice(3);
  else if (/^Digit\d$/.test(code)) name = 'DIGIT_' + code.slice(5);
  else if (/^Arrow/.test(code)) name = 'ARROW_' + code.slice(5).toUpperCase();
  else name = code.replace(/([a-z])([A-Z])/g, '$1_$2').toUpperCase();
  return typeof K[name] === 'number' ? K[name] : -1;
}

/** Drives the runtime once per frame. Added to the canvas by boot.ts. */
export class RuntimeDriver extends Component {
  rt: Runtime | null = null;
  /** Set in place of `rt` when the page was opened to watch somebody play (engine/cocos/live.ts). */
  watcher: { update(): void } | null = null;
  update(dt: number) {
    if (this.watcher) { try { this.watcher.update(); } catch (e) { console.error('[mw] live: frame failed', e); } return; }
    try { this.rt?.update(dt); } catch (e) { console.error('[mw] frame failed', e); this.rt?.analytics.fault(e instanceof Error ? e.message : String(e)); }
  }
}
