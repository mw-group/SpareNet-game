// The card kit, first half: colours, letters, plates, and pages with buttons for finger, mouse, keys and gamepad.
// klondike and spider each have their own copy of this file.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Face, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { hear } from './sounds';

export const W = 960, H = 540;
export const LAYER = { back: -50, slot: -20, card: 0, air: 300, hud: 600, shade: 700, sheet: 702, text: 706, note: 780 };
export const PAL = { cream: '#fff4d8', gold: '#ffd27a', ink: '#2b2a33', soft: '#6b6154', dark: '#0c1512' };

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };

const cut = (image: string, inset: [number, number, number, number]): Face => ({ image, inset: inset.map((v) => v * 3) as [number, number, number, number], scale: 1 / 3 });
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    paper: cut('panel', [30, 30, 30, 30]),
    main: cut('btnMain', [26, 22, 26, 22]),
    side: cut('btnSide', [26, 22, 26, 22]),
    on: { color: '#fff1c4', color2: '#ffe09a', radius: 12, border: { color: '#b98f3e', width: 2.5 }, edge: 0, gloss: 0 },
    off: { color: '#f4ead2', color2: '#eadfc4', radius: 12, border: { color: '#cdbd98', width: 1.5 }, edge: 0, gloss: 0 },
    pick: { color: '#fff7dd', radius: 16, border: { color: '#e08a1e', width: 4 }, edge: 0, gloss: 0 },
    pill: { color: '#0c1512d0', radius: 18, border: { color: '#c9a45a', width: 1.5 }, edge: 0, gloss: 0 },
    strip: { color: '#0c151270', radius: 16, edge: 0, gloss: 0, highlight: 0 },
  },
};
export let sk: Skin;
/** Every scene starts with its own set of plates. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); }

/** Words at a place; with `room` they shrink until they fit into one line, with `wrap` they break into lines instead. */
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: Partial<TextDef> & { room?: number; wrap?: number } = {}): Actor {
  const { room, wrap, ...look } = more;
  const a = ctx.world.spawn({ x, y, layer, text: { text, size, color, font: 'text', align: 'center', ...(wrap ? { width: wrap } : {}), ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (!wrap && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2;
  if (!wrap && look.align === 'right') a.x = x - (a.width * a.scaleX) / 2;
  return a;
}

interface Key { x: number; y: number; w: number; h: number; fn: () => void }

/** A sheet with words and buttons over the game. */
export class Page {
  private all: { kill(): void }[] = [];
  private keys: Key[] = [];
  private mark: Actor | null = null;
  private at = 0; private held = true; private age = 0; private dead = false;
  readonly ctx: Ctx;
  /** What Esc does; without it Esc does nothing. */
  back: (() => void) | null = null;
  /** Runs every frame while the page is open. */
  tick: ((dt: number) => void) | null = null;
  constructor(ctx: Ctx) { this.ctx = ctx; }

  keep<T extends { kill(): void }>(a: T): T { this.all.push(a); return a; }
  /** Darkens the game behind and keeps taps away from it. */
  shade(alpha = 0.62): void {
    const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 2, height: H * 2, color: PAL.dark }, layer: LAYER.shade }));
    a.alpha = 0; void a.tween({ alpha }, 0.16); a.onTap(() => undefined);
  }
  panel(x: number, y: number, width: number, height: number, style = 'paper', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: LAYER.sheet + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = PAL.ink, more: Partial<TextDef> & { room?: number; wrap?: number } = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, LAYER.text, more)); }
  image(x: number, y: number, image: string, width: number, height: number): Actor { return this.keep(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: LAYER.text })); }

  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 23): Actor {
    const a = this.panel(x, y, w, h, style, 1);
    if (label) this.text(x, y + 1, label, size, style === 'side' || style === 'pill' ? PAL.cream : PAL.ink, { room: w - 26 });
    this.key(x, y, w, h, fn, a);
    return a;
  }
  /** A row of choices, the present one bright. Choosing calls `fn` with its number. */
  choice(x: number, y: number, w: number, labels: string[], now: number, fn: (i: number) => void, h = 44): void {
    const each = w / labels.length;
    labels.forEach((l, i) => this.button(x - w / 2 + each * (i + 0.5), y, each - 8, h, l, () => fn(i), i === now ? 'on' : 'off', 20));
  }
  /** Makes a place on the page react. */
  key(x: number, y: number, w: number, h: number, fn: () => void, on: Actor): void {
    const k: Key = { x, y, w, h, fn };
    this.keys.push(k);
    on.onTap(() => { if (this.age > 0.2 && !this.dead) { this.at = this.keys.indexOf(k); this.press(k); } });
  }
  private press(k: Key): void { hear(this.ctx, 'tap', { volume: 0.6 }); k.fn(); }
  first(i: number): void { this.at = i; }
  /** Which button the keys stand on, to come back to it after the page was built anew. */
  get place(): number { return this.at; }
  get pointed(): boolean { return this.mark !== null; }

  update(dt: number): void {
    if (this.dead) return;
    this.age += dt;
    this.tick?.(dt);
    if (this.dead) return;
    const { input } = this.ctx, v = input.stick('move');
    if (Math.hypot(v.x, v.y) < 0.4) this.held = false;
    else if (!this.held && this.keys.length) {
      this.held = true;
      if (this.mark) {
        const c = this.keys[this.at], x = Math.abs(v.x) > Math.abs(v.y) ? Math.sign(v.x) : 0, y = x ? 0 : Math.sign(v.y);
        let best = -1, least = 1e9;
        this.keys.forEach((k, i) => { const dx = k.x - c.x, dy = k.y - c.y, along = dx * x + dy * y, off = Math.abs(dx * y) + Math.abs(dy * x); if (along > 8 && along + off * 2 < least) { best = i; least = along + off * 2; } });
        if (best >= 0) this.at = best;
      }
      this.point();
    }
    if (input.device === 'touch' && this.mark) { this.mark.kill(); this.mark = null; }
    if (this.age < 0.2) return;
    if (this.back && (input.pressed('pause') || input.pressed('back'))) { hear(this.ctx, 'tap', { volume: 0.6 }); this.back(); return; }
    if (input.pressed('ok') && this.keys.length) this.press(this.keys[Math.min(this.at, this.keys.length - 1)]);
  }
  /** Shows where the keys stand. */
  point(): void {
    const k = this.keys[Math.min(this.at, this.keys.length - 1)];
    this.mark?.kill();
    this.mark = k ? sk.panel({ x: k.x, y: k.y, width: k.w + 12, height: k.h + 12, style: 'pick', layer: LAYER.sheet + 0.5 }) : null;
  }
  get closed(): boolean { return this.dead; }
  kill(): void { if (this.dead) return; this.dead = true; this.mark?.kill(); for (const a of this.all) a.kill(); this.all = []; }
}

