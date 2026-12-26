// Watching a player live, without video. The player's side (Sender) reads what stands in the picture
// and sends it as data; a watcher's side (Watcher) is the same game opened with ?watch=<id>: it runs
// no game code and draws what arrives. The relay between them is server/shows.ts.
//
// What is read is the tree of nodes below the game's root, one layer under the middle engine, so every
// module is covered without knowing of this file: places, sizes, pictures, texts, drawn shapes. A picture
// or a font is named by the id it has in the build, which is the same on both sides.
// Particles and random effects are not carried exactly, and need not be.
//
// The player comes first: nothing is read while nobody watches, a reading happens a few times a second
// and never while the last one is still on its way, and when a reading takes long the pace drops.
// Not carried yet: 3D things (models, their cameras and lights), pictures painted while playing after
// their first sending, and the two-colour tone of a text.

import {
  AudioClip, AudioSource, Color, Graphics, ImageAsset, Label, Node, Quat, Rect, ResolutionPolicy, Size, Sprite, SpriteFrame,
  Texture2D, TTFFont, UIOpacity, UITransform, Vec2, Vec3, assetManager, isValid, view,
} from 'cc';

// ───── Drawn shapes: what a Graphics was told is kept beside it, so it can be told again elsewhere ─────

import type { Runtime } from './runtime';

const PATH = ['moveTo', 'lineTo', 'bezierCurveTo', 'quadraticCurveTo', 'arc', 'ellipse', 'circle', 'rect', 'roundRect', 'close'] as const;
const FILL = 10, STROKE = 11;
/** A shape of more steps than this is carried up to here: no game draws so much into one node. */
const MOST_STEPS = 6000;
type Step = (number | boolean)[];
type Drawn = Graphics & { mwSteps?: Step[]; mwRev?: number };
type Methods = Record<string, (this: Drawn, ...a: number[]) => unknown>;

function keep(g: Drawn, step: Step) {
  const steps = g.mwSteps ?? (g.mwSteps = []);
  if (steps.length < MOST_STEPS) steps.push(step);
  g.mwRev = (g.mwRev ?? 0) + 1;
}
{
  const proto = Graphics.prototype as unknown as Methods;
  PATH.forEach((name, i) => {
    const real = proto[name];
    proto[name] = function (...a) { keep(this, [i, ...a]); return real.apply(this, a); };
  });
  const fill = proto.fill, stroke = proto.stroke, clear = proto.clear;
  proto.fill = function () { keep(this, [FILL, val(this.fillColor)]); return fill.call(this); };
  proto.stroke = function () { keep(this, [STROKE, val(this.strokeColor), this.lineWidth, this.lineJoin, this.lineCap, this.miterLimit]); return stroke.call(this); };
  proto.clear = function () { this.mwSteps = []; this.mwRev = (this.mwRev ?? 0) + 1; return clear.call(this); };
}

// ───── What travels ─────

/** One node's news. Only what changed is there; `n` marks a node the watcher has not met. */
interface News {
  i: number; n?: 1; p?: number;
  t?: number[]; r?: number[]; s?: number[]; a?: 0 | 1; l?: number;
  u?: number[] | 0; o?: number;
  sp?: unknown[] | 0; lb?: unknown[] | 0; g?: Step[] | 0;
  c?: number[];
}
interface Frame {
  /** 1: the whole picture; a watcher forgets what it had. */
  k?: 1;
  /** The 3D stage (stage3d.ts), or null when there is none. Left out by games without one. */
  s3?: unknown;
  /** Milliseconds until the next frame is likely: the time a watcher takes to glide there. */
  g: number;
  /** The size the picture is designed in. */
  sz?: number[];
  n: News[];
  /** Nodes that are gone. */
  x: number[];
  /** Pictures made while playing, by id, as image addresses. */
  tx?: Record<string, string>;
  /** Sounds since the last frame: [id of the sound in the build, volume]. */
  ev?: [string, number][];
  /** The music that plays: its id in the build and volume, or null. */
  mu?: [string, number] | null;
  end?: 1;
}

const r2 = (v: number) => Math.round(v * 100) / 100;
const r4 = (v: number) => Math.round(v * 10000) / 10000;
/** A colour as the one number it travels as. */
const val = (c: Readonly<Color>): number => ((c.a << 24) | (c.b << 16) | (c.g << 8) | c.r) >>> 0;
const uuidOf = (a: unknown): string => (a as { uuid?: string } | null)?.uuid ?? '';

