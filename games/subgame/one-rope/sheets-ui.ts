// The sheets that lie over the picture: how to play, and tapping along to find out how late the loudspeaker is.
import type { Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { hear } from './sounds';
import { keep, memory } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 70), pics: [string, number, number][] = [['tao-pull', 88, 100], ['bell2', 96, 96], ['sign1', 76, 76], ['tao-hold', 88, 100], ['bell4', 104, 104]]; prepare(ctx, pics.map((q) => q[0]));
  p.veil('#1b1720b0'); p.plate(0, 0, 670, 1090, 'sheet'); p.text(0, 462, w.help, 54, { color: PAL.red, font: 'title', fit: 560 });
  w.helpLines.forEach((t, i) => { const y = 326 - i * 158; p.picture(-250, y, ...pics[i]); const a = p.text(56, y, t, 28, { color: PAL.ink, width: 456, align: 'left' }); a.x = 56; });
  p.button(0, -464, 320, 88, 'main', () => { p.close(); back(); }, w.close, 36); p.back = () => { p.close(); back(); };
  return p;
}
/** A tick every 0.8 seconds; eight taps show how late they are heard. */
export class Beat extends Panel {
  private c: Ctx;
  private done: () => void;
  private from = 1.2;
  private n = 0;
  private late: number[] = [];
  private lamps;
  private bell;
  private end = false;
  constructor(ctx: Ctx, back: () => void) {
    super(ctx, 70); this.c = ctx; this.done = back; const w = TEXT[langOf(ctx)]; prepare(ctx, ['sign2', 'star']); this.from += ctx.time.now;
    this.veil('#1b1720b0'); this.plate(0, 0, 640, 720, 'sheet'); this.text(0, 280, w.beat, 48, { color: PAL.red, font: 'title', fit: 560 }); this.text(0, 170, w.beatLine, 29, { color: PAL.ink, width: 540 });
    this.bell = this.picture(0, 0, 'sign2', 170); this.lamps = Array.from({ length: 8 }, (_, i) => { const a = this.picture(-210 + i * 60, -140, 'star', 46); a.alpha = 0.2; return a; }); this.back = () => this.leave();
  }
  private leave(): void { this.close(); this.done(); }
  override update(dt: number): void {
    const { input, time } = this.c; if (this.end) { super.update(dt); return; }
    if (time.now >= this.from + this.n * 0.8) { this.n++; hear(this.c, 'tick3', { volume: 0.9 }); }
    if (input.pressed('back') || input.pressed('pause')) { this.leave(); return; }
    if ((input.pointer.pressed || input.pressed('ok')) && time.now > this.from - 0.3) {
      const x = (time.now - this.from) / 0.8, d = (x - Math.round(x - 0.2)) * 0.8; this.late.push(d); if (this.lamps[this.late.length - 1]) this.lamps[this.late.length - 1].alpha = 1; void this.bell.tween({ angle: 14 }, 0.08).then(() => this.bell.tween({ angle: 0 }, 0.3));
      if (this.late.length >= 8) { this.end = true; const s = [...this.late].sort((a, b) => a - b), m = (s[3] + s[4]) / 2, late = m > 0.06 && m < 0.45 ? m : 0, w = TEXT[langOf(this.c)]; memory(this.c).delay = late; keep(this.c); this.text(0, -200, late ? w.beatDone(Math.round(late * 1000)) : w.beatNone, 29, { color: PAL.ink, fit: 560 }); this.button(0, -278, 300, 84, 'main', () => this.leave(), w.close, 34); }
    }
  }
}
