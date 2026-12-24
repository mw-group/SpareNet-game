// Lie of the Land: letters, slabs of clay with buttons for finger, mouse, keys and gamepad, and the saved state.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { C, need } from './art';
import type { Board, House, Stamp, Tool } from './land';

export const W = 540, H = 960, NOTE = 312;
export const LAYER = { back: -60, board: -20, tile: 0, water: 8, home: 10, mark: 20, number: 30, cloud: 40, hud: 60, drag: 80, shade: 100, sheet: 102, text: 106 };

// ───────── Saved state ─────────
/** A plot that is not finished yet. */
export interface Plot { key: string; board: Board; deck: number[]; hand: number[]; cuts: number }
export interface Store {
  coins: number; at: number; own: (House | Tool)[]; best: number[]; misses: number[];
  lands: (Board | null)[]; stamps: Stamp[]; days: Record<string, number>; free: Board | null; plot: Plot | null; seen: Record<string, boolean>;
}
const FRESH: Store = { coins: 0, at: 0, own: [], best: [], misses: [], lands: [], stamps: [], days: {}, free: null, plot: null, seen: {} };
export const load = (ctx: Ctx): Store => ({ ...FRESH, best: [], misses: [], lands: [], stamps: [], own: [], days: {}, seen: {}, ...ctx.save.get<Partial<Store>>('land', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('land', s);

// ───────── Letters and slabs ─────────
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    paper: { color: '#f8eedb', color2: '#e6d6ba', radius: 34, border: { color: '#fffaf0', width: 3 }, edge: 9, edgeColor: '#a98a6c', gloss: 0, highlight: 0.4, shadow: { color: '#0d081499', dy: 10, blur: 22 } },
    main: { color: '#dd8257', color2: '#c0603c', radius: 17, border: { color: '#f3b48c', width: 2 }, edge: 8, edgeColor: '#7f3827', gloss: 0.06, shadow: { color: '#0d081466', dy: 5, blur: 8 } },
    side: { color: '#ecc367', color2: '#d9a444', radius: 17, border: { color: '#fae3a4', width: 2 }, edge: 7, edgeColor: '#8f6424', gloss: 0.06, shadow: { color: '#0d081455', dy: 4, blur: 7 } },
    quiet: { color: '#fbf3e2', color2: '#e9dabf', radius: 17, border: { color: '#fffaf0', width: 1.5 }, edge: 6, edgeColor: '#b3957a', gloss: 0, shadow: { color: '#0d081444', dy: 3, blur: 6 } },
    dim: { color: '#4a5880', color2: '#414e74', radius: 17, border: { color: '#6a78a2', width: 1.5 }, edge: 0, gloss: 0, highlight: 0 },
    pick: { color: '#fff3b400', color2: '#fff3b400', radius: 22, border: { color: '#ffe27a', width: 5 }, edge: 0, gloss: 0, highlight: 0 },
    strip: { color: '#221a30e6', color2: '#221a30e6', radius: 16, edge: 0, gloss: 0, highlight: 0 },
    shelf: { color: '#2b2440', color2: '#352c4c', radius: 24, border: { color: '#5a4c74', width: 2 }, edge: 0, gloss: 0, highlight: 0 },
    bar: { color: '#8fae52', color2: '#7a9a42', radius: 9, edge: 0, gloss: 0.1, highlight: 0 }, bed: { color: '#1b1428aa', color2: '#1b1428aa', radius: 9, edge: 0, gloss: 0, highlight: 0 },
  },
};
export let sk: Skin;
/** Every scene starts with its own set of plates. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); }

/** Words at a place; with `room` they shrink until they fit into one line, with `width` they break into lines. */
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: Partial<TextDef> & { room?: number } = {}): Actor {
  size = Math.max(18, size); // 13 real pixels on a phone 390 wide
  const { room, ...look } = more, a = ctx.world.spawn({ x, y, layer, text: { text, size, color, font: 'text', align: 'center', ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (!look.width && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2;
  return a;
}
interface Key { x: number; y: number; w: number; h: number; fn: () => void }

/** A sheet of clay over the land. */
export class Sheet {
  private all: { kill(): void }[] = [];
  private keys: Key[] = [];
  private mark: Actor | null = null;
  private at = 0; private held = true; private age = 0; private dead = false;
  readonly ctx: Ctx;
  back: (() => void) | null = null;
  tick: ((dt: number) => void) | null = null;
  constructor(ctx: Ctx) { this.ctx = ctx; }
  keep<T extends { kill(): void }>(a: T): T { this.all.push(a); return a; }
  shade(alpha = 0.55): void { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 3, height: H * 2, color: '#150e20' }, layer: LAYER.shade })); a.alpha = 0; void a.tween({ alpha }, 0.2); }
  panel(x: number, y: number, width: number, height: number, style = 'paper', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: LAYER.sheet + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = C.ink, more: Partial<TextDef> & { room?: number } = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, LAYER.text, more)); }
  image(x: number, y: number, image: string, width: number, height = width, lift = 0): Actor { need(this.ctx, [image]); return this.keep(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: LAYER.text + lift })); }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 23): void {
    const a = this.panel(x, y, w, h, style, 1);
    if (label) this.text(x, y + 1, label, size, style === 'main' ? '#fffaf0' : style === 'dim' ? '#dfe4f4' : C.ink, { room: w - 26, ...(style !== 'main' ? {} : { shadow: { color: '#3a2a2a66', dy: -1.5, blur: 2 } }) });
    this.key(x, y, w, h, fn, a);
  }
  key(x: number, y: number, w: number, h: number, fn: () => void, on: Actor): void {
    const k: Key = { x, y, w, h, fn };
    this.keys.push(k);
    on.onTap(() => { if (this.age > 0.2 && !this.dead) { this.at = this.keys.indexOf(k); this.press(k); } });
  }
  private press(k: Key): void { this.ctx.audio.play('tap', { volume: 0.7 }); k.fn(); }
  first(i: number): void { this.at = i; }
  get count(): number { return this.keys.length; }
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
      const k = this.keys[this.at];
      this.mark?.kill(); this.mark = sk.panel({ x: k.x, y: k.y, width: k.w + 10, height: k.h + 10, style: 'pick', layer: LAYER.sheet + 2 });
    }
    if (input.device === 'touch' && this.mark) { this.mark.kill(); this.mark = null; }
    if (this.age < 0.2) return;
    if (this.back && (input.pressed('pause') || input.pressed('slow'))) { this.ctx.audio.play('tap', { volume: 0.7 }); this.back(); return; }
    if (input.pressed('ok') && this.keys.length) this.press(this.keys[Math.min(this.at, this.keys.length - 1)]);
  }
  kill(): void { if (this.dead) return; this.dead = true; this.mark?.kill(); for (const a of this.all) a.kill(); this.all = []; }
}

