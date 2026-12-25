// Small things every page needs: writing, pictures, buttons for finger, mouse, keys and pad, and the saved progress.
import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { CHALK, DUST, NIGHT, PALE, ready, ROSE, SKY, SLATE, YOLK } from './art';
import { bare, type Kit, ROLLS } from './rules';
import { hear } from './sounds';
import { langOf, type T } from './words';

export const W = 720, H = 1280;
export { CHALK, DUST, NIGHT, PALE, ROSE, SKY, SLATE, YOLK };
export const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
/** Picks the language of the player out of a triple. */
export const say = (ctx: Ctx) => { const l = langOf(ctx); return (t: T, n?: number | string): string => (n === undefined ? t[l] : t[l].replace(/\{[nx]\}/, String(n))); };
export function pic(ctx: Ctx, image: string, x: number, y: number, layer: number, size?: { width: number; height: number }): Actor { ready(ctx, [image]); return ctx.world.spawn({ x, y, image, layer, size }); }
/** Chalk writing on the board. */
export function text(ctx: Ctx, x: number, y: number, words: string, size: number, layer: number, more: Partial<TextDef> = {}): Actor {
  // The engine centres every text on its x. Writing that starts or ends at x gets a box of known width beside it.
  if (more.align === 'left' || more.align === 'right') { const width = more.width ?? 560; x += more.align === 'left' ? width / 2 : -width / 2; more = { ...more, width }; }
  return ctx.world.spawn({ x, y, layer, text: { text: words, size, color: CHALK, font: 'body', ...more } });
}
export const boxOf = (ctx: Ctx, x: number, y: number, width: number, height: number, layer: number, color: string): Actor => ctx.world.spawn({ x, y, layer, shape: { kind: 'rect', width, height, color } });
/** Largest size at which a line fits into a width; Chinese and Japanese letters count double. */
export const fit = (words: string, width: number, most: number, least = 24): number => { let n = 0; for (const ch of words) n += ch.charCodeAt(0) > 0x2e00 ? 1.02 : 0.55; return clamp(Math.floor(width / n), least, most); };

// ───────── Saved progress ─────────

/** known: photographs that were readable once. star: photographs with one more look. ends: 1 early, 2 late. */
export interface Saved { silver: number; kit: Kit; known: boolean[][]; star: boolean[]; done: number[]; still: boolean[]; guests: number; ends: number[]; tips: string[]; half: number }
export function load(ctx: Ctx): Saved { const s = ctx.save.get<Partial<Saved> | null>('darkroom', null) ?? {}; return { silver: s.silver ?? 0, kit: { ...bare(), ...s.kit }, known: ROLLS.map((r, i) => r.photos.map((_p, k) => !!s.known?.[i]?.[k])), star: ROLLS.map((_r, i) => !!s.star?.[i]), done: ROLLS.map((_r, i) => s.done?.[i] ?? 0), still: ROLLS.map((_r, i) => !!s.still?.[i]), guests: s.guests ?? 0, ends: s.ends ?? [], tips: s.tips ?? [], half: 0 }; }
export const keep = (ctx: Ctx, s: Saved): void => ctx.save.set('darkroom', s);
/** The first roll that is not solved yet, 12 when all are. */
export const nextRoll = (s: Saved): number => { const i = s.done.findIndex((d) => !d); return i < 0 ? ROLLS.length : i; };
/** True the first time a hint is asked for. */
export const once = (s: Saved, tip: string): boolean => { if (s.tips.includes(tip)) return false; s.tips.push(tip); return true; };

// ───────── Menus ─────────