// ───── The player's side ─────

class Seen {
  round = 0;
  px = NaN; py = 0; pz = 0; qx = NaN; qy = 0; qz = 0; qw = 0; sx = NaN; sy = 0; sz = 0;
  on = -1; layer = -1; kids = '';
  ui = ''; op = -1; sprite = ''; label = ''; rev = -1;
  constructor(readonly id: number) {}
}

/** Paces: the usual time between two readings, and the slowest it may become, in milliseconds. */
const GAP = 66, SLOWEST = 400;

/**
 * A part of the picture that is not made of 2D nodes joins in here: the 3D stage, in builds that have it.
 * `read` gives the changes since the last reading (`fresh`: everything counts as new; `all`: everything, nothing remembered).
 */
export const liveParts: {
  read?: (all: boolean, fresh: boolean) => unknown;
  take?: (rt: Runtime, told: unknown, gap: number) => void;
  step?: (dt: number) => void;
} = {};
/** A reading that takes longer than this (milliseconds) slows the pace. */
const BUDGET = 1.5;
/** A picture made while playing is carried up to this edge length. */
const MOST_EDGE = 2048;

export class Sender {
  private key = '';
  private base = '';
  private seen = new Map<Node, Seen>();
  private nextId = 1;
  private round = 0;
  private busy = false;
  private last = 0;
  private gap = GAP;
  private watching = 0;
  private wantKey = false;
  private whole = true;
  private frames = new WeakMap<SpriteFrame, string>();
  private made = new WeakMap<Texture2D, string>();
  private pictures: Record<string, string> = {};
  /** Pictures whose data arrived since the last reading: packing one takes a while and is not waited for. */
  private late: Record<string, string> = {};
  private nextPicture = 1;
  private sounds: [string, number][] = [];
  private music: [string, number] | null = null;
  private musicTold = false;
  /** The slowest reading so far and the last one, in milliseconds: for measuring. */
  cost = { last: 0, worst: 0, readings: 0, bytes: 0 };

  constructor(private root: Node, private skip: () => Node[], private tell: (watching: number, id: string) => void) {
    // On a developer's own machine the page can read what a reading costs.
    try { if (/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) (window as unknown as { mwLive?: Sender }).mwLive = this; } catch { /* no page */ }
  }

  get on(): boolean { return !!this.key; }

  /** The player switched showing on (with the key the site gave) or off (null). */
  set(key: string | null, base = location.origin + '/live') {
    if (this.key && this.key !== key) void fetch(`${this.base}/stop?key=${encodeURIComponent(this.key)}`, { method: 'POST' }).catch(() => {});
    this.key = key ?? '';
    this.base = base;
    this.watching = 0; this.wantKey = false; this.whole = true; this.last = 0; this.gap = GAP;
    this.seen.clear();
    if (!key) this.tell(0, '');
  }

  /** A sound was played. */
  sound(clip: AudioClip, volume: number) {
    if (!this.key || this.watching === 0 || this.sounds.length > 20) return;
    const id = uuidOf(clip);
    if (id) this.sounds.push([id, r2(volume)]);
  }

  /** The music changed (null: silence). */
  song(clip: AudioClip | null, volume: number) {
    const id = clip ? uuidOf(clip) : '';
    this.music = id ? [id, r2(volume)] : null;
    this.musicTold = false;
  }

  /** Once a frame, after the game has moved everything. */
  tick() {
    if (!this.key || this.busy) return;
    const now = performance.now();
    // Nobody watches: nothing is read, and a short post now and then asks whether somebody came.
    const idle = this.watching === 0 && !this.wantKey;
    if (now - this.last < (idle ? 2000 : this.gap)) return;
    this.last = now;
    if (idle) { this.post(''); return; }
    // The first watcher, or a post that was lost: everybody gets the whole picture.
    if (this.whole) { this.seen.clear(); this.musicTold = false; }
    const frame = this.read(false);
    if (this.whole) { frame.k = 1; frame.tx = this.pictures; }
    let body = JSON.stringify(frame);
    if (this.whole) body += '\n' + body;
    else if (this.wantKey) {
      const all = this.read(true);
      all.k = 1; all.tx = this.pictures; all.mu = this.music;
      body += '\n' + JSON.stringify(all);
    }
    const cost = performance.now() - now;
    this.cost.last = cost; this.cost.worst = Math.max(this.cost.worst, cost); this.cost.readings++; this.cost.bytes += body.length;
    // Slower when a reading weighs on the frame, back to the usual pace when it does not.
    this.gap = cost > BUDGET ? Math.min(SLOWEST, this.gap * 1.5) : Math.max(GAP, this.gap * 0.9);
    this.whole = false; this.wantKey = false;
    this.post(body);
  }

