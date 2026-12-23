// The Unfallen Snow, the tools of the scenes: colours, layers, words, plates, buttons and their focus, figures.

import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Skin } from '../../../engine/api/skin';
import { EDGES, FEET, SIZES } from './look';
import { hear } from './sounds';
import { pick, WORDS, type Lang, type Line } from './words';

export const W = 1280;
export const H = 720;
export const INK = '#26313a', SOFT = '#5f6b70', CREAM = '#fbf4e4', PAPER = '#efe6d2', THREAD = '#c8352b', GOLD = '#e8b75a', MOSS = '#5f7a55', NIGHT = '#141d26';
/** Every hero has a colour of his own in fights and lists; red belongs to the thread alone. */
export const HUE: Record<string, string> = { iori: '#d99a3a', doran: '#4f86ad', piri: '#5f9a63', pell: '#8a76b0' };
export const L = { far: -50, back: -40, tint: -30, thing: 0, air: 60, hud: 80, fight: 200, fighter: 220, effect: 260, panel: 300, talk: 400, menu: 500, shade: 480, top: 700 };

export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const easeOut = (k: number): number => 1 - (1 - k) * (1 - k);
export const easeBack = (k: number): number => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);

/** About how wide a letter is, as a share of its height. */
function wide(c: string): number {
  if (c >= '\u2e80') return 1;
  if ('ijl.,;:!\'|()[] '.indexOf(c) >= 0) return 0.32;
  if ('frt"-'.indexOf(c) >= 0) return 0.42;
  if ('mwMW…—'.indexOf(c) >= 0) return 0.86;
  return c >= 'A' && c <= 'Z' ? 0.68 : 0.54;
}
export const lengthOf = (text: string, size: number): number => { let n = 0; for (const c of text) n += wide(c); return n * size; };
/** Breaks a text into lines before it is typed out, so that no word jumps to the next line while it appears. */
export function wrap(text: string, size: number, width: number): string {
  const out: string[] = [];
  for (const part of text.split('\n')) {
    let line = '', used = 0;
    // Words stay whole; Japanese and Chinese may break anywhere but before a closing mark or after an opening one.
    const bits = part.match(/[^\s\u2e80-\uffff“”‘’…]+\s*|[“‘「『（《]*[\s\S][”’」』）》。、，！？：；…ー]*\s*/g) ?? [];
    for (const b of bits) {
      const n = lengthOf(b.replace(/\s+$/, ''), size);
      if (line && used + n > width) { out.push(line.replace(/\s+$/, '')); line = ''; used = 0; }
      line += b;
      used += lengthOf(b, size);
    }
    out.push(line);
  }
  return out.join('\n');
}

/** Something that can be pressed, and reached with keys or a gamepad. */
export interface Spot { x: number; y: number; w: number; h: number; layer: number; go: () => void; deep: number; tag: string; alive: () => boolean; focus?: () => void; off?: boolean }

