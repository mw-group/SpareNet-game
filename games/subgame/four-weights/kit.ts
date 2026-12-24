// Small things every page needs: writing, pictures, weights, buttons for finger, mouse, keys and pad, and the saved progress.
import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { KEY, PAPER as CREAM, ready } from './art';
import type { Guest } from './rules';
import { hear } from './sounds';
import { langOf } from './words';

export const W = 1280, H = 720, INKY = KEY, REDDISH = '#c23f26';
export const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
export const L = langOf;

export function pic(ctx: Ctx, image: string, x: number, y: number, layer: number, size?: { width: number; height: number }): Actor { ready(ctx, [image]); return ctx.world.spawn({ x, y, image, layer, size }); }
/** Ordinary writing: cream, meant for the black strips; on paper give it the colour INKY. */
export function text(ctx: Ctx, x: number, y: number, words: string, size: number, layer: number, more: Partial<TextDef> = {}): Actor {
  // The engine centres every text on its x. Writing that starts or ends at x gets a box of known width beside it.
  if (more.align === 'left' || more.align === 'right') { const width = more.width ?? 560; x += more.align === 'left' ? width / 2 : -width / 2; more = { ...more, width }; }
  return ctx.world.spawn({ x, y, layer, text: { text: words, size, color: CREAM, font: 'body', ...more } });
}
export const EDGE = { color: KEY, width: 6 };

/** Heavier iron is bigger, as iron is. */
export const sizeOf = (w: number): number => 62 + 40 * Math.cbrt(w / 30);
/** A weight: the iron and its number. */
export const iron = (ctx: Ctx, w: number, x: number, y: number, layer: number, k = 1): Actor[] => { const z = sizeOf(w) * k; return [pic(ctx, 'iron', x, y, layer, { width: z, height: z }), text(ctx, x, y - z * 0.17, String(w), z * 0.42, layer + 0.05, { font: 'num', color: '#fff3c0', outline: { color: KEY, width: 5 } })]; };
/** Board, bright board, writing. */
export const button = (ctx: Ctx, x: number, y: number, w: number, h: number, name: string, label: string, size: number, layer: number): Actor[] => [pic(ctx, name, x, y, layer, { width: w, height: h }), pic(ctx, name + '_on', x, y, layer + 0.1, { width: w, height: h }), text(ctx, x, y + 3, label, size, layer + 0.2, { outline: EDGE })];
/** Post, foot and what was bought for the scales. */
export function dress(ctx: Ctx, s: Saved, x: number, y: number, floor: number): Actor[] { const h = y - floor + 22, o = [pic(ctx, 'post', x, y - h / 2 + 24, 5, { width: 108, height: h }), pic(ctx, s.gear[2] ? 'base_wood' : 'base', x, floor + (s.gear[2] ? 14 : 8), 6)]; if (s.gear[0]) o.push(pic(ctx, 'string', x, y - 74, 7.5)); if (s.gear[1]) o.push(pic(ctx, 'hook', x, y + 48, 4.5)); if (s.gear[3]) o.push(pic(ctx, 'sparrow', x + 6, y + (s.gear[1] ? 74 : 56), 7.6, { width: 78, height: 64 })); return o; }
/** Who stands there: patient people are the old gentleman, baskets belong to four of them. */
export const faceOf = (g: Guest, i: number): number => (g.slow ? 1 : g.basket ? [0, 7][i % 2] : [2, 3, 4, 5, 6, 8, 9][(i * 5 + 2) % 7]);

// ───────── Progress ─────────

/** Per day: `top` best points, `scale` everybody right at once, `cheap` with the cheapest set, `tries` lost since the last win. `book` how 1 to 40 were weighed and `when`, `gear` bought things, `pan` which pans hang there, `asks` questions answered, `paper` scrap paper open. */
export interface Saved { money: number; won: number; top: number[]; scale: boolean[]; cheap: boolean[]; tries: number[]; book: string[]; when: string[]; gear: boolean[]; pan: number; asks: boolean[]; paper: boolean; seen: string[] }
export function load(ctx: Ctx): Saved {
  const s = ctx.save.get<Partial<Saved> | null>('stall', null) ?? {}, all = <V>(v: V[] | undefined, or: V, n = 12): V[] => Array.from({ length: n }, (_, i) => v?.[i] ?? or);
  return { money: s.money ?? 0, won: s.won ?? 0, top: all(s.top, 0), scale: all(s.scale, false), cheap: all(s.cheap, false), tries: all(s.tries, 0), book: all(s.book, '', 40), when: all(s.when, '', 40), gear: all(s.gear, false, 8), pan: s.pan ?? 0, asks: all(s.asks, false, 20), paper: s.paper ?? false, seen: s.seen ?? [] };
}
export const keep = (ctx: Ctx, s: Saved): void => ctx.save.set('stall', s);

