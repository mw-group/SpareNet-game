// Plates and buttons anywhere on the screen, for the lobby: for finger, mouse, keys and gamepad. The column of boxes that
// the other scenes use is the Menu in kit.ts.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import { GILT, LAYER, PAL, picture, SHADE, sfx, sk, type Letters } from './kit';

interface Button { x: number; y: number; w: number; h: number; fn: () => void; parts: Actor[] }

export class Panel {
  private all: Actor[] = [];
  readonly buttons: Button[] = [];
  private frame: Actor | null = null;
  private at = -1;
  private stick = { x: 0, y: 0 };
  /** The button that keys begin with. */
  first = 0;
  constructor(private ctx: Ctx, private wait = 0.05) {}
  keep<T extends Actor>(a: T): T { this.all.push(a); return a; }
  board(x: number, y: number, width: number, height: number, style = 'panel', up = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: LAYER.box - 2 + up * 0.1 })); }
  picture(x: number, y: number, name: string, scale = 1): Actor { return this.keep(this.ctx.world.spawn({ x, y, ...picture(name, scale), layer: LAYER.box + 1 })); }
  /** Words that shrink where they would be wider than `room`. */
  text(x: number, y: number, text: string, size: number, color: Color = PAL.text, room = 0, align: 'left' | 'center' | 'right' = 'center', more: Letters = {}): Actor {
    const a = this.keep(this.ctx.world.spawn({ x, y, text: { text, size, color, align, font: 'text', shadow: SHADE, ...more }, layer: LAYER.label }));
    const s = room ? Math.min(1, room / Math.max(1, a.width)) : 1;
    a.scaleX = a.scaleY = s;
    if (align !== 'center') a.x += ((align === 'left' ? 1 : -1) * a.width * s) / 2;
    return a;
  }
  title(x: number, y: number, text: string, size: number, room = 0): Actor { return this.text(x, y, text, size, PAL.text, room, 'center', { font: 'brush', ...GILT }); }
  button(x: number, y: number, w: number, h: number, main: boolean, fn: () => void, label: string, size = 30): Button {
    const face = this.board(x, y, w, h, main ? 'main' : 'side', 10), word = this.text(x, y, label, size, PAL.text, w - 40, 'center', { font: 'brush', ...GILT, outline: { color: main ? '#5a1410' : '#0c1024', width: 4 } });
    const b: Button = { x, y, w, h, fn, parts: [face, word] };
    this.buttons.push(b);
    return b;
  }
  private push(b: Button): void { sfx(this.ctx, 'tap', 0.7); b.fn(); }
  press(x: number, y: number): void {
    if (this.wait > 0) return;
    const b = this.buttons.find((q) => Math.abs(x - q.x) <= q.w / 2 + 3 && Math.abs(y - q.y) <= q.h / 2 + 3);
    if (b) this.push(b);
  }
  /** Where the frame of keys and gamepad stands, -1 while nobody uses it. A panel that is drawn anew keeps it there. */
  get spot(): number { return this.at; }
  resume(at: number): void {
    if (at < 0 || !this.buttons.length) return;
    this.at = Math.min(at, this.buttons.length - 1);
    this.stick = this.sticks();
    this.mark();
  }
  private mark(): void { const b = this.buttons[this.at]; this.frame?.kill(); this.frame = this.board(b.x, b.y, b.w + 14, b.h + 14, 'mark', 9); }
  private sticks(): { x: number; y: number } { const a = this.ctx.input.stick('move'), b = this.ctx.input.stick('move2'); return { x: a.x + b.x, y: a.y + b.y }; }
  update(dt: number): void {
    const { input } = this.ctx, { pointer } = input;
    this.wait -= dt;
    if (pointer.pressed) { this.press(pointer.x, pointer.y); return; }
    if (this.wait > 0) return;
    const at = this.sticks(), was = this.stick, step = (v: number): number => (v > 0.5 ? 1 : v < -0.5 ? -1 : 0);
    const dx = step(at.x) === step(was.x) ? 0 : step(at.x), dy = step(at.y) === step(was.y) ? 0 : step(at.y);
    this.stick = at;
    if (!this.buttons.length) return;
    if (dx || dy) {
      const from = this.buttons[this.at];
      if (!from) this.at = Math.min(this.first, this.buttons.length - 1);
      else {
        let best = -1, far = 1e9;
        this.buttons.forEach((b, i) => { const x = b.x - from.x, y = b.y - from.y, ahead = x * dx + y * dy, side = Math.abs(x * dy) + Math.abs(y * dx); if (ahead > 5 && ahead + side * 2 < far) { far = ahead + side * 2; best = i; } });
        if (best >= 0) this.at = best;
      }
      this.mark();
    }
    if (input.pressed('ok') || input.pressed('ok2')) this.push(this.buttons[this.at] ?? this.buttons[Math.min(this.first, this.buttons.length - 1)]);
  }
  close(): void { this.frame = null; for (const a of this.all) a.kill(); }
}
