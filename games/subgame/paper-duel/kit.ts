// Paper Duel, the tools of the scenes: colours, layers, groups of pictures, animation, buttons.

import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Skin } from '../../../engine/api/skin';
import { EDGES, SIZES, type Part } from './look';
import { hear } from './sounds';
import { pick, WORDS, type Lang, type Line } from './words';

export const W = 720;
export const H = 1360;
export const INK = '#2b2a33';
export const RUST = '#a3301c';
export const CREAM = '#fffaf0';
export const GOLD = '#ffc857';
export const RED = '#d9483b';
export const BLUE = '#3f6fb5';
export const GREEN = '#3f9a6b';
export const PLUM = '#6a5a94';
export const BROWN = '#7a4a2c';
/** The dark edge around light letters. */
const EDGE = '#2a1712';
/** The colour of a button chooses its picture. */
const BUTTONS: Record<string, string> = { [RED]: 'btn-red', [BLUE]: 'btn-blue', [PLUM]: 'btn-plum', [GREEN]: 'btn-green' };
export const L = { back: -20, desk: 0, beast: 10, effect: 20, hud: 30, card: 40, lifted: 50, fly: 60, shade: 100, panel: 104 };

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

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    this.fx = fx(ctx, { layer: L.effect, limit: 420 });
    this.sk = skin(ctx, { bar: {
      back: { color: '#241512', color2: '#3a231c', radius: 16, border: { color: '#c99a4a', width: 2 }, highlight: 0 },
      fill: { color: '#ff8a6a', color2: '#c4352a', radius: 12, gloss: 0.4 }, padding: 4,
    } });
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => this.tick(dt) });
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

  /** A bar that slides to its new value. */
  bar(x: number, y: number, w: number, h: number, layer: number): (k: number) => void {
    const b = this.sk.bar({ x: x, y: y, width: w, height: h, value: 1, layer: layer });
    let k = 1, to = 1;
    this.each((dt) => {
      if (Math.abs(to - k) < 0.002) return;
      k += (to - k) * Math.min(1, dt * 9);
      b.value = k;
    });
    return (v) => { to = clamp(v, 0, 1); };
  }

  /** Quiet words: explanations, hints, small print. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, tags: string[] = []): Actor {
    const light = color === CREAM || color === GOLD;
    return this.ctx.world.spawn({ x: x, y: y, text: { text: text, size: size, color: color, font: 'body', align: 'center', ...(light ? { outline: { color: EDGE, width: 2 } } : {}) }, layer: layer, tags: tags });
  }

  /** Cut-paper letters (Chinese has its own font, which has no kana): titles, names, buttons, numbers. Light ones get a dark edge and a short shadow. */
  sign(x: number, y: number, text: string, size: number, color: string, layer: number): Actor {
    return this.ctx.world.spawn({ x: x, y: y, layer: layer, text: {
      text: text, size: size, color: color, font: this.lang === 'zh' && /[^\x20-\x7e]/.test(text) ? 'sign-zh' : 'sign', align: 'center',
      ...(color === INK || color === BROWN || color === RUST ? {} : { outline: { color: EDGE, width: Math.max(2, Math.round(size / 12)) }, shadow: { color: '#1a0a08aa', dy: -Math.max(2, Math.round(size / 16)), blur: 2 } }),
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
    face.onTap(() => {
      if (used) return;
      used = true;
      hear(this.ctx, 'tap', { volume: 0.85 });
      const press = (k: number): void => { for (const a of all) a.scaleX = a.scaleY = 1 - 0.06 * k; };
      void this.run(0.07, press).then(() => this.run(0.09, (k) => press(1 - k)))
        .then(() => { used = false; if (face.alive) fn(); });
    });
    return [...all, mark];
  }
}
