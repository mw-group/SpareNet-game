// Buttons, plates, pictures and words for finger, mouse, keys and gamepad. One press goes to one thing only: the panel
// that is open on top gets it first, so nothing below a menu reacts. skin.ts says what the plates look like.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import { skin, type Skin } from '../../../engine/api/skin';
import { PAL, SHADE, STYLE, type Letters } from './skin';

export interface Button { x: number; y: number; w: number; h: number; fn: () => void; parts: Actor[]; on: boolean }

let sk: Skin;
/** Every scene puts on its own plates first. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); }

export class Panel {
  readonly all: Actor[] = [];
  readonly buttons: Button[] = [];
  open = true;
  /** The button that keys begin with. */
  first = 0;
  /** What Escape or B does here. */
  back: (() => void) | null = null;
  private frame: Actor | null = null;
  private at = -1;
  private stick = { x: 0, y: 0 };
  private wait: number;
  /** For `delay` seconds nothing can be pressed: a quick finger was still meant for what lay here before. */
  constructor(private ctx: Ctx, private base = 50, delay = 0.2) { this.wait = delay; }
  keep(a: Actor): Actor { this.all.push(a); return a; }
  /** A flat colour. */
  plate(x: number, y: number, width: number, height: number, color: Color, radius = 0, up = 0): Actor { return this.keep(this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width, height, color, radius }, layer: this.base + up })); }
  /** A plate named in STYLE.panels. */
  board(x: number, y: number, width: number, height: number, style = 'panel', up = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: this.base + up })); }
  picture(x: number, y: number, image: string, size: number, up = 4): Actor { return this.keep(this.ctx.world.spawn({ x, y, image, size: { width: size, height: size }, layer: this.base + up })); }
  text(x: number, y: number, text: string, size: number, color: Color = PAL.ink, align: 'left' | 'center' | 'right' = 'center', width?: number, more: Letters = {}): Actor {
    const a = this.keep(this.ctx.world.spawn({ x, y, text: { text, size, color, width, align, font: 'text', ...more }, layer: this.base + 5 }));
    if (align !== 'center') a.x += (align === 'left' ? 1 : -1) * a.width / 2;
    return a;
  }
  /** Words on wood, bright with a shadow. */
  light(x: number, y: number, text: string, size: number, color: Color = PAL.paper, more: Letters = {}): Actor { return this.text(x, y, text, size, color, 'center', undefined, { shadow: SHADE, ...more }); }
  drop(a: Actor | null): void { if (a) { this.all.splice(this.all.indexOf(a), 1); a.kill(); } }
  /** `kind` is a plate of STYLE.panels. A long label is written smaller until it fits. */
  button(x: number, y: number, w: number, h: number, kind: string, fn: () => void, label = '', size = 24): Button {
    const b: Button = { x, y, w, h, fn, on: true, parts: [this.board(x, y, w, h, kind, 2)] };
    if (label) {
      const word = (s: number): Actor => this.light(x, y + 1, label, s);
      let a = word(size);
      if (a.width > w - 26) { const fit = (size * (w - 26)) / a.width; this.drop(a); a = word(fit); }
      b.parts.push(a);
    }
    this.buttons.push(b);
    return b;
  }
  /** Gives a press to the button under it. */
  press(x: number, y: number): boolean {
    if (!this.open || this.wait > 0) return false;
    const b = this.buttons.find((q) => q.on && Math.abs(x - q.x) < q.w / 2 + 3 && Math.abs(y - q.y) < q.h / 2 + 3);
    if (!b) return false;
    this.push(b);
    return true;
  }
  private push(b: Button): void {
    for (const a of b.parts) { a.scaleX = a.scaleY = 0.95; void a.tween({ scaleX: 1, scaleY: 1 }, 0.16, 'out'); }
    b.fn();
  }
  /** Where the frame of the keys stands, -1 while nobody uses it. */
  get spot(): number { return this.at; }
  /** A menu that is drawn anew keeps the frame where it was. */
  resume(at: number): void { this.wait = 0; this.stick = { ...this.ctx.input.stick('move') }; if (at >= 0 && this.buttons[at]) { this.at = at; this.mark(this.buttons[at]); } }
  private mark(b: Button): void { this.frame?.kill(); this.frame = this.board(b.x, b.y, b.w + 10, b.h + 10, 'mark', 1); }
  /** Arrow keys or a gamepad walk over the buttons. */
  keys(): void {
    if (!this.open || this.wait > 0) return;
    const { input } = this.ctx, at = input.stick('move'), was = this.stick, step = (v: number): number => (v > 0.5 ? 1 : v < -0.5 ? -1 : 0);
    const dx = step(at.x) === step(was.x) ? 0 : step(at.x), dy = step(at.y) === step(was.y) ? 0 : step(at.y), list = this.buttons;
    this.stick = { x: at.x, y: at.y };
    if (this.back && (input.pressed('back') || input.pressed('pause'))) { this.back(); return; }
    if (!list.length) return;
    if (dx || dy) {
      const from = list[this.at];
      if (!from) this.at = Math.min(this.first, list.length - 1);
      else {
        let best = -1, far = 1e9;
        list.forEach((b, i) => { const x = b.x - from.x, y = b.y - from.y, ahead = x * dx + y * dy, side = Math.abs(x * dy) + Math.abs(y * dx); if (b.on && ahead > 5 && ahead + side * 2 < far) { far = ahead + side * 2; best = i; } });
        if (best >= 0) this.at = best;
      }
      this.mark(list[this.at]);
    }
    if (input.pressed('ok')) this.push(list[this.at] ?? list[Math.min(this.first, list.length - 1)]);
  }
  update(dt: number): void { this.wait -= dt; }
  close(): void { this.open = false; this.frame = null; for (const a of this.all) a.kill(); }
}
