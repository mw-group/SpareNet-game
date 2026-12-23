// Star Catcher, the tools of the scenes: colours, layers, groups of pictures, animation, buttons.

import type { Actor, Ctx } from '../../engine/api/core';
import { fx, type Fx } from '../../engine/api/fx';
import { skin, type Skin } from '../../engine/api/skin';
import { EDGES, SIZES, type Part } from './look';
import { hear } from './sounds';
import { pick, WORDS, type Lang, type Line } from './words';

export const W = 720;
export const H = 1360;
export const INK = '#23323f';
export const CREAM = '#fff5e2';
export const GOLD = '#ffd25e';
export const CORAL = '#e8604c';
export const TEAL = '#1f7f82';
export const GREY = '#5d6f7a';
/** The dark edge around light letters. */
const EDGE = '#142633';
/** The colour of a button chooses its picture. */
export const BUTTONS: Record<string, string> = { [CORAL]: 'btn-coral', [TEAL]: 'btn-teal', [GOLD]: 'btn-gold' };
export const L = { back: -30, chart: -20, shadow: -4, ground: -6, thing: 4, bear: 10, effect: 20, hud: 30, fly: 60, shade: 100, panel: 104 };

/** Several actors that move, turn and scale as one. */
export class Group {
  x = 0;
  y = 0;
  scale = 1;
  squash = 1;
  angle = 0;
  alpha = 1;
  /** `k` is the part's own scale. */
  parts: { a: Actor; x: number; y: number; angle: number; k?: number }[] = [];

  constructor(ctx: Ctx, parts: Part[], x: number, y: number, layer: number, tags: string[] = []) {
    parts.forEach((p, n) => {
      const def = { x: x, y: y, layer: layer, tags: n === 0 ? tags : [] };
      if (p[0] === 'i') {
        const [width, height] = SIZES[p[1]];
        this.parts.push({ a: ctx.world.spawn({ ...def, image: p[1], size: { width: p[4] ?? width, height: p[5] ?? height } }), x: p[2] ?? 0, y: p[3] ?? 0, angle: 0 });
      }
      else if (p[0] === 'c') this.parts.push({ a: ctx.world.spawn({ ...def, shape: { kind: 'circle', radius: p[3], color: p[4] } }), x: p[1], y: p[2], angle: 0 });
      else this.parts.push({ a: ctx.world.spawn({ ...def, shape: { kind: 'rect', width: p[3], height: p[4], color: p[5], radius: p[6] ?? 0 } }), x: p[1], y: p[2], angle: p[7] ?? 0 });
    });
    this.at(x, y);
  }

  add(other: Group): this {
    this.parts.push(...other.parts);
    this.at(this.x, this.y);
    return this;
  }

  at(x: number, y: number): void {
    this.x = x;
    this.y = y;
    const turn = (this.angle * Math.PI) / 180;
    const cos = Math.cos(turn);
    const sin = Math.sin(turn);
    const sx = this.scale / Math.sqrt(this.squash);
    const sy = this.scale * this.squash;
    for (const p of this.parts) {
      p.a.x = x + (p.x * cos - p.y * sin) * sx;
      p.a.y = y + (p.x * sin + p.y * cos) * sy;
      p.a.angle = this.angle + p.angle;
      // A turned part cannot be squashed along the screen axes, so it only scales.
      p.a.scaleX = (p.angle ? this.scale : sx) * (p.k ?? 1);
      p.a.scaleY = (p.angle ? this.scale : sy) * (p.k ?? 1);
    }
  }

  refresh(): void { this.at(this.x, this.y); }

  fade(alpha: number): void {
    this.alpha = alpha;
    for (const p of this.parts) p.a.alpha = alpha;
  }

  set layer(v: number) { for (const p of this.parts) p.a.layer = v; }

  kill(): void {
    for (const p of this.parts) if (p.a.alive) p.a.kill();
    this.parts = [];
  }
}

export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const mix = (a: number, b: number, k: number): number => a + (b - a) * k;
export const easeOut = (k: number): number => 1 - (1 - k) * (1 - k);
export const easeIn = (k: number): number => k * k;
export const easeBack = (k: number): number => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);