  private post(body: string) {
    this.busy = true;
    fetch(`${this.base}/push?key=${encodeURIComponent(this.key)}`, { method: 'POST', body })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((a: { watching: number; key: boolean; id: string }) => {
        if (this.watching === 0 && a.watching > 0) this.whole = true;
        if (a.watching !== this.watching) this.tell(a.watching, a.id);
        this.watching = a.watching;
        if (a.key) this.wantKey = true;
        this.busy = false;
      })
      // What was in a lost post cannot be sent again as changes: the next one carries everything.
      .catch(() => { this.whole = true; setTimeout(() => { this.busy = false; }, 1000); });
  }

  /** The changes since the last reading, or with `all` everything as it stands (the reading before must be fresh). */
  private read(all: boolean): Frame {
    const frame: Frame = { g: Math.round(this.gap), n: [], x: [] };
    if (!all) this.round++;
    const skip = this.skip();
    const size = view.getDesignResolutionSize();
    frame.sz = [size.width, size.height];
    this.kidsOf(this.root, 0, frame, all, skip);
    const stage = liveParts.read?.(all, !all && this.whole);
    if (stage !== undefined) frame.s3 = stage;
    if (!all) {
      for (const [node, s] of this.seen) if (s.round !== this.round) { frame.x.push(s.id); this.seen.delete(node); }
      if (this.sounds.length) { frame.ev = this.sounds; this.sounds = []; }
      if (!this.musicTold) { frame.mu = this.music; this.musicTold = true; }
      if (Object.keys(this.late).length) { frame.tx = this.late; this.late = {}; }
    }
    return frame;
  }

  private kidsOf(node: Node, id: number, frame: Frame, all: boolean, skip: Node[]): string {
    let kids = '';
    for (const kid of node.children) {
      if (skip.indexOf(kid) >= 0) continue;
      kids += this.node(kid, id, frame, all, skip) + ',';
    }
    return kids;
  }