// ───────── Menus ─────────

export interface Item { x: number; y: number; w: number; h: number; image?: string; label?: string; size?: number; off?: boolean; stay?: boolean; pick: () => void }
/** Buttons that work by touch, mouse, keys and pad. The arrow keys go to the nearest button in that direction. A board `name` has a second picture `name_on` for the chosen state. */
export class Menu {
  private list: { def: Item; back: Actor; lit: Actor | null; label: Actor | null }[] = [];
  private held = 'start'; private age = 0; private gone = false; private ctx: Ctx; private back?: () => void; index: number;
  constructor(ctx: Ctx, defs: Item[], index = 0, back?: () => void, layer = 60) {
    this.ctx = ctx; this.index = index; this.back = back;
    defs.forEach((def, i) => {
      const size = { width: def.w, height: def.h }, body = def.image ? pic(ctx, def.image, def.x, def.y, layer, size) : ctx.world.spawn({ x: def.x, y: def.y, layer, shape: { kind: 'rect', width: def.w, height: def.h, color: '#ffffff01' } });
      const lit = def.image?.startsWith('btn') ? pic(ctx, def.image + '_on', def.x, def.y, layer + 0.1, size) : null, label = def.label ? text(ctx, def.x, def.y + 3, def.label, def.size ?? 30, layer + 0.2, { outline: EDGE }) : null;
      if (def.off && lit) { body.alpha = 0.55; if (label) label.alpha = 0.6; }
      body.onTap(() => { if (this.gone) return; this.index = i; this.press(); }); this.list.push({ def, back: body, lit, label });
    });
  }
  get item(): Item | undefined { return this.list[this.index]?.def; }
  private press(): void {
    const it = this.list[this.index]; if (!it || this.gone || this.age < 0.25) return; hear(this.ctx, it.def.off ? 'nope' : 'tap'); if (it.def.stay) { it.def.pick(); return; }
    this.gone = true; for (const a of [it.back, it.lit, it.label]) if (a) void a.tween({ y: a.y - 6 }, 0.06); this.ctx.time.after(0.12, () => it.def.pick());
  }
  step(dt: number): void {
    this.age += dt; const s = this.ctx.input.stick('move'), dx = s.x > 0.5 ? 1 : s.x < -0.5 ? -1 : 0, dy = s.y > 0.5 ? 1 : s.y < -0.5 ? -1 : 0, now = `${dx},${dy}`;
    if (now !== this.held && this.held !== 'start' && (dx || dy) && !this.gone) this.go(dx, dy); this.held = now; this.list.forEach((it, i) => { if (it.lit) it.lit.visible = i === this.index; }); if (this.gone || this.age < 0.25) return;
    if (this.ctx.input.pressed('ok') || this.ctx.input.pressed('a1')) this.press(); else if (this.back && (this.ctx.input.pressed('back') || this.ctx.input.pressed('pause'))) { this.gone = true; hear(this.ctx, 'tap'); this.back(); }
  }
  private go(dx: number, dy: number): void {
    const from = this.item; if (!from) return; let best = -1, least = 1e9;
    this.list.forEach(({ def }, i) => { const x = def.x - from.x, y = def.y - from.y, along = x * dx + y * dy, d = along + (Math.abs(x * dy) + Math.abs(y * dx)) * 2.2; if (i !== this.index && along > 8 && d < least) { least = d; best = i; } });
    if (best >= 0) { this.index = best; hear(this.ctx, 'tap', 0.4, 1.2); }
  }
  remove(): void { this.gone = true; for (const it of this.list) for (const a of [it.back, it.lit, it.label]) a?.kill(); this.list = []; }
}

/** The page comes out of the dark. */
export function rise(ctx: Ctx): void { const a = ctx.world.spawn({ x: 0, y: 0, layer: 200, shape: { kind: 'rect', width: 1500, height: 900, color: KEY } }); void a.tween({ alpha: 0 }, 0.3, 'out').then(() => a.kill()); }