/** Animation clock, pictures, buttons and words shared by all scenes. */
export class Stage {
  ctx: Ctx;
  lang: Lang;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: ((dt: number) => void)[] = [];
  fx: Fx;
  private sk: Skin;
  /** The buttons on the screen, for keys and a gamepad. */
  private spots: { face: Actor; deep: number; ring: number; go: () => void }[] = [];
  /** False while the stick and the dash belong to the bear. */
  menus = true;
  private at: Actor | null = null;
  private ring: Actor;
  private held = true;

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    this.fx = fx(ctx, { layer: L.effect, limit: 420 });
    this.sk = skin(ctx);
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    this.ring = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 100, height: 100, color: GOLD, radius: 26 } });
    this.ring.visible = false;
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => { this.walk(); this.tick(dt); } });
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

  /** Without a finger or a mouse: the stick walks from button to button, dash presses. Only the topmost panel counts. */
  private walk(): void {
    const input = this.ctx.input, st = input.stick('move');
    const push = Math.hypot(st.x, st.y) > 0.6, press = input.pressed('dash');
    this.spots = this.spots.filter((b) => b.face.alive);
    const top = Math.max(-99, ...this.spots.map((b) => b.deep)), open = this.spots.filter((b) => b.deep === top);
    if (!open.some((b) => b.face === this.at)) this.at = null;
    const fresh = push && !this.held;
    this.held = push;
    if (!this.menus || !open.length || input.device === 'touch') { this.ring.visible = false; return; }
    if ((fresh || press) && !this.at) { if (press) open[0].go(); else this.at = open[0].face; }
    else if (press) open.find((b) => b.face === this.at)?.go();
    else if (fresh && this.at) {
      let best = 1e9;
      const from = this.at;
      for (const b of open) {
        const dx = b.face.x - from.x, dy = b.face.y - from.y, along = dx * st.x + dy * st.y, side = Math.abs(dx * st.y - dy * st.x);
        if (along > 20 && along + side * 2 < best) { best = along + side * 2; this.at = b.face; }
      }
    }
    this.ring.visible = !!this.at;
    if (this.at) { this.ring.x = this.at.x; this.ring.y = this.at.y; this.ring.layer = open.find((b) => b.face === this.at)!.ring; this.ring.scaleX = (this.at.width + 18) / 100; this.ring.scaleY = (this.at.height + 18) / 100; }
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

  /** Quiet words: explanations, hints, small print. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, tags: string[] = []): Actor {
    const light = color === CREAM || color === GOLD;
    return this.ctx.world.spawn({ x: x, y: y, text: { text: text, size: size, color: color, font: 'body', align: 'center', ...(light ? { outline: { color: EDGE, width: 2 } } : {}) }, layer: layer, tags: tags });
  }

  /** Quiet words that begin at x instead of standing around it. */
  left(x: number, y: number, text: string, size: number, color: string, layer: number): Actor {
    return this.ctx.world.spawn({ x: x + 230, y: y, text: { text: text, size: size, color: color, font: 'body', align: 'left', width: 460 }, layer: layer });
  }

  /** Puffy letters like cut out of felt (Japanese and Chinese have fonts of their own): titles, names, buttons, numbers. Light ones get a dark edge and a short shadow. */
  sign(x: number, y: number, text: string, size: number, color: string, layer: number): Actor {
    return this.ctx.world.spawn({ x: x, y: y, layer: layer, text: {
      text: text, size: size, color: color, font: this.lang !== 'en' && /[^\x20-\x7e]/.test(text) ? 'sign-' + this.lang : 'sign', align: 'center',
      ...([INK, GREY, CORAL].includes(color) ? {} : { outline: { color: EDGE, width: Math.max(2, Math.round(size / 12)) }, shadow: { color: '#08121caa', dy: -Math.max(2, Math.round(size / 16)), blur: 2 } }),
    } });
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
    const a = this.sign(x, y, text, size, color, L.fly + 5);
    void this.run(0.2, (k) => { a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); })
      .then(() => this.run(0.35, (k) => { a.y += 1; a.alpha = 1 - k; }, hold))
      .then(() => a.kill());
  }

  button(x: number, y: number, w: number, h: number, label: string, color: string, layer: number, tag: string, fn: () => void): Actor[] {
    const face = this.skin(BUTTONS[color], x, y, w, h, layer);
    // Letters are about 0.62 as wide as they are high, kana and characters about 1.
    let wide = 0;
    for (const c of label) wide += c < '\u2000' ? 0.62 : 1.02;
    const text = this.sign(x, y + h * 0.04, label, Math.min(44, h * 0.44, (w - 52) / wide), color === GOLD ? INK : CREAM, layer);
    return this.tappable([face, text], tag, fn);
  }

  /** A picture that works as a button. */
  icon(name: string, x: number, y: number, scale: number, layer: number, tag: string, fn: () => void): Actor[] {
    return this.tappable([this.pic(name, x, y, layer, scale)], tag, fn);
  }

  /** An invisible button over things that are drawn already. */
  spot(x: number, y: number, w: number, h: number, tag: string, layer: number, fn: () => void): Actor[] {
    const face = this.box(x, y, w, h, '#ffffff', layer, 24);
    face.alpha = 0.001;
    return this.tappable([face], tag, fn, layer - 4);
  }

  /** The first actor takes the tap; all of them give way a little. */
  private tappable(all: Actor[], tag: string, fn: () => void, ring?: number): Actor[] {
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
    face.onTap(go);
    this.spots.push({ face: face, deep: face.layer, ring: ring ?? face.layer - 0.5, go: go });
    return [...all, mark];
  }
}
