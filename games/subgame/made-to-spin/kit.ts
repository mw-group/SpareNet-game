// Small things every page needs: writing, pictures, buttons for finger, mouse, keys and pad, and the saved progress.
import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { ready } from './art';
import { CORAL, INK, PAPER, SEA } from './marker';
import type { Move } from './rules';
import { hear } from './sounds';
import { langOf, type T } from './words';

export const W = 1280, H = 720;
export { CORAL, INK, PAPER, SEA };
/** Quiet writing. */
export const DIM = '#5d626e';
export const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
/** Picks the language of the player out of a triple. */
export const say = (ctx: Ctx) => { const l = langOf(ctx); return (t: T, n?: number | string): string => (n === undefined ? t[l] : t[l].replace(/\{[nx]\}/, String(n))); };
export function pic(ctx: Ctx, image: string, x: number, y: number, layer: number, size?: { width: number; height: number }): Actor { ready(ctx, [image]); return ctx.world.spawn({ x, y, image, layer, size }); }
/** Ink on paper. */
export function text(ctx: Ctx, x: number, y: number, words: string, size: number, layer: number, more: Partial<TextDef> = {}): Actor {
  // The engine centres every text on its x. Writing that starts or ends at x gets a box of known width beside it.
  if (more.align === 'left' || more.align === 'right') { const width = more.width ?? 560; x += more.align === 'left' ? width / 2 : -width / 2; more = { ...more, width }; }
  return ctx.world.spawn({ x, y, layer, text: { text: words, size, color: INK, font: 'body', ...more } });
}
export const boxOf = (ctx: Ctx, x: number, y: number, width: number, height: number, layer: number, color: string): Actor => ctx.world.spawn({ x, y, layer, shape: { kind: 'rect', width, height, color } });
/** Largest size at which a line fits into a width; Chinese and Japanese letters count double. */
export const fit = (words: string, width: number, most: number, least = 24): number => { let n = 0; for (const ch of words) n += ch.charCodeAt(0) > 0x2e00 ? 1.02 : 0.55; return clamp(Math.floor(width / n), least, most); };

// ───────── Saved progress ─────────

