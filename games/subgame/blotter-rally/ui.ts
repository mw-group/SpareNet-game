// Small helpers of all screens: words, plates, buttons that also listen to keys, times.

import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { skin } from '../../../engine/api/skin';
import { COLORS, METAL } from './look';
import { hear } from './sounds';
import { TEXT, type Words } from './words';

export type Lang = keyof Words;
export const langOf = (ctx: Ctx): Lang => (ctx.platform.lang.startsWith('ja') ? 'ja' : ctx.platform.lang.startsWith('zh') ? 'zh' : 'en');

export function write(ctx: Ctx, x: number, y: number, text: string, size: number, more: Partial<TextDef> & { layer?: number } = {}): Actor {
  const { layer = 120, ...def } = more;
  // Text that starts or ends at x gets a box of its own beside it.
  if (def.align && def.align !== 'center') { def.width ??= 500; x += (def.align === 'left' ? 1 : -1) * def.width / 2; }
  return ctx.world.spawn({ x, y, layer, text: { text, size, color: COLORS.ink, font: 'sign', ...def } });
}
export const rect = (ctx: Ctx, x: number, y: number, width: number, height: number, color: string, layer: number, radius = 0): Actor =>
  ctx.world.spawn({ x, y, layer, shape: { kind: 'rect', width, height, color, radius } });
export const LIGHT = { color: COLORS.cream, outline: { color: '#26304a', width: 4 } };

/** 83.456 becomes 1:23.45. */
export function clock(s: number): string { const c = Math.floor(s * 100 + 1e-6), m = Math.floor(c / 6000); return `${m}:${String(Math.floor(c / 100) % 60).padStart(2, '0')}.${String(c % 100).padStart(2, '0')}`; }
export function nth(n: number, lang: Lang): string { return lang === 'zh' ? `第${n}` : lang === 'ja' ? `${n}位` : ['1st', '2nd', '3rd'][n - 1] ?? `${n}th`; }

export interface Item { x: number; y: number; w: number; h: number; act(): void }
/** Lets arrows and buttons walk through what can also be tapped. */
export class Focus {
  private at = 0; private was = { x: 0, y: 0 }; private frame: Actor[] = []; private used = false;
  constructor(private ctx: Ctx, private items: Item[], private layer = 140) {}
  private show(): void {
    this.frame.forEach((a) => a.kill()); this.frame = [];
    const i = this.items[this.at];
    if (!i || !this.used) return;
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) this.frame.push(rect(this.ctx, i.x + sx * (i.w / 2 - 6), i.y + sy * (i.h / 2 + 4), 22, 5, COLORS.orange, this.layer, 2), rect(this.ctx, i.x + sx * (i.w / 2 + 4), i.y + sy * (i.h / 2 - 6), 5, 22, COLORS.orange, this.layer, 2));
  }
  /** Begin at item n; `used` keeps the frame visible over a rebuilt screen. */
  start(n: number, used = false): void { this.at = Math.max(0, Math.min(n, this.items.length - 1)); this.used = used; this.show(); }
  get state(): { at: number; used: boolean } { return { at: this.at, used: this.used }; }
  end(): void { this.frame.forEach((a) => a.kill()); this.frame = []; }
  update(): void {
    const i = this.ctx.input;
    let x = 0, y = 0;
    for (const n of ['driveA', 'driveB']) { const s = i.stick(n); if (Math.abs(s.x) > 0.5) x = Math.sign(s.x); if (Math.abs(s.y) > 0.5) y = Math.sign(s.y); }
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
    if (i.pressed('ok') || i.pressed('slideA') || i.pressed('slideB')) {
      // Enter means the first button at once; the riding buttons may still be held from before and only show the frame.
      if (!this.used && !i.pressed('ok')) { this.used = true; this.show(); return; }
      this.items[this.at]?.act();
    }
  }
}

/** A page or sheet of buttons and texts that can be built again as a whole. */
export class Page {
  actors: Actor[] = []; items: Item[] = []; private buttons: { remove(): void }[] = []; focus: Focus;
  constructor(readonly ctx: Ctx, readonly layer = 110) { this.focus = new Focus(ctx, this.items, layer + 40); }
  add<T extends Actor>(a: T): T { this.actors.push(a); return a; }
  text(x: number, y: number, text: string, size: number, more: Partial<TextDef> & { layer?: number } = {}): Actor { return this.add(write(this.ctx, x, y, text, size, { layer: this.layer + 10, ...more })); }
  plate(x: number, y: number, width: number, height: number, style?: string, up = 0): Actor { return this.add(skin(this.ctx, METAL).panel({ x, y, width, height, style, layer: this.layer - 2 + up })); }
  picture(x: number, y: number, image: string, width: number, height: number, up = 5): Actor { return this.add(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: this.layer + up })); }
  button(x: number, y: number, w: number, h: number, label: string, act: () => void, style?: string): void {
    this.items.push({ x, y, w, h, act: () => { hear(this.ctx, 'tap', { volume: 0.5 }); act(); } });
    this.buttons.push(skin(this.ctx, METAL).button({ x, y, width: w, height: h, label, style, layer: this.layer, onTap: act }));
  }
  /** A row of small keys, one of them pressed. */
  keys<T>(x: number, y: number, w: number, list: [T, string][], now: T, pick: (v: T) => void, h = 34): void {
    const step = w + 6, x0 = x - ((list.length - 1) * step) / 2;
    list.forEach(([v, word], i) => this.button(x0 + i * step, y, w, h, word, () => pick(v), v === now ? 'picked' : 'pick'));
  }
  clear(): void { this.actors.forEach((a) => a.kill()); this.buttons.forEach((b) => b.remove()); this.actors = []; this.buttons = []; this.items.length = 0; this.focus.end(); }
}

/** The name of a friend. Who gave none is called "Player 3" by the server: said in the language of whoever reads it. */
export function called(name: string | undefined, lang: Lang): string { const n = /^Player (\d)$/.exec(name ?? ''); return n ? `${TEXT.player[lang]} ${n[1]}` : name ?? ''; }