export class Stage {
  ctx: Ctx;
  lang: Lang;
  fx: Fx;
  private sk: Skin;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: { fn: (dt: number) => void; alive: () => boolean }[] = [];
  private spots: Spot[] = [];
  /** Panels lying over each other: only what belongs to the topmost can be pressed. */
  deep = 0;
  /** What has the focus while keys or a gamepad are used. */
  at: Spot | null = null;
  private ring: Actor;
  private pushed = false;
  /** Pressed beside every button. */
  onGround: ((x: number, y: number) => void) | null = null;
  /** Pressed the "use" key with nothing in focus. */
  onUse: (() => void) | null = null;
  onBack: (() => void) | null = null;
  /** The stick moves the focus; the walking scene turns it off. */
  steer = true;
  /** The time runs this much faster: fights that are hurried along. */
  pace = 1;

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    this.fx = fx(ctx, { layer: L.effect, limit: 360 });
    this.sk = skin(ctx, {
      font: 'body',
      dialog: { title: { color: INK, size: 34 }, text: { color: SOFT, size: 26 } },
      panel: this.plate('ui-paper'), button: { ...this.plate('ui-button'), text: { color: INK, size: 26 } }, buttons: { primary: { ...this.plate('ui-button-red'), text: { color: CREAM, size: 26 } } },
      bar: { back: { color: '#1b252d', color2: '#2b3841', radius: 7, highlight: 0 }, fill: { color: '#a9c27a', color2: '#7a9a55', radius: 5, gloss: 0.25 }, padding: 2 },
    });
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    this.ring = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 100, height: 100, color: GOLD, radius: 12 } });
    this.ring.visible = false;
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => this.tick(dt) });
  }
  private plate(name: string): { image: string; inset: [number, number, number, number]; scale: number } {
    const e = EDGES[name];
    return { image: name, inset: [e[0] * 3, e[1] * 3, e[2] * 3, e[3] * 3], scale: 1 / 3 };
  }

  say(key: string, value: string | number = ''): string { return pick(WORDS[key], this.lang).replace('#', String(value)); }
  line(l: Line): string { return pick(l, this.lang); }

  each(fn: (dt: number) => void, alive: () => boolean = () => true): void { this.tickers.push({ fn: fn, alive: alive }); }
  /** Calls fn with 0 to 1 over `span` seconds. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> {
    return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: Math.max(0.001, span), fn: fn, done: done }); });
  }
  wait(seconds: number): Promise<void> { return this.run(seconds, () => undefined); }

  private tick(dt: number): void {
    this.tickers = this.tickers.filter((t) => t.alive());
    for (const t of this.tickers) t.fn(dt);
    const playing = this.anims, quick = dt * this.pace;
    this.anims = [];
    for (const a of playing) {
      if (a.wait > 0) a.wait -= quick;
      else { a.t = Math.min(1, a.t + quick / a.span); a.fn(a.t); }
      if (a.t >= 1) a.done(); else this.anims.push(a);
    }
    this.press();
  }

  // ───────── pressing ─────────

  spot(s: { x: number; y: number; w: number; h: number; layer: number; go: () => void; tag?: string; alive: () => boolean; focus?: () => void; off?: boolean }): Spot {
    const made: Spot = { ...s, tag: s.tag ?? '', deep: this.deep };
    this.spots.push(made);
    // Only so that an automatic playtest can find it.
    if (made.tag) { const mark = this.ctx.world.spawn({ x: s.x, y: s.y, tags: ['button', made.tag] }); this.each(() => { if (made.alive()) { mark.x = made.x; mark.y = made.y; } else mark.kill(); }, () => mark.alive); }
    return made;
  }
  /** Puts the focus on the first thing with this tag. */
  lead(tag: string): void { this.at = this.open().filter((v) => v.tag === tag)[0] ?? null; }
  private open(): Spot[] { return this.spots.filter((v) => v.deep === this.deep && v.alive()); }

  private press(): void {
    const { input } = this.ctx, st = input.stick('walk'), push = Math.hypot(st.x, st.y) > 0.6, fresh = push && !this.pushed;
    this.pushed = push;
    this.spots = this.spots.filter((v) => v.alive());
    if (this.at && !(this.at.alive() && this.at.deep === this.deep)) this.at = null;
    const p = input.pointer;
    if (p.pressed) {
      this.at = null;
      const hit = this.open().filter((v) => Math.abs(p.x - v.x) <= v.w / 2 && Math.abs(p.y - v.y) <= v.h / 2).sort((a, b) => b.layer - a.layer)[0];
      if (hit) hit.go(); else this.onGround?.(p.x, p.y);
    } else if (input.pressed('use')) { if (this.at) this.at.go(); else if (this.onUse && !this.deep) this.onUse(); else this.open()[0]?.go(); }
    else if (input.pressed('quick')) this.open().filter((v) => v.tag === 'fast' || v.tag === 'auto')[0]?.go();
    else if (input.pressed('back')) this.onBack?.();
    else if (fresh && (this.steer || this.deep > 0)) this.move(st.x, st.y);
    const v = input.device === 'touch' || (!this.steer && !this.deep) ? null : this.at;
    this.ring.visible = !!v;
    // Behind a plate only its rim shows; behind a figure it is a soft light.
    if (v) { this.ring.alpha = v.layer === L.fighter ? 0.3 : 1; this.ring.x = v.x; this.ring.y = v.y; this.ring.layer = v.layer - 1; this.ring.scaleX = (v.w + 12) / 100; this.ring.scaleY = (v.h + 12) / 100; }
  }
  private move(dx: number, dy: number): void {
    const open = this.open();
    if (!open.length) return;
    let best = this.at ? null : open[0], far = 1e9;
    if (this.at) for (const v of open) {
      const x = v.x - this.at.x, y = v.y - this.at.y, along = x * dx + y * dy, side = Math.abs(x * dy - y * dx);
      if (v !== this.at && along > 12 && along + side * 2.2 < far) { far = along + side * 2.2; best = v; }
    }
    if (best) { this.at = best; hear(this.ctx, 'move', { volume: 0.4 }); best.focus?.(); }
  }

  // ───────── things to look at ─────────

  pic(name: string, x: number, y: number, layer: number, scale = 1): Actor {
    const s = SIZES[name] ?? [60, 60];
    return this.ctx.world.spawn({ x: x, y: y, image: name, size: { width: s[0] * scale, height: s[1] * scale }, layer: layer });
  }
  panel(name: 'ui-paper' | 'ui-button' | 'ui-button-red' | 'ui-bubble', x: number, y: number, w: number, h: number, layer: number): Actor {
    return this.sk.panel({ x: x, y: y, width: w, height: h, layer: layer, style: this.plate(name) });
  }
  box(x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0): Actor {
    return this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w, height: h, color: color, radius: radius }, layer: layer });
  }
  bar(x: number, y: number, w: number, h: number, layer: number, value = 1): { set(v: number): void; remove(): void } {
    const b = this.sk.bar({ x: x, y: y, width: w, height: h, value: value, layer: layer });
    let now = value, to = value, alive = true;
    this.each((dt) => { if (Math.abs(to - now) > 0.002) { now += (to - now) * Math.min(1, dt * 9); b.value = now; } }, () => alive);
    return { set: (v) => { to = clamp(v, 0, 1); }, remove: () => { alive = false; b.remove(); } };
  }
  /** Running words. `align` left starts at x. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, align: 'left' | 'center' = 'center'): Actor {
    const light = color === CREAM || color === GOLD;
    // Words are placed by their middle: words that start at x get a box as long as they are.
    const box = align === 'left' ? lengthOf(text, size) + size * 2 : 0;
    return this.ctx.world.spawn({ x: x + box / 2, y: y, layer: layer, text: { text: text, size: size, color: color, font: 'body', align: align, ...(box ? { width: box } : {}), ...(light ? { outline: { color: '#16202acc', width: 2 } } : {}) } });
  }
  /** Names, titles, numbers. */
  sign(x: number, y: number, text: string, size: number, color: string, layer: number): Actor {
    const zh = this.lang === 'zh' && /[^\x20-\x7e]/.test(text);
    const light = color !== INK && color !== SOFT;
    return this.ctx.world.spawn({ x: x, y: y, layer: layer, text: { text: text, size: zh ? size * 1.1 : size, color: color, font: zh ? 'sign-zh' : 'sign', align: 'center', ...(light ? { outline: { color: '#16202a', width: Math.max(2, Math.round(size / 14)) } } : {}) } });
  }
  /** Words that rise and fade. */
  float(x: number, y: number, text: string, size: number, color: string, hold = 0.5): void {
    const a = this.sign(x, y, text, size, color, L.effect + 10);
    void this.run(0.16, (k) => { a.scaleX = a.scaleY = 0.6 + 0.4 * easeOut(k); })
      .then(() => this.run(0.4, (k) => { a.y = y + 26 * k; a.alpha = 1 - k; }, hold)).then(() => a.kill());
  }

  button(o: { x: number; y: number; w: number; h: number; label: string; layer: number; tag: string; go: () => void; red?: boolean; off?: boolean; size?: number; note?: string; focus?: () => void }): Button {
    const face = this.panel(o.red ? 'ui-button-red' : 'ui-button', o.x, o.y, o.w, o.h, o.layer);
    const size = Math.min(o.size ?? 28, (o.w - 28) / Math.max(1, lengthOf(o.label, 1)));
    const words = this.text(o.x, o.y + (o.note ? o.h * 0.14 : 1), o.label, size, o.red ? CREAM : INK, o.layer + 1);
    const all = [face, words];
    if (o.note) all.push(this.text(o.x, o.y - o.h * 0.22, o.note, Math.min(19, (o.w - 24) / Math.max(1, lengthOf(o.note, 1))), o.red ? CREAM : SOFT, o.layer + 1));
    if (o.off) for (const a of all) a.alpha = 0.45;
    let busy = false;
    const go = (): void => {
      if (busy) return;
      if (o.off) { hear(this.ctx, 'nope', { volume: 0.6 }); return; }
      busy = true;
      hear(this.ctx, 'tap', { volume: 0.7 });
      void this.run(0.08, (k) => { for (const a of all) if (a.alive) a.scaleX = a.scaleY = 1 - 0.05 * Math.sin(k * Math.PI); }).then(() => { busy = false; if (face.alive) o.go(); });
    };
    const spot = this.spot({ x: o.x, y: o.y, w: o.w, h: o.h, layer: o.layer, go: go, tag: o.tag, alive: () => face.alive, focus: o.focus });
    return { all: all, spot: spot, kill: () => { for (const a of all) if (a.alive) a.kill(); } };
  }
}
export interface Button { all: Actor[]; spot: Spot; kill(): void }

