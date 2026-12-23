// Seven Keys Till Dawn, the tools of the flat screen: words, letters, buttons, panels, animation.

import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Skin } from '../../../engine/api/skin';
import { BROWN, CREAM, EDGE_COLOR, GOLD, H, INK, SIZES, STYLE, W } from './look';
import { pick, WORDS, type Lang, type Line } from './words';

/** What is written on paper has no outline. */
const PAPER = [INK, BROWN];
export type Kind = 'green' | 'rose' | 'cream';
export const L = { fx: 10, hud: 30, shade: 80, panel: 90 };
export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const ease = (k: number): number => 1 - (1 - k) * (1 - k);

/** What the player set for himself, kept on the device. */
export interface Prefs { turn: number; bob: boolean }
export const prefsOf = (ctx: Ctx): Prefs => ctx.save.get<Prefs>('prefs', { turn: 1, bob: false });

export class Screen {
  readonly ctx: Ctx;
  readonly lang: Lang;
  readonly fx: Fx;
  readonly skin: Skin;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: ((dt: number) => void)[] = [];
  /** The buttons on the screen, for a gamepad. */
  private spots: { face: Actor; tag: string; deep: number; ring: number; go: () => void }[] = [];
  private at: Actor | null = null;
  private ring: Actor;
  private held = true;
  /** A scene of buttons alone: arrows and Enter walk over them from the start. In play they belong to an open panel only. */
  menus = false;
  /** Only the mouse was used lately, so the frame stays away. */
  private mouse = false;
  /** Seconds since these buttons came up: whoever is still hammering a key must not press one at once. */
  private calm = 0;
  private many = 0;
  /** Seconds since the topmost panel came up. */
  private up = 0;
  private topmost = -99;

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    this.fx = fx(ctx, { layer: L.fx, limit: 160 });
    this.skin = skin(ctx, STYLE);
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    this.ring = this.box(0, 0, 100, 100, GOLD, 0, 20);
    this.ring.visible = false;
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => { this.walk(dt); this.tick(dt); } });
  }

  /** The key that does things, for whatever the player holds; a phone has a button with its name on it. */
  key(): string { const d = this.ctx.input.device; return d === 'touch' ? '' : d === 'pad' ? 'A' : 'E'; }
  say(key: string, value: string | number = ''): string { return this.pick(WORDS[key]).replace('#', String(value)); }
  pick(line: Line): string { return pick(line, this.lang); }
  each(fn: (dt: number) => void): void { this.tickers.push(fn); }
  /** Calls fn with 0 to 1 over `span` seconds. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> { return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: span, fn: fn, done: done }); }); }
  /** The stick or the arrow keys walk from button to button, A or Enter presses. Only the topmost panel counts. */
  private walk(dt: number): void {
    const input = this.ctx.input, st = input.stick('move');
    const push = Math.hypot(st.x, st.y) > 0.6, pad = input.device === 'pad';
    this.spots = this.spots.filter((b) => b.face.alive);
    const top = Math.max(-99, ...this.spots.map((b) => b.deep)), open = this.spots.filter((b) => b.deep === top);
    if (!open.some((b) => b.face === this.at)) { this.at = null; this.calm = 0; }
    if (open.length !== this.many) { this.many = open.length; this.calm = 0; }
    this.calm += dt;
    if (top !== this.topmost) { this.topmost = top; this.up = 0; }
    this.up += dt;
    const press = pad ? input.pressed('use') && this.up > 0.25 : input.pressed('ok') && this.calm > 0.4;
    const fresh = push && !this.held;
    this.held = push;
    if (input.pointer.pressed) this.mouse = true; else if (push || press) this.mouse = false;
    if ((this.menus || (top >= L.panel && this.up > 0.3)) && input.pressed('out')) { open.find((b) => b.tag === 'back')?.go(); return; }
    const keys = input.device === 'keys' && !this.mouse && (this.menus || top >= L.panel);
    if (!open.length || !(pad || keys)) { this.ring.visible = false; return; }
    if (keys && !this.at) this.at = open[0].face;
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
      if (a.wait > 0) a.wait -= dt; else { a.t = Math.min(1, a.t + dt / a.span); a.fn(a.t); }
      if (a.t >= 1) a.done(); else this.anims.push(a);
    }
  }

  pic(name: string, x: number, y: number, layer: number, scale = 1): Actor {
    const [width, height] = SIZES[name];
    return this.ctx.world.spawn({ x: x, y: y, image: name, size: { width: width * scale, height: height * scale }, layer: layer });
  }
  box(x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0): Actor { return this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w, height: h, color: color, radius: radius }, layer: layer }); }
  /** Quiet words. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, more: Partial<TextDef> = {}): Actor {
    return this.ctx.world.spawn({ x: x, y: y, layer: layer, text: { text: text, size: size, color: color, font: 'body', align: 'center', ...(PAPER.includes(color) ? {} : { outline: { color: EDGE_COLOR, width: 3 } }), ...more } });
  }
  /** Quiet words that begin at x. */
  left(x: number, y: number, text: string, size: number, color: string, layer: number, width = 520): Actor { return this.text(x + width / 2, y, text, size, color, layer, { align: 'left', width: width }); }
  /** New words, only when they really are new. */
  set(a: Actor, text: string): void { if (a.state.said === text) return; a.state.said = text; a.setText(text); }
  /** Letters like on an old hotel sign: titles, names, numbers. */
  sign(x: number, y: number, text: string, size: number, color: string, layer: number, more: Partial<TextDef> = {}): Actor {
    return this.ctx.world.spawn({ x: x, y: y, layer: layer, text: {
      text: text, size: size, color: color, font: this.font(text), align: 'center', ...(PAPER.includes(color) ? {} : { outline: { color: EDGE_COLOR, width: Math.max(3, Math.round(size / 11)) }, shadow: { color: '#000000aa', dy: -Math.max(2, Math.round(size / 18)), blur: 4 } }), ...more,
    } });
  }
  private font(text: string): string { return this.lang === 'zh' && /[^\x20-\x7e]/.test(text) ? 'sign-zh' : 'sign'; }
  /** Letters no larger than fit into this width. */
  private fit(text: string, size: number, width: number): number {
    let wide = 0;
    for (const c of text) wide += c < '\u2000' ? 0.58 : 1.02;
    return Math.min(size, width / wide);
  }

  button(x: number, y: number, w: number, h: number, label: string, kind: Kind, tag: string, layer: number, fn: () => void): Actor[] {
    const color = kind === 'cream' ? INK : CREAM, base = kind === 'green' ? STYLE.button! : { ...STYLE.button!, ...STYLE.buttons![kind] };
    const b = this.skin.button({ x: x, y: y, width: w, height: h, label: label, layer: layer, tags: ['button', tag], onTap: fn, style: { ...base, text: { ...base.text, color: color, ...(color === INK ? { outline: undefined } : {}), size: this.fit(label, h * 0.42, w - 60), font: this.font(label) } } });
    this.spots.push({ face: b.actor, tag: tag, deep: layer, ring: layer - 0.5, go: fn });
    return [b.actor];
  }
}

