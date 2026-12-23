// Buttons, plates and words of the menus for finger, mouse, keys and gamepad. The newest press goes to one button only.
// skin.ts says what the plates look like.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Skin } from '../../../engine/api/skin';
import { GILT, PAL, SHADE, STYLE, type Letters } from './skin';

export interface Button { x: number; y: number; w: number; h: number; fn: () => void; parts: Actor[] }
let sk: Skin;
/** Every scene puts on its own plates first. Returns the particles of the scene. */
export function dress(ctx: Ctx): Fx { sk = skin(ctx, STYLE); return fx(ctx, { layer: 12, limit: 320 }); }
export const plates = (): Skin => sk;

/** Free words on the picture, made narrower where they would not fit into `room`. */
export function words(ctx: Ctx, x: number, y: number, text: string, size: number, more: Letters = {}, layer = 40, room = 0): Actor {
  const { align = 'center' } = more, a = ctx.world.spawn({ x, y, text: { text, size, color: PAL.paper, font: 'text', shadow: SHADE, ...more }, layer });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (align !== 'center') a.x += ((align === 'left' ? 1 : -1) * a.width * a.scaleX) / 2;
  return a;
}

export class Panel {
  private all: Actor[] = [];
  private buttons: Button[] = [];
  private frame: Actor | null = null;
  private at = -1;
  private wait = 0.2;
  private was = { x: 0, y: 0 };
  /** The button that keys and gamepad begin with. */
  first = 0;
  constructor(private ctx: Ctx, readonly base = 50) {}
  board(x: number, y: number, width: number, height: number, style = 'panel', up = 0): Actor { const a = sk.panel({ x, y, width, height, style, layer: this.base + up }); this.all.push(a); return a; }
  picture(x: number, y: number, image: string, width: number, height = width, up = 4): Actor { const a = this.ctx.world.spawn({ x, y, image, size: { width, height }, layer: this.base + up }); this.all.push(a); return a; }
  text(x: number, y: number, text: string, size: number, more: Letters = {}, room = 0): Actor { const a = words(this.ctx, x, y, text, size, more, this.base + 5, room); this.all.push(a); return a; }
  title(x: number, y: number, text: string, size: number, more: Letters = {}, room = 0): Actor { return this.text(x, y, text, size, { font: 'title', ...GILT, ...more }, room); }
  button(x: number, y: number, w: number, h: number, kind: 'main' | 'side', label: string, size: number, fn: () => void, color: Color = PAL.paper): Button {
    const b: Button = { x, y, w, h, fn, parts: [this.board(x, y, w, h, kind, 2), this.text(x, y + 1, label, size, { color }, w - 28)] };
    this.buttons.push(b);
    return b;
  }
  /** Draws the frame of keys and gamepad where it was before the menu was drawn anew. */
  resume(at: number): void { if (at >= 0 && this.buttons.length) { this.at = Math.min(at, this.buttons.length - 1); this.was = { ...this.ctx.input.stick('move') }; this.mark(); } }
  get spot(): number { return this.at; }
  /** How many buttons there are so far. */
  get count(): number { return this.buttons.length; }
  private mark(): void { const b = this.buttons[this.at]; this.frame?.kill(); this.frame = sk.panel({ x: b.x, y: b.y, width: b.w + 10, height: b.h + 10, style: 'mark', layer: this.base + 1 }); }
  update(dt: number): void {
    this.wait -= dt;
    const { input } = this.ctx, p = input.pointer, s = input.stick('move'), step = (v: number): number => (v > 0.5 ? 1 : v < -0.5 ? -1 : 0);
    const dx = step(s.x) === step(this.was.x) ? 0 : step(s.x), dy = step(s.y) === step(this.was.y) ? 0 : step(s.y);
    this.was = { x: s.x, y: s.y };
    if (this.wait > 0 || !this.buttons.length) return;
    if (p.pressed) { const b = this.buttons.find((q) => Math.abs(p.x - q.x) <= q.w / 2 + 4 && Math.abs(p.y - q.y) <= q.h / 2 + 4); if (b) this.push(b); return; }
    if (dx || dy) {
      const from = this.buttons[this.at];
      if (!from) this.at = this.first;
      else {
        let best = -1, far = 1e9;
        this.buttons.forEach((b, i) => { const x = b.x - from.x, y = b.y - from.y, ahead = x * dx + y * dy, side = Math.abs(x * dy) + Math.abs(y * dx); if (ahead > 5 && ahead + side * 2 < far) { far = ahead + side * 2; best = i; } });
        if (best >= 0) this.at = best;
      }
      this.mark();
    }
    if (input.pressed('hit')) this.push(this.buttons[this.at] ?? this.buttons[this.first]);
  }
  private push(b: Button): void {
    this.ctx.audio.play('pick', { volume: 0.7 });
    for (const a of b.parts) { const s = a.scaleX; a.scaleX = a.scaleY = s * 0.94; void a.tween({ scaleX: s, scaleY: s }, 0.16, 'out'); }
    b.fn();
  }
}
