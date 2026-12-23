// Market Kickabout, the tools of the flat screen: words, letters, buttons, panels, animation, and the frame that goes
// from button to button for people with a gamepad or a keyboard.

import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Skin } from '../../../engine/api/skin';
import { CREAM, EDGE_COLOR, GOLD, H, INK, SIZES, STYLE, W } from './look';
import { pick, WORDS, type Lang, type Line } from './words';

export type Kind = 'red' | 'blue' | 'wood';
export const L = { fx: 10, hud: 30, shade: 80, panel: 90 };
export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const ease = (k: number): number => 1 - (1 - k) * (1 - k);

interface Spot { x: number; y: number; w: number; h: number; layer: number; tag: string; fn: () => void; actor: Actor }

export class Screen {
  readonly ctx: Ctx;
  readonly lang: Lang;
  readonly fx: Fx;
  readonly skin: Skin;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: ((dt: number) => void)[] = [];
  private spots: Spot[] = [];
  private at: Spot | null = null;
  private frame: Actor[] = [];
  private held = 0;
  /** What going back does here: the innermost one counts. */
  backs: (() => void)[] = [];
  /** False while the sticks and buttons belong to the match. */
  browse = true;
  private fresh = false;
  /** Only the mouse was used lately, so the frame stays away. */
  private mouse = false;
  private quiet = 0;
  private longest = 0;

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    this.fx = fx(ctx, { layer: L.fx, limit: 420 });
    this.skin = skin(ctx, STYLE);
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => this.tick(dt) });
  }

  say(key: string, value: string | number = ''): string { return this.pick(WORDS[key]).replace('#', String(value)); }
  pick(line: Line): string { return pick(line, this.lang); }
  each(fn: (dt: number) => void): void { this.tickers.push(fn); }
  /** Calls fn with 0 to 1 over `span` seconds. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> { return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: span, fn: fn, done: done }); }); }
  private tick(dt: number): void {
    this.steer(dt);
    for (const fn of this.tickers) fn(dt);
    const playing = this.anims;
    this.anims = [];
    for (const a of playing) {
      if (a.wait > 0) a.wait -= dt; else { a.t = Math.min(1, a.t + dt / a.span); a.fn(a.t); }
      if (a.t >= 1) a.done(); else this.anims.push(a);
    }
  }

  // ───────── The frame ─────────
  /** Takes no key or gamepad button until a second has passed without one, at most three: whoever still hammers the shoot key at the whistle chooses nothing. */
  settle(): void { this.quiet = 1; this.longest = 3; }
  /** Left stick, cross or arrows move the frame; pass, shoot or Enter presses the button in it; run or Escape goes back. */
  private steer(dt: number): void {
    const { input } = this.ctx;
    this.spots = this.spots.filter((s) => s.actor.alive);
    if (!this.browse) { this.hideFrame(); this.at = null; this.fresh = true; return; }
    // The press that opened a panel must not also close it.
    if (this.fresh) { this.fresh = false; return; }
    const press = ['ok', 'passA', 'passB', 'shootA', 'shootB'].some((n) => input.pressed(n));
    if (this.quiet > 0 && this.longest > 0) { this.longest -= dt; this.quiet = press ? 1 : this.quiet - dt; return; }
    const top = this.spots.reduce((n, s) => Math.max(n, s.actor.visible ? s.layer : -1), -1), open = this.spots.filter((s) => s.layer === top && s.actor.visible);
    if (this.at && !open.includes(this.at)) { this.at = null; if (this.frame.length && open.length) this.focus(this.lead(open)); }
    if (input.pointer.pressed) this.mouse = true; else if (press) this.mouse = false;
    // With keys or a gamepad the frame stands on the first button from the start.
    if (!this.at && open.length && input.device !== 'touch' && !this.mouse) this.focus(this.lead(open));
    const a = input.stick('moveA'), b = input.stick('moveB'), x = a.x + b.x, y = a.y + b.y;
    if (Math.hypot(x, y) > 0.55) {
      this.mouse = false;
      this.held -= dt;
      if (this.held <= 0) {
        this.held = this.held < -0.5 ? 0.38 : 0.17;
        if (!this.at) this.focus(open[0] ?? null); else this.move(open, x, y);
      }
    } else this.held = -1;
    if (press && this.at && this.frame.length) { const s = this.at; this.ctx.audio.play('tap'); s.fn(); } else if (press && open.length) this.focus(this.at ?? open[0]);
    if (input.pressed('menu') || input.pressed('runA')) this.backs[this.backs.length - 1]?.();
    if (input.pointer.pressed) this.hideFrame();
  }
  /** Where the frame begins: on what goes on, so that Enter alone leads into a match. */
  private lead(open: Spot[]): Spot { return open.find((s) => /^(start|go-on|next|again|ok)$/.test(s.tag)) ?? open[0]; }
  private move(open: Spot[], x: number, y: number): void {
    const from = this.at!; let best: Spot | null = null, d = 1e9;
    for (const s of open) {
      if (s === from) continue;
      // Along the way counts less than aside of it.
      const l = Math.hypot(x, y), dx = s.x - from.x, dy = s.y - from.y, on = (dx * x + dy * y) / l, off = Math.abs(dx * y - dy * x) / l;
      if (on < 12 || off > on * 2.6) continue;
      const e = on + off * 2.2;
      if (e < d) { d = e; best = s; }
    }
    if (best) this.focus(best);
  }
  private hideFrame(): void { for (const a of this.frame) if (a.alive) a.kill(); this.frame = []; }
  private focus(s: Spot | null): void {
    this.hideFrame(); this.at = s;
    if (!s) return;
    const w = s.w + 12, h = s.h + 12, t = 5;
    for (const [x, y, fw, fh] of [[0, h / 2, w, t], [0, -h / 2, w, t], [w / 2, 0, t, h], [-w / 2, 0, t, h]]) this.frame.push(this.box(s.x + x, s.y + y, fw + (fw > fh ? t : 0), fh, GOLD, s.layer + 1, 2));
  }

  pic(name: string, x: number, y: number, layer: number, scale = 1): Actor {
    const [width, height] = SIZES[name];
    return this.ctx.world.spawn({ x: x, y: y, image: name, size: { width: width * scale, height: height * scale }, layer: layer });
  }
  box(x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0): Actor { return this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w, height: h, color: color, radius: radius }, layer: layer }); }
  /** Quiet words. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, more: Partial<TextDef> = {}): Actor {
    return this.ctx.world.spawn({ x: x, y: y, layer: layer, text: { text: text, size: size, color: color, font: 'body', align: 'center', ...(color === CREAM || color === GOLD ? { outline: { color: EDGE_COLOR, width: 4 } } : {}), ...more } });
  }
  /** Quiet words that begin at x. */
  left(x: number, y: number, text: string, size: number, color: string, layer: number, width = 520): Actor { return this.text(x + width / 2, y, text, size, color, layer, { align: 'left', width: width }); }
  /** New words, only when they really are new. */
  set(a: Actor, text: string): void { if (a.state.said === text) return; a.state.said = text; a.setText(text); }
  /** Letters painted broad like on a market sign: titles, names, numbers. */
  sign(x: number, y: number, text: string, size: number, color: string, layer: number, more: Partial<TextDef> = {}): Actor {
    return this.ctx.world.spawn({ x: x, y: y, layer: layer, text: {
      text: text, size: size, color: color, font: this.font(text), align: 'center', ...(color === INK ? {} : { outline: { color: EDGE_COLOR, width: Math.max(4, Math.round(size / 9)) }, shadow: { color: '#00000099', dy: -Math.max(3, Math.round(size / 14)), blur: 4 } }), ...more,
    } });
  }
  private font(text: string): string { return this.lang === 'zh' && /[^\x20-\x7e]/.test(text) ? 'sign-zh' : 'sign'; }
  /** Letters no larger than fit into this width. */
  fit(text: string, size: number, width: number): number {
    let wide = 0;
    for (const c of text) wide += c < '\u2000' ? 0.66 : 1.02;
    return Math.min(size, width / Math.max(1, wide));
  }

  button(x: number, y: number, w: number, h: number, label: string, kind: Kind, tag: string, layer: number, fn: () => void, icon?: string): Actor[] {
    const base = kind === 'wood' ? STYLE.button! : { ...STYLE.button!, ...STYLE.buttons![kind] };
    const b = this.skin.button({ x: x, y: y, width: w, height: h, label: label, layer: layer, tags: ['button', tag], onTap: fn, ...(icon ? { icon: icon, iconSize: h * 0.72 } : {}), style: { ...base, text: { ...base.text, color: CREAM, size: this.fit(label, h * 0.4, w - (icon ? h + 40 : 56)), font: this.font(label) } } });
    this.spots.push({ x: x, y: y, w: w, h: h, layer: layer, tag: tag, fn: fn, actor: b.actor });
    return [b.actor];
  }
}

