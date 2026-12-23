// Bluebreak, the tools of the scenes: animation, pictures, words, buttons, panels, the frame for a gamepad.

import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Skin } from '../../../engine/api/skin';
import { CREAM, EDGES, GOLD, H, INK, L, SIZES, W } from './look';
import { hear } from './sounds';
import { pick, WORDS, type Lang, type Line } from './words';

/** The dark edge around light letters. */
const EDGE = '#14233a';

export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const mix = (a: number, b: number, k: number): number => a + (b - a) * k;
export const easeOut = (k: number): number => 1 - (1 - k) * (1 - k);
export const easeIn = (k: number): number => k * k;
export const easeBack = (k: number): number => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);

/** Something the stick can go to. `key` tells one from another; without `w` nothing is drawn round it. */
export interface Spot {
  key: unknown; x: number; y: number; w: number; h: number; layer: number; deep: number; go: () => void;
  /** Done as soon as the stick comes here. */
  enter?: () => void;
  /** The button to go to once this one was pressed. */
  next?: string; tag?: string;
}

type Paint = 'orange' | 'blue' | 'navy';

/** Animation clock, pictures, buttons and words shared by all scenes. */
/** Dark letters stand on light panels and need no edge. */
const dark = (color: string): boolean => [1, 3, 5].reduce((t, i) => t + parseInt(color.slice(i, i + 2), 16), 0) < 380;

