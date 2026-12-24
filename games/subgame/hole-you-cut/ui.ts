// Letters over the cells, and pages of cell-painted buttons that finger, mouse, keys and gamepad can all use.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { PAL, pic, rgb } from './art';
import type { Screen } from './screen';

/** Cells → the engine's units. */
export const ux = (x: number): number => (x - 90) * 4;
export const uy = (y: number): number => (160 - y) * 4;
export const finger = (ctx: Ctx): [number, number] => [ctx.input.pointer.x / 4 + 90, 160 - ctx.input.pointer.y / 4];
export type More = Partial<TextDef> & { room?: number; wrap?: number };
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color = PAL.text, layer = 20, more: More = {}): Actor {
  const { room, wrap, ...look } = more; if (look.font === 'title' && ctx.platform.lang.startsWith('zh')) size = Math.round(size * 1.18); const a = ctx.world.spawn({ x: ux(x), y: uy(y), layer, text: { text, size, color, font: 'text', align: 'center', ...(wrap ? { width: wrap } : {}), ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width; if (!wrap && look.align === 'left') a.x = ux(x) + (a.width * a.scaleX) / 2; return a;
}
/** Japanese and Chinese lines too long for one row break after the mark nearest to the middle, never inside a word. */
export const even = (text: string, most: number, lang: number): string => {
  if (lang === 0 || text.length <= most || text.includes('\n')) return text;
  let at = -1; for (let i = 0; i < text.length - 2; i++) if ('、。，？！：'.includes(text[i]) && Math.abs(i + 1 - text.length / 2) < Math.abs(at + 1 - text.length / 2)) at = i;
  return at + 1 < text.length * 0.25 ? text : text.slice(0, at + 1) + '\n' + text.slice(at + 1).trimStart();
};
export type Face = 'main' | 'side' | 'dull' | 'on';
const FACE: Record<Face, [number, number, number]> = { main: [0xc4422f, 0xffc65a, 0x8a2a24], side: [0x43261a, 0x9c6338, 0x2d1811], dull: [0x182436, 0x31465c, 0x101a29], on: [0x1f5870, 0x8fc3cf, 0x12314a] };
interface Item { x: number; y: number; w: number; h: number; face: Face; fn: (() => void) | null; icon?: string; at: 'left' | 'top'; down: number; lit?: () => boolean }

export class Menu {
  private items: Item[] = []; private words: { kill(): void }[] = []; private at = 0; private shown = false; private held = true; private age = 0; private dead = false; back: (() => void) | null = null;
  constructor(readonly ctx: Ctx, readonly layer = 30) {}
  text(x: number, y: number, text: string, size: number, color: Color = PAL.text, more: More = {}): Actor { const a = write(this.ctx, x, y, text, size, color, this.layer, more); this.words.push(a); return a; }
  /** x, y: upper left corner in cells. */
  plate(x: number, y: number, w: number, h: number, face: Face = 'side'): void { this.items.push({ x, y, w, h, face, fn: null, at: 'left', down: 0 }); }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, face: Face = 'side', size = 30, icon?: string, at: 'left' | 'top' = 'left'): void {
    this.items.push({ x, y, w, h, face, fn, icon, at, down: 0 }); if (label) { const side = icon && at === 'left' ? 26 : 0; this.text(x + (w + side) / 2, at === 'top' && icon ? y + h - 8 : y + h / 2 - 1, label, size, face === 'dull' ? '#7f96a8' : PAL.text, { room: (w - side - 5) * 4 }); }
  }
  first(n: number): void { this.at = n; }
  private get spots(): Item[] { return this.items.filter((i) => i.fn); }
  private press(i: Item): void { i.down = 0.12; this.ctx.audio.play('tap', { volume: 0.6 }); i.fn!(); }
  update(dt: number): void {
    if (this.dead) return; this.age += dt; for (const i of this.items) i.down = Math.max(0, i.down - dt); const { input } = this.ctx, s = this.spots, v = input.stick('move'); if (input.device === 'touch') this.shown = false; else if (input.device === 'pad' || input.device === 'keys') this.shown = true;
    if (Math.hypot(v.x, v.y) < 0.4) this.held = false; else if (!this.held && s.length) {
      this.held = true; const c = s[Math.min(this.at, s.length - 1)], hx = Math.abs(v.x) > Math.abs(v.y) ? Math.sign(v.x) : 0, hy = hx ? 0 : -Math.sign(v.y); let best = -1, least = 1e9; if (this.shown) s.forEach((k, n) => { const dx = k.x + k.w / 2 - c.x - c.w / 2, dy = k.y + k.h / 2 - c.y - c.h / 2, along = dx * hx + dy * hy, off = Math.abs(dx * hy) + Math.abs(dy * hx); if (along > 2 && along + off * 2 < least) { best = n; least = along + off * 2; } }); if (best >= 0) this.at = best; this.shown = true;
    }
    if (this.age < 0.2) return; if (this.back && (input.pressed('pause') || input.pressed('cut'))) { this.ctx.audio.play('tap', { volume: 0.6 }); this.back(); return; }
    if (input.pointer.pressed) { const [x, y] = finger(this.ctx), i = s.find((k) => x >= k.x - 1 && x < k.x + k.w + 1 && y >= k.y - 1 && y < k.y + k.h + 1); if (i) { this.at = s.indexOf(i); this.press(i); return; } }
    if ((input.pressed('go') || input.pressed('ok')) && s.length) this.press(s[Math.min(this.at, s.length - 1)]);
  }
  draw(to: Screen): void {
    const s = this.spots; for (const i of this.items) { const [f, e, l] = FACE[i.face], d = i.down > 0 ? 2 : 0; if (this.shown && i.fn && s[this.at] === i) to.rect(i.x - 2, i.y - 2, i.w + 4, i.h + 4, rgb(PAL.glow), true); to.plate(i.x, i.y + d, i.w, i.h - d, f, e, l); if (i.icon) { const p = pic(this.ctx, i.icon); to.put(p, i.at === 'top' ? i.x + (i.w - p.w) / 2 : i.x + 4 + (24 - p.w) / 2, i.at === 'top' ? i.y + 3 + d : i.y + (i.h - p.h) / 2 + d - 1, { shine: true, by: i.face === 'dull' ? 0.5 : 0, tint: 0x182436 }); } }
  }
  kill(): void { this.dead = true; for (const w of this.words) w.kill(); this.words = []; this.items = []; }
}