/** A notice board over a darkened picture. Everything put on it goes when it closes. */
export class Panel {
  parts: Actor[] = [];
  private s: Screen;
  constructor(s: Screen, w: number, h: number, title: string, back: () => void = () => undefined) {
    this.s = s;
    s.backs.push(back);
    const shade = s.box(0, 0, W, H, '#140a10', L.shade);
    shade.alpha = 0;
    void s.run(0.2, (k) => { if (shade.alive) shade.alpha = 0.6 * k; });
    this.parts.push(shade, s.skin.panel({ x: 0, y: 0, width: w, height: h, layer: L.panel }));
    if (title) this.sign(0, h / 2 - 84, title, s.fit(title, 46, w - 150), INK);
  }
  sign(x: number, y: number, text: string, size: number, color: string): Actor { const a = this.s.sign(x, y, text, size, color, L.panel + 1); this.parts.push(a); return a; }
  text(x: number, y: number, text: string, size: number, color: string, width?: number): Actor { const a = this.s.text(x, y, text, size, color, L.panel + 1, width ? { width: width } : {}); this.parts.push(a); return a; }
  left(x: number, y: number, text: string, size: number, color: string, width?: number): void { this.parts.push(this.s.left(x, y, text, size, color, L.panel + 1, width)); }
  button(x: number, y: number, w: number, h: number, label: string, kind: Kind, tag: string, fn: () => void, icon?: string): Actor { const [a] = this.s.button(x, y, w, h, label, kind, tag, L.panel + 1, fn, icon); this.parts.push(a); return a; }
  pic(name: string, x: number, y: number, scale = 1): Actor { const a = this.s.pic(name, x, y, L.panel + 1, scale); this.parts.push(a); return a; }
  close(): void { if (!this.parts.length) return; for (const a of this.parts) if (a.alive) a.kill(); this.parts = []; this.s.backs.pop(); }
}
