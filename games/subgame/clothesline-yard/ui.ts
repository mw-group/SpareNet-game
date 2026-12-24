// Clothesline Yard: letters, printed plates with buttons for finger, mouse, keys and gamepad, and the saved state.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { C, need } from './art';
import type { Day, Good } from './yard';

export const W = 540, H = 960, NOTE = 312;
export const LAYER = { back: -60, band: -10, behind: 0, rope: 10, front: 12, say: 30, hud: 60, fly: 80, note: 90, shade: 100, sheet: 102, text: 106 };

// ───────── Saved state ─────────
export interface Store {
  coins: number; at: number; own: Good[]; best: number[]; flowers: number[]; most: number; days: Record<string, number>; day: { key: string; day: Day } | null; seen: Record<string, boolean>;
}
export const load = (ctx: Ctx): Store => ({ coins: 0, at: 0, own: [], best: [], flowers: [], most: 0, days: {}, day: null, seen: {}, ...ctx.save.get<Partial<Store>>('yard', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('yard', s);

// ───────── Letters and slabs ─────────
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    paper: { color: '#fff8e8', color2: '#fff8e8', radius: 18, border: { color: '#1f2a5a', width: 4 }, edge: 8, edgeColor: '#1f2a5a', gloss: 0, highlight: 0 },
    main: { color: '#ee4b3c', color2: '#ee4b3c', radius: 14, border: { color: '#1f2a5a', width: 3.4 }, edge: 7, edgeColor: '#1f2a5a', gloss: 0, highlight: 0 },
    side: { color: '#ffc52f', color2: '#ffc52f', radius: 14, border: { color: '#1f2a5a', width: 3.4 }, edge: 6, edgeColor: '#1f2a5a', gloss: 0, highlight: 0 },
    quiet: { color: '#ffffff', color2: '#ffffff', radius: 14, border: { color: '#1f2a5a', width: 3.2 }, edge: 5, edgeColor: '#1f2a5a', gloss: 0, highlight: 0 },
    dim: { color: '#c9d3e0', color2: '#c9d3e0', radius: 14, border: { color: '#1f2a5a', width: 2.6 }, edge: 0, edgeColor: '#1f2a5a', gloss: 0, highlight: 0 },
    blue: { color: '#a9e0f0', color2: '#a9e0f0', radius: 12, border: { color: '#1f2a5a', width: 3.2 }, edge: 0, edgeColor: '#1f2a5a', gloss: 0, highlight: 0 },
    goal: { color: '#2ba877', color2: '#2ba877', radius: 12, border: { color: '#1f2a5a', width: 3.2 }, edge: 0, edgeColor: '#1f2a5a', gloss: 0, highlight: 0 },
    pick: { color: '#ffffff00', color2: '#ffffff00', radius: 18, border: { color: '#2f7fe0', width: 6 }, edge: 0, gloss: 0, highlight: 0 },
    strip: { color: '#1f2a5a', color2: '#1f2a5a', radius: 14, edge: 0, gloss: 0, highlight: 0 },
  },
};
export let sk: Skin;
/** Every scene starts with its own set of plates. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); }

/** Words at a place; with `room` they shrink until they fit into one line, with `width` they break into lines. */
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: Partial<TextDef> & { room?: number } = {}): Actor {
  size = Math.max(18, size); // 13 real pixels on a phone 390 wide
  const { room, ...look } = more; if (ctx.platform.lang.startsWith('zh') && look.font !== 'title') { size *= 1.08; look.bold = true; }
  const a = ctx.world.spawn({ x, y, layer, text: { text, size, color, font: 'text', align: 'center', ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (!look.width && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2;
  return a;
}
interface Key { x: number; y: number; w: number; h: number; fn: () => void }

/** A printed card over the yard. */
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
  shade(alpha = 0.55): void { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 3, height: H * 2, color: '#1f2a5a' }, layer: LAYER.shade })); a.alpha = 0; void a.tween({ alpha }, 0.2); }
  panel(x: number, y: number, width: number, height: number, style = 'paper', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: LAYER.sheet + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = C.ink, more: Partial<TextDef> & { room?: number } = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, LAYER.text, more)); }
  image(x: number, y: number, image: string, width: number, height = width, lift = 0): Actor { need(this.ctx, [image]); return this.keep(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: LAYER.text + lift })); }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 23): void {
    const a = this.panel(x, y, w, h, style, 1);
    if (label) this.text(x, y + 1, label, size, style === 'main' ? '#ffffff' : C.ink, { room: w - 26 });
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
  private ctx: Ctx; private y: number;
  /** On a full wall the words come over the speech plate. */
  constructor(ctx: Ctx, high = false) { this.ctx = ctx; this.y = high ? 422 : NOTE; }
  /** Says something at once, or after what is being said when `later`. */
  say(text: string, seconds = 3.4, later = false): void {
    if (later && this.now.length) { this.wait.push([text, seconds]); return; }
    this.clear();
    let t = write(this.ctx, this.x, this.y, text, 23, '#fdf6e2', LAYER.note + 2);
    const most = this.y === NOTE ? 440 : 310; if (t.width > most) { t.kill(); t = write(this.ctx, this.x, this.y, text, this.y === NOTE ? 23 : 20, '#fdf6e2', LAYER.note + 2, { width: most }); }
    const p = sk.panel({ x: this.x, y: this.y, width: this.y === NOTE ? Math.min(496, t.width + 44) : 344, height: this.y === NOTE ? t.height + 22 : 94, style: 'strip', layer: LAYER.note });
    this.now = [p, t]; this.left = seconds;
    for (const a of this.now) { a.alpha = 0; void a.tween({ alpha: 1 }, 0.25); }
  }
  private get x(): number { return this.y === NOTE ? 0 : 26; }
  clear(): void { for (const a of this.now) a.kill(); this.now = []; }
  update(dt: number): void {
    if (!this.now.length) return;
    this.left -= dt;
    if (this.left < 0.35) for (const a of this.now) a.alpha = Math.max(0, this.left / 0.35);
    if (this.left <= 0) { this.clear(); const n = this.wait.shift(); if (n) this.say(n[0], n[1]); }
  }
}
