// Letters, soft buttons, and pages that finger, mouse, keys and gamepad can all use.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';

export const W = 720, H = 1280;
const flat = (color: string, edge: string, width = 3): object => ({ color, color2: color, radius: 26, edge: 0, gloss: 0, highlight: 0, border: { color: edge, width }, shadow: { color: '#060a1c', dx: 0, dy: 6, blur: 10 } });
const STYLE: SkinStyle = {
  font: 'text', button: { ...flat(PAL.deep, PAL.slate), text: { size: 28, color: PAL.cream } }, buttons: { side: {} },
  panels: {
    main: flat(PAL.lamp, '#fff0c8'), side: flat('#24316a', '#7f90c8'), on: flat('#3c4f92', PAL.lamp, 4), card: flat('#18214a', '#7f90c8'), hint: { ...flat('#111838', '#5a6aa0', 2), radius: 22 }, tag: { ...flat('#111838', '#5a6aa0', 2), radius: 18 },
    pick: { color: '#ffffff00', color2: '#ffffff00', radius: 30, edge: 0, gloss: 0, border: { color: PAL.cream, width: 5 } },
  },
  dialog: { title: { color: PAL.cream, font: 'title' }, text: { color: PAL.cream } },
};
STYLE.panels!.dialog = STYLE.panels!.card;
export let sk: Skin;
export const dress = (ctx: Ctx): void => { sk = skin(ctx, STYLE); };

export type More = Partial<TextDef> & { room?: number; wrap?: number };
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: More = {}): Actor {
  const { room, wrap, ...look } = more;
  const a = ctx.world.spawn({ x, y, layer, text: { text, size, color, font: 'text', align: 'center', ...(wrap ? { width: wrap } : {}), ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (!wrap && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2;
  return a;
}
interface Spot { x: number; y: number; w: number; h: number; fn: () => void }

export class Page {
  readonly ctx: Ctx; readonly base: number;
  private all: { kill(): void }[] = []; private spots: Spot[] = []; private mark: Actor | null = null;
  private at = 0; private held = true; private age = 0; private dead = false;
  back: (() => void) | null = null;
  constructor(ctx: Ctx, base = 200) { this.ctx = ctx; this.base = base; }
  keep<A extends { kill(): void }>(a: A): A { this.all.push(a); return a; }
  shade(alpha = 0.6): void { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, layer: this.base - 2, shape: { kind: 'rect', width: W * 2, height: H * 2, color: PAL.night } })); a.alpha = 0; void a.tween({ alpha }, 0.18); a.onTap(() => undefined); }
  panel(x: number, y: number, width: number, height: number, style = 'card', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: this.base + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = PAL.cream, more: More = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, this.base + 4, more)); }
  image(x: number, y: number, image: string, scale = 1, lift = 3): Actor { const a = this.keep(this.ctx.world.spawn({ x, y, image, layer: this.base + lift })); a.scaleX = a.scaleY = scale; return a; }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 28): Actor {
    const a = this.panel(x, y, w, h, style, 1);
    if (label) this.text(x, y + 2, label, size, style === 'main' ? PAL.night : PAL.cream, { room: w - 22 });
    this.spot(x, y, w, h, fn, a);
    return a;
  }
  spot(x: number, y: number, w: number, h: number, fn: () => void, on: Actor): void {
    const s = { x, y, w, h, fn }; this.spots.push(s);
    on.onTap(() => { if (this.age > 0.2 && !this.dead) { this.at = this.spots.indexOf(s); this.press(s); } });
  }
  private press(s: Spot): void { this.ctx.audio.play('tap', { volume: 0.6 }); s.fn(); }
  /** For a page that is there from the start and is not updated: takes presses at once. */
  awake(): this { this.age = 1; return this; }
  first(i: number): void { this.at = Math.max(0, i); }
  get place(): number { return this.at; }
  get size(): number { return this.spots.length; }
  /** Whether nothing of the page lies higher than the marked one. */
  get top(): boolean { const c = this.spots[this.at]; return !c || this.spots.every((s) => s.y < c.y + 20); }
  unpoint(): void { this.mark?.kill(); this.mark = null; }
  get shown(): boolean { return this.mark !== null; }
  update(dt: number): void {
    if (this.dead) return;
    this.age += dt;
    const { input } = this.ctx, v = input.stick('move');
    if (Math.hypot(v.x, v.y) < 0.4) this.held = false;
    else if (!this.held && this.spots.length) {
      this.held = true;
      if (this.mark) {
        const c = this.spots[Math.min(this.at, this.spots.length - 1)], x = Math.abs(v.x) > Math.abs(v.y) ? Math.sign(v.x) : 0, y = x ? 0 : Math.sign(v.y); let best = -1, least = 1e9;
        this.spots.forEach((k, i) => { const dx = k.x - c.x, dy = k.y - c.y, along = dx * x + dy * y, off = Math.abs(dx * y) + Math.abs(dy * x); if (along > 8 && along + off * 2 < least) { best = i; least = along + off * 2; } });
        if (best >= 0) this.at = best;
      }
      this.point();
    }
    if (input.device === 'touch' && this.mark) { this.mark.kill(); this.mark = null; }
    if (this.age < 0.2) return;
    if (this.back && input.pressed('pause')) { this.ctx.audio.play('tap', { volume: 0.6 }); this.back(); return; }
    if ((input.pressed('pat') || input.pressed('ok')) && this.spots.length) { if (!this.mark && input.device !== 'touch') { this.point(); if (input.pressed('ok')) return; } this.press(this.spots[Math.min(this.at, this.spots.length - 1)]); }
  }
  point(): void { const s = this.spots[Math.min(this.at, this.spots.length - 1)]; this.mark?.kill(); this.mark = s ? sk.panel({ x: s.x, y: s.y - 1, width: s.w + 14, height: s.h + 14, style: 'pick', layer: this.base + 0.5 }) : null; }
  kill(): void { if (this.dead) return; this.dead = true; this.mark?.kill(); for (const a of this.all) a.kill(); this.all = []; }
}
/** Lines of about equal length, broken only where the language allows it. */
export function even(text: string, size: number, room: number): string {
  const wide = (s: string): number => [...s].reduce((n, c) => n + (c.charCodeAt(0) > 0x2e7f ? 1 : c === ' ' ? 0.3 : 0.55), 0) * size, all = wide(text), n = Math.ceil(all / room); if (n < 2) return text;
  const cjk = /[\u3040-\u9fff]/.test(text), parts = cjk ? text.split(/(?<=[，。、？！：　])/) : text.split(/(?<= )/), out: string[] = []; let line = '', left = all;
  for (const w of parts) { const aim = left / (n - out.length); if (line && out.length < n - 1 && wide(line) + wide(w) / 2 > aim) { out.push(line.trim()); left -= wide(line); line = ''; } line += w; } out.push(line.trim()); return out.every((l) => wide(l) <= room * 1.06) ? out.join('\n') : text;
}