/** A few words that appear over the table and leave by themselves, or stay until `clear`. */
export class Notes {
  private now: Actor[] = [];
  private left = 0;
  private ctx: Ctx;
  constructor(ctx: Ctx) { this.ctx = ctx; }
  say(text: string, seconds = 3.2, y = -232, x = 0): void {
    this.clear();
    const t = write(this.ctx, x, y, text, 21, PAL.cream, LAYER.note + 1, { room: 640 });
    const p = sk.panel({ x, y, width: t.width * t.scaleX + 44, height: 42, style: 'pill', layer: LAYER.note });
    this.now = [p, t]; this.left = seconds;
    for (const a of this.now) { a.alpha = 0; void a.tween({ alpha: 1 }, 0.18); }
  }
  clear(): void { for (const a of this.now) a.kill(); this.now = []; }
  get open(): boolean { return this.now.length > 0; }
  update(dt: number): void {
    if (!this.now.length) return;
    this.left -= dt;
    if (this.left < 0.3) for (const a of this.now) a.alpha = Math.max(0, this.left / 0.3);
    if (this.left <= 0) this.clear();
  }
}

export const clock = (seconds: number): string => {
  const s = Math.floor(seconds), h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, two = (v: number): string => ('0' + v).slice(-2);
  return h ? `${h}:${two(m)}:${two(s % 60)}` : `${m}:${two(s % 60)}`;
};
