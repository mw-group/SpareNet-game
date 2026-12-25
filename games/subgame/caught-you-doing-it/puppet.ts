// Shows a pose with actors: every picture of the animal has one of its own, kept and moved from frame to frame.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, PICS } from './art';
import { BEAT } from './rules';
import { cells, still, type Pose } from './rig';

export class Puppet {
  private own: Record<string, Actor[]> = {};
  q: Pose = still();
  constructor(readonly ctx: Ctx, readonly i: number, public x: number, public y: number, public scale: number, readonly layer: number, private beads = 7, private shadow = true) {}
  show(q: Pose, alpha = 1): void {
    this.q = q; const used: Record<string, number> = {}, k = this.scale;
    for (const [n, x, y, sx, sy, ang, al, z] of cells(this.i, q, this.beads)) {
      if (n === 'shade' && !this.shadow) continue; const m = (used[n] = (used[n] ?? 0) + 1), list = (this.own[n] ??= []), a = list[m - 1] ?? (list[m - 1] = pic(this.ctx, n, 0, 0, this.layer)), l = this.layer + z * 0.1 + m * 0.0005;
      a.visible = true; a.x = this.x + x * k; a.y = this.y + y * k; a.scaleX = sx * k; a.scaleY = sy * k; a.angle = ang; a.alpha = al * alpha; if (Math.abs(a.layer - l) > 0.0004) a.layer = l;
    }
    for (const n in this.own) for (let m = used[n] ?? 0; m < this.own[n].length; m++) this.own[n][m].visible = false;
  }
  /** Where its mouth is, on the screen. */
  mouth(): [number, number] { return [this.x + this.q.x * this.scale, this.y + (this.q.y + (this.i === 7 ? 110 : 195)) * this.scale]; }
  kill(): void { for (const n in this.own) for (const a of this.own[n]) a.kill(); this.own = {}; }
}
/** The room a trick takes at its best, to choose a size that stays on the screen: top and half width. */
export function room(i: number, f: (q: Pose, e: number, t: number) => void, swell: (t: number) => number): [number, number] {
  let top = 0, wide = 0; for (let t = 0; t < BEAT; t += 0.1) { const q = still(); f(q, swell(t), t); for (const [n, x, y, sx, sy] of cells(i, q, 3)) { const p = PICS[n].size; if (n !== 'p-skip') top = Math.max(top, y + (p[1] / 2) * Math.abs(sy) * 0.85); wide = Math.max(wide, Math.abs(x) + (p[0] / 2) * Math.abs(sx) * 0.9); } } return [top, wide];
}
/** Breathing, a blink now and then, a tail that cannot lie. */
export function idle(q: Pose, i: number, now: number, glad = 0): Pose { q.sq *= 1 + 0.012 * Math.sin(now * 2.6 + i); q.tail += (6 + 16 * glad) * Math.sin(now * (3 + 6 * glad) + i); if (q.eyes === 'open' && (now + i * 0.7) % 3.7 < 0.13) q.eyes = 'shut'; return q; }
