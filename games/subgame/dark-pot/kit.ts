// Pot in the Dark, the tools of the scenes: layers, words, buttons, movement, the keyboard on buttons.

import type { ActionDef, Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { Art, CREAM, INK, RED } from './art';
import { hear } from './sounds';
import { pick, WORDS, type Lang, type Line } from './words';

export const W = 1400, H = 780;
export const L = { back: -30, map: 0, plate: 20, held: 60, hud: 70, shade: 100, panel: 104, top: 120 };
export const FAINT = '#7a6350';
export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const mix = (a: number, b: number, k: number): number => a + (b - a) * k;
export const easeOut = (k: number): number => 1 - (1 - k) * (1 - k);
export const easeInOut = (k: number): number => k * k * (3 - 2 * k);
export const easeBack = (k: number): number => 1 + 2.4 * Math.pow(k - 1, 3) + 1.4 * Math.pow(k - 1, 2);

export const ACTIONS: Record<string, ActionDef> = {
  move: { kind: 'stick', label: 'Move', keys: 'both' },
  ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
  pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  drop: { kind: 'button', label: 'Drop', keys: ['KeyF', 'Backspace'] },
  notes: { kind: 'button', label: 'Notes', keys: ['KeyN', 'Tab'] },
  knock: { kind: 'button', label: 'Tap', keys: ['KeyE'] },
  one: { kind: 'button', label: '1', keys: ['Digit1'] }, two: { kind: 'button', label: '2', keys: ['Digit2'] }, three: { kind: 'button', label: '3', keys: ['Digit3'] }, four: { kind: 'button', label: '4', keys: ['Digit4'] },
  five: { kind: 'button', label: '5', keys: ['Digit5'] }, six: { kind: 'button', label: '6', keys: ['Digit6'] }, seven: { kind: 'button', label: '7', keys: ['Digit7'] }, eight: { kind: 'button', label: '8', keys: ['Digit8'] },
};

interface Spot { face: Actor; tag: string; w: number; h: number; go: () => void }

export class Stage {
  readonly ctx: Ctx;
  readonly lang: Lang;
  readonly art: Art;
  readonly fx: Fx;
  /** A scene of buttons alone: the arrows choose among them even without a sheet. */
  menu = false;
  /** The button that is chosen first. */
  get first(): string { return this.lead; }
  set first(tag: string) { this.lead = tag; this.at = null; }
  private lead = '';
  /** Directions pressed anew in this frame. */
  dx = 0;
  dy = 0;
  private held = [0, 0];
  private spots: Spot[] = [];
  private at: Spot | null = null;
  private mark: Actor[] = [];
  private still = 0;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: ((dt: number) => void)[] = [];

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    this.art = new Art(ctx);
    this.fx = fx(ctx, { layer: L.held + 5, limit: 260 });
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    ctx.world.spawn({ x: 0, y: 0, update: (_s, dt) => this.tick(dt) });
  }

  say(key: string, value: string | number = ''): string { return this.pick(WORDS[key]).replace('#', String(value)); }
  pick(line: Line): string { return pick(line, this.lang); }
  each(fn: (dt: number) => void): void { this.tickers.push(fn); }
  /** Calls fn with 0 to 1 over `span` seconds. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> { return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: span, fn: fn, done: done }); }); }
  wait(span: number): Promise<void> { return this.run(span, () => undefined); }

  private tick(dt: number): void {
    const s = this.ctx.input.stick('move'), x = Math.abs(s.x) > 0.5 ? Math.sign(s.x) : 0, y = Math.abs(s.y) > 0.5 ? Math.sign(s.y) : 0;
    this.dx = x !== this.held[0] ? x : 0; this.dy = y !== this.held[1] ? y : 0;
    this.held = [x, y];
    this.keys(dt);
    for (const fn of this.tickers) fn(dt);
    const now = this.anims;
    this.anims = [];
    for (const a of now) {
      if (a.wait > 0) a.wait -= dt; else { a.t = Math.min(1, a.t + dt / a.span); a.fn(a.t); }
      if (a.t >= 1) a.done(); else this.anims.push(a);
    }
  }

  // ── Keyboard and gamepad on buttons ──
  /** The button the keys are on. */
  get focused(): string { return this.at?.tag ?? ''; }
  /** True while a sheet covers the scene. */
  get covered(): boolean { return this.spots.some((s) => s.face.alive && s.face.layer >= L.panel); }
  private keys(dt: number): void {
    const { input } = this.ctx, count = this.spots.length;
    this.spots = this.spots.filter((s) => s.face.alive);
    const over = this.spots.filter((s) => s.face.layer >= L.panel), all = over.length ? over : this.menu ? this.spots : [];
    this.still = count === this.spots.length ? this.still + dt : 0;
    if (!this.at || !all.includes(this.at)) { this.at = all.find((s) => s.tag === this.first) ?? all.find((s) => s.tag !== 'pause' && s.tag !== 'back') ?? all[0] ?? null; this.still = 0; }
    if (input.pressed('pause')) {
      const s = (over.length ? over : this.spots).find((q) => ['resume', 'ok', 'back', 'pause'].includes(q.tag));
      if (s) { s.go(); return; }
    }
    if (this.at && (this.dx || this.dy)) {
      const from = this.at.face, x = this.dx, y = x ? 0 : this.dy;
      let least = Infinity;
      for (const s of all) {
        const u = s.face.x - from.x, v = s.face.y - from.y, on = u * x + v * y, off = Math.abs(u * y) + Math.abs(v * x);
        if (on > 12 && on + 2 * off < least) { least = on + 2 * off; this.at = s; }
      }
    }
    const show = this.at && this.ctx.input.device !== 'touch' ? this.at : null;
    if (!show) { for (const m of this.mark) m.visible = false; }
    else {
      if (!this.mark.length) this.mark = [0, 1, 2, 3].map(() => this.ctx.world.spawn({ x: 0, y: 0, layer: L.top, shape: { kind: 'rect', width: 22, height: 22, color: '#ffd98a', radius: 11 } }));
      this.mark.forEach((m, i) => { m.visible = true; m.x = show.face.x + (i % 2 ? 1 : -1) * (show.w / 2 + 2); m.y = show.face.y + (i < 2 ? 1 : -1) * (show.h / 2 + 2); m.scaleX = m.scaleY = 0.8 + 0.12 * Math.sin(this.ctx.time.now * 3); });
    }
    if (this.at && this.still > 0.35 && input.pressed('ok')) this.at.go();
  }

  // ── Pictures, words, buttons ──
  pic(name: string, x: number, y: number, layer: number, scale = 1): Actor {
    const a = this.ctx.world.spawn({ x: x, y: y, image: this.art.need(name), layer: layer });
    a.scaleX = a.scaleY = scale;
    return a;
  }
  sheet(x: number, y: number, w: number, h: number, layer: number, color?: string): Actor { return this.ctx.world.spawn({ x: x, y: y, image: this.art.sheet(w, h, color), layer: layer }); }
  text(x: number, y: number, text: string, size: number, color: string, layer: number, align: 'left' | 'center' | 'right' = 'center', width?: number): Actor {
    return this.ctx.world.spawn({ x: x, y: y, layer: layer, text: { text: text, size: size, color: color, font: this.lang === 'zh' ? 'body-zh' : 'body', align: align, width: width } });
  }
  /** Large words in the lettering of the game. */
  sign(x: number, y: number, text: string, size: number, color: string, layer: number, line = '', left = 0): Actor {
    // The heavy Latin letters and digits are broad.
    if (this.lang === 'en' || /^[\x20-\x7e]*$/.test(text)) size *= 0.8;
    return this.ctx.world.spawn({ x: x + left / 2, y: y, layer: layer, text: { text: text, size: size, color: color, align: left ? 'left' : 'center', width: left || undefined, outline: line ? { color: line, width: Math.max(5, size * 0.11) } : undefined, font: this.lang === 'en' || /^[\x20-\x7e]*$/.test(text) ? 'sign' : this.lang === 'zh' && /\d/.test(text) ? 'body-zh' : this.lang === 'zh' ? 'sign-zh' : 'sign-ja' } });
  }
  /** About how wide a text comes out, in letters of size 1. */
  wide(text: string): number { let w = 0; for (const c of text) w += c < '\u2000' ? 0.56 : 1; return w; }
  /** Breaks a text into lines of nearly the same length, each at most `room` wide at the given size, at a space or after a sign. */
  fold(text: string, size: number, room: number): string {
    const en = this.lang === 'en', stop = '、。，；！？”’';
    text = text.replace(/\n/g, en ? ' ' : '');
    const all = this.wide(text) * size, n = Math.ceil(all / room), out: string[] = [];
    if (n < 2) return text;
    let line = '', done = 0;
    for (let i = 0; i < text.length; i++) {
      line += text[i];
      if (out.length >= n - 1) continue;
      const here = this.wide(line) * size, want = (all - done) / (n - out.length), sign = !en && stop.includes(text[i]);
      if (en ? text[i] !== ' ' : stop.includes(text[i + 1] ?? '-')) continue;
      // Japanese words are not cut: a line ends between a kana and what is not one.
      if (this.lang === 'ja' && !sign && here < room && !(/[\u3040-\u309f]/.test(text[i]) && !/[\u3040-\u309f\u30fc]/.test(text[i + 1] ?? 'あ'))) continue;
      // A sign a little after the even length is the better place.
      let near = false;
      if (!en && !sign) for (let j = 1; j < 5; j++) near ||= stop.includes(text[i + j] ?? '-') && here + j * size <= room * 1.12;
      if (sign ? here > want * 0.7 : here + (en ? size * 1.4 : 0) >= want && !near) { out.push(line.trim()); done += here; line = ''; }
    }
    return [...out, line.trim()].join('\n');
  }
  button(x: number, y: number, w: number, h: number, label: string, kind: string, layer: number, tag: string, fn: () => void, icon?: string): Actor[] {
    const face = this.ctx.world.spawn({ x: x, y: y, image: this.art.button(w, h, kind), layer: layer }), side = icon ? h * 0.56 : 0, room = w - 48 - (label ? side : 0);
    const size = (this.lang === 'zh' ? 1.08 : 1) * Math.min(40, h * 0.42, room / Math.max(1, ...label.split('\n').map((l) => this.wide(l)))), all = [face];
    if (icon) all.push(this.pic(icon, label ? x - Math.min(room, this.wide(label) * size) / 2 - h * 0.14 : x, y + 4, layer, label ? h / 104 : h / 80));
    if (label) all.push(this.sign(x + side / 2, y + 4, label, size, CREAM, layer));
    return this.tappable(all, tag, w, h, fn);
  }
  /** The first actor takes the tap; all give way a little. */
  tappable(all: Actor[], tag: string, w: number, h: number, fn: () => void): Actor[] {
    const face = all[0], mark = this.ctx.world.spawn({ x: face.x, y: face.y, tags: ['button', tag] }), own = all.map((a) => a.scaleX);
    let used = false;
    const press = (k: number): void => all.forEach((a, i) => { if (a.alive) a.scaleX = a.scaleY = own[i] * (1 - 0.05 * k); });
    const go = (): void => {
      if (used || !face.alive) return;
      // The engine gives a tap to the actor made last, not to the uppermost: what came up under an open sheet passes it on.
      if (face.layer < L.panel && this.covered) {
        const p = this.ctx.input.pointers[0] ?? this.ctx.input.pointer;
        this.spots.filter((s) => s.face.alive && s.face.layer >= L.panel && Math.abs(p.x - s.face.x) < s.w / 2 && Math.abs(p.y - s.face.y) < s.h / 2).pop()?.go();
        return;
      }
      used = true;
      hear(this.ctx, 'tap');
      void this.run(0.06, press).then(() => this.run(0.08, (k) => press(1 - k))).then(() => { used = false; if (face.alive) fn(); });
    };
    face.onTap(go);
    this.spots.push({ face: face, tag: tag, w: w, h: h, go: go });
    // What the keys should begin with has just come up.
    if (tag === this.lead) this.at = null;
    return [...all, mark];
  }
}

