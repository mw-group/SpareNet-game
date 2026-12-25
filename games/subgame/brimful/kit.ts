// The tools of the scenes: colours, layers, words, buttons and their focus. Everything on the screen can be pressed with a
// finger or the mouse, or reached with the arrow keys or a gamepad's stick.

import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type ButtonStyle, type Face, type Skin } from '../../../engine/api/skin';
import { hear } from './sounds';
import { WORDS, type Lang, type Line } from './words';

export const W = 1280;
export const H = 720;
export const INK = '#16302f', CREAM = '#f7f1e0', AMBER = '#e6bb45', RED = '#a8431f', SOFT = '#3f5f62';
export const Z = { back: -60, ground: -30, thing: -10, foe: 0, hero: 10, rain: 20, effect: 26, hud: 40, shade: 80, menu: 90, top: 120 };
/** Flat blocks like on a poster: no line, no gloss, only a darker foot. */
const WOOD: ButtonStyle = { color: '#c8d8d2', color2: '#c8d8d2', radius: 6, edge: 7, edgeColor: '#7f9c9a', gloss: 0, highlight: 0, text: { color: INK, size: 26 } };
const MAIN: ButtonStyle = { ...WOOD, color: '#e6bb45', color2: '#e6bb45', edgeColor: '#a87f22' };
export const PAPER: Face = { color: '#f3ecd9', color2: '#f3ecd9', radius: 6, highlight: 0 };
export const LIT: Face = { ...PAPER, color: '#f2d589', color2: '#f2d589' };
export const DEEP: Face = { ...PAPER, color: '#16302fd9', color2: '#16302fd9' };
/** The round controls of a phone: plain discs, dark enough for a wet sky and a pale wall. */
const DISC = { color: '#16302fb0', color2: '#16302fb0', edge: 0, gloss: 0, highlight: 0, border: { color: '#f3ecd9', width: 3 } };

export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const easeOut = (k: number): number => 1 - (1 - k) * (1 - k);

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

/** The same, but with lines of about the same length, so that no single letter is left over. */
export function even(text: string, size: number, width: number): string {
  const t = wrap(text, size, width), n = t.split('\n').length; if (n < 2 || text.includes('\n')) return t;
  for (let w = (lengthOf(text, size) / n) * 1.02 + size * 0.5; w < width; w += size * 0.5) { const u = wrap(text, size, w); if (u.split('\n').length === n) return u; } return t;
}

/** Something that can be pressed, and reached with keys or a gamepad. */
export interface Spot { x: number; y: number; w: number; h: number; layer: number; go: () => void; deep: number; tag: string; alive: () => boolean; born: number; grab?: boolean }
const FRESH = 0.3;

export class Stage {
  lang: Lang;
  fx: Fx;
  sk: Skin;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: { fn: (dt: number) => void; alive: () => boolean }[] = [];
  private spots: Spot[] = [];
  /** Panels lying over each other: only what belongs to the topmost can be pressed. */
  deep = 0;
  at: Spot | null = null;
  private ring: Actor[] = [];
  private pushed = false;
  /** True while something else than a button is steered. */
  busy = false;
  onGround: ((x: number, y: number) => void) | null = null;
  onBack: (() => void) | null = null;