  private node(node: Node, parent: number, frame: Frame, all: boolean, skip: Node[]): number {
    let s = this.seen.get(node);
    let d: News | null = null;
    if (!s) { s = new Seen(this.nextId++); this.seen.set(node, s); d = { i: s.id, n: 1, p: parent }; }
    else if (all) d = { i: s.id, n: 1, p: parent };
    s.round = this.round;
    const news = () => d ?? (d = { i: s!.id });

    const p = node.position, q = node.rotation, sc = node.scale;
    if (all || p.x !== s.px || p.y !== s.py || p.z !== s.pz) { s.px = p.x; s.py = p.y; s.pz = p.z; news().t = [r2(p.x), r2(p.y), r2(p.z)]; }
    if (all || q.x !== s.qx || q.y !== s.qy || q.z !== s.qz || q.w !== s.qw) { s.qx = q.x; s.qy = q.y; s.qz = q.z; s.qw = q.w; news().r = [r4(q.x), r4(q.y), r4(q.z), r4(q.w)]; }
    if (all || sc.x !== s.sx || sc.y !== s.sy || sc.z !== s.sz) { s.sx = sc.x; s.sy = sc.y; s.sz = sc.z; news().s = [r4(sc.x), r4(sc.y), r4(sc.z)]; }
    const on = node.active ? 1 : 0;
    if (all || on !== s.on) { s.on = on; news().a = on; }
    if (all || node.layer !== s.layer) { s.layer = node.layer; news().l = node.layer; }

    let ui = '', op = -1, sprite = '', label = '', rev = -1;
    let uiOut: number[] | null = null, spriteOut: unknown[] | null = null, labelOut: unknown[] | null = null, drawn: Drawn | null = null;
    for (const c of node.components) {
      if (c instanceof UITransform) {
        uiOut = [r2(c.width), r2(c.height), r4(c.anchorX), r4(c.anchorY)];
        ui = uiOut.join();
      } else if (c instanceof UIOpacity) op = c.opacity;
      else if (c instanceof Sprite) {
        spriteOut = [c.enabled ? this.frame(c.spriteFrame) : '', val(c.color), c.sizeMode, c.type, c.trim ? 1 : 0, c.fillType, r4(c.fillStart), r4(c.fillRange)];
        sprite = spriteOut.join();
      } else if (c instanceof Label) {
        labelOut = [
          c.enabled ? c.string : '', c.fontSize, c.lineHeight, c.horizontalAlign, c.verticalAlign, c.overflow, c.enableWrapText ? 1 : 0,
          c.isBold ? 1 : 0, c.isItalic ? 1 : 0, c.isUnderline ? 1 : 0, c.spacingX, val(c.color),
          c.enableOutline ? 1 : 0, val(c.outlineColor), c.outlineWidth, c.enableShadow ? 1 : 0, val(c.shadowColor), c.shadowOffset.x, c.shadowOffset.y, c.shadowBlur,
          c.useSystemFont ? 1 : 0, c.fontFamily, uuidOf(c.font),
        ];
        label = labelOut.join('\u0001');
      } else if (c instanceof Graphics) { drawn = c as Drawn; rev = c.enabled ? (drawn.mwRev ?? 0) : -2; }
    }
    if (all || ui !== s.ui) { s.ui = ui; news().u = uiOut ?? 0; }
    if ((all && op >= 0) || op !== s.op) { s.op = op; news().o = op < 0 ? 255 : op; }
    if ((all && spriteOut) || sprite !== s.sprite) { s.sprite = sprite; news().sp = spriteOut ?? 0; }
    if ((all && labelOut) || label !== s.label) { s.label = label; news().lb = labelOut ?? 0; }
    if ((all && drawn) || rev !== s.rev) { s.rev = rev; news().g = drawn && rev !== -2 ? (drawn.mwSteps ?? []) : 0; }

    // What stands below a node that is switched off is not looked at: it counts as gone until the node shows again.
    const at = frame.n.length;
    if (d) frame.n.push(d);
    const kids = on ? this.kidsOf(node, s.id, frame, all, skip) : '';
    if (all || kids !== s.kids) {
      s.kids = kids;
      const order = kids ? kids.slice(0, -1).split(',').map(Number) : [];
      if (d) d.c = order; else frame.n.splice(at, 0, { i: s.id, c: order });
    }
    return s.id;
  }

  /** How a watcher finds the same picture: by its id in the build, or as a piece of a texture, or as one made while playing. */
  private frame(f: SpriteFrame | null): string {
    if (!f) return '';
    let key = this.frames.get(f);
    if (key !== undefined) return key;
    const own = uuidOf(f);
    // A picture cut in nine for stretching says where the cuts are; a copy of a file's picture may carry cuts of its own.
    const nine = f.insetLeft || f.insetTop || f.insetRight || f.insetBottom ? `,${f.insetLeft},${f.insetTop},${f.insetRight},${f.insetBottom}` : '';
    if (own && !nine) key = 'u|' + own;
    else {
      // Small pictures are gathered on one large sheet while the game runs; the picture's own texture and place are what both sides share.
      const packed = (f as unknown as { original?: { _texture: Texture2D; _x: number; _y: number } | null }).original;
      const tex = (packed?._texture ?? f.texture) as Texture2D, r = f.rect, o = f.originalSize, off = f.offset;
      const cut = `|${packed ? packed._x : r.x},${packed ? packed._y : r.y},${r.width},${r.height},${f.rotated ? 1 : 0},${o.width},${o.height},${off.x},${off.y}${nine}`;
      const id = uuidOf(tex);
      if (id) key = 't|' + id + cut;
      else {
        let made = this.made.get(tex);
        if (made === undefined) {
          made = '';
          const id = String(this.nextPicture);
          // The watchers get the picture when it is packed; until then they show the place empty.
          if (encode(tex, (data) => { this.pictures[id] = data; this.late[id] = data; })) { made = id; this.nextPicture++; }
          this.made.set(tex, made);
        }
        key = made ? 'd|' + made + cut : '';
      }
    }
    this.frames.set(f, key);
    return key;
  }
}

