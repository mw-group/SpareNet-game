// Small things every page needs: writing, pictures, buttons for finger, mouse, keys and pad, and the saved progress.
import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { CREAM, INK, ready } from './art';
import { type Gear, NO_GEAR } from './rules';
import { hear } from './sounds';
import { langOf } from './words';

export const W = 1280, H = 720, RED = '#b8322a';
export const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
export const L = langOf;

export function pic(ctx: Ctx, image: string, x: number, y: number, layer: number, size?: { width: number; height: number }): Actor { ready(ctx, [image]); return ctx.world.spawn({ x, y, image, layer, size }); }
/** Ordinary writing: cream, meant for dark ground; PAPER turns it into ink for light ground. */
export function text(ctx: Ctx, x: number, y: number, words: string, size: number, layer: number, more: Partial<TextDef> = {}): Actor {
  // The engine centres every text on its x. Writing that starts or ends at x gets a box of known width beside it.
  if (more.align === 'left' || more.align === 'right') { const width = more.width ?? 560; x += more.align === 'left' ? width / 2 : -width / 2; more = { ...more, width }; }
  return ctx.world.spawn({ x, y, layer, text: { text: words, size, color: CREAM, font: 'body', ...more } });
}
export const EDGE = { color: INK, width: 6 };
export const PAPER: Partial<TextDef> = { color: '#4a2a30' };

// ───────── Progress ─────────

export interface Saved { pegs: number; gear: Gear; pattern: number; won: number; gold: boolean[]; corner: number; best: number; seen: string[] }
export function load(ctx: Ctx): Saved {
  const s = ctx.save.get<Partial<Saved> | null>('yard', null) ?? {};
  return { pegs: s.pegs ?? 0, gear: { ...NO_GEAR, ...(s.gear ?? {}) }, pattern: s.pattern ?? 0, won: s.won ?? 0, gold: Array.from({ length: 12 }, (_, i) => !!s.gold?.[i]), corner: s.corner ?? 0, best: s.best ?? 0, seen: s.seen ?? [] };
}
export const keep = (ctx: Ctx, s: Saved): void => ctx.save.set('yard', s);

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
    if (this.ctx.input.pressed('lift') || this.ctx.input.pressed('ok')) this.press(); else if (this.back && (this.ctx.input.pressed('back') || this.ctx.input.pressed('pause'))) { this.gone = true; hear(this.ctx, 'tap'); this.back(); }
  }
  private go(dx: number, dy: number): void {
    const from = this.item; if (!from) return; let best = -1, least = 1e9;
    this.list.forEach(({ def }, i) => { const x = def.x - from.x, y = def.y - from.y, along = x * dx + y * dy, d = along + (Math.abs(x * dy) + Math.abs(y * dx)) * 2.2; if (i !== this.index && along > 8 && d < least) { least = d; best = i; } });
    if (best >= 0) { this.index = best; hear(this.ctx, 'tap', 0.4, 1.2); }
  }
  remove(): void { this.gone = true; for (const it of this.list) for (const a of [it.back, it.lit, it.label]) a?.kill(); this.list = []; }
}

/** The page comes up from below the hem of the sheet. */
export function rise(ctx: Ctx): void { const a = ctx.world.spawn({ x: 0, y: 0, layer: 200, shape: { kind: 'rect', width: 1500, height: 900, color: INK } }); void a.tween({ alpha: 0 }, 0.3, 'out').then(() => a.kill()); }
/** A line of help that follows what the player holds: keys, pad or fingers. */
export function helpLine(ctx: Ctx, x: number, y: number, words: Record<'keys' | 'pad' | 'touch', string>, layer = 50): void {
  let is = '', line: Actor | null = null, back: Actor | null = null;
  ctx.world.spawn({ x: 0, y: 0, update() { const now = ctx.input.device; if (now === is) return; is = now; line?.kill(); back?.kill(); back = pic(ctx, 'plate', x, y, layer - 0.1, { width: 880, height: 56 }); line = text(ctx, x, y + 3, words[now], 26, layer); } });
}