/** A skirt on the rail: which dance, which skirt (its number in rules.ts), which pattern. */
export interface Hung { d: number; s: number; p: number }
/** done: dances passed so far. best: points per dance. tries: the skirts rehearsed for each dance, by number. nights: evenings per dance. mine: a dance of one's own. */
export interface Saved { done: number; best: number[]; money: number; owned: number[]; rail: Hung[]; tries: number[][]; nights: number[]; last: number; dye: number; tips: string[]; ended: boolean; three: number; mine: Move[]; seasons: number[] }
export function load(ctx: Ctx): Saved { const s = ctx.save.get<Partial<Saved> | null>('mine', null) ?? {}, row = (a?: number[]): number[] => Array.from({ length: 12 }, (_v, i) => a?.[i] ?? 0); return { done: s.done ?? 0, best: row(s.best), money: s.money ?? 0, owned: s.owned ?? [], rail: s.rail ?? [], tries: Array.from({ length: 12 }, (_v, i) => s.tries?.[i] ?? []), nights: row(s.nights), last: s.last ?? 284, dye: s.dye ?? -1, tips: s.tips ?? [], ended: s.ended ?? false, three: s.three ?? 0, mine: s.mine ?? [], seasons: s.seasons ?? [] }; }
export const keep = (ctx: Ctx, s: Saved): void => ctx.save.set('mine', s);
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
      const lit = def.image ? pic(ctx, def.image + '_on', def.x, def.y, layer + 0.1, size) : null, s = def.size ?? 30, label = def.label ? text(ctx, def.x - 3, def.y + 4, def.label, s, layer + 0.2) : null, bright = def.label && (def.image === 'btn' || def.image === 'small') ? text(ctx, def.x - 3, def.y + 4, def.label, s, layer + 0.3, { color: '#ffffff' }) : null;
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
    if (this.ctx.input.pressed('ok')) this.press(); else if (this.back && (this.ctx.input.pressed('back') || this.ctx.input.pressed('pause'))) { this.gone = true; hear(this.ctx, 'tap'); this.back(); }
  }
  private go(dx: number, dy: number): void {
    const from = this.item; if (!from) return; let best = -1, least = 1e9;
    this.list.forEach(({ def }, i) => { const x = def.x - from.x, y = def.y - from.y, along = x * dx + y * dy, d = along + (Math.abs(x * dy) + Math.abs(y * dx)) * 2.2; if (i !== this.index && along > 8 && d < least) { least = d; best = i; } });
    if (best >= 0) { this.index = best; hear(this.ctx, 'tap', 0.4, 1.2); }
  }
  /** The pictures of the button at a place. */
  at(x: number, y: number): Actor[] { return this.list.filter((i) => i.def.x === x && i.def.y === y).flatMap((i) => (i.lit ? [i.back, i.lit] : [i.back])); }
  remove(): void { this.gone = true; for (const it of this.list) for (const a of [it.back, it.lit, it.label, it.bright]) a?.kill(); this.list = []; }
}
export const button = (label: string, x: number, y: number, pick: () => void, w = 320, more: Partial<Item> = {}): Item => ({ x, y, w, h: 92, image: 'btn', label, size: fit(label, w - 48, 34, 24), pick, ...more });
/** Tall, slim letters, as on the cover of a fashion magazine. */
export const TALLNESS = 0.74;
export function heading(ctx: Ctx, v: string, x = 0, y = 300, size = 60, layer = 20, color = INK, align: 'left' | 'center' = 'center'): Actor { let n = 0; for (const ch of v) n += ch.charCodeAt(0) > 0x2e00 ? 1.02 : 0.56; const a = ctx.world.spawn({ x: align === 'left' ? x + (n * size * TALLNESS) / 2 : x, y, layer, text: { text: v, size, color, font: 'title' } }); a.scaleX = TALLNESS; return a; }
export const steps = (ctx: Ctx, fn: (dt: number) => void): Actor => ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => fn(dt) });
/** The page comes out of white paper. */
export function rise(ctx: Ctx): void { const a = ctx.world.spawn({ x: 0, y: 0, layer: 200, shape: { kind: 'rect', width: 3000, height: 1700, color: PAPER } }); void a.tween({ alpha: 0 }, 0.3, 'out').then(() => a.kill()); }
/** White paper and one quick drawing behind every menu. */
export function wall(ctx: Ctx, name = 'attic'): void { boxOf(ctx, 0, 0, 3200, 1800, -100, PAPER); const k = Math.max(1, ctx.screen.full.width / 1600); pic(ctx, name, 0, 0, -99, { width: 1600 * k, height: 900 * k }); }
export const edges = (ctx: Ctx): { L: number; R: number; top: number; low: number } => { const f = ctx.screen.full, s = ctx.screen.safe; return { L: Math.max(-W / 2, -f.width / 2 + s.left), R: Math.min(W / 2, f.width / 2 - s.right), top: Math.min(H / 2 + 20, f.height / 2 - s.top), low: Math.max(-H / 2 - 20, -f.height / 2 + s.bottom) }; };
/** Round button: picture, key action, and whether it can be used now. */
export interface Knob { name: string; x: number; y: number; r: number; act: string; on: boolean; hot: boolean; a: Actor; b: Actor; label: Actor }
export function knob(ctx: Ctx, name: string, x: number, y: number, r: number, act: string, label: string, layer = 80): Knob { const size = { width: r * 2, height: r * 2 }, a = pic(ctx, name, x, y, layer, size), b = pic(ctx, name + '_on', x, y, layer + 0.1, size); b.visible = false; return { name, x, y, r, act, on: true, hot: false, a, b, label: text(ctx, x, y + r + 14, label, 24, layer + 0.2, { color: INK }) }; }
/** Which button was pressed in this frame. */
export function poke(ctx: Ctx, list: Knob[]): Knob | null { let hit: Knob | null = null; const q = ctx.input.pointer; for (const k of list) { k.a.alpha = k.label.alpha = k.on ? 1 : 0.35; k.b.visible = k.on && k.hot; if (k.on && ((q.pressed && Math.hypot(q.x - k.x, q.y - k.y) < k.r + 8) || ctx.input.pressed(k.act))) hit = k; } return hit; }
export const overKnob = (list: Knob[], x: number, y: number): boolean => list.some((k) => Math.hypot(x - k.x, y - k.y) < k.r + 10);