/** A picture that exists only in this page, as an image address. Empty when it cannot be read or is too large. */
function encode(tex: Texture2D, done: (data: string) => void): boolean {
  // Packed by the browser beside the game, so that the player's own picture does not stall.
  const pack = (canvas: HTMLCanvasElement): boolean => {
    canvas.toBlob((blob) => {
      if (!blob) return;
      const reader = new FileReader();
      reader.onload = () => { if (typeof reader.result === 'string') done(reader.result); };
      reader.readAsDataURL(blob);
    }, 'image/webp', 0.85);
    return true;
  };
  try {
    const image = tex.image as ImageAsset | null;
    const data = image?.data as unknown;
    const w = tex.width, h = tex.height;
    if (!data || w < 1 || h < 1 || w > MOST_EDGE || h > MOST_EDGE || typeof document === 'undefined') return false;
    if (data instanceof HTMLCanvasElement) return pack(data);
    const canvas = document.createElement('canvas');
    canvas.width = w; canvas.height = h;
    const g = canvas.getContext('2d');
    if (!g) return false;
    if (data instanceof HTMLImageElement || (typeof ImageBitmap !== 'undefined' && data instanceof ImageBitmap)) g.drawImage(data, 0, 0);
    else if (ArrayBuffer.isView(data) && data.byteLength === w * h * 4) g.putImageData(new ImageData(new Uint8ClampedArray(data.buffer as ArrayBuffer, data.byteOffset, data.byteLength), w, h), 0, 0);
    else return false;
    return pack(canvas);
  } catch { return false; }
}

// ───── A watcher's side ─────

interface Glide { node: Node; from: number[]; to: number[]; kind: 't' | 'r' | 's' }
type Placed = Node & { mwSprite?: string; mwFont?: string; mwFill?: number[] };

/** Runs in place of the game when the page was opened to watch (see boot.ts). */
export class Watcher {
  private holder: Node;
  private nodes = new Map<number, Placed>();
  private glides = new Map<string, Glide>();
  private glideFrom = 0;
  private glideFor = GAP;
  private loaded = new Map<string, SpriteFrame | Texture2D | TTFFont | AudioClip | null>();
  private waiting = new Map<string, ((a: unknown) => void)[]>();
  private made = new Map<string, Texture2D>();
  private cut = new Map<string, SpriteFrame>();
  private sound: AudioSource;
  private song: AudioSource;
  private songId = '';
  private shown = false;
  private bars: Graphics;
  private source: EventSource | null = null;
  private tries = 0;

  private stepped = 0;

  constructor(root: Node, private id: string, private rt: Runtime | null = null, private base = location.origin + '/live') {
    this.holder = new Node('live');
    this.holder.layer = root.layer;
    root.addChild(this.holder);
    this.holder.addComponent(UITransform);
    const bars = new Node('bars');
    bars.layer = root.layer;
    root.addChild(bars);
    this.bars = bars.addComponent(Graphics);
    this.sound = root.addComponent(AudioSource);
    this.song = root.addComponent(AudioSource);
    this.song.loop = true;
    this.say('waiting');
    this.listen();
  }

  private say(state: 'waiting' | 'on' | 'end') {
    try { if (window.parent !== window) window.parent.postMessage({ mw: 'live_watch', state }, '*'); } catch { /* not embedded */ }
    if (state !== 'waiting') { try { (globalThis as { __mwLoading?: (part: number) => void }).__mwLoading?.(1); } catch { /* no loading screen */ } }
  }

  private listen() {
    const s = new EventSource(`${this.base}/watch?id=${encodeURIComponent(this.id)}`);
    this.source = s;
    s.onmessage = (e) => {
      this.tries = 0;
      try { this.take(JSON.parse(String(e.data)) as Frame); } catch (err) { console.error('[mw] live: a frame could not be shown', err); }
    };
    // The browser tries again by itself while the line is only broken; when the relay says there is no show it stops for good.
    s.onerror = () => {
      if (s.readyState !== EventSource.CLOSED) return;
      // Nobody shows under this id (yet): ask a few more times, then give up.
      if (++this.tries <= 5 && !this.shown) setTimeout(() => this.listen(), 2000);
      else this.over();
    };
  }

  private over() {
    this.source?.close();
    this.source = null;
    this.song.stop();
    this.say('end');
  }

