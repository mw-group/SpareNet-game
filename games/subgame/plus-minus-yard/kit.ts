// Small things every page needs: writing, pictures, buttons for finger, mouse, keys and pad, and the saved progress.
import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { ready } from './art';
import { NO_GEAR, type Gear } from './rules';
import { hear } from './sounds';
import { langOf } from './words';

export const W = 1280, H = 720;
export const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export function pic(ctx: Ctx, image: string, x: number, y: number, layer: number, size?: { width: number; height: number }): Actor { ready(ctx, [image]); return ctx.world.spawn({ x, y, image, layer, size }); }
/** Ordinary writing: cream, meant for dark ground; PAPER turns it into ink for light ground. */
export function text(ctx: Ctx, x: number, y: number, words: string, size: number, layer: number, more: Partial<TextDef> = {}): Actor {
  // The engine centres every text on its x. Writing that starts or ends at x gets a box of known width beside it.
  if (more.align === 'left' || more.align === 'right') { const width = more.width ?? 560; x += more.align === 'left' ? width / 2 : -width / 2; more = { ...more, width }; }
  return ctx.world.spawn({ x, y, layer, text: { text: words, size, color: '#fff0d2', font: 'body', ...more } });
}
export const EDGE = { color: '#2b2130', width: 4 };
export const PAPER: Partial<TextDef> = { color: '#3a2c3c' };

// ───────── Progress ─────────

export interface Saved {
  copper: number; gear: Gear;
  /** Stars per yard as three bits; how many yards are won in a row. */
  stars: number[]; won: number;
  /** Fewest shots per page of the book, 0 while open. */
  pages: number[]; night: number; chain: number; seen: string[];
}
export function load(ctx: Ctx): Saved {
  const s = ctx.save.get<Partial<Saved> | null>('yard', null) ?? {};
  return { copper: s.copper ?? 0, gear: { ...NO_GEAR, ...(s.gear ?? {}) }, stars: Array.from({ length: 15 }, (_, i) => s.stars?.[i] ?? 0), won: s.won ?? 0, pages: Array.from({ length: 30 }, (_, i) => s.pages?.[i] ?? 0), night: s.night ?? 0, chain: s.chain ?? 0, seen: s.seen ?? [] };
}
export const keep = (ctx: Ctx, s: Saved): void => ctx.save.set('yard', s);
export const bits = (n: number): number => (n & 1) + ((n >> 1) & 1) + ((n >> 2) & 1);
export const starSum = (s: Saved): number => s.stars.reduce((a, b) => a + bits(b), 0);
/** Every nine stars bring a new face for Zero and a new coat for the gun. */
export const rankOf = (s: Saved): number => Math.min(5, Math.floor(starSum(s) / 9));

// ───────── Menus ─────────

export interface Item { x: number; y: number; w: number; h: number; image?: string; label?: string; size?: number; off?: boolean; stay?: boolean; pick: () => void }
/**
 * Buttons that work by touch, mouse, keys and pad. The arrow keys go to the nearest button in that direction.
 * A picture `name` of a steel button has a second one `name_on` for the chosen state; other pages mark the choice themselves.
 */
export class Menu {
  private list: { def: Item; back: Actor; lit: Actor | null; label: Actor | null }[] = [];
  private held = 'start'; private age = 0; private gone = false;
  constructor(private ctx: Ctx, defs: Item[], public index = 0, private back?: () => void, layer = 60) {
    defs.forEach((def, i) => {
      const size = { width: def.w, height: def.h }, body = def.image ? pic(ctx, def.image, def.x, def.y, layer, size) : ctx.world.spawn({ x: def.x, y: def.y, layer, shape: { kind: 'rect', width: def.w, height: def.h, color: '#ffffff01' } });
      const lit = def.image?.startsWith('btn') ? pic(ctx, def.image + '_on', def.x, def.y, layer + 0.1, size) : null;
      const label = def.label ? text(ctx, def.x, def.y + 5, def.label, def.size ?? 26, layer + 0.2, { outline: EDGE }) : null;
      if (def.off && lit) { body.alpha = 0.55; if (label) label.alpha = 0.6; }
      body.onTap(() => { if (this.gone) return; this.index = i; this.press(); });
      this.list.push({ def, back: body, lit, label });
    });
  }
  get item(): Item | undefined { return this.list[this.index]?.def; }
  private press(): void {
    const it = this.list[this.index];
    if (!it || this.gone || this.age < 0.25) return;
    hear(this.ctx, it.def.off ? 'nope' : 'tap');
    if (it.def.stay) { it.def.pick(); return; }
    this.gone = true;
    for (const a of [it.back, it.lit, it.label]) if (a) void a.tween({ scaleX: 0.94, scaleY: 0.92 }, 0.08);
    this.ctx.time.after(0.12, () => it.def.pick());
  }
  step(dt: number): void {
    this.age += dt;
    const s = this.ctx.input.stick('move'), dx = s.x > 0.5 ? 1 : s.x < -0.5 ? -1 : 0, dy = s.y > 0.5 ? 1 : s.y < -0.5 ? -1 : 0, now = `${dx},${dy}`;
    if (now !== this.held && this.held !== 'start' && (dx || dy) && !this.gone) this.go(dx, dy);
    this.held = now;
    this.list.forEach((it, i) => { if (it.lit) it.lit.visible = i === this.index; });
    if (this.gone || this.age < 0.25) return;
    if (this.ctx.input.pressed('fire') || this.ctx.input.pressed('shoot')) this.press();
    else if (this.back && (this.ctx.input.pressed('back') || this.ctx.input.pressed('pause'))) { this.gone = true; hear(this.ctx, 'tap'); this.back(); }
  }
  private go(dx: number, dy: number): void {
    const from = this.item; if (!from) return;
    let best = -1, least = 1e9;
    this.list.forEach(({ def }, i) => { const x = def.x - from.x, y = def.y - from.y, along = x * dx + y * dy, off = Math.abs(x * dy) + Math.abs(y * dx), d = along + off * 2.2; if (i !== this.index && along > 8 && d < least) { least = d; best = i; } });
    if (best >= 0) { this.index = best; hear(this.ctx, 'tap', 0.4, 1.2); }
  }
  remove(): void { this.gone = true; for (const it of this.list) for (const a of [it.back, it.lit, it.label]) a?.kill(); this.list = []; }
}

/** The page comes up out of the dark. */
export function rise(ctx: Ctx): void { const a = ctx.world.spawn({ x: 0, y: 0, layer: 200, shape: { kind: 'rect', width: 1700, height: 1000, color: '#17112a' } }); void a.tween({ alpha: 0 }, 0.35, 'out').then(() => a.kill()); }
export const L = langOf;
/** Headings: the Chinese sign letters are only for the big title, some of them are hard to read. */
export const HEAD = { en: 'sign', ja: 'sign', zh: 'body' } as const;
/** A line of help that follows what the player holds: keys, pad or fingers. */
export function helpLine(ctx: Ctx, x: number, y: number, words: Record<'keys' | 'pad' | 'touch', string>, layer = 50): void {
  let is = '', line: Actor | null = null;
  pic(ctx, 'strip_l', x, y, layer - 0.1);
  ctx.world.spawn({ x: 0, y: 0, update() { const now = ctx.input.device; if (now === is) return; is = now; line?.kill(); line = text(ctx, x, y + 1, words[now], 25, layer); } });
}