/** A few words on a dark strip that leave by themselves. */
export class Notes {
  private now: Actor[] = [];
  private left = 0;
  private wait: [string, number][] = [];
  private ctx: Ctx;
  constructor(ctx: Ctx) { this.ctx = ctx; }
  /** Says something at once, or after what is being said when `later`. */
  say(text: string, seconds = 3.4, later = false): void {
    if (later && this.now.length) { this.wait.push([text, seconds]); return; }
    this.clear();
    let t = write(this.ctx, 0, NOTE, text, 23, '#fdf6e2', LAYER.hud + 9);
    if (t.width > 440) { t.kill(); t = write(this.ctx, 0, NOTE, text, 23, '#fdf6e2', LAYER.hud + 9, { width: 452 }); }
    const p = sk.panel({ x: 0, y: NOTE, width: Math.min(496, t.width + 44), height: t.height + 22, style: 'strip', layer: LAYER.hud + 8 });
    this.now = [p, t]; this.left = seconds;
    for (const a of this.now) { a.alpha = 0; void a.tween({ alpha: 1 }, 0.25); }
  }
  clear(): void { for (const a of this.now) a.kill(); this.now = []; }
  update(dt: number): void {
    if (!this.now.length) return;
    this.left -= dt;
    if (this.left < 0.35) for (const a of this.now) a.alpha = Math.max(0, this.left / 0.35);
    if (this.left <= 0) { this.clear(); const n = this.wait.shift(); if (n) this.say(n[0], n[1]); }
  }
}
