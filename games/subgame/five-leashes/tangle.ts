// The picture of the tangle: cords from one hand to the dogs, row by row, laid out from the list of crossings. The oldest
// crossing lies next to the hand and never moves; a new one lies as low as the cords below it let it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { LANE, need } from './art';
import { floors, order, type Cross } from './leash';

export const HAND = -262, LOW = -168, HIGH = 172, DOGY = 232;
export const LAYERS = { cord: 0, under: 1, over: 2, ring: 5, dog: 10, sign: 16 };

export class Tangle {
  private ctx: Ctx; private parts: Actor[] = []; private at = new Map<Cross, { x: number; y: number }>();
  readonly dogs: Actor[] = []; readonly only: number; private step = 0; private odd = 0; sitting = false; private row = 68;
  /** With `only` below five just the first dogs are there. */
  constructor(ctx: Ctx, only = 5) {
    this.ctx = ctx; this.only = only; const names: string[] = []; for (let n = 0; n < only; n++) names.push('cord-' + n, 'under-' + n, 'over-' + n, 'fan-' + n, `run-${n}-0`, `run-${n}-1`, 'sit-' + n, 'glad-' + n); need(ctx, [...names, 'puff', 'glow']);
    for (let n = 0; n < only; n++) { const x = this.x(n); this.dogs.push(ctx.world.spawn({ x, y: DOGY, image: `run-${n}-0`, size: { width: 104, height: 142 }, layer: LAYERS.dog })); if (only === 5) ctx.world.spawn({ x: 0, y: (HAND + LOW) / 2, image: 'fan-' + n, size: { width: 420, height: LOW - HAND + 14 }, layer: LAYERS.cord }); else { const c = ctx.world.spawn({ x: x / 2, y: (HAND + LOW) / 2, image: 'under-' + n, size: { width: 68, height: LOW - HAND + 6 }, layer: LAYERS.cord }); if (n === 0) c.scaleX = -1; } }
    this.set([], true);
  }
  x(lane: number): number { return (lane - (this.only - 1) / 2) * LANE; }
  /** Where crossing `c` is drawn. */
  where(c: Cross): { x: number; y: number } { return this.at.get(c) ?? { x: 0, y: 0 }; }
  get high(): number { return this.row; }
  /** Draws the tangle. What was there before slides to its new row. */
  set(w: readonly Cross[], quick = false): void {
    const { ctx } = this; for (const a of this.parts) a.kill(); this.parts = []; const f = floors(w), n = Math.max(5, ...f.map((v) => v + 1)), h = (this.row = (HIGH - LOW) / n), old = this.at; this.at = new Map(); const o = [0, 1, 2, 3, 4];
    const put = (image: string, x: number, y: number, width: number, layer: number, flip = false): Actor => { const a = ctx.world.spawn({ x, y, image, size: { width, height: h + 1 }, layer }); if (flip) a.scaleX = -1; this.parts.push(a); return a; };
    for (let r = 0; r < n; r++) {
      const y = LOW + h * (r + 0.5), busy = new Set<number>(); w.forEach((c, k) => { if (f[k] !== r) return; busy.add(c.i); busy.add(c.i + 1); const l = o[c.i], g = o[c.i + 1], x = this.x(c.i) + LANE / 2, was = old.get(c); this.at.set(c, { x, y }); const a = put((c.s > 0 ? 'over-' : 'under-') + l, x, y, 136, c.s > 0 ? LAYERS.over : LAYERS.under), b = put((c.s > 0 ? 'under-' : 'over-') + g, x, y, 136, c.s > 0 ? LAYERS.under : LAYERS.over, true); for (const q of [a, b]) if (!quick) { if (was) { if (Math.abs(was.y - y) > 1) { q.y = was.y; void q.tween({ y }, 0.2, 'out'); } } else { q.alpha = 0; void q.tween({ alpha: 1 }, 0.16); } } o[c.i] = g; o[c.i + 1] = l; });
      for (let i = 0; i < this.only; i++) if (!busy.has(i)) put('cord-' + o[i], this.x(i), y, 40, LAYERS.cord);
    }
  }
  /** Every dog goes to its place. */
  stand(w: readonly Cross[], seconds = 0.4): void { order(w).forEach((d, i) => { const a = this.dogs[d]; if (a && Math.abs(a.x - this.x(i)) > 0.5) { if (seconds) void a.tween({ x: this.x(i) }, seconds, 'in-out'); else a.x = this.x(i); } }); }
  sit(on: boolean, glad = false): void { this.sitting = on; this.dogs.forEach((a, n) => { a.setImage(on ? (glad ? 'glad-' : 'sit-') + n : `run-${n}-0`); a.scaleX = a.scaleY = 1; if (on) { a.scaleX = 0.94; a.scaleY = 0.73; } }); }
  /** A soft flash where a crossing came undone. */
  pop(p: { x: number; y: number }): void { const { ctx } = this, g = ctx.world.spawn({ x: p.x, y: p.y, image: 'glow', size: { width: 150, height: 120 }, layer: LAYERS.ring + 1 }); void g.tween({ alpha: 0 }, 0.6).then(() => g.kill()); for (let i = 0; i < 6; i++) { const t = (i / 6) * 6.2832 + 0.3, a = ctx.world.spawn({ x: p.x, y: p.y, image: 'puff', size: { width: 26, height: 26 }, layer: LAYERS.ring + 1 }); void a.tween({ x: p.x + Math.cos(t) * 62, y: p.y + Math.sin(t) * 46, alpha: 0 }, 0.6, 'out').then(() => a.kill()); } }
  update(dt: number, moving = true): void { if (this.sitting || !moving) return; this.step += dt; if (this.step > 0.17) { this.step = 0; this.odd = 1 - this.odd; this.dogs.forEach((a, n) => a.setImage(`run-${n}-${(this.odd + n) % 2}`)); } }
}
