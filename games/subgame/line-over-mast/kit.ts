// Small things every page needs: writing, pictures, buttons for finger, mouse, keys and pad, and the saved progress.
import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { PITCH, ready } from './art';
import { BARE, type Own } from './rules';
import { hear } from './sounds';
import { langOf } from './words';

export const W = 1280, H = 720;
export const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
export const L = langOf, PALE = '#fbf4e0', BONE = '#efe6cf';
export { PITCH };
/** Puts numbers into a sentence. */
export const put = (s: string, n: number | string): string => s.replace('{n}', String(n));

export function pic(ctx: Ctx, image: string, x: number, y: number, layer: number, size?: { width: number; height: number }): Actor { ready(ctx, [image]); return ctx.world.spawn({ x, y, image, layer, size }); }
/** Ordinary writing: dark on boards; on dark boards give it the colour PALE. */
export function text(ctx: Ctx, x: number, y: number, words: string, size: number, layer: number, more: Partial<TextDef> = {}): Actor {
  // The engine centres every text on its x. Writing that starts or ends at x gets a box of known width beside it.
  if (more.align === 'left' || more.align === 'right') { const width = more.width ?? 560; x += more.align === 'left' ? width / 2 : -width / 2; more = { ...more, width }; }
  return ctx.world.spawn({ x, y, layer, text: { text: words, size, color: '#22201b', font: 'body', ...more } });
}
export const boxOf = (ctx: Ctx, x: number, y: number, width: number, height: number, layer: number, color: string): Actor => ctx.world.spawn({ x, y, layer, shape: { kind: 'rect', width, height, color } });
/** Largest size at which a line of so many letters fits into a width; Chinese and Japanese letters count double. */
export const fit = (words: string, width: number, most: number, least = 24): number => { let n = 0; for (const ch of words) n += ch.charCodeAt(0) > 0x2e00 ? 1.02 : 0.53; return clamp(Math.floor(width / n), least, most); };

/** How wide a line is, in half letters. */
export const wide = (words: string): number => { let n = 0; for (const ch of words) n += ch.charCodeAt(0) > 0x2e00 ? 2 : 1; return n; };

// ───────── Progress ─────────

/** A ship that is not empty yet: who is still aboard, how many tides and ropes it has taken. */
export interface Aboard { key: string; left: number[]; tide: number; shots: number; wind: number }
/** next: the wreck that is due; home: who came ashore, one bit a person; warm: faces at the fire; salt changes the weather from game to game. */
export interface Saved { next: number; done: boolean[]; star: boolean[]; old: boolean[]; home: number[]; now: Aboard | null; bank: number; own: Own; mends: number; nights: number[]; flags: number[]; warm: number[]; seen: string[]; best: { far: number; wind: number }; salt: number; ended: boolean }
export function load(ctx: Ctx): Saved {
  const s = ctx.save.get<Partial<Saved> | null>('mast', null) ?? {}, all = <V>(v: V[] | undefined, or: V): V[] => Array.from({ length: 18 }, (_, i) => v?.[i] ?? or);
  return { next: s.next ?? 0, done: all(s.done, false), star: all(s.star, false), old: all(s.old, false), home: all(s.home, 0), now: s.now ?? null, bank: s.bank ?? 0, own: { ...BARE, ...s.own }, mends: s.mends ?? 0, nights: s.nights ?? [], flags: s.flags ?? [1, 3], warm: s.warm ?? [], seen: s.seen ?? [], best: s.best ?? { far: 0, wind: 0 }, salt: s.salt ?? 0, ended: s.ended ?? false };
}
export const keep = (ctx: Ctx, s: Saved): void => ctx.save.set('mast', s);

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
      const lit = def.image?.startsWith('btn') ? pic(ctx, def.image + '_on', def.x, def.y, layer + 0.1, size) : null, label = def.label ? text(ctx, def.x, def.y + 3, def.label, def.size ?? 30, layer + 0.2, { color: PALE }) : null;
      if (def.off && lit) { body.alpha = 0.5; if (label) label.alpha = 0.7; }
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
export function rise(ctx: Ctx): void { const a = ctx.world.spawn({ x: 0, y: 0, layer: 200, shape: { kind: 'rect', width: 1900, height: 1000, color: PITCH } }); void a.tween({ alpha: 0 }, 0.3, 'out').then(() => a.kill()); }