  private take(f: Frame) {
    if (f.end) { this.over(); return; }
    if (f.k) {
      this.holder.destroyAllChildren();
      this.nodes.clear(); this.glides.clear();
    } else if (!this.shown) return;
    if (f.sz) {
      const now = view.getDesignResolutionSize();
      if (now.width !== f.sz[0] || now.height !== f.sz[1]) view.setDesignResolutionSize(f.sz[0], f.sz[1], ResolutionPolicy.SHOW_ALL);
      if (f.k) this.frameBars(f.sz[0], f.sz[1]);
    }
    for (const [id, data] of Object.entries(f.tx ?? {})) this.picture(id, data);
    // What is still gliding arrives at once; then the new glides start.
    this.settle();
    this.glideFrom = performance.now();
    this.glideFor = Math.max(30, f.g * 1.15);
    for (const d of f.n) this.apply(d, !!f.k);
    if (f.s3 !== undefined && this.rt) liveParts.take?.(this.rt, f.s3, this.glideFor);
    for (const id of f.x) { const n = this.nodes.get(id); this.nodes.delete(id); if (n && isValid(n, true)) n.destroy(); }
    for (const [id, volume] of f.ev ?? []) this.asset<AudioClip>(id, (clip) => { if (clip) this.sound.playOneShot(clip, volume); });
    if (f.mu !== undefined) this.music(f.mu);
    if (f.k && !this.shown) { this.shown = true; this.say('on'); }
  }

  /** Black around the designed picture, as the player has it: what a game lets stick out past its edges stays unseen. */
  private frameBars(w: number, h: number) {
    const g = this.bars, far = 6000;
    g.clear();
    g.fillColor = new Color(0, 0, 0, 255);
    g.rect(-far, -far, far - w / 2, far * 2); g.rect(w / 2, -far, far - w / 2, far * 2);
    g.rect(-far, h / 2, far * 2, far - h / 2); g.rect(-far, -far, far * 2, far - h / 2);
    g.fill();
  }

  private music(mu: [string, number] | null) {
    const id = mu?.[0] ?? '';
    if (mu) this.song.volume = mu[1];
    if (id === this.songId) return;
    this.songId = id;
    this.song.stop();
    if (id) this.asset<AudioClip>(id, (clip) => { if (clip && this.songId === id) { this.song.clip = clip; this.song.play(); } });
  }

  private apply(d: News, whole: boolean) {
    let node = this.nodes.get(d.i);
    const met = !!node && isValid(node, true);
    if (!met) {
      if (!d.n) return;
      node = new Node('n' + d.i) as Placed;
      const parent = (d.p && this.nodes.get(d.p)) || this.holder;
      node.layer = parent.layer;
      parent.addChild(node);
      this.nodes.set(d.i, node);
    }
    const n = node!;
    if (d.l !== undefined) n.layer = d.l;
    if (d.t) this.move(n, d.i, 't', d.t, !met || whole);
    if (d.r) this.move(n, d.i, 'r', d.r, !met || whole);
    if (d.s) this.move(n, d.i, 's', d.s, !met || whole);
    if (d.u !== undefined) {
      if (d.u) { const ui = n.getComponent(UITransform) ?? n.addComponent(UITransform); ui.setAnchorPoint(d.u[2], d.u[3]); ui.setContentSize(d.u[0], d.u[1]); }
    }
    if (d.o !== undefined) (n.getComponent(UIOpacity) ?? n.addComponent(UIOpacity)).opacity = d.o;
    if (d.sp !== undefined) this.sprite(n, d.sp);
    if (d.lb !== undefined) this.label(n, d.lb);
    if (d.g !== undefined) this.draw(n, d.g);
    if (d.a !== undefined) n.active = d.a === 1;
    if (d.c) d.c.forEach((id, i) => { const kid = this.nodes.get(id); if (kid && kid.parent === n) kid.setSiblingIndex(i); });
  }

  private move(node: Node, id: number, kind: Glide['kind'], to: number[], atOnce: boolean) {
    const key = kind + id;
    if (atOnce) { this.glides.delete(key); place(node, kind, to); return; }
    const p = kind === 't' ? node.position : kind === 's' ? node.scale : node.rotation;
    const from = kind === 'r' ? [p.x, p.y, p.z, (p as Quat).w] : [p.x, p.y, p.z];
    this.glides.set(key, { node, from, to, kind });
  }

  private settle() {
    for (const g of this.glides.values()) if (isValid(g.node, true)) place(g.node, g.kind, g.to);
    this.glides.clear();
  }

