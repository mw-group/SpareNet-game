// Bluebreak, the picture of the bullets: one actor for every place in the arrays, made once and used again.
// All show the same sheet, so that the engine draws them together.

import type { Actor, Ctx } from '../../../engine/api/core';
import { SHOWN, type Bullets } from './bullets';

export class Swarm {
  private actors: (Actor | undefined)[] = [];
  private made: number[] = [];
  private look: number[] = [];
  constructor(private ctx: Ctx, private from: Bullets, private layer: number, private alpha = 1) {}

  /** `late` is the part of a second that has passed since the last step of the rules. */
  show(late: number): void {
    const b = this.from, { actors, made } = this;
    for (let i = 0; i < b.top; i++) {
      let a = actors[i];
      if (!b.on[i]) { if (a && a.visible) a.visible = false; continue; }
      if (!a) { a = actors[i] = this.ctx.world.spawn({ x: 0, y: 0, sheet: { name: 'bullets', anim: 'b' + b.look[i] }, layer: this.layer }); made[i] = -1; this.look[i] = b.look[i]; if (this.alpha < 1) a.alpha = this.alpha; }
      if (made[i] !== b.made[i]) {
        made[i] = b.made[i];
        if (this.look[i] !== b.look[i]) { this.look[i] = b.look[i]; a.play('b' + b.look[i]); }
        a.scaleX = a.scaleY = (SHOWN[b.look[i] >> 2] * b.size[i]) / 64;
        a.angle = b.look[i] < 8 ? 0 : b.angle[i] * 57.29578;
        a.visible = true;
      } else if (b.turn[i] && b.look[i] >= 8) a.angle = b.angle[i] * 57.29578;
      a.x = b.x[i] + b.vx[i] * late; a.y = b.y[i] + b.vy[i] * late;
    }
    for (let i = b.top; i < actors.length; i++) { const a = actors[i]; if (a?.visible) a.visible = false; }
  }
}