export interface Item { x: number; y: number; w: number; h: number; image?: string; label?: string; size?: number; off?: boolean; stay?: boolean; pick: () => void }
/** Buttons that work by touch, mouse, keys and pad. The arrow keys go to the nearest button in that direction. A board `name` has a second picture `name_on` for the chosen state. */
export class Menu {
  private list: { def: Item; back: Actor; lit: Actor | null; label: Actor | null; bright: Actor | null }[] = [];
  private held = 'start'; private age = 0; private gone = false; private ctx: Ctx; private back?: () => void; index: number;
  constructor(ctx: Ctx, defs: Item[], index = 0, back?: () => void, layer = 60) {
    this.ctx = ctx; this.index = index; this.back = back;
    defs.forEach((def, i) => {
      const size = { width: def.w, height: def.h }, body = def.image ? pic(ctx, def.image, def.x, def.y, layer, size) : ctx.world.spawn({ x: def.x, y: def.y, layer, shape: { kind: 'rect', width: def.w, height: def.h, color: '#ffffff01' } });
      const lit = def.image ? pic(ctx, def.image + '_on', def.x, def.y, layer + 0.1, size) : null, s = def.size ?? 30, label = def.label ? text(ctx, def.x - 3, def.y + 4, def.label, s, layer + 0.2) : null, bright = def.label && def.image === 'btn' ? text(ctx, def.x - 3, def.y + 4, def.label, s, layer + 0.3, { color: YOLK }) : null;
      if (def.off) { body.alpha = 0.6; if (label) label.alpha = 0.55; } body.onTap(() => { if (this.gone) return; this.index = i; this.press(); }); this.list.push({ def, back: body, lit, label, bright });
    }); this.show();
  }
  get item(): Item | undefined { return this.list[this.index]?.def; }
  private show(): void { this.list.forEach((it, i) => { const on = i === this.index; if (it.lit) it.lit.visible = on; if (it.bright) { it.bright.visible = on; it.label!.visible = !on; } }); }
  private press(): void {
    const it = this.list[this.index]; if (!it || this.gone || this.age < 0.25) return; hear(this.ctx, it.def.off ? 'nope' : 'tap'); if (it.def.stay) { it.def.pick(); return; }
    this.gone = true; for (const a of [it.back, it.lit, it.label, it.bright]) if (a) void a.tween({ y: a.y - 6 }, 0.06); this.ctx.time.after(0.12, () => it.def.pick());
  }
  step(dt: number): void {
    this.age += dt; const s = this.ctx.input.stick('move'), dx = s.x > 0.5 ? 1 : s.x < -0.5 ? -1 : 0, dy = s.y > 0.5 ? 1 : s.y < -0.5 ? -1 : 0, now = `${dx},${dy}`;
    if (now !== this.held && this.held !== 'start' && (dx || dy) && !this.gone) this.go(dx, dy); this.held = now; this.show(); if (this.gone || this.age < 0.25) return;
    if (this.ctx.input.pressed('lift') || this.ctx.input.pressed('ok')) this.press(); else if (this.back && (this.ctx.input.pressed('back') || this.ctx.input.pressed('pause'))) { this.gone = true; hear(this.ctx, 'tap'); this.back(); }
  }
  private go(dx: number, dy: number): void {
    const from = this.item; if (!from) return; let best = -1, least = 1e9;
    this.list.forEach(({ def }, i) => { const x = def.x - from.x, y = def.y - from.y, along = x * dx + y * dy, d = along + (Math.abs(x * dy) + Math.abs(y * dx)) * 2.2; if (i !== this.index && along > 8 && d < least) { least = d; best = i; } });
    if (best >= 0) { this.index = best; hear(this.ctx, 'tap', 0.4, 1.2); }
  }
  remove(): void { this.gone = true; for (const it of this.list) for (const a of [it.back, it.lit, it.label, it.bright]) a?.kill(); this.list = []; }
}
export const button = (label: string, x: number, y: number, pick: () => void, w = 320, more: Partial<Item> = {}): Item => ({ x, y, w, h: 92, image: 'btn', label, size: fit(label, w - 48, 36, 24), pick, ...more });
export const heading = (ctx: Ctx, v: string, x = 0, y = 540, size = 64): Actor => text(ctx, x, y, v, size, 20, { font: 'title', color: CHALK });
export const steps = (ctx: Ctx, fn: (dt: number) => void): Actor => ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => fn(dt) });
/** The page comes out of the dark. */
export function rise(ctx: Ctx): void { const a = ctx.world.spawn({ x: 0, y: 0, layer: 200, shape: { kind: 'rect', width: 3000, height: 1700, color: NIGHT } }); void a.tween({ alpha: 0 }, 0.3, 'out').then(() => a.kill()); }
/** The board behind everything, also on wide screens. */
export function wall(ctx: Ctx): void { boxOf(ctx, 0, 0, 3200, 1800, -100, NIGHT); pic(ctx, 'wallboard', 0, 0, -99, { width: Math.max(1100, ctx.screen.full.width + 40), height: Math.max(1500, ctx.screen.full.height + 40) }); }
