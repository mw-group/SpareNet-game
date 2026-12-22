// Buttons, plates and words for finger, mouse and keys. One press goes to one thing only: the newest panel
// that is open gets it first, so nothing below a menu reacts.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import { LAYER, PAL } from './look';

export interface Button { x: number; y: number; w: number; h: number; fn: () => void; box: Actor; on: boolean }

export class Panel {
  readonly all: Actor[] = [];
  readonly buttons: Button[] = [];
  private frame: Actor | null = null;
  private at = -1;
  private wait = 0;
  open = true;
  constructor(protected ctx: Ctx, readonly base = LAYER.menu, delay = 0.2) { this.wait = delay; }
  keep<T extends Actor>(a: T): T { this.all.push(a); return a; }
  plate(x: number, y: number, width: number, height: number, color: Color, radius = 14, up = 0): Actor { return this.keep(this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width, height, color, radius }, layer: this.base + up })); }
  dot(x: number, y: number, radius: number, color: Color, up = 3): Actor { return this.keep(this.ctx.world.spawn({ x, y, shape: { kind: 'circle', radius, color }, layer: this.base + up })); }
  text(x: number, y: number, text: string, size: number, color: Color = PAL.paper, align: 'left' | 'center' | 'right' = 'center', width?: number): Actor {
    const a = this.keep(this.ctx.world.spawn({ x, y, text: { text, size, color, width }, layer: this.base + 5 }));
    if (align !== 'center') a.x += (align === 'left' ? 1 : -1) * a.width / 2;
    return a;
  }
  star(x: number, y: number, r: number, lit: boolean): void {
    // Two squares and a disc make a small eight-pointed star.
    const c = lit ? PAL.gold : '#4a5876';
    for (const angle of [0, 45]) this.keep(this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width: r * 1.5, height: r * 1.5, color: c, radius: r * 0.25 }, layer: this.base + 4 })).angle = angle;
    if (lit) this.dot(x - r * 0.25, y + r * 0.25, r * 0.3, '#fff3c4', 5);
  }
  button(x: number, y: number, w: number, h: number, color: Color, fn: () => void, label = '', size = 26): Button {
    const b: Button = { x, y, w, h, fn, on: true, box: this.plate(x, y, w, h, color, Math.min(16, h / 3), 2) };
    if (label) this.text(x, y, label, size);
    this.buttons.push(b);
    return b;
  }
  /** Gives a press to the button under it. */
  press(x: number, y: number): boolean {
    if (!this.open || this.wait > 0) return false;
    const b = this.buttons.find((q) => q.on && Math.abs(x - q.x) <= q.w / 2 + 3 && Math.abs(y - q.y) <= q.h / 2 + 3);
    if (!b) return false;
    b.fn();
    return true;
  }
  /** Arrow keys walk over the buttons, Enter presses one. For menus only. */
  keys(): void {
    if (!this.open || this.wait > 0) return;
    const { input } = this.ctx, dx = (input.pressed('right') ? 1 : 0) - (input.pressed('left') ? 1 : 0), dy = (input.pressed('up') ? 1 : 0) - (input.pressed('down') ? 1 : 0), list = this.buttons.filter((b) => b.on);
    if (!list.length) return;
    if (dx || dy) {
      const from = list[this.at];
      if (!from) this.at = 0;
      else {
        let best = -1, far = 1e9;
        list.forEach((b, i) => { const x = b.x - from.x, y = b.y - from.y, ahead = x * dx + y * dy, side = Math.abs(x * dy) + Math.abs(y * dx); if (ahead > 5 && ahead + side * 2 < far) { far = ahead + side * 2; best = i; } });
        if (best >= 0) this.at = best;
      }
      const b = list[this.at];
      this.frame?.kill();
      this.frame = this.plate(b.x, b.y, b.w + 10, b.h + 10, PAL.gold, Math.min(20, b.h / 3 + 5), 1);
    }
    if (input.pressed('ok')) (list[this.at] ?? list[0]).fn();
  }
  update(dt: number): void { this.wait -= dt; }
  close(): void { this.open = false; this.frame = null; for (const a of this.all) a.kill(); }
}
