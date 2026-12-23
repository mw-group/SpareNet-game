// Buttons, plates, pictures and words for finger, mouse and keys. One press goes to one thing only: the newest
// panel that is open gets it first, so nothing below a menu reacts. skin.ts says what the plates look like.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Bar, type Skin } from '../../../engine/api/skin';
import { GILT, LABEL, PAL, SHADE, STYLE, type Letters } from './skin';

export interface Button { x: number; y: number; w: number; h: number; fn: () => void; parts: Actor[]; on: boolean }

let sk: Skin;
/** Every scene puts on its own plates first. Returns the particles of the scene. */
export function dress(ctx: Ctx, layer = 30): Fx { sk = skin(ctx, STYLE); return fx(ctx, { layer, limit: 320 }); }

export class Panel {
  readonly all: Actor[] = [];
  readonly buttons: Button[] = [];
  private frame: Actor | null = null;
  private at = -1;
  private stick = { x: 0, y: 0 };
  private wait = 0;
  open = true;
  /** The button that keys begin with. */
  first = 0;
  /** Which keys walk over it: everybody's, or those of one of two players. */
  who: 0 | 1 | 2 = 0;
  constructor(protected ctx: Ctx, readonly base = 50, delay = 0.2) { this.wait = delay; }
  keep<T extends Actor>(a: T): T { this.all.push(a); return a; }
  /** A flat colour: shades, lines and the zones of a gauge. */
  plate(x: number, y: number, width: number, height: number, color: Color, radius = 14, up = 0): Actor { return this.keep(this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width, height, color, radius }, layer: this.base + up })); }
  /** A painted plate, named in STYLE.panels. */
  board(x: number, y: number, width: number, height: number, style = 'panel', up = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: this.base + up })); }
  dot(x: number, y: number, radius: number, color: Color, up = 3): Actor { return this.keep(this.ctx.world.spawn({ x, y, shape: { kind: 'circle', radius, color }, layer: this.base + up })); }
  picture(x: number, y: number, image: string, size: number, up = 4): Actor { return this.keep(this.ctx.world.spawn({ x, y, image, size: { width: size, height: size }, layer: this.base + up })); }
  text(x: number, y: number, text: string, size: number, color: Color = PAL.paper, align: 'left' | 'center' | 'right' = 'center', width?: number, more: Letters = {}): Actor {
    const a = this.keep(this.ctx.world.spawn({ x, y, text: { text, size, color, width, align, font: 'text', shadow: SHADE, ...more }, layer: this.base + 5 }));
    if (align !== 'center') a.x += (align === 'left' ? 1 : -1) * a.width / 2;
    return a;
  }
  /** New words in place of `old`, a little smaller where they would not fit into `room`. */
  swap(old: Actor | null, x: number, y: number, text: string, size: number, color: Color, room: number, more: Letters = {}): Actor {
    if (old) { this.all.splice(this.all.indexOf(old), 1); old.kill(); }
    const a = this.text(x, y, text, size, color, 'center', undefined, more);
    a.scaleX = a.scaleY = Math.min(1, room / a.width);
    return a;
  }
  /** Big letters in the hand of the game. */
  title(x: number, y: number, text: string, size: number, more: Letters = {}): Actor { return this.text(x, y, text, size, PAL.paper, 'center', undefined, { font: 'title', ...GILT, ...more }); }
  /** What fills a gauge, without the frame. */
  fill(x: number, y: number, width: number, color: Color, value = 0): Bar {
    const bar = sk.bar({ x, y, width: width - 24, height: 11, value, color, layer: this.base + 2 });
    this.keep(bar.actor);
    return bar;
  }
  /** A gauge in its frame. The frame is `width` wide, what fills it a little less. */
  gauge(x: number, y: number, width: number, color: Color, value = 0): Bar { this.board(x, y, width, 24, 'frame', 1); return this.fill(x, y, width, color, value); }
  star(x: number, y: number, r: number, lit: boolean): Actor { const a = this.picture(x, y, 'star', r * 2.5); a.alpha = lit ? 1 : 0.22; return a; }
  /** `kind` is a plate of STYLE.panels. */
  button(x: number, y: number, w: number, h: number, kind: string, fn: () => void, label = '', size = 28): Button {
    const b: Button = { x, y, w, h, fn, on: true, parts: [this.board(x, y, w, h, kind, 2)] };
    if (label) {
      const word = (at: number): Actor => this.text(x, y + 1, label, at, PAL.paper, 'center', undefined, { ...LABEL, outline: { color: kind === 'main' ? PAL.mainInk : PAL.ink, width: 4 } });
      let a = word(size);
      // Long words are written smaller: a press sets the scale back to 1, so the size must fit by itself.
      if (label.length > 2 && a.width > w - 34) { const fit = (size * (w - 34)) / a.width; this.all.pop(); a.kill(); a = word(fit); }
      b.parts.push(a);
    }
    this.buttons.push(b);
    return b;
  }
  /** Gives a press to the button under it. */
  press(x: number, y: number): boolean {
    if (!this.open || this.wait > 0) return false;
    const b = this.buttons.find((q) => q.on && Math.abs(x - q.x) <= q.w / 2 + 3 && Math.abs(y - q.y) <= q.h / 2 + 3);
    if (!b) return false;
    this.push(b);
    return true;
  }
  /** The plate gives a little under the finger. */
  private push(b: Button): void {
    for (const a of b.parts) { a.scaleX = a.scaleY = 0.94; void a.tween({ scaleX: 1, scaleY: 1 }, 0.18, 'out'); }
    b.fn();
  }
  /** Where the frame of keys and gamepad stands, -1 while nobody uses it. */
  get spot(): number { return this.at; }
  /** A menu that is drawn anew keeps the frame where it was. */
  resume(at: number): void {
    const list = this.buttons.filter((b) => b.on);
    if (at < 0 || !list.length) return;
    this.at = Math.min(at, list.length - 1);
    // A stick that is still held must not walk on by itself.
    this.stick = this.sticks();
    this.mark(list[this.at]);
  }
  /** What is chosen lies on the hill itself: only an edge is drawn round it. */
  bare = false;
  private mark(b: Button): void { this.frame?.kill(); this.frame = this.board(b.x, b.y, b.w + 12, b.h + 12, (this.bare ? 'ring' : 'mark') + (this.who === 2 ? '2' : ''), 1); }
  private sticks(): { x: number; y: number } { const none = { x: 0, y: 0 }, a = this.who === 2 ? none : this.ctx.input.stick('move'), b = this.who === 1 ? none : this.ctx.input.stick('move2'); return { x: a.x + b.x, y: a.y + b.y }; }
  /** Arrow keys or a gamepad walk over the buttons, Enter presses one. For menus only. */
  keys(): void {
    if (!this.open || this.wait > 0) return;
    const { input } = this.ctx, at = this.sticks(), was = this.stick, step = (v: number): number => (v > 0.5 ? 1 : v < -0.5 ? -1 : 0);
    const dx = step(at.x) === step(was.x) ? 0 : step(at.x), dy = step(at.y) === step(was.y) ? 0 : step(at.y), list = this.buttons.filter((b) => b.on);
    this.stick = at;
    if (!list.length) return;
    if (dx || dy) {
      const from = list[this.at];
      if (!from) this.at = Math.min(this.first, list.length - 1);
      else {
        let best = -1, far = 1e9;
        list.forEach((b, i) => { const x = b.x - from.x, y = b.y - from.y, ahead = x * dx + y * dy, side = Math.abs(x * dy) + Math.abs(y * dx); if (ahead > 5 && ahead + side * 2 < far) { far = ahead + side * 2; best = i; } });
        if (best >= 0) this.at = best;
      }
      this.mark(list[this.at]);
    }
    if ((this.who !== 2 && input.pressed('ok')) || (this.who !== 1 && input.pressed('ok2'))) this.push(list[this.at] ?? list[Math.min(this.first, list.length - 1)]);
  }
  update(dt: number): void { this.wait -= dt; }
  close(): void { this.open = false; this.frame = null; for (const a of this.all) a.kill(); }
}