/** A plate over a darkened picture. Everything put on it goes when it closes. */
export class Panel {
  parts: Actor[] = [];
  private s: Screen;
  constructor(s: Screen, w: number, h: number, title: string, face: 'panel' | 'paper' = 'panel', dim = 0.62) {
    this.s = s;
    const shade = s.box(0, 0, W, H, '#07050d', L.shade);
    shade.alpha = 0;
    void s.run(0.2, (k) => { if (shade.alive) shade.alpha = dim * k; });
    this.parts.push(shade, s.skin.panel({ x: 0, y: 0, width: w, height: h, layer: L.panel, ...(face === 'paper' ? { style: 'paper' } : {}) }));
    if (title) this.sign(0, h / 2 - 78, title, 50, face === 'paper' ? INK : GOLD);
  }
  sign(x: number, y: number, text: string, size: number, color: string): Actor { const a = this.s.sign(x, y, text, size, color, L.panel + 1); this.parts.push(a); return a; }
  text(x: number, y: number, text: string, size: number, color: string, width?: number): Actor { const a = this.s.text(x, y, text, size, color, L.panel + 1, width ? { width: width } : {}); this.parts.push(a); return a; }
  left(x: number, y: number, text: string, size: number, color: string, width?: number): Actor { const a = this.s.left(x, y, text, size, color, L.panel + 1, width); this.parts.push(a); return a; }
  button(x: number, y: number, w: number, h: number, label: string, kind: Kind, tag: string, fn: () => void): void { this.parts.push(...this.s.button(x, y, w, h, label, kind, tag, L.panel + 1, fn)); }
  pic(name: string, x: number, y: number, scale = 1): Actor { const a = this.s.pic(name, x, y, L.panel + 1, scale); this.parts.push(a); return a; }
  close(): void { for (const a of this.parts) if (a.alive) a.kill(); this.parts = []; }
}
