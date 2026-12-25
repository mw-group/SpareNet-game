// Small things every page needs: writing, pictures, buttons for finger, mouse, keys and pad, and the saved progress.
import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { BROWN, GOLD, LILAC, NACRE, NIGHT, PALE, ready, SHU, UMBER } from './art';
import { bare, CHILDREN, type Kit, type Test } from './rules';
import { hear } from './sounds';
import { langOf, type T } from './words';

export const W = 1280, H = 720;
export { BROWN, GOLD, LILAC, NACRE, NIGHT, PALE, SHU, UMBER };
/** Quiet writing. */
export const DIM = '#c4a779';
export const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
/** Picks the language of the player out of a triple. */
export const say = (ctx: Ctx) => { const l = langOf(ctx); return (t: T, n?: number | string): string => (n === undefined ? t[l] : t[l].replace(/\{[nx]\}/, String(n))); };
export function pic(ctx: Ctx, image: string, x: number, y: number, layer: number, size?: { width: number; height: number }): Actor { ready(ctx, [image]); return ctx.world.spawn({ x, y, image, layer, size }); }
/** Writing in pale gold. */
export function text(ctx: Ctx, x: number, y: number, words: string, size: number, layer: number, more: Partial<TextDef> = {}): Actor {
  // The engine centres every text on its x. Writing that starts or ends at x gets a box of known width beside it.
  if (more.align === 'left' || more.align === 'right') { const width = more.width ?? 560; x += more.align === 'left' ? width / 2 : -width / 2; more = { ...more, width }; }
  return ctx.world.spawn({ x, y, layer, text: { text: words, size, color: PALE, font: 'body', ...more } });
}
export const boxOf = (ctx: Ctx, x: number, y: number, width: number, height: number, layer: number, color: string): Actor => ctx.world.spawn({ x, y, layer, shape: { kind: 'rect', width, height, color } });
/** Largest size at which a line fits into a width; Chinese and Japanese letters count double. */
export const fit = (words: string, width: number, most: number, least = 24): number => { let n = 0; for (const ch of words) n += ch.charCodeAt(0) > 0x2e00 ? 1.02 : 0.55; return clamp(Math.floor(width / n), least, most); };

// ───────── Saved progress ─────────

/** One evening on the road, so that it can be taken up again after the page was closed. */
export interface Run { kind: 'night' | 'book' | 'free'; n: number; seed: number; blocked: Test | null; /** order of the line, first behind the teacher */ line: number[]; /** next stop, and which way after the fork: 0 not chosen */ at: number; way: 0 | 1 | 2; group: 0 | 1; oil: number; marks: Record<number, number>; log: { test: Test; lit: number[]; odd: number[] }[]; talks: number; told: number[]; sweets: number; out: number[]; found: number[]; tries: number; used: number[]; changed?: boolean }
/** night: 0 to 8, 9 the last one, 10 after the end. habits: seen habits of each child. pages: diary pages. */
export interface Saved { night: number; round: number; coins: number; kit: Kit; habits: boolean[][]; pages: number[]; caught: Test | null; tips: string[]; read: boolean[]; streak: number; best: number; run: Run | null; last: { place: number; oil: number; poured: number } | null }
export function load(ctx: Ctx): Saved { const s = ctx.save.get<Partial<Saved> | null>('school', null) ?? {}; return { night: s.night ?? 0, round: s.round ?? 1, coins: s.coins ?? 0, kit: { ...bare(), ...s.kit }, habits: CHILDREN.map((_c, i) => [!!s.habits?.[i]?.[0], !!s.habits?.[i]?.[1]]), pages: CHILDREN.map((_c, i) => s.pages?.[i] ?? 0), caught: s.caught ?? null, tips: s.tips ?? [], read: Array.from({ length: 24 }, (_v, i) => !!s.read?.[i]), streak: s.streak ?? 0, best: s.best ?? 0, run: s.run ?? null, last: s.last ?? null }; }
export const keep = (ctx: Ctx, s: Saved): void => ctx.save.set('school', s);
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
      const lit = def.image ? pic(ctx, def.image + '_on', def.x, def.y, layer + 0.1, size) : null, s = def.size ?? 30, label = def.label ? text(ctx, def.x - 3, def.y + 4, def.label, s, layer + 0.2) : null, bright = def.label && def.image === 'btn' ? text(ctx, def.x - 3, def.y + 4, def.label, s, layer + 0.3, { color: '#fff6df' }) : null;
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
  remove(): void { this.gone = true; for (const it of this.list) for (const a of [it.back, it.lit, it.label, it.bright]) a?.kill(); this.list = []; }
}
export const button = (label: string, x: number, y: number, pick: () => void, w = 320, more: Partial<Item> = {}): Item => ({ x, y, w, h: 92, image: 'btn', label, size: fit(label, w - 48, 36, 24), pick, ...more });
export const heading = (ctx: Ctx, v: string, x = 0, y = 300, size = 60): Actor => text(ctx, x, y, v, size, 20, { font: 'title', color: PALE });
export const steps = (ctx: Ctx, fn: (dt: number) => void): Actor => ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => fn(dt) });
/** The page comes out of the dark. */
export function rise(ctx: Ctx): void { const a = ctx.world.spawn({ x: 0, y: 0, layer: 200, shape: { kind: 'rect', width: 3000, height: 1700, color: NIGHT } }); void a.tween({ alpha: 0 }, 0.3, 'out').then(() => a.kill()); }
/** A dark lacquer page. */
export function wall(ctx: Ctx, scene = 'st_ask', dim = 0.72): void { boxOf(ctx, 0, 0, 3200, 1800, -100, NIGHT); const k = Math.max(1, ctx.screen.full.width / 1600); pic(ctx, scene, 0, 0, -99, { width: 1600 * k, height: 900 * k }); boxOf(ctx, 0, 0, 3200, 1800, -98, NIGHT).alpha = dim; }
/** Round button of the road: picture, key action, and whether it can be used now. */
export interface Knob { name: string; x: number; y: number; r: number; act: string; on: boolean; hot: boolean; a: Actor; b: Actor; label: Actor }
export function knob(ctx: Ctx, name: string, x: number, y: number, r: number, act: string, label: string, layer = 80): Knob { const size = { width: r * 2, height: r * 2 }, a = pic(ctx, name, x, y, layer, size), b = pic(ctx, name + '_on', x, y, layer + 0.1, size); b.visible = false; return { name, x, y, r, act, on: true, hot: false, a, b, label: text(ctx, x, y + r + 13, label, 24, layer + 0.2, { color: PALE }) }; }
/** Which button was pressed in this frame. */
export function poke(ctx: Ctx, list: Knob[]): Knob | null { let hit: Knob | null = null; const q = ctx.input.pointer; for (const k of list) { k.a.alpha = k.label.alpha = k.on ? 1 : 0.35; k.b.visible = k.on && k.hot; if (k.on && ((q.pressed && Math.hypot(q.x - k.x, q.y - k.y) < k.r + 8) || ctx.input.pressed(k.act))) hit = k; } return hit; }
export const overKnob = (list: Knob[], x: number, y: number): boolean => list.some((k) => Math.hypot(x - k.x, y - k.y) < k.r + 10);
