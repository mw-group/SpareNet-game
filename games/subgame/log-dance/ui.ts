// Last One Dry: square boards for finger, mouse, keys and gamepad, and the saved state.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { C, need } from './art';
import type { Gear } from './log';

export const W = 960, H = 540, NOTE = 172;
export const LAYER = { sky: -60, water: -50, log: -20, man: 0, hud: 30, note: 50, shade: 100, sheet: 102, text: 106 };

// ───────── Saved state ─────────
export interface Store {
  /** The rival that comes next, 0 to 16; whose hats hang on the wall; who lost two straight rounds; whose habit is known. */
  at: number; hats: boolean[]; bands: number[]; known: number[];
  /** Gear from the bank, hats given away for it, matches lost in a row, longest row with two at one screen. */
  gear: Gear[]; gave: number; fails: number; row: number; taught: boolean; slow: boolean;
  /** The rival made by hand: how often what, 0 to 10, and one habit or -1. */
  own: { mix: number[]; habit: number };
}
export const load = (ctx: Ctx): Store => ({ at: 0, hats: [], bands: [], known: [], gear: [], gave: 0, fails: 0, row: 0, taught: false, slow: false, own: { mix: [3, 4, 3], habit: -1 }, ...ctx.save.get<Partial<Store>>('hut', {}) });
export const store = (ctx: Ctx, s: Store): void => { for (let i = 0; i < 16; i++) s.hats[i] ??= false; ctx.save.set('hut', s); };

// ───────── Boards ─────────
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    page: { color: '#fdf8ea', color2: '#fdf8ea', radius: 0, border: { color: '#1b1a2e', width: 6 }, edge: 8, edgeColor: '#1b1a2e', gloss: 0, highlight: 0 },
    red: { color: '#d9453c', color2: '#d9453c', radius: 0, border: { color: '#1b1a2e', width: 5 }, edge: 8, edgeColor: '#8c2338', gloss: 0, highlight: 0 },
    yellow: { color: '#f4b83a', color2: '#f4b83a', radius: 0, border: { color: '#1b1a2e', width: 5 }, edge: 8, edgeColor: '#b8741f', gloss: 0, highlight: 0 },
    blue: { color: '#3f66b5', color2: '#3f66b5', radius: 0, border: { color: '#1b1a2e', width: 5 }, edge: 8, edgeColor: '#14465e', gloss: 0, highlight: 0 },
    side: { color: '#f5e4bd', color2: '#f5e4bd', radius: 0, border: { color: '#1b1a2e', width: 4 }, edge: 6, edgeColor: '#b8741f', gloss: 0, highlight: 0 },
    off: { color: '#e6d7b2', color2: '#e6d7b2', radius: 0, border: { color: '#c9b88f', width: 2 }, edge: 0, edgeColor: '#1b1a2e', gloss: 0, highlight: 0 },
    plate: { color: '#1b1a2e', color2: '#1b1a2e', radius: 0, border: { color: '#4fb3ac', width: 4 }, edge: 0, edgeColor: '#1b1a2e', gloss: 0, highlight: 0 },
    dark: { color: '#1b1a2e', color2: '#1b1a2e', radius: 0, border: { color: '#1b1a2e', width: 4 }, edge: 0, edgeColor: '#1b1a2e', gloss: 0, highlight: 0 },
    strip: { color: '#1b1a2e', color2: '#1b1a2e', radius: 0, border: { color: '#f4b83a', width: 4 }, edge: 0, edgeColor: '#1b1a2e', gloss: 0, highlight: 0 },
    pin: { color: '#ffffff22', color2: '#ffffff22', radius: 0, border: { color: '#f4b83a', width: 5 }, edge: 0, edgeColor: '#1b1a2e', gloss: 0, highlight: 0 },
    pick: { color: '#ffffff00', color2: '#ffffff00', radius: 0, border: { color: '#5aa350', width: 7 }, edge: 0, edgeColor: '#1b1a2e', gloss: 0, highlight: 0 },
    rule: { color: '#1b1a2e', color2: '#1b1a2e', radius: 0, edge: 0, gloss: 0, highlight: 0 },
    clear: { color: '#ffffff01', color2: '#ffffff01', radius: 0, edge: 0, gloss: 0, highlight: 0 },
  },
};
export let sk: Skin;
/** Every scene starts with its own set of plates. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); }

/** Words at a place; with `room` they shrink until they fit into one line, with `width` they break into lines. */
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: Partial<TextDef> & { room?: number } = {}): Actor {
  size = Math.max(18, size); // 13 real pixels on a phone 390 wide
  const { room, ...look } = more;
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
  shade(alpha = 0.72): void { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 3, height: H * 2, color: '#0d0c18' }, layer: LAYER.shade })); a.alpha = 0; void a.tween({ alpha }, 0.2); }
  panel(x: number, y: number, width: number, height: number, style = 'page', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: LAYER.sheet + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = C.ink, more: Partial<TextDef> & { room?: number } = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, LAYER.text, more)); }
  image(x: number, y: number, image: string, width: number, height = width, lift = 0): Actor { need(this.ctx, [image]); return this.keep(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: LAYER.text + lift })); }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 23): void {
    const a = this.panel(x, y, w, h, style, 1);
    if (label) this.text(x, y + 1, label, size, style === 'red' || style === 'blue' ? C.white : C.ink, { room: w - 26 });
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
  constructor(ctx: Ctx, y = NOTE) { this.ctx = ctx; this.y = y; }
  /** Says something at once, or after what is being said when `later`. */
  say(text: string, seconds = 3.4, later = false): void {
    if (later && this.now.length) { this.wait.push([text, seconds]); return; }
    this.clear();
    let t = write(this.ctx, 0, this.y, text, 24, '#fdf8ea', LAYER.note + 2);
    if (t.width > 560) { t.kill(); t = write(this.ctx, 0, this.y, text, 23, '#fdf8ea', LAYER.note + 2, { width: 560 }); }
    const p = sk.panel({ x: 0, y: t.y, width: Math.min(640, t.width + 50), height: t.height + 24, style: 'strip', layer: LAYER.note });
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
