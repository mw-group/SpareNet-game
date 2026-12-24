// Buttons, plates and words for finger, mouse, keys and gamepad. One press goes to one thing only: the panel that is open
// on top gets it first, so nothing below a sheet reacts.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin, type SkinStyle } from '../../../engine/api/skin';

export interface Button { x: number; y: number; w: number; h: number; fn: () => void; parts: Actor[]; on: boolean }
export type Letters = Partial<Omit<TextDef, 'text' | 'size'>> & { /** The widest it may get: longer words are written smaller. */ fit?: number };

let sk: Skin, press: (ctx: Ctx) => void = () => {};
/** Every scene puts on its plates first. `sound` is heard at every press of a button. */
export function dress(ctx: Ctx, style: SkinStyle, sound: (ctx: Ctx) => void): void { sk = skin(ctx, style); press = sound; }

export class Panel {
  readonly all: Actor[] = [];
  readonly buttons: Button[] = [];
  open = true;
  /** The button that keys begin with, and what Escape or B does here. */
  first = 0;
  back: (() => void) | null = null;
  private ctx: Ctx;
  private base: number;
  private wait: number;
  private frame: Actor | null = null;
  private at = -1;
  private stick = { x: 0, y: 0 };
  /** For `delay` seconds nothing can be pressed: a quick finger was still meant for what lay here before. */
  constructor(ctx: Ctx, base = 50, delay = 0.2) { this.ctx = ctx; this.base = base; this.wait = delay; }
  keep(a: Actor): Actor { this.all.push(a); return a; }
  veil(color: Color): Actor { return this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 3000, height: 3000, color }, layer: this.base })); }
  /** A plate named in the style. */
  plate(x: number, y: number, width: number, height: number, style: string, up = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: this.base + up })); }
  picture(x: number, y: number, image: string, width: number, height = width, up = 4): Actor { return this.keep(this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: this.base + up })); }
  text(x: number, y: number, text: string, size: number, more: Letters = {}, up = 5): Actor {
    const { fit, ...rest } = more, make = (s: number): Actor => this.ctx.world.spawn({ x, y, text: { text, size: s, align: 'center', font: 'text', ...rest }, layer: this.base + up });
    let a = make(size);
    if (fit && a.width > fit) { const s = (size * fit) / a.width; a.kill(); a = make(s); }
    if (rest.align === 'left') a.x += a.width / 2; else if (rest.align === 'right') a.x -= a.width / 2;
    return this.keep(a);
  }
  drop(a: Actor | null): void { if (a) { const i = this.all.indexOf(a); if (i >= 0) this.all.splice(i, 1); a.kill(); } }
  button(x: number, y: number, w: number, h: number, kind: string, fn: () => void, label = '', size = 22, more: Letters = {}): Button {
    const body = this.plate(x, y, w, h, kind, 2), b: Button = { x, y, w, h, fn, on: true, parts: [body] };
    if (label) b.parts.push(this.text(x, y + 1, label, size, { fit: w - 22, ...LABEL[kind], ...more }));
    this.buttons.push(b);
    return b;
  }
  /** A place that can be pressed, with whatever pictures belong to it. */
  spot(x: number, y: number, w: number, h: number, fn: () => void, parts: Actor[] = []): Button { const b: Button = { x, y, w, h, fn, on: true, parts }; this.buttons.push(b); return b; }
  hit(x: number, y: number): Button | undefined { return this.open ? [...this.buttons].reverse().find((q) => q.on && Math.abs(x - q.x) < q.w / 2 + 3 && Math.abs(y - q.y) < q.h / 2 + 3) : undefined; }
  press(x: number, y: number): boolean {
    if (this.wait > 0) return false;
    const b = this.hit(x, y);
    if (b) this.push(b);
    return !!b;
  }
  private push(b: Button): void { for (const a of b.parts) { const sx = a.scaleX, sy = a.scaleY; a.scaleX *= 0.95; a.scaleY *= 0.95; void a.tween({ scaleX: sx, scaleY: sy }, 0.16, 'out'); } press(this.ctx); b.fn(); }
  /** Where the mark of the keys stands, -1 while nobody uses it. */
  get mark(): number { return this.at; }
  set mark(i: number) { this.at = i; this.frame?.kill(); this.frame = null; const b = this.buttons[i]; if (b) this.frame = this.plate(b.x, b.y, b.w + 12, b.h + 12, 'mark', 1); }
  /** Arrow keys or a gamepad walk over the buttons. Tells whether something was done. */
  keys(): boolean {
    if (!this.open || this.wait > 0) return false;
    const { input } = this.ctx, at = input.stick('move'), was = this.stick, step = (v: number): number => (v > 0.5 ? 1 : v < -0.5 ? -1 : 0);
    const dx = step(at.x) === step(was.x) ? 0 : step(at.x), dy = step(at.y) === step(was.y) ? 0 : step(at.y), list = this.buttons;
    this.stick = { x: at.x, y: at.y };
    if (this.back && (input.pressed('back') || input.pressed('pause'))) { press(this.ctx); this.back(); return true; }
    if (!list.length) return false;
    if (dx || dy) {
      const from = list[this.at];
      if (!from) this.mark = Math.min(this.first, list.length - 1);
      else {
        let best = -1, far = 1e9;
        list.forEach((b, i) => { const x = b.x - from.x, y = b.y - from.y, ahead = x * dx + y * dy, side = Math.abs(x * dy) + Math.abs(y * dx); if (b.on && ahead > 5 && ahead + side * 2 < far) { far = ahead + side * 2; best = i; } });
        if (best >= 0) this.mark = best;
      }
      return true;
    }
    if (input.pressed('ok')) { const b = list[this.at] ?? list[Math.min(this.first, list.length - 1)]; if (b.on) this.push(b); return true; }
    return false;
  }
  /** One call each frame while this panel is on top. */
  update(dt: number): void { this.wait -= dt; const p = this.ctx.input.pointer; if (p.pressed) this.press(p.x, p.y); else this.keys(); }
  /** The same for a panel beside the play: finger and mouse only, the keys belong to the play. */
  touch(dt: number): void { this.wait -= dt; const p = this.ctx.input.pointer; if (p.pressed) this.press(p.x, p.y); }
  close(): void { this.open = false; this.frame = null; for (const a of this.all) a.kill(); this.all.length = 0; }
}
/** How the words on each kind of button look. */
export const LABEL: Record<string, Letters> = {};
const written = new WeakMap<Actor, string>();
/** Changes words only when they are different: for numbers that are looked at in every frame. */
export function write(a: Actor, text: string): void { if (written.get(a) !== text) { written.set(a, text); a.setText(text); } }
