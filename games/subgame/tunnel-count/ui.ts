// Letters, soft buttons, and pages that finger, mouse, keys and gamepad can all use.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';

export const W = 720, H = 1280;
const flat = (top: string, low: string, edge: string, width = 3, radius = 14): object => ({ color: top, color2: low, radius, edge: 0, gloss: 0, highlight: 0, border: { color: edge, width }, shadow: { color: '#080b20', dy: 7, blur: 10 } });
const STYLE: SkinStyle = {
  font: 'text', button: { ...flat(PAL.cream, '#efcf98', PAL.brown), text: { size: 28, color: PAL.brown } }, buttons: { side: {} },
  panels: {
    main: flat('#e2694a', '#b23a2c', PAL.cream, 4, 18), side: flat('#3a4d9c', '#2a3878', '#8fa3dc'), on: flat('#ffd070', '#eda23a', PAL.cream, 4), sheet: flat(PAL.cream, '#f3d6a2', '#c98a3a', 5, 20), hint: flat('#1a2150', '#141a3c', PAL.honey, 3, 20), dark: flat('#241a2c', '#1a1424', '#7a5a4a', 2, 20), bar: flat('#1f2a5e', '#171f48', '#5f76bd', 3, 16), row: flat('#fff4da', '#f7e0b4', '#d9ab6c', 2, 14), rowon: flat('#ffe29a', '#ffd070', PAL.brick, 4, 14),
    pick: { color: '#ffffff00', color2: '#ffffff00', radius: 24, edge: 0, gloss: 0, border: { color: '#ffffff', width: 6 } },
  },
  dialog: { title: { color: PAL.brown, font: 'title' }, text: { color: PAL.brown } },
};
STYLE.panels!.dialog = STYLE.panels!.sheet;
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
  panel(x: number, y: number, width: number, height: number, style = 'sheet', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: this.base + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = PAL.brown, more: More = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, this.base + 4, more)); }
  image(x: number, y: number, image: string, scale = 1, lift = 3): Actor { const a = this.keep(this.ctx.world.spawn({ x, y, image, layer: this.base + lift })); a.scaleX = a.scaleY = scale; return a; }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 28): Actor {
    const a = this.panel(x, y, w, h, style, 1);
    if (label) this.text(x, y + 1, label, size, style === 'main' || style === 'side' ? PAL.cream : PAL.brown, { room: w - 26 });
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
    if ((input.pressed('a') || input.pressed('ok') || input.pressed('enter')) && this.spots.length) { if (!this.mark && input.device !== 'touch') { this.point(); if (input.pressed('ok') || input.pressed('enter')) return; } this.press(this.spots[Math.min(this.at, this.spots.length - 1)]); }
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
/** The largest letters, up to `size`, with which a sentence fills a box. Breaks after commas first, else between any two letters. */
export function fill(text: string, size: number, w: number, h: number): { text: string; size: number } {
  const wide = (s: string): number => [...s].reduce((n, c) => n + (c.charCodeAt(0) > 0x2e7f || c === '—' ? 1 : c === ' ' ? 0.3 : 0.57), 0);
  for (let z = size; ; z -= 2) {
    const most = Math.max(1, Math.floor(h / (z * 1.22))), nice = even(text, z, w); const l = nice.split('\n'); if (l.length <= most && l.every((q) => wide(q) * z <= w)) return { text: nice, size: z };
    const bits = /[\u3040-\u9fff]/.test(text) ? [...text] : text.split(/(?<= )/), out: string[] = []; let line = ''; for (const b of bits) { if (line && wide(line.trimEnd() + b.trimEnd()) * z > w && !/^[，。、？！：）」”…]/.test(b)) { out.push(line.trim()); line = ''; } line += b; } out.push(line.trim());
    if ((out.length <= most && out[out.length - 1].length > 1) || z <= 18) return { text: out.join('\n'), size: z };
  }
}