/** Actors that go together, so that a panel can be cleared in one go. */
export class Heap {
  private all: { kill?(): void; remove?(): void }[] = [];
  add<T extends { kill?(): void; remove?(): void }>(a: T): T { this.all.push(a); return a; }
  clear(): void { for (const a of this.all) { if (a.kill) a.kill(); else a.remove?.(); } this.all = []; }
}

/** Somebody standing or walking: a picture, and for the company two boots that step under the coat. */
export class Figure {
  x = 0; y = 0; scale = 1; left = false; alpha = 1; lean = 0; lift = 0;
  /** 0 standing, 1 walking. */
  going = 0;
  body: Actor;
  readonly tall: number;
  private feet: Actor[] = [];
  private shadow: Actor;
  private step = 0;
  private age = (Figure.made++ * 1.7) % 6;
  private static made = 0;
  private w: number; private h: number; private k: number;
  private under: { apart: number; over: number } | null;
  alive = true;

  constructor(s: Stage, pic: string, tall: number, layer: number) {
    const size = SIZES[pic] ?? [120, 240];
    this.under = FEET[pic] ?? null;
    this.tall = tall;
    this.shadow = s.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 50, color: '#10181f55' }, layer: layer });
    if (this.under) for (let i = 0; i < 2; i++) this.feet.push(s.pic(pic.replace('h-', 'boot-'), 0, 0, layer));
    this.body = s.pic(pic, 0, 0, layer);
    this.k = tall / (size[1] + (this.under ? 34 : 0));
    this.w = size[0]; this.h = size[1];
    s.each((dt) => this.draw(dt), () => this.alive);
  }
  get width(): number { return this.w * this.k * this.scale; }
  /** The middle of the figure. */
  get mid(): number { return this.y + this.lift + (this.tall * this.scale) / 2; }
  set layer(v: number) { for (const a of [this.shadow, ...this.feet, this.body]) a.layer = v; }
  set visible(v: boolean) { for (const a of [this.shadow, ...this.feet, this.body]) a.visible = v; }

  private draw(dt: number): void {
    this.age += dt;
    const k = this.k * this.scale, side = this.left ? -1 : 1, u = this.under, turn = (this.lean * Math.PI) / 180;
    this.step += dt * 7.4 * this.going;
    // Walking lifts the body a very little; standing, it breathes.
    const rise = this.going * Math.abs(Math.sin(this.step)) * 3 * k, breath = 1 + Math.sin(this.age * 1.5) * 0.006 * (1 - this.going);
    const foot = u ? 34 * k : 0;
    const b = this.body;
    b.scaleX = k * side; b.scaleY = k * breath; b.angle = -this.lean * side; b.alpha = this.alpha;
    const mid = foot + (this.h * k * breath) / 2;
    b.x = this.x + Math.sin(turn) * mid * side;
    b.y = this.y + this.lift + rise + mid * Math.cos(turn);
    this.feet.forEach((f, i) => {
      const swing = Math.sin(this.step + i * Math.PI), up = Math.max(0, Math.cos(this.step + i * Math.PI));
      f.scaleX = k * side; f.scaleY = k; f.alpha = this.alpha;
      f.x = this.x + side * k * ((i ? 1 : -1) * u!.apart * (1 - this.going * 0.6) + swing * 24 * this.going);
      f.y = this.y + this.lift + k * (30 + up * 13 * this.going);
      f.angle = side * -swing * 12 * this.going;
    });
    const s = this.shadow;
    s.x = this.x; s.y = this.y + 3; s.scaleX = (this.w * k) / 100 * 0.8; s.scaleY = 0.16 * k; s.alpha = this.alpha * (this.lift > 4 ? 0.6 : 1);
  }
  kill(): void { this.alive = false; for (const a of [this.shadow, ...this.feet, this.body]) if (a.alive) a.kill(); }
}