  /** Every frame: everything that moves glides a little further toward where the last news put it. */
  update() {
    const now = performance.now(), dt = this.stepped ? Math.min(0.1, (now - this.stepped) / 1000) : 0;
    this.stepped = now;
    liveParts.step?.(dt);
    if (this.glides.size === 0) return;
    const part = Math.min(1, (performance.now() - this.glideFrom) / this.glideFor);
    for (const g of this.glides.values()) {
      if (!isValid(g.node, true)) continue;
      if (g.kind === 'r') {
        Quat.slerp(QUAT, QUAT_A.set(g.from[0], g.from[1], g.from[2], g.from[3]), QUAT_B.set(g.to[0], g.to[1], g.to[2], g.to[3]), part);
        g.node.setRotation(QUAT);
      } else {
        const f = g.from, t = g.to;
        VEC.set(f[0] + (t[0] - f[0]) * part, f[1] + (t[1] - f[1]) * part, f[2] + (t[2] - f[2]) * part);
        if (g.kind === 't') g.node.setPosition(VEC); else g.node.setScale(VEC);
      }
    }
    if (part >= 1) this.glides.clear();
  }

  private sprite(node: Placed, sp: unknown[] | 0) {
    let s = node.getComponent(Sprite);
    if (!sp) { if (s) s.enabled = false; node.mwSprite = ''; return; }
    if (!s) s = node.addComponent(Sprite);
    const [key, color, sizeMode, type, trim, fillType, fillStart, fillRange] = sp as [string, number, number, number, number, number, number, number];
    s.enabled = !!key;
    s.sizeMode = sizeMode; s.trim = !!trim;
    // How the picture is laid out can only be set once the picture is there: the base engine reads its size for that.
    node.mwFill = [type, fillType, fillStart, fillRange];
    const fill = () => {
      const v = node.mwFill;
      if (!v || !s!.spriteFrame) return;
      s!.type = v[0];
      if (v[0] === Sprite.Type.FILLED) { s!.fillType = v[1]; s!.fillStart = v[2]; s!.fillRange = v[3]; }
    };
    fill();
    s.color = tint(color);
    if (node.mwSprite === key) return;
    node.mwSprite = key;
    if (!key) { s.spriteFrame = null; return; }
    const size = node.getComponent(UITransform)?.contentSize.clone();
    this.frame(key, (frame) => {
      if (!isValid(node, true) || node.mwSprite !== key || !frame) return;
      s!.spriteFrame = frame;
      fill();
      // A picture stretched to a size of the game's choosing keeps that size.
      if (size && sizeMode === Sprite.SizeMode.CUSTOM) node.getComponent(UITransform)?.setContentSize(size);
    });
  }

  private label(node: Placed, lb: unknown[] | 0) {
    let l = node.getComponent(Label);
    if (!lb) { if (l) l.enabled = false; return; }
    const size = node.getComponent(UITransform)?.contentSize.clone();
    if (!l) l = node.addComponent(Label);
    l.enabled = true;
    const v = lb as [string, number, number, number, number, number, number, number, number, number, number, number, number, number, number, number, number, number, number, number, number, string, string];
    l.fontSize = v[1]; l.lineHeight = v[2]; l.horizontalAlign = v[3]; l.verticalAlign = v[4]; l.overflow = v[5]; l.enableWrapText = !!v[6];
    l.isBold = !!v[7]; l.isItalic = !!v[8]; l.isUnderline = !!v[9]; l.spacingX = v[10]; l.color = tint(v[11]);
    l.enableOutline = !!v[12]; l.outlineColor = tint(v[13]); l.outlineWidth = v[14];
    l.enableShadow = !!v[15]; l.shadowColor = tint(v[16]); l.shadowOffset = new Vec2(v[17], v[18]); l.shadowBlur = v[19];
    l.fontFamily = v[21];
    const font = v[22];
    if (!font) l.useSystemFont = !!v[20];
    else if (node.mwFont !== font) {
      node.mwFont = font;
      this.asset<TTFFont>(font, (f) => { if (f && isValid(node, true) && node.mwFont === font) { l!.useSystemFont = false; l!.font = f; } });
    }
    l.string = v[0];
    // A text box of a fixed width keeps it; a free one measures itself as it did for the player.
    if (size && v[5] !== Label.Overflow.NONE) node.getComponent(UITransform)?.setContentSize(size);
  }