export class Stage {
  ctx: Ctx;
  lang: Lang;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: ((dt: number) => void)[] = [];
  fx: Fx;
  private sk: Skin;
  // ── for a gamepad, or the arrow keys: the stick goes from one thing to the next ──
  /** Panels lying over each other; only what belongs to the topmost can be reached. */
  depth = 0;
  /** Things that move or come and go, asked for anew every time: the cards in the hand, the places. They come first. */
  moving: () => Spot[] = () => [];
  /** False in flight, where the keys belong to the plane; panels take them all the same. */
  menu = true;
  /** False while the scene plays something out: the frame waits. */
  idle: () => boolean = () => true;
  private spots: (Spot & { face: Actor })[] = [];
  /** What the frame is round, and where it was last. */
  private at: Spot | null = null;
  private last: { x: number; y: number } | null = null;
  private pushed = false;
  /** Keys were used last, not a finger or the mouse: the frame shows by itself. */
  private keyed = false;
  private seen = 0;
  /** Where the frame was under each open panel. */
  private under: ({ x: number; y: number } | null)[] = [];
  private ring: Actor;
  /** A dark edge round the frame: on the light panels gold alone can hardly be seen. */
  private edge: Actor;

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    this.fx = fx(ctx, { layer: L.spark, limit: 360 });
    this.sk = skin(ctx);
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    this.ring = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 100, height: 100, color: GOLD, radius: 14 } });
    this.edge = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 100, height: 100, color: '#14233a', radius: 14 } });
    this.ring.visible = this.edge.visible = false;
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => { this.tick(dt); this.walk(); } });
  }

  say(key: string, value: string | number = ''): string {
    return this.pick(WORDS[key]).replace('#', String(value));
  }

  pick(line: Line): string { return pick(line, this.lang); }

  each(fn: (dt: number) => void): void { this.tickers.push(fn); }

  /** Calls fn with 0 to 1 over `span` seconds. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> {
    return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: span, fn: fn, done: done }); });
  }

  private tick(dt: number): void {
    for (const fn of this.tickers) fn(dt);
    const playing = this.anims;
    this.anims = [];
    for (const a of playing) {
      if (a.wait > 0) a.wait -= dt;
      else {
        a.t = Math.min(1, a.t + dt / a.span);
        a.fn(a.t);
      }
      if (a.t >= 1) a.done(); else this.anims.push(a);
    }
  }

  /** A hint in the words that fit what one plays with. */
  hint(key: string): string { return this.say(this.pad && WORDS[key + 'Pad'] ? key + 'Pad' : key); }
  /** A gamepad is in use, so the hints speak of its buttons. */
  get pad(): boolean { return this.ctx.input.device === 'pad'; }
  /** The frame is shown round something. */
  get led(): boolean { return !!this.at; }

  /** Takes taps on `face`, and lets the stick reach it too. */
  spot(face: Actor, go: () => void, more: { w?: number; h?: number; enter?: boolean; next?: string; tag?: string } = {}): void {
    face.onTap(go);
    this.reach(face, go, more);
  }
  private reach(face: Actor, go: () => void, more: { w?: number; h?: number; enter?: boolean; next?: string; tag?: string } = {}): void {
    this.spots.push({ key: face, face: face, x: face.x, y: face.y, w: more.w ?? face.width, h: more.h ?? face.height, layer: face.layer - 0.5, deep: this.depth, go: go, enter: more.enter ? go : undefined, next: more.next, tag: more.tag });
  }
  /** Puts the frame on what lies nearest to this point, now or as soon as something is there. */
  lead(x: number, y: number): void { this.at = null; this.last = { x: x, y: y }; }
  /** Closes the topmost panel the gentle way. */
  back(): boolean {
    const b = this.spots.filter((v) => v.face.alive && v.deep === this.depth && /^(resume|ok|back)$/.test(v.tag ?? ''))[0];
    b?.go();
    return !!b;
  }

  private walk(): void {
    const { input } = this.ctx, one = input.stick('walk'), other = input.stick('walk2'), st = { x: one.x + other.x, y: one.y + other.y };
    const push = Math.hypot(st.x, st.y) > 0.6, same = this.depth === this.seen, fresh = push && !this.pushed && same, press = same && (input.pressed('ok') || input.pressed('bomb'));
    // What opened or closed a panel must not work in it as well.
    while (this.seen < this.depth) { this.under[this.seen++] = this.at ?? this.last; this.at = this.last = null; }
    while (this.seen > this.depth) { const p = this.under[--this.seen] ?? null; this.at = null; this.last = this.last ?? p; }
    this.pushed = push;
    if (!this.menu && !this.depth) { this.at = null; this.ring.visible = this.edge.visible = false; return; }
    if (push || press) this.keyed = true;
    // A finger, a mouse or a number key takes over again.
    if (input.device === 'touch' || input.pointer.pressed) { this.keyed = false; this.at = this.last = null; this.ring.visible = this.edge.visible = false; return; }
    if (!this.depth && !this.idle()) { this.ring.visible = this.edge.visible = false; return; }
    if (same && (input.pressed('back') || input.pressed('menu'))) { if (this.back()) return; }
    this.spots = this.spots.filter((v) => v.face.alive);
    const open = [...(this.depth ? [] : this.moving()), ...this.spots.filter((v) => v.deep === this.depth)];
    const was = this.at;
    let now = was ? open.filter((v) => v.key === was.key)[0] ?? null : null;
    if (was && !now) this.last = { x: was.x, y: was.y };
    if (!open.length) { this.at = null; this.ring.visible = this.edge.visible = false; return; }
    let come = false;
    if (!now && this.last) { now = this.near(open, this.last); come = true; }
    else if (!now && press && !this.depth) {
      // The first press on a scene works at once, without choosing something before.
      now = open.filter((v) => v.tag !== 'pause')[0] ?? open[0];
      now.go();
    } else if (!now && (fresh || this.pad || this.keyed)) { now = open.filter((v) => v.tag !== 'pause')[0] ?? open[0]; come = true; }
    else if (now && press) {
      now.go();
      const next = now.next;
      if (next) now = open.filter((v) => v.tag === next)[0] ?? now;
      // Pressing may have moved the frame itself.
      if (!this.at && this.last) return;
    } else if (now && fresh) {
      let best = 1e9;
      const from = now;
      for (const v of open) {
        const dx = v.x - from.x, dy = v.y - from.y, along = dx * st.x + dy * st.y, side = Math.abs(dx * st.y - dy * st.x);
        if (v.key !== from.key && along > 20 && along + side * 2 < best) { best = along + side * 2; now = v; }
      }
      come = now !== from;
    }
    this.at = now;
    this.last = null;
    this.ring.visible = this.edge.visible = !!now && now.w > 0;
    if (!now) return;
    if (come) { if (fresh) hear(this.ctx, 'pick', { volume: 0.35 }); now.enter?.(); }
    this.ring.x = now.x; this.ring.y = now.y; this.ring.layer = now.layer;
    this.ring.scaleX = (now.w + 16) / 100; this.ring.scaleY = (now.h + 16) / 100;
    this.edge.x = now.x; this.edge.y = now.y; this.edge.layer = now.layer - 0.1;
    this.edge.scaleX = (now.w + 28) / 100; this.edge.scaleY = (now.h + 28) / 100;
  }
  private near(open: Spot[], p: { x: number; y: number }): Spot {
    let best = open[0], far = 1e9;
    for (const v of open) { const d = Math.hypot(v.x - p.x, v.y - p.y); if (d < far) { far = d; best = v; } }
    return best;
  }

  /** A picture at its listed size times `scale`. */
  pic(name: string, x: number, y: number, layer: number, scale = 1): Actor {
    const [width, height] = SIZES[name];
    return this.ctx.world.spawn({ x: x, y: y, image: name, size: { width: width * scale, height: height * scale }, layer: layer });
  }

  /** A picture stretched to any size; its edges keep their thickness. */
  skin(name: string, x: number, y: number, w: number, h: number, layer: number): Actor {
    // The files hold three pixels for every pixel on screen.
    const inset = EDGES[name.split('-')[0]].map((v) => v * 3) as [number, number, number, number];
    return this.sk.panel({ x: x, y: y, width: w, height: h, layer: layer, style: { image: name, inset: inset, scale: 1 / 3 } });
  }

  /** Lets a text begin (or end) at x; without this x is its middle. Call it again after a change of the text. */
  hang(a: Actor, x: number, align: 'left' | 'center' | 'right' = 'center'): Actor { a.x = align === 'left' ? x + a.width / 2 : align === 'right' ? x - a.width / 2 : x; return a; }

  /** Quiet words: explanations, hints, small print. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, more: { width?: number; align?: 'left' | 'center' | 'right'; tags?: string[] } = {}): Actor {
    const light = !dark(color);
    return this.hang(this.ctx.world.spawn({ x: x, y: y, text: { text: text, size: size, color: color, font: 'body', align: more.align ?? 'center', ...(more.width ? { width: more.width } : {}), ...(light ? { outline: { color: EDGE, width: 2 } } : {}) }, layer: layer, tags: more.tags }), x, more.align);
  }

  /** Heavy letters (Chinese has its own font, which has no kana): titles, names, buttons, numbers. Light ones get a dark edge and a short shadow. */
  sign(x: number, y: number, text: string, size: number, color: string, layer: number, align: 'left' | 'center' | 'right' = 'center'): Actor {
    return this.hang(this.ctx.world.spawn({ x: x, y: y, layer: layer, text: {
      text: text, size: size, color: color, font: this.lang === 'zh' && /[^\x20-\x7e]/.test(text) ? 'sign-zh' : 'sign', align: align,
      ...(dark(color) ? {} : { outline: { color: EDGE, width: Math.max(2, Math.round(size / 12)) }, shadow: { color: '#0a1424aa', dy: -Math.max(2, Math.round(size / 16)), blur: 2 } }),
    } }), x, align);
  }

  box(x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0, angle = 0): Actor {
    const a = this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w, height: h, color: color, radius: radius }, layer: layer });
    a.angle = angle;
    return a;
  }

  dot(x: number, y: number, radius: number, color: string, layer: number): Actor {
    return this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'circle', radius: radius, color: color }, layer: layer });
  }

  /** Big words that pop up over the board and drift away. */
  shout(x: number, y: number, text: string, size: number, color: string, hold = 0.45): void {
    const a = this.sign(x, y, text, size, color, L.word);
    void this.run(0.2, (k) => { a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); })
      .then(() => this.run(0.35, (k) => { a.y += 1; a.alpha = 1 - k; }, hold))
      .then(() => a.kill());
  }

  button(x: number, y: number, w: number, h: number, label: string, color: Paint, layer: number, tag: string, fn: () => void): Actor[] {
    const face = this.skin('btn-' + color, x, y, w, h, layer);
    // Letters are about 0.62 as wide as they are high, kana and characters about 1.
    let wide = 0;
    for (const c of label) wide += c < '\u2000' ? 0.62 : 1.02;
    const text = this.sign(x, y + h * 0.04, label, Math.min(44, h * 0.44, (w - 52) / wide), CREAM, layer);
    return this.tappable([face, text], tag, fn);
  }

  /** A picture that works as a button. */
  icon(name: string, x: number, y: number, scale: number, layer: number, tag: string, fn: () => void): Actor[] {
    return this.tappable([this.pic(name, x, y, layer, scale)], tag, fn);
  }

  /** The first actor takes the tap; all of them give way a little. */
  private tappable(all: Actor[], tag: string, fn: () => void): Actor[] {
    const face = all[0];
    // The marker only tells an automatic playtest where the button is.
    const mark = this.ctx.world.spawn({ x: face.x, y: face.y, tags: ['button', tag] });
    let used = false;
    const go = (): void => {
      if (used) return;
      used = true;
      hear(this.ctx, 'tap', { volume: 0.85 });
      const press = (k: number): void => { for (const a of all) a.scaleX = a.scaleY = 1 - 0.06 * k; };
      void this.run(0.07, press).then(() => this.run(0.09, (k) => press(1 - k)))
        .then(() => { used = false; if (face.alive) fn(); });
    };
    this.spot(face, go, { tag: tag });
    return [...all, mark];
  }
}

