// Tide Solitaire, the tools of the scenes: colours, layers, groups of shapes, animation, buttons.

import type { Actor, Ctx } from '../../../engine/api/core';
import { SIZES, type Part } from './look';
import { pick, WORDS, type Lang, type Line } from './words';

export const W = 720;
export const H = 1360;
export const INK = '#23344d';
export const CREAM = '#fffaf0';
export const GOLD = '#ffc83d';
export const RED = '#e8505b';
export const BLUE = '#1f8fc4';
export const GREEN = '#1fa58a';
export const PLUM = '#5b6fc0';
/** The cards of row r of the beach lie on layer card + r. */
export const L = { back: -20, floor: 0, card: 4, water: 16, tray: 20, effect: 24, hud: 30, fly: 60, shade: 100, panel: 104 };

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
      if (p[0] === 'i') this.parts.push({ a: ctx.world.spawn({ ...def, image: p[1], size: SIZES[p[1]] }), x: 0, y: 0, angle: 0 });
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

interface Spark { a: Actor; color: string; life: number; span: number; gravity: number }

/** Animation clock, sparks, buttons and words shared by all scenes. */
export class Stage {
  ctx: Ctx;
  lang: Lang;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: ((dt: number) => void)[] = [];
  private sparks: Spark[] = [];
  private idle: Spark[] = [];

  constructor(ctx: Ctx) {
    this.ctx = ctx;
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
    this.sparks = this.sparks.filter((s) => {
      s.life -= dt;
      if (s.life <= 0) {
        s.a.vx = 0; s.a.vy = 0; s.a.x = 5000;
        this.idle.push(s);
        return false;
      }
      s.a.vy -= s.gravity * dt;
      const k = s.life / s.span;
      s.a.alpha = Math.min(1, k * 2);
      s.a.scaleX = s.a.scaleY = 0.3 + 0.7 * k;
      return true;
    });
  }

  spark(x: number, y: number, color: string, count: number, speed: number, gravity = 900): void {
    const r = this.ctx.random;
    for (let i = 0; i < count && this.sparks.length < 160; i++) {
      const n = this.idle.findIndex((s) => s.color === color);
      const s = n >= 0 ? this.idle.splice(n, 1)[0] : { a: this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 8, color: color }, layer: L.effect + 2 }), color: color, life: 0, span: 0, gravity: 0 };
      const turn = r.range(0, Math.PI * 2);
      const v = speed * r.range(0.3, 1);
      s.a.x = x; s.a.y = y; s.a.vx = Math.cos(turn) * v; s.a.vy = Math.sin(turn) * v;
      s.life = s.span = r.range(0.3, 0.6);
      s.gravity = gravity;
      this.sparks.push(s);
    }
  }

  text(x: number, y: number, text: string, size: number, color: string, layer: number, tags: string[] = []): Actor {
    return this.ctx.world.spawn({ x: x, y: y, text: { text: text, size: size, color: color, align: 'center' }, layer: layer, tags: tags });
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
    // Four dark copies make an outline, so the words read on anything.
    const edge = Math.max(2, size / 18);
    const both = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([dx, dy]) => this.text(x + dx * edge, y + dy * edge - 1, text, size, INK, L.fly + 4));
    both.push(this.text(x, y, text, size, color, L.fly + 5));
    void this.run(0.2, (k) => { for (const a of both) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); })
      .then(() => this.run(0.35, (k) => { for (const a of both) { a.y += 1.2; a.alpha = 1 - k; } }, hold))
      .then(() => { for (const a of both) a.kill(); });
  }

  button(x: number, y: number, w: number, h: number, label: string, color: string, layer: number, tag: string, fn: () => void): Actor[] {
    const edge = this.box(x, y - 7, w, h, INK, layer, h / 3);
    const face = this.box(x, y, w, h, color, layer, h / 3);
    const text = this.text(x, y, label, Math.min(34, h * 0.42), color === GOLD ? INK : '#ffffff', layer);
    // The marker only tells an automatic playtest where the button is.
    const mark = this.ctx.world.spawn({ x: x, y: y, tags: ['button', tag] });
    let used = false;
    face.onTap(() => {
      if (used) return;
      used = true;
      this.ctx.audio.play('tap');
      void this.run(0.07, (k) => { face.y = text.y = y - 6 * k; })
        .then(() => this.run(0.07, (k) => { face.y = text.y = y - 6 * (1 - k); }))
        .then(() => { used = false; if (face.alive) fn(); });
    });
    return [edge, face, text, mark];
  }
}

