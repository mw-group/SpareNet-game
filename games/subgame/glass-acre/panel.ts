// Plates, buttons, icons and words, for finger, mouse, keys and gamepad. The newest panel gets every press first.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Skin } from '../../../engine/api/skin';
import { LABEL, PAL, STYLE, TITLE, type Letters } from './look';

export interface Button { x: number; y: number; w: number; h: number; fn: () => void; parts: Actor[]; on: boolean }
let sk: Skin;
/** Every scene puts on its plates first. Returns the particles of the scene. */
export function dress(ctx: Ctx, layer = 20): Fx { sk = skin(ctx, STYLE); return fx(ctx, { layer, limit: 320 }); }
export const plate = (x: number, y: number, width: number, height: number, style: string, layer: number): Actor => sk.panel({ x, y, width, height, style, layer });
/** One still frame of a sheet. */
export const still = (ctx: Ctx, x: number, y: number, sheet: string, frame: number, width: number, height: number, layer: number): Actor => ctx.world.spawn({ x, y, sheet: { name: sheet, anim: 'f' + frame }, size: { width, height }, layer });

export class Panel {
  readonly all: Actor[] = [];
  readonly buttons: Button[] = [];
  private frame: Actor | null = null;
  private at = -1;
  private wait: number;
  open = true;
  /** The button that keys begin with. */
  first = 0;
  /** What Escape and the B button do here. */
  back: (() => void) | null = null;
  constructor(protected ctx: Ctx, readonly base = 60, delay = 0.18) { this.wait = delay; }
  keep<T extends Actor>(a: T): T { this.all.push(a); return a; }
  rect(x: number, y: number, width: number, height: number, color: Color, radius = 12, up = 0): Actor { return this.keep(this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width, height, color, radius }, layer: this.base + up })); }
  shade(): Actor { return this.rect(0, 0, 2200, 2200, '#20180f99', 0, -1); }
  board(x: number, y: number, w: number, h: number, style = 'panel', up = 0): Actor { return this.keep(plate(x, y, w, h, style, this.base + up)); }
  still(x: number, y: number, sheet: string, frame: number, width: number, height: number, up = 4): Actor { return this.keep(still(this.ctx, x, y, sheet, frame, width, height, this.base + up)); }
  text(x: number, y: number, text: string, size: number, color: Color = PAL.ink, align: 'left' | 'center' | 'right' = 'center', width?: number, more: Letters = {}): Actor {
    const a = this.keep(this.ctx.world.spawn({ x, y, text: { text, size, color, width, align, font: 'text', ...more }, layer: this.base + 5 }));
    if (align !== 'center') a.x += (align === 'left' ? 1 : -1) * a.width / 2;
    return a;
  }
  /** Words that must fit into a width: made smaller where they do not. */
  fit(x: number, y: number, text: string, size: number, room: number, color: Color = PAL.ink, align: 'left' | 'center' | 'right' = 'center', more: Letters = {}): Actor {
    const a = this.text(0, y, text, size, color, 'center', undefined, more), k = Math.min(1, room / Math.max(1, a.width));
    a.scaleX = a.scaleY = k;
    a.x = x + (align === 'left' ? 1 : align === 'right' ? -1 : 0) * (a.width * k) / 2;
    return a;
  }
  title(x: number, y: number, text: string, size: number, more: Letters = {}): Actor { return this.text(x, y, text, size, PAL.paper, 'center', undefined, { font: 'title', ...TITLE, ...more }); }
  button(x: number, y: number, w: number, h: number, kind: string, fn: () => void, label = '', size = 26): Button {
    const b: Button = { x, y, w, h, fn, on: true, parts: [this.board(x, y, w, h, kind, 2)] };
    if (label) { const a = this.fit(x, y + 1, label, size, w - 34, kind === 'main' ? PAL.paper : PAL.ink, 'center', kind === 'main' ? { ...LABEL, outline: { color: PAL.leafInk, width: 4 } } : {}); b.parts.push(a); }
    this.buttons.push(b);
    return b;
  }
  /** An invisible button over something that is drawn already. */
  area(x: number, y: number, w: number, h: number, fn: () => void, parts: Actor[] = []): Button { const b = { x, y, w, h, fn, on: true, parts }; this.buttons.push(b); return b; }
  press(x: number, y: number): boolean {
    if (!this.open || this.wait > 0) return false;
    const b = this.buttons.filter((q) => q.on && Math.abs(x - q.x) <= q.w / 2 + 3 && Math.abs(y - q.y) <= q.h / 2 + 3).pop(); // the last one lies on top
    if (!b) return false;
    this.push(b);
    return true;
  }
  private push(b: Button): void {
    for (const a of b.parts) { const k = Math.abs(a.scaleX) || 1; a.scaleX = a.scaleY = k * 0.95; void a.tween({ scaleX: k, scaleY: k }, 0.16, 'out'); }
    b.fn();
  }
  keys(): void {
    if (!this.open || this.wait > 0) return;
    const { input } = this.ctx, s = input.stick('move'), pushed = Math.hypot(s.x, s.y) > 0.6;
    if (input.pressed('pause') || input.pressed('back')) { this.back?.(); return; }
    const go = pushed && !this.pushed; this.pushed = pushed;
    const list = this.buttons.filter((b) => b.on);
    if (!list.length) return;
    if (go) {
      const dx = Math.abs(s.x) > Math.abs(s.y) ? Math.sign(s.x) : 0, dy = dx ? 0 : Math.sign(s.y), from = list[this.at];
      if (!from) this.at = Math.min(this.first, list.length - 1);
      else {
        let best = -1, far = 1e9;
        list.forEach((b, i) => { const x = b.x - from.x, y = b.y - from.y, ahead = x * dx + y * dy, side = Math.abs(x * dy) + Math.abs(y * dx); if (ahead > 5 && ahead + side * 2 < far) { far = ahead + side * 2; best = i; } });
        if (best >= 0) this.at = best;
      }
      const b = list[this.at];
      this.frame?.kill();
      this.frame = this.board(b.x, b.y, b.w + 14, b.h + 14, 'mark', 1);
    }
    if (input.pressed('act')) this.push(list[this.at] ?? list[Math.min(this.first, list.length - 1)]);
  }
  private pushed = true;
  update(dt: number): void {
    this.wait -= dt;
    const p = this.ctx.input.pointer;
    if (p.pressed) this.press(p.x, p.y); else this.keys();
  }
  close(): void { this.open = false; this.frame = null; for (const a of this.all) if (a.alive) a.kill(); this.all.length = 0; }
}