/** A plate over the scene, with a title and buttons. */
export class Panel {
  parts: Actor[] = [];
  readonly h: number;
  private shade: Actor;
  private s: Stage;
  private open = true;

  constructor(s: Stage, height: number, title: string, width = 660) {
    this.s = s; this.h = height;
    s.depth++;
    this.shade = s.box(0, 0, W + 40, H + 40, '#0c1726', L.shade + s.depth * 10);
    this.shade.alpha = 0;
    void s.run(0.2, (k) => { if (this.shade.alive) this.shade.alpha = 0.62 * k; });
    // The shade also keeps taps away from the buttons under it.
    this.shade.onTap(() => undefined);
    this.parts = [s.skin('panel', 0, 0, width, height, this.layer)];
    if (title) this.parts.push(s.skin('btn-blue', 0, height / 2 - 6, Math.min(width - 60, 470), 92, this.layer + 1), s.sign(0, height / 2 - 2, title, 38, CREAM, this.layer + 2));
  }
  /** Panels may lie over each other. */
  get layer(): number { return this.shade.layer + 1; }
  add(...a: Actor[]): void { this.parts.push(...a); }
  text(x: number, y: number, text: string, size: number, more: { color?: string; width?: number; align?: 'left' | 'center' | 'right' } = {}): Actor {
    const a = this.s.text(x, y, text, size, more.color ?? INK, this.layer + 2, more);
    this.parts.push(a);
    return a;
  }
  sign(x: number, y: number, text: string, size: number, color = INK, align: 'left' | 'center' | 'right' = 'center'): Actor { const a = this.s.sign(x, y, text, size, color, this.layer + 2, align); this.parts.push(a); return a; }
  pic(name: string, x: number, y: number, scale = 1): Actor { const a = this.s.pic(name, x, y, this.layer + 2, scale); this.parts.push(a); return a; }
  button(x: number, y: number, w: number, h: number, label: string, color: Paint, tag: string, fn: () => void): Actor[] {
    const b = this.s.button(x, y, w, h, label, color, this.layer + 2, tag, fn);
    this.parts.push(...b);
    return b;
  }
  close(): void {
    if (!this.open) return;
    this.open = false;
    this.s.depth--;
    for (const a of this.parts) if (a.alive) a.kill();
    void this.s.run(0.15, (k) => { this.shade.alpha = 0.62 * (1 - k); }).then(() => this.shade.kill());
  }
}