  private draw(node: Node, steps: Step[] | 0) {
    let g = node.getComponent(Graphics);
    if (!steps) { if (g) { g.clear(); g.enabled = false; } return; }
    if (!g) g = node.addComponent(Graphics);
    g.enabled = true;
    g.clear();
    const tell = g as unknown as Record<string, (...a: unknown[]) => void>;
    for (const step of steps) {
      const what = step[0] as number;
      if (what === FILL) { g.fillColor = tint(step[1] as number); g.fill(); }
      else if (what === STROKE) {
        g.strokeColor = tint(step[1] as number); g.lineWidth = step[2] as number; g.lineJoin = step[3] as number; g.lineCap = step[4] as number; g.miterLimit = step[5] as number;
        g.stroke();
      } else if (PATH[what]) tell[PATH[what]](...step.slice(1));
    }
  }

  // ── Pictures, fonts and sounds, fetched once ──

  /** Anything of the build by its id; `then` gets null when it is not there. */
  private asset<T>(id: string, then: (a: T | null) => void) {
    if (this.loaded.has(id)) { then(this.loaded.get(id) as T | null); return; }
    const list = this.waiting.get(id);
    if (list) { list.push(then as (a: unknown) => void); return; }
    this.waiting.set(id, [then as (a: unknown) => void]);
    assetManager.loadAny({ uuid: id }, (err: Error | null, asset: unknown) => {
      if (err) console.error('[mw] live: not in this build: ' + id);
      this.loaded.set(id, err ? null : (asset as SpriteFrame));
      for (const fn of this.waiting.get(id) ?? []) fn(err ? null : asset);
      this.waiting.delete(id);
    });
  }

  private picture(id: string, data: string) {
    if (this.made.has(id) || !/^data:image\//.test(data)) return;
    const tex = new Texture2D();
    this.made.set(id, tex);
    const img = new Image();
    img.onload = () => {
      tex.image = new ImageAsset(img);
      for (const fn of this.waiting.get('d' + id) ?? []) fn(tex);
      this.waiting.delete('d' + id);
      this.loaded.set('d' + id, tex);
    };
    img.src = data;
  }

  private frame(key: string, then: (f: SpriteFrame | null) => void) {
    const part = key.split('|');
    if (part[0] === 'u') { this.asset<SpriteFrame>(part[1], then); return; }
    const ready = this.cut.get(key);
    if (ready) { then(ready); return; }
    const build = (tex: Texture2D | null) => {
      if (!tex) { then(null); return; }
      let f = this.cut.get(key);
      if (!f) {
        const [x, y, w, h, rotated, ow, oh, ox, oy, il, it, ir, ib] = part[2].split(',').map(Number);
        f = new SpriteFrame();
        f.texture = tex;
        f.rect = new Rect(x, y, w, h);
        f.rotated = !!rotated;
        f.originalSize = new Size(ow, oh);
        f.offset = new Vec2(ox, oy);
        if (il || it || ir || ib) { f.insetLeft = il; f.insetTop = it; f.insetRight = ir; f.insetBottom = ib; }
        this.cut.set(key, f);
      }
      then(f);
    };
    if (part[0] === 't') { this.asset<Texture2D>(part[1], build); return; }
    const id = 'd' + part[1];
    if (this.loaded.has(id)) { build(this.loaded.get(id) as Texture2D); return; }
    const list = this.waiting.get(id) ?? [];
    list.push(build as (a: unknown) => void);
    this.waiting.set(id, list);
  }
}

const VEC = new Vec3(), QUAT = new Quat(), QUAT_A = new Quat(), QUAT_B = new Quat();

function place(node: Node, kind: Glide['kind'], v: number[]) {
  if (kind === 't') node.setPosition(v[0], v[1], v[2]);
  else if (kind === 's') node.setScale(v[0], v[1], v[2]);
  else node.setRotation(v[0], v[1], v[2], v[3]);
}

/** A colour from the one number it travels as. */
function tint(val: number): Color {
  return new Color(val & 255, (val >>> 8) & 255, (val >>> 16) & 255, (val >>> 24) & 255);
}

/** The id of the show this page was opened to watch, or empty. */
export function watching(): string {
  try {
    const id = new URLSearchParams(location.search).get('watch') ?? '';
    return /^[0-9a-f]{20}$/.test(id) ? id : '';
  } catch { return ''; }
}
