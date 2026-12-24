// Forty-Eight Drawers: letters, paper and wooden plates for finger, mouse, keys and gamepad, and the saved state.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { C, need } from './art';
import type { Who } from './goods';
import type { Tool } from './shop';

export const W = 960, H = 540, NOTE = -244;
export const LAYER = { back: -60, wall: 0, card: 20, hud: 30, fly: 40, note: 50, shade: 100, sheet: 102, text: 106 };

// ───────── Saved state ─────────
export interface Store {
  /** The day that comes next, 0 to 20. */
  day: number; coins: number; own: Tool[]; decor: number[]; seals: number[]; told: Partial<Record<Who, number>>;
  /** What lies in each drawer, -1 for nothing; drawers with a label; the day a thing was last in hand. */
  slots: number[]; tags: number[]; last: number[];
  /** Things still to be found in the stocktaking; the wall as it was on the last three mornings. */
  count: number[]; backs: { day: number; slots: number[] }[]; swaps: number; time: number; friend: number; moves: number; labelNote: boolean;
}
export const load = (ctx: Ctx): Store => { const s = { day: 0, coins: 0, own: [], decor: [], seals: [], told: {}, slots: [], tags: [], last: [], count: [], backs: [], swaps: 3, time: 0, friend: 0, moves: 0, labelNote: false, ...ctx.save.get<Partial<Store>>('shop', {}) } as Store; while (s.slots.length < 48) s.slots.push(-1); return s; };
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('shop', s);

// ───────── Letters and slabs ─────────
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    paper: { color: '#fff3d8', color2: '#f0dcb4', radius: 5, border: { color: '#2b1a12', width: 3.4 }, edge: 0, edgeColor: '#2b1a12', gloss: 0, highlight: 0 },
    main: { color: '#d2482f', color2: '#b3331f', radius: 6, border: { color: '#2b1a12', width: 3.4 }, edge: 6, edgeColor: '#2b1a12', gloss: 0, highlight: 0 },
    side: { color: '#f6e2b6', color2: '#e0bf86', radius: 6, border: { color: '#2b1a12', width: 3.4 }, edge: 5, edgeColor: '#2b1a12', gloss: 0, highlight: 0 },
    quiet: { color: '#e8cfa0', color2: '#d9b98a', radius: 5, border: { color: '#2b1a12', width: 2.6 }, edge: 0, edgeColor: '#2b1a12', gloss: 0, highlight: 0 },
    wood: { color: '#7a4526', color2: '#5a321c', radius: 8, border: { color: '#2b1a12', width: 4.4 }, edge: 8, edgeColor: '#2b1a12', gloss: 0, highlight: 0 },
    dark: { color: '#2b1a12e8', color2: '#2b1a12e8', radius: 6, border: { color: '#8a5330', width: 2.6 }, edge: 0, edgeColor: '#2b1a12', gloss: 0, highlight: 0 },
    rule: { color: '#2b1a12', color2: '#2b1a12', radius: 1, edge: 0, gloss: 0, highlight: 0 },
    pick: { color: '#ffffff00', color2: '#ffffff00', radius: 8, border: { color: '#ffc96b', width: 6 }, edge: 0, gloss: 0, highlight: 0 },
    strip: { color: '#2b1a12f2', color2: '#2b1a12f2', radius: 6, border: { color: '#c98b52', width: 2.4 }, edge: 0, gloss: 0, highlight: 0 },
  },
};
export let sk: Skin;
/** Every scene starts with its own set of plates. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); }

/** Words at a place; with `room` they shrink until they fit into one line, with `width` they break into lines. */
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: Partial<TextDef> & { room?: number } = {}): Actor {
  size = Math.max(18, size); // 13 real pixels on a phone 390 wide
  const { room, ...look } = more; const l = ctx.platform.lang; if (!look.font && l.startsWith('zh')) size *= 1.04;
  const a = ctx.world.spawn({ x, y, layer, text: { text, size, color, font: 'text', align: 'center', ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (!look.width && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2;
  return a;
}
interface Key { x: number; y: number; w: number; h: number; fn: () => void }

/** A page over the shop. */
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
  shade(alpha = 0.55): void { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 3, height: H * 2, color: '#1a0d07' }, layer: LAYER.shade })); a.alpha = 0; void a.tween({ alpha }, 0.2); }
  panel(x: number, y: number, width: number, height: number, style = 'paper', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: LAYER.sheet + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = C.ink, more: Partial<TextDef> & { room?: number } = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, LAYER.text, more)); }
  image(x: number, y: number, image: string, width: number, height = width, lift = 0): Actor { need(this.ctx, [image]); return this.keep(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: LAYER.text + lift })); }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 23): void {
    const a = this.panel(x, y, w, h, style, 1);
    if (label) this.text(x, y + 1, label, size, style === 'main' ? C.cream : C.ink, { room: w - 26 });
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
    if (this.back && (input.pressed('pause') || input.pressed('undo'))) { this.ctx.audio.play('tap', { volume: 0.7 }); this.back(); return; }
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
    let t = write(this.ctx, 158, NOTE, text, 24, '#fff3d8', LAYER.note + 2);
    if (t.width > 450) { t.kill(); t = write(this.ctx, 158, NOTE, text, 23, '#fff3d8', LAYER.note + 2, { width: 450 }); }
    t.y = Math.max(NOTE, (t.height + 24) / 2 - 264);
    const p = sk.panel({ x: 158, y: t.y, width: Math.min(506, t.width + 50), height: t.height + 24, style: 'strip', layer: LAYER.note });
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