/** A sheet of paper over the scene. */
export class Panel {
  readonly parts: Actor[] = [];
  private shade: Actor;
  private s: Stage;
  constructor(s: Stage, w: number, h: number, title = '', y = 0) {
    this.s = s;
    this.shade = s.ctx.world.spawn({ x: 0, y: 0, layer: L.shade, shape: { kind: 'rect', width: 1900, height: 1100, color: '#120a07' } });
    this.shade.alpha = 0;
    // The shade also keeps taps away from what lies under it.
    this.shade.onTap(() => undefined);
    void s.run(0.2, (k) => { if (this.shade.alive) this.shade.alpha = 0.6 * k; });
    this.parts.push(s.sheet(0, y, w, h, L.panel));
    if (title) this.parts.push(s.sign(0, y + h / 2 - 62, title, Math.min(56, (w - 130) / s.wide(title)), RED, L.panel + 1));
  }
  add(...a: Actor[]): this { this.parts.push(...a); return this; }
  text(x: number, y: number, text: string, size: number, align: 'left' | 'center' = 'center', color = INK): this { return this.add(this.s.text(x, y, text, size, color, L.panel + 1, align)); }
  button(x: number, y: number, w: number, h: number, label: string, kind: string, tag: string, fn: () => void, icon?: string): this { return this.add(...this.s.button(x, y, w, h, label, kind, L.panel + 1, tag, fn, icon)); }
  close(): void {
    for (const a of this.parts) if (a.alive) a.kill();
    const s = this.shade;
    void this.s.run(0.15, (k) => { if (s.alive) s.alpha = 0.6 * (1 - k); }).then(() => { if (s.alive) s.kill(); });
  }
}
