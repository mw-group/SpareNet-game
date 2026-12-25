// Small things every page needs: writing, pictures, word cards, buttons for finger, mouse, keys and pad, and the saved progress.
import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { BLUE, DEEP, PAPER, ready, RED, WHITE } from './art';
import { PALE } from './riso';
import { BARE, type Card, isLook, isThing, type Own } from './rules';
import { hear } from './sounds';
import { langOf, NAME } from './words';

export const W = 1280, H = 720, L = langOf;
export { BLUE, DEEP, PALE, PAPER, RED, WHITE };
export const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
export const put = (s: string, n: number | string): string => s.replace('{n}', String(n));
export function pic(ctx: Ctx, image: string, x: number, y: number, layer: number, size?: { width: number; height: number }): Actor { ready(ctx, [image]); return ctx.world.spawn({ x, y, image, layer, size }); }
/** Ordinary writing: dark on paper; on dark boards give it the colour PAPER. */
export function text(ctx: Ctx, x: number, y: number, words: string, size: number, layer: number, more: Partial<TextDef> = {}): Actor {
  // The engine centres every text on its x. Writing that starts or ends at x gets a box of known width beside it.
  if (more.align === 'left' || more.align === 'right') { const width = more.width ?? 560; x += more.align === 'left' ? width / 2 : -width / 2; more = { ...more, width }; }
  return ctx.world.spawn({ x, y, layer, text: { text: words, size, color: DEEP, font: 'body', ...more } });
}
export const boxOf = (ctx: Ctx, x: number, y: number, width: number, height: number, layer: number, color: string): Actor => ctx.world.spawn({ x, y, layer, shape: { kind: 'rect', width, height, color } });
/** Largest size at which a line fits into a width; Chinese and Japanese letters count double. */
export const fit = (words: string, width: number, most: number, least = 24): number => { let n = 0; for (const ch of words) n += ch.charCodeAt(0) > 0x2e00 ? 1.02 : 0.55; return clamp(Math.floor(width / n), least, most); };

// ───────── Word cards ─────────

export const kindOf = (c: Card): 'thing' | 'look' | 'mark' => (isThing(c) ? 'thing' : isLook(c) ? 'look' : 'mark');
export type Face = '' | '_on' | '_off';
/** One word: its card, its sign, its name. All three move together. */
export class Word {
  readonly card: Card; private back: Actor; private sign: Actor; private name: Actor; private face: Face = ''; private k: number; x = 0; y = 0; private s = 1;
  constructor(ctx: Ctx, card: Card, x: number, y: number, layer: number, k = 1) {
    this.card = card; this.k = k; const kind = kindOf(card), n = NAME[card][L(ctx)]; ready(ctx, ['i_' + card, `c_${kind}`, `c_${kind}_on`, `c_${kind}_off`]); this.back = pic(ctx, `c_${kind}`, x, y, layer, { width: 112 * k, height: 112 * k }); this.sign = pic(ctx, 'i_' + card, x, y, layer + 0.1, { width: 62 * k, height: 62 * k }); this.name = text(ctx, x, y, n, fit(n, (kind === 'mark' ? 72 : 90) * (L(ctx) === 'en' ? 0.86 : 1) * k, 25 * k, 15), layer + 0.2); this.go(x, y);
  }
  go(x: number, y: number, scale = this.s): void { this.x = x; this.y = y; this.s = scale; const k = this.k * scale; for (const a of [this.back, this.sign, this.name]) { a.scaleX = a.scaleY = scale; } this.back.x = x; this.back.y = y; this.sign.x = x - 2 * k; this.sign.y = y + 15 * k; this.name.x = x - 2 * k; this.name.y = y - 32 * k; }
  look(f: Face): void { if (f === this.face) return; this.face = f; this.back.setImage(`c_${kindOf(this.card)}${f}`); this.sign.alpha = this.name.alpha = f === '_off' ? 0.45 : 1; }
  set layer(v: number) { this.back.layer = v; this.sign.layer = v + 0.1; this.name.layer = v + 0.2; }
  set shown(v: boolean) { this.back.visible = this.sign.visible = this.name.visible = v; }
  kill(): void { this.back.kill(); this.sign.kill(); this.name.kill(); }
}

