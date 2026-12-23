// Small helpers of all screens: words, plates, cats, buttons that also listen to keys.

import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { skin } from '../../../engine/api/skin';
import { CATS } from './cast';
import { catPicture, COLORS, DOOR, has } from './look';
import { hear } from './sounds';
import type { Tongue } from './words';

export type Lang = Tongue;
export const langOf = (ctx: Ctx): Lang => (ctx.platform.lang.startsWith('ja') ? 'ja' : ctx.platform.lang.startsWith('zh') ? 'zh' : 'en');

export function write(ctx: Ctx, x: number, y: number, text: string, size: number, more: Partial<TextDef> & { layer?: number } = {}): Actor {
  const { layer = 120, ...def } = more;
  // 'device': typed words and mixed languages, for which the game's own fonts have no letters.
  if (def.font === 'device') def.font = undefined; else def.font ??= 'sign';
  // Text that starts or ends at x gets a box of its own beside it.
  if (def.align && def.align !== 'center') { def.width ??= 500; x += (def.align === 'left' ? 1 : -1) * def.width / 2; }
  return ctx.world.spawn({ x, y, layer, text: { text, size, color: COLORS.ink, ...def } });
}
export const rect = (ctx: Ctx, x: number, y: number, width: number, height: number, color: string, layer: number, radius = 0): Actor =>
  ctx.world.spawn({ x, y, layer, shape: { kind: 'rect', width, height, color, radius } });
export const LIGHT = { color: COLORS.cream, outline: { color: '#1f4a45', width: 4 } };

export interface Item { x: number; y: number; w: number; h: number; act(): void }
/** Lets arrows and buttons walk through what can also be tapped. */
export class Focus {
  private at = 0; private was = { x: 0, y: 0 }; private frame: Actor[] = []; private used = false;
  constructor(private ctx: Ctx, private items: Item[], private layer = 140) {}
  private show(): void {
    this.frame.forEach((a) => a.kill()); this.frame = [];
    const i = this.items[this.at];
    if (!i || !this.used) return;
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) this.frame.push(rect(this.ctx, i.x + sx * (i.w / 2 - 6), i.y + sy * (i.h / 2 + 4), 22, 5, COLORS.red, this.layer, 2), rect(this.ctx, i.x + sx * (i.w / 2 + 4), i.y + sy * (i.h / 2 - 6), 5, 22, COLORS.red, this.layer, 2));
  }
  /** Begin at item n; `used` keeps the frame visible over a rebuilt screen. */
  start(n: number, used = false): void { this.at = Math.max(0, Math.min(n, this.items.length - 1)); this.used = used; this.show(); }
  get state(): { at: number; used: boolean } { return { at: this.at, used: this.used }; }
  end(): void { this.frame.forEach((a) => a.kill()); this.frame = []; }
  update(): void {
    const i = this.ctx.input;
    let x = 0, y = 0;
    const s = i.stick('move'); if (Math.abs(s.x) > 0.5) x = Math.sign(s.x); if (Math.abs(s.y) > 0.5) y = Math.sign(s.y);
    const dx = x !== this.was.x ? x : 0, dy = y !== this.was.y ? y : 0;
    this.was = { x, y };
    if (dx || dy) {
      if (!this.used) { this.used = true; this.show(); return; }
      const from = this.items[this.at];
      let best = -1, cost = 1e9;
      this.items.forEach((q, n) => {
        const a = (q.x - from.x) * dx + (q.y - from.y) * dy, b = Math.abs((q.x - from.x) * dy) + Math.abs((q.y - from.y) * dx);
        if (n !== this.at && a > 8 && a + b * 2 < cost) { cost = a + b * 2; best = n; }
      });
      if (best >= 0) { this.at = best; hear(this.ctx, 'tap', { volume: 0.25, rate: 1.3 }); this.show(); }
    }
    if (i.pressed('ok')) this.items[this.at]?.act();
  }
}

/** A page or sheet of buttons and texts that can be built again as a whole. */
export class Page {
  actors: Actor[] = []; items: Item[] = []; private buttons: { remove(): void }[] = []; focus: Focus;
  constructor(readonly ctx: Ctx, readonly layer = 110) { this.focus = new Focus(ctx, this.items, layer + 40); }
  add<T extends Actor>(a: T): T { this.actors.push(a); return a; }
  text(x: number, y: number, text: string, size: number, more: Partial<TextDef> & { layer?: number } = {}): Actor { return this.add(write(this.ctx, x, y, text, size, { layer: this.layer + 10, ...more })); }
  plate(x: number, y: number, width: number, height: number, style?: string, up = 0): Actor { return this.add(skin(this.ctx, DOOR).panel({ x, y, width, height, style, layer: this.layer - 2 + up })); }
  picture(x: number, y: number, image: string, width: number, height: number, up = 5): Actor { return this.add(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: this.layer + up })); }
  button(x: number, y: number, w: number, h: number, label: string, act: () => void, style?: string): void {
    this.items.push({ x, y, w, h, act: () => { hear(this.ctx, 'tap', { volume: 0.5 }); act(); } });
    this.buttons.push(skin(this.ctx, DOOR).button({ x, y, width: w, height: h, label, style, layer: this.layer, onTap: act }));
  }
  /** A row of small keys, one of them pressed. */
  keys<T>(x: number, y: number, w: number, list: [T, string][], now: T, pick: (v: T) => void, h = 34): void {
    const step = w + 6, x0 = x - ((list.length - 1) * step) / 2;
    list.forEach(([v, word], i) => this.button(x0 + i * step, y, w, h, word, () => pick(v), v === now ? 'keyOn' : 'key'));
  }
  /** One of the eight cats, as big as asked. */
  cat(x: number, y: number, cat: number, size: number, up = 5): Actor {
    if (has(catPicture(cat))) return this.picture(x, y, catPicture(cat), size, size, up);
    return this.add(this.ctx.world.spawn({ x, y, layer: this.layer + up, shape: { kind: 'circle', radius: size * 0.44, color: CATS[cat].color } }));
  }
  /** A small picture that can be tapped, or a sign where the picture is not there. */
  sign(x: number, y: number, image: string, size: number, instead: string, act: () => void, style = 'key'): void {
    this.button(x, y, size, size, has(image) ? '' : instead, act, style);
    if (has(image)) this.picture(x, y + 2, image, size * 0.72, size * 0.72, 8);
  }
  clear(): void { this.actors.forEach((a) => a.kill()); this.buttons.forEach((b) => b.remove()); this.actors = []; this.buttons = []; this.items.length = 0; this.focus.end(); }
}
