// The Moon for a Clock: letters and cut plates for finger, mouse, keys and gamepad, and the saved state.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { C, need } from './art';
import type { Tool } from './sky';

export const W = 540, H = 960, NOTE = -118;
export const LAYER = { back: -60, path: 0, moon: 6, card: 20, hud: 30, fly: 40, note: 50, shade: 100, sheet: 102, text: 106 };

// ───────── Saved state ─────────
export interface Store {
  /** The letter that comes next, 0 to 18; stamps; what Old Ding has sent. */
  at: number; coins: number; own: Tool[];
  /** Letters with three close looks, letters carried without tools, answers read, how often each letter was tried. */
  gold: number[]; bare: number[]; news: number[]; tries: number[];
  /** Errors in minutes on the first and the last evening; sayings heard. */
  before: number[]; after: number[]; learnt: number[]; skip: boolean;
  /** South of the equator; best night round; moons seen outside. */
  down: boolean; night: number; seen: number;
}
export const load = (ctx: Ctx): Store => ({ at: 0, coins: 0, own: [], gold: [], bare: [], news: [], tries: [], before: [], after: [], learnt: [], skip: false, down: false, night: 0, seen: 0, ...ctx.save.get<Partial<Store>>('post', {}) });
export const store = (ctx: Ctx, s: Store): void => ctx.save.set('post', s);

// ───────── Letters and slabs ─────────
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    page: { color: '#10234a', color2: '#10234a', radius: 2, border: { color: '#8db4e3', width: 3.4 }, edge: 0, edgeColor: '#081022', gloss: 0, highlight: 0 },
    main: { color: '#ff7452', color2: '#ff7452', radius: 2, border: { color: '#e6eefa', width: 3.4 }, edge: 7, edgeColor: '#8f2f1c', gloss: 0, highlight: 0 },
    side: { color: '#1a3768', color2: '#1a3768', radius: 2, border: { color: '#8db4e3', width: 3 }, edge: 5, edgeColor: '#081022', gloss: 0, highlight: 0 },
    dark: { color: '#081022d8', color2: '#081022d8', radius: 2, border: { color: '#4d7bb6', width: 2 }, edge: 0, edgeColor: '#081022', gloss: 0, highlight: 0 },
    strip: { color: '#081022f4', color2: '#081022f4', radius: 2, border: { color: '#ff7452', width: 2.6 }, edge: 0, edgeColor: '#081022', gloss: 0, highlight: 0 },
    pick: { color: '#ffffff00', color2: '#ffffff00', radius: 4, border: { color: '#fff0bf', width: 6 }, edge: 0, edgeColor: '#081022', gloss: 0, highlight: 0 },
    rule: { color: '#8db4e3', color2: '#8db4e3', radius: 0, edge: 0, gloss: 0, highlight: 0 },
    clear: { color: '#ffffff01', color2: '#ffffff01', radius: 0, edge: 0, gloss: 0, highlight: 0 },
  },
};
export let sk: Skin;
/** Every scene starts with its own set of plates. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); }

/** Words at a place; with `room` they shrink until they fit into one line, with `width` they break into lines. */
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: Partial<TextDef> & { room?: number } = {}): Actor {
  size = Math.max(18, size); // 13 real pixels on a phone 390 wide
  const { room, ...look } = more; if (look.font === 'title' && size < 33) look.font = 'text'; // the hollow letters need room 
  const a = ctx.world.spawn({ x, y, layer, text: { text, size, color, font: 'text', align: 'center', ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (!look.width && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2;
  return a;
}
interface Key { x: number; y: number; w: number; h: number; fn: () => void }

/** A page over the night. */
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
  shade(alpha = 0.55): void { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 3, height: H * 2, color: '#040914' }, layer: LAYER.shade })); a.alpha = 0; void a.tween({ alpha }, 0.2); }
  panel(x: number, y: number, width: number, height: number, style = 'page', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: LAYER.sheet + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = C.pale, more: Partial<TextDef> & { room?: number } = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, LAYER.text, more)); }
  image(x: number, y: number, image: string, width: number, height = width, lift = 0): Actor { need(this.ctx, [image]); return this.keep(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: LAYER.text + lift })); }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 23): void {
    const a = this.panel(x, y, w, h, style, 1);
    if (label) this.text(x, y + 1, label, size, style === 'main' ? C.ink : C.pale, { room: w - 26 });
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
    let t = write(this.ctx, 0, NOTE, text, 24, '#e6eefa', LAYER.note + 2);
    if (t.width > 450) { t.kill(); t = write(this.ctx, 0, NOTE, text, 23, '#e6eefa', LAYER.note + 2, { width: 450 }); }
    const p = sk.panel({ x: 0, y: t.y, width: Math.min(506, t.width + 50), height: t.height + 24, style: 'strip', layer: LAYER.note });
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
