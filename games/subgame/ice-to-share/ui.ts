// Ice to Share: letters, night-blue glass and ice buttons for finger, mouse, keys and gamepad, and the saved state.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { C, need } from './art';
import type { Kind, Look, Poly, Tool } from './ice';

export const W = 540, H = 960, NOTE = -356;
export const LAYER = { back: -60, raft: 0, beast: 4, ice: 10, line: 18, stand: 24, fog: 28, fly: 34, hud: 40, note: 50, shade: 100, sheet: 102, text: 106 };

// ───────── Saved state ─────────
export interface Store { coins: number; fish: number; at: number; own: Tool[]; just: number[]; met: Kind[]; tales: Partial<Record<Kind, number>>; album: Partial<Record<Look, Poly>>; far: number; days: Record<string, number>; seen: Record<string, boolean> }
export const load = (ctx: Ctx): Store => ({ coins: 0, fish: 0, at: 0, own: [], just: [], met: [], tales: {}, album: {}, far: 0, days: {}, seen: {}, ...ctx.save.get<Partial<Store>>('ice', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('ice', s);

// ───────── Letters and slabs ─────────
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    paper: { color: '#1b3f73f5', color2: '#122a58f5', radius: 34, border: { color: '#8fd0ee', width: 3 }, edge: 0, edgeColor: '#0a1734', gloss: 0, highlight: 0 },
    main: { color: '#ffe08a', color2: '#ffc04a', radius: 30, border: { color: '#fff4cf', width: 3 }, edge: 7, edgeColor: '#b8722a', gloss: 0, highlight: 0 },
    side: { color: '#f2fbff', color2: '#b9def3', radius: 30, border: { color: '#ffffff', width: 3 }, edge: 7, edgeColor: '#3f86b4', gloss: 0, highlight: 0 },
    quiet: { color: '#1d4a80', color2: '#1a3f72', radius: 28, border: { color: '#8fd0ee', width: 3 }, edge: 0, edgeColor: '#0a1734', gloss: 0, highlight: 0 },
    dark: { color: '#0c1f48d8', color2: '#0c1f48d8', radius: 22, border: { color: '#3f78ac', width: 2 }, edge: 0, edgeColor: '#0a1734', gloss: 0, highlight: 0 },
    row: { color: '#16336488', color2: '#16336488', radius: 22, border: { color: '#2d5688', width: 2 }, edge: 0, edgeColor: '#0a1734', gloss: 0, highlight: 0 },
    pale: { color: '#f4fbff', color2: '#d3eafa', radius: 30, border: { color: '#ffffff', width: 3 }, edge: 0, edgeColor: '#0a1734', gloss: 0, highlight: 0 },
    pick: { color: '#ffffff00', color2: '#ffffff00', radius: 32, border: { color: '#ffd36b', width: 6 }, edge: 0, gloss: 0, highlight: 0 },
    strip: { color: '#0a1a3ee8', color2: '#0a1a3ee8', radius: 24, border: { color: '#6fb6de', width: 2 }, edge: 0, gloss: 0, highlight: 0 },
  },
};
export let sk: Skin;
/** Every scene starts with its own set of plates. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); }

/** Words at a place; with `room` they shrink until they fit into one line, with `width` they break into lines. */
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: Partial<TextDef> & { room?: number } = {}): Actor {
  size = Math.max(18, size); // 13 real pixels on a phone 390 wide
  const { room, ...look } = more; const l = ctx.platform.lang; if (!look.font && !l.startsWith('ja')) { look.bold = true; if (l.startsWith('zh')) size *= 1.08; }
  const a = ctx.world.spawn({ x, y, layer, text: { text, size, color, font: 'text', align: 'center', ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (!look.width && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2;
  return a;
}
interface Key { x: number; y: number; w: number; h: number; fn: () => void }

/** A page over the sea. */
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
  shade(alpha = 0.55): void { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 3, height: H * 2, color: '#081230' }, layer: LAYER.shade })); a.alpha = 0; void a.tween({ alpha }, 0.2); }
  panel(x: number, y: number, width: number, height: number, style = 'paper', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: LAYER.sheet + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = C.ink, more: Partial<TextDef> & { room?: number } = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, LAYER.text, more)); }
  image(x: number, y: number, image: string, width: number, height = width, lift = 0): Actor { need(this.ctx, [image]); return this.keep(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: LAYER.text + lift })); }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 23): void {
    const a = this.panel(x, y, w, h, style, 1);
    if (label) this.text(x, y + 1, label, size, style === 'quiet' ? C.pale : C.ink, { room: w - 26 });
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
    let t = write(this.ctx, 0, NOTE, text, 24, '#eaf6ff', LAYER.note + 2);
    if (t.width > 450) { t.kill(); t = write(this.ctx, 0, NOTE, text, 23, '#eaf6ff', LAYER.note + 2, { width: 450 }); }
    const p = sk.panel({ x: 0, y: NOTE, width: Math.min(506, t.width + 50), height: t.height + 24, style: 'strip', layer: LAYER.note });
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
