// One Longer, One Shorter: letters, flat plates with a hard shadow for finger, mouse, keys and gamepad, and the saved state.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { C, need } from './art';

export const W = 960, H = 540, NOTE = 206;
export const LAYER = { sky: -60, far: -50, near: -40, water: -30, cell: 0, mark: 10, boy: 20, front: 26, hud: 40, note: 50, shade: 100, sheet: 102, text: 106 };

// ───────── Saved state ─────────
export interface Day { walks: number; own: number[]; steps: number }
export interface Store {
  /** How many rivers are behind him. */
  at: number; pebbles: number; walks: number;
  /** His own stones, river by river; the fewest steps so far; rivers with a sign. */
  own: number[][]; best: number[]; dry: number[]; short: number[]; days: Record<number, Day>; seen: Record<string, boolean>; two: boolean;
}
export const load = (ctx: Ctx): Store => ({ at: 0, pebbles: 0, walks: 0, own: [], best: [], dry: [], short: [], days: {}, seen: {}, two: false, ...ctx.save.get<Partial<Store>>('walk', {}) });
export const store = (ctx: Ctx, s: Store): void => { for (let i = 0; i < 24; i++) { s.own[i] ??= []; s.best[i] ??= 0; } ctx.save.set('walk', s); };

// ───────── Letters and slabs ─────────
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    paper: { color: '#fdf3dc', color2: '#fdf3dc', radius: 18, border: { color: '#17302f', width: 4 }, edge: 7, edgeColor: '#17302f', gloss: 0, highlight: 0 },
    main: { color: '#ff5a36', color2: '#ff5a36', radius: 16, border: { color: '#17302f', width: 4 }, edge: 7, edgeColor: '#17302f', gloss: 0, highlight: 0 },
    side: { color: '#ffd02e', color2: '#ffd02e', radius: 16, border: { color: '#17302f', width: 4 }, edge: 6, edgeColor: '#17302f', gloss: 0, highlight: 0 },
    now: { color: '#ffd02e', color2: '#ffd02e', radius: 18, border: { color: '#17302f', width: 4 }, edge: 7, edgeColor: '#17302f', gloss: 0, highlight: 0 },
    off: { color: '#0e8f96', color2: '#0e8f96', radius: 18, border: { color: '#17302f', width: 4 }, edge: 0, edgeColor: '#17302f', gloss: 0, highlight: 0 },
    strip: { color: '#17302f', color2: '#17302f', radius: 22, border: { color: '#17302f', width: 2 }, edge: 0, edgeColor: '#17302f', gloss: 0, highlight: 0 },
    pick: { color: '#ffffff00', color2: '#ffffff00', radius: 20, border: { color: '#ffffff', width: 6 }, edge: 0, gloss: 0, highlight: 0 },
  },
};
export let sk: Skin;
/** Every scene starts with its own set of plates. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); }

/** Words at a place; with `room` they shrink until they fit into one line, with `width` they break into lines. */
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: Partial<TextDef> & { room?: number } = {}): Actor {
  size = Math.max(18, size); // 13 real pixels on a phone 390 wide
  const { room, ...look } = more; const l = ctx.platform.lang; 
  const a = ctx.world.spawn({ x, y, layer, text: { text, size, color, font: 'text', align: 'center', ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (!look.width && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2;
  return a;
}
interface Key { x: number; y: number; w: number; h: number; fn: () => void }

/** A page over the river. */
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
  shade(alpha = 0.55): void { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 3, height: H * 2, color: '#0b2322' }, layer: LAYER.shade })); a.alpha = 0; void a.tween({ alpha }, 0.2); }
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
    let t = write(this.ctx, 0, NOTE, text, 24, '#fdf3dc', LAYER.note + 2);
    if (t.width > 590) { t.kill(); t = write(this.ctx, 0, NOTE, text, 22, '#fdf3dc', LAYER.note + 2, { width: 590 }); }
    const p = sk.panel({ x: 0, y: t.y, width: Math.min(640, t.width + 50), height: t.height + 16, style: 'strip', layer: LAYER.note });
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