// ───────── Progress ─────────

export interface Hand { belt: (Card | null)[]; bench: Card[] }
/** One time through a book: what page, what words, what comes next. */
export interface Run extends Hand { kind: 'book' | 'endless' | 'limit'; book: number; page: number; life: number; stage: 'offer' | 'desk' | 'page' | 'rule'; offer: Card[]; rules: string[]; seed: number; told: boolean }
export interface Line { belt: Card[]; book: number; name: number }
export interface Saved { run: Run | null; open: number; marks: (({ page: number } & Hand) | null)[]; pins: Card[][]; paid: number[]; ink: number; own: Own; tasks: Card[]; lines: Line[]; best: number; times: number[]; seen: string[]; ended: boolean; salt: number }
export function load(ctx: Ctx): Saved {
  const s = ctx.save.get<Partial<Saved> | null>('sentence', null) ?? {}, eight = <V>(v: V[] | undefined, or: () => V): V[] => Array.from({ length: 8 }, (_, i) => v?.[i] ?? or());
  return { run: s.run ?? null, open: s.open ?? 0, marks: eight(s.marks, () => null), pins: eight(s.pins, () => []), paid: s.paid ?? [], ink: s.ink ?? 0, own: { ...BARE, ...s.own }, tasks: s.tasks ?? [], lines: s.lines ?? [], best: s.best ?? 0, times: eight(s.times, () => 0), seen: s.seen ?? [], ended: s.ended ?? false, salt: s.salt ?? 1 };
}
export const keep = (ctx: Ctx, s: Saved): void => ctx.save.set('sentence', s);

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
      const lit = def.image ? pic(ctx, def.image + '_on', def.x, def.y, layer + 0.1, size) : null, s = def.size ?? 30, label = def.label ? text(ctx, def.x - 3, def.y + 4, def.label, s, layer + 0.2) : null, bright = def.label && def.image === 'btn' ? text(ctx, def.x - 3, def.y + 4, def.label, s, layer + 0.3, { color: WHITE }) : null;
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
    if (this.ctx.input.pressed('ok') || this.ctx.input.pressed('roll')) this.press(); else if (this.back && (this.ctx.input.pressed('back') || this.ctx.input.pressed('pause'))) { this.gone = true; hear(this.ctx, 'tap'); this.back(); }
  }
  private go(dx: number, dy: number): void {
    const from = this.item; if (!from) return; let best = -1, least = 1e9;
    this.list.forEach(({ def }, i) => { const x = def.x - from.x, y = def.y - from.y, along = x * dx + y * dy, d = along + (Math.abs(x * dy) + Math.abs(y * dx)) * 2.2; if (i !== this.index && along > 8 && d < least) { least = d; best = i; } });
    if (best >= 0) { this.index = best; hear(this.ctx, 'tap', 0.4, 1.2); }
  }
  remove(): void { this.gone = true; for (const it of this.list) for (const a of [it.back, it.lit, it.label, it.bright]) a?.kill(); this.list = []; }
}
export const button = (label: string, x: number, y: number, pick: () => void, w = 264, more: Partial<Item> = {}): Item => ({ x, y, w, h: 88, image: 'btn', label, size: fit(label, w - 44, 32, 21), pick, ...more });
export const heading = (ctx: Ctx, v: string, x = 0, y = 306, size = 56): Actor => text(ctx, x, y, v, size, 20, { font: 'title', color: PAPER, outline: { color: DEEP, width: 8 } });
export const steps = (ctx: Ctx, fn: (dt: number) => void): Actor => ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => fn(dt) });
export const desk = (ctx: Ctx): void => { pic(ctx, 'desk', 0, 0, -60); };
/** The page comes out of the dark. */
export function rise(ctx: Ctx): void { const a = ctx.world.spawn({ x: 0, y: 0, layer: 200, shape: { kind: 'rect', width: 1900, height: 1000, color: DEEP } }); void a.tween({ alpha: 0 }, 0.3, 'out').then(() => a.kill()); }