  constructor(readonly ctx: Ctx) {
    this.fx = fx(ctx, { layer: Z.effect, limit: 220 });
    this.sk = skin(ctx, { font: 'body', panel: PAPER, button: WOOD, buttons: { primary: MAIN }, controls: { button: { ...DISC, text: { color: CREAM, size: 30 } }, buttons: { jump: { label: WORDS.tJump }, hit: { label: WORDS.tHit }, hold: { label: WORDS.tHold, color: '#2f6f78c0', color2: '#2f6f78c0' } }, stick: { base: { color: '#16302f66', border: { color: '#f3ecd9', width: 3 } }, knob: { color: '#f3ecd9d0' } } }, dialog: { title: { color: INK, size: 34, font: 'title' }, text: { color: SOFT, size: 26 } } });
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    for (const [w, h, x, y] of [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]) { const a = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: w ? 100 : 4, height: h ? 100 : 4, color: AMBER, radius: 2 }, layer: Z.top }); a.state.side = [x, y]; a.visible = false; this.ring.push(a); }
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => this.tick(dt) });
  }

  say(key: string, value: string | number = ''): string { return this.line(WORDS[key]).replace('#', String(value)); }
  line(l: Line): string { return l[this.lang]; }

  each(fn: (dt: number) => void, alive: () => boolean = () => true): void { this.tickers.push({ fn: fn, alive: alive }); }
  /** Calls fn with 0 to 1 over `span` seconds. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> { return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: Math.max(0.001, span), fn: fn, done: done }); }); }
  wait(seconds: number): Promise<void> { return this.run(seconds, () => undefined); }

  private tick(dt: number): void {
    this.tickers = this.tickers.filter((t) => t.alive());
    for (const t of this.tickers) t.fn(dt);
    const playing = this.anims;
    this.anims = [];
    for (const a of playing) { if (a.wait > 0) a.wait -= dt; else { a.t = Math.min(1, a.t + dt / a.span); a.fn(a.t); } if (a.t >= 1) a.done(); else this.anims.push(a); }
    this.press();
  }

  // ───────── pressing ─────────
  spot(s: { x: number; y: number; w: number; h: number; layer: number; go: () => void; tag?: string; alive: () => boolean; grab?: boolean }): Spot {
    const made: Spot = { ...s, tag: s.tag ?? '', deep: this.deep, born: this.ctx.time.now };
    this.spots.push(made);
    // Only so that an automatic playtest can find it.
    if (made.tag) { const mark = this.ctx.world.spawn({ x: s.x, y: s.y, tags: ['button', made.tag] }); this.each(() => { if (made.alive()) { mark.x = made.x; mark.y = made.y; } else mark.kill(); }, () => mark.alive); }
    return made;
  }
  lead(tag: string): void { this.at = this.open().filter((v) => v.tag === tag)[0] ?? null; }
  open(): Spot[] { return this.spots.filter((v) => v.deep === this.deep && v.alive()); }
  under(x: number, y: number): Spot | undefined { return this.open().filter((v) => Math.abs(x - v.x) <= v.w / 2 && Math.abs(y - v.y) <= v.h / 2).sort((a, b) => b.layer - a.layer || a.w * a.h - b.w * b.h)[0]; }

  private press(): void {
    const { input } = this.ctx, st = input.stick('walk'), push = Math.hypot(st.x, st.y) > 0.6, fresh = push && !this.pushed, young = (v: Spot): boolean => this.ctx.time.now - v.born < FRESH;
    this.pushed = push;
    const walking = this.busy && this.deep === 0;
    this.spots = this.spots.filter((v) => v.alive());
    if (this.at && !(this.at.alive() && this.at.deep === this.deep)) this.at = null;
    const p = input.pointer;
    if (p.pressed) { this.at = null; const hit = this.under(p.x, p.y); if (hit) { if (!young(hit) && !hit.grab) hit.go(); } else this.onGround?.(p.x, p.y); }
    else if (!walking && (input.pressed('jump') || input.pressed('ok'))) { const v = this.at ?? this.open().filter((q) => q.tag !== 'back')[0]; if (v && !young(v)) { this.at = v; v.go(); } }
    else if (input.pressed('menu')) this.onBack?.();
    else if (fresh && !walking) this.move(st.x, st.y);
    const v = input.device === 'touch' ? null : this.at;
    for (const r of this.ring) { r.visible = !!v; if (v) { const [x, y] = r.state.side as number[]; r.x = v.x + x * (v.w / 2 + 5); r.y = v.y + y * (v.h / 2 + 5); if (y) r.scaleX = (v.w + 14) / 100; else r.scaleY = (v.h + 14) / 100; } }
  }
  private move(dx: number, dy: number): void {
    const open = this.open();
    if (!open.length) return;
    let best = this.at ? null : (open.filter((v) => v.tag !== 'back')[0] ?? open[0]), far = 1e9;
    if (this.at) for (const v of open) { const x = v.x - this.at.x, y = v.y - this.at.y, along = x * dx + y * dy, side = Math.abs(x * dy - y * dx); if (v !== this.at && along > 12 && along + side * 2.2 < far) { far = along + side * 2.2; best = v; } }
    if (best) { this.at = best; hear(this.ctx, 'move', { volume: 0.4 }); }
  }

  // ───────── things to look at ─────────
  box(x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0): Actor { return this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w, height: h, color: color, radius: radius }, layer: layer }); }
  dot(x: number, y: number, r: number, color: string, layer: number): Actor { return this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'circle', radius: r, color: color }, layer: layer }); }
  panel(x: number, y: number, w: number, h: number, layer: number, style: Face = PAPER): Actor { return this.sk.panel({ x: x, y: y, width: w, height: h, layer: layer, style: style }); }
  /** `align` left starts at x; `width` breaks the lines; `room` keeps space for words that change. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center'; width?: number; font?: string; dark?: boolean; room?: number } = {}): Actor {
    const t = o.width ? even(text, size, o.width) : text, long = Math.max(...t.split('\n').map((l) => lengthOf(l, size))), box = o.room ?? (o.align === 'left' ? long * 1.1 + size : 0), light = color === CREAM;
    return this.ctx.world.spawn({ x: o.align === 'left' ? x + box / 2 : x, y: y, layer: layer, text: { text: t, size: size, color: color, font: o.font ?? 'body', align: o.align ?? 'center', ...(box ? { width: box } : {}), ...(light && !o.dark ? { shadow: { color: '#16302f99', dy: -2, blur: 1 } } : {}) } });
  }
  sign(x: number, y: number, text: string, size: number, color: string, layer: number): Actor { return this.text(x, y, text, size, color, layer, { font: 'title' }); }
  float(x: number, y: number, text: string, size: number, color: string, hold = 0.6): void {
    const a = this.ctx.world.spawn({ x: x, y: y, layer: Z.effect + 10, text: { text: text, size: size, color: color, font: 'body', outline: { color: '#16302f', width: 5 } } });
    void this.run(0.5, (k) => { a.y = y + 30 * k; a.alpha = 1 - k; }, hold).then(() => a.kill());
  }
  button(o: { x: number; y: number; w: number; h: number; label: string; layer: number; tag: string; go: () => void; main?: boolean; off?: boolean; size?: number; icon?: string; note?: string }): Button {
    const face = this.sk.panel({ x: o.x, y: o.y, width: o.w, height: o.h, layer: o.layer, style: o.main ? MAIN : WOOD }), room = o.w - 40;
    const words = this.text(o.x, o.y + (o.note ? o.h * 0.15 : 2), o.label, Math.min(o.size ?? 28, room / Math.max(1, lengthOf(o.label, 1))), INK, o.layer + 1), all = [face, words];
    if (o.note) all.push(this.text(o.x, o.y - o.h * 0.2, o.note, Math.min(24, room / Math.max(1, lengthOf(o.note, 1))), INK, o.layer + 1));
    if (o.off) for (const a of all) a.alpha = 0.5;
    let busy = false;
    const go = (): void => {
      if (busy) return;
      if (o.off) { hear(this.ctx, 'nope', { volume: 0.5 }); return; }
      busy = true; hear(this.ctx, 'tap', { volume: 0.6 });
      const y = all.map((a) => a.y);
      void this.run(0.1, (k) => { all.forEach((a, i) => { if (a.alive) a.y = y[i] - 4 * Math.sin(k * Math.PI); }); }).then(() => { busy = false; if (face.alive) o.go(); });
    };
    const spot = this.spot({ x: o.x, y: o.y, w: o.w, h: Math.max(o.h, 64), layer: o.layer, go: go, tag: o.tag, alive: () => face.alive });
    return { all: all, spot: spot, kill: () => { for (const a of all) if (a.alive) a.kill(); } };
  }
  /** A question or a word over everything; resolves to the button pressed. */
  ask(title: string, text: string, labels: string[], back = labels.length - 1): Promise<number> {
    return new Promise((done) => {
      const h = new Heap(), was = this.onBack, t = even(text, 34, 540), rows = t.split('\n').length, tall = 236 + rows * 47 + (labels.length - 1) * 86, end = (i: number): void => { h.clear(); this.deep--; this.onBack = was; done(i); };
      this.deep++;
      this.onBack = () => end(back);
      h.add(this.box(0, 0, 2400, 2400, '#0e2120c0', Z.shade)); h.add(this.panel(0, 0, 640, tall, Z.menu));
      h.add(this.text(0, tall / 2 - 58, title, Math.min(42, 540 / lengthOf(title, 1)), INK, Z.menu + 1)); h.add(this.text(0, tall / 2 - 104 - rows * 23.5, t, 34, INK, Z.menu + 1));
      labels.forEach((l, i) => h.add(this.button({ x: 0, y: -tall / 2 + 58 + (labels.length - 1 - i) * 86, w: 440, h: 76, size: 34, label: l, main: i === 0, layer: Z.menu + 2, tag: 'ask' + i, go: () => end(i) })));
      this.lead('ask0');
    });
  }
}
export interface Button { all: Actor[]; spot: Spot; kill(): void }
/** Actors that go together, so that a panel can be cleared in one go. */
export class Heap {
  private all: { kill?(): void; remove?(): void }[] = [];
  add<T extends { kill?(): void; remove?(): void }>(a: T): T { this.all.push(a); return a; }
  clear(): void { for (const a of this.all) { if (a.kill) a.kill(); else a.remove?.(); } this.all = []; }
}
