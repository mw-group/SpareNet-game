// The window knocker with the pole: it reaches from their hands to any window, and carries what was bought for it.

import type { Actor } from '../../../engine/api/core';
import { pic } from './art';
import { INK, Z, type Stage } from './kit';
import type { Saved } from './state';

export const PAINT = ['#f0553f', '#ffc93c', '#f8f3ff', '#9d90d4', '#5a4fa3', '#1a1636'];
/** The head painted by oneself: seven by seven cells. */
export function ownTip(s: Stage, cells: number[], x: number, y: number, size: number, layer: number): Actor[] { const c = size / 7, out: Actor[] = []; cells.forEach((v, i) => { if (v < 0) return; const px = x + ((i % 7) - 3) * c, py = y + (3 - Math.floor(i / 7)) * c; const b = s.box(px, py, c + 3, c + 3, INK, layer); b.state.off = [px - x, py - y]; out.push(b); }); cells.forEach((v, i) => { if (v < 0) return; const px = x + ((i % 7) - 3) * c, py = y + (3 - Math.floor(i / 7)) * c, b = s.box(px, py, c + 0.4, c + 0.4, PAINT[v], layer + 1); b.state.off = [px - x, py - y]; out.push(b); }); return out; }

export class Pole {
  me: Actor; private wood: Actor[]; private tip: Actor[]; private ribbon: Actor | null = null; private hat: Actor | null = null;
  x: number; tx: number; ty: number; wantX: number; wantTx: number; wantTy: number; push = 0; private gait = 0;
  constructor(private s: Stage, g: Saved, tip: string, x: number, private y: number, private z: number, layer = Z.water) {
    this.x = this.wantX = x; this.tx = this.wantTx = x + 60; this.ty = this.wantTy = y + 190; this.me = pic(s.ctx, 'knocker', x, y, layer + 1, z);
    this.wood = [s.box(0, 0, 100, 13, INK, layer + 2, 5), s.box(0, 0, 100, 6.5, '#e0a05a', layer + 3, 3)]; this.tip = tip === 'own' ? ownTip(s, g.tip, 0, 0, 52, layer + 4) : [pic(s.ctx, tip, 0, 0, layer + 4, 1.05)]; if (g.ribbon >= 0) this.ribbon = pic(s.ctx, 'ribbon' + g.ribbon, 0, 0, layer + 5, 0.66); if (g.hat >= 0) this.hat = pic(s.ctx, 'hat' + g.hat, 0, 0, layer + 2, 0.92 * z); this.draw();
  }
  clear(): void { for (const a of [this.me, ...this.wood, ...this.tip]) a.kill(); this.ribbon?.kill(); this.hat?.kill(); }
  /** Points at a window; the knocker walks under it. */
  aim(x: number, y: number, lo = -470, hi = 420): void { this.wantTx = x; this.wantTy = y; this.wantX = Math.max(lo, Math.min(hi, x - 34 * this.z)); }
  knock(): void { this.push = 1; }
  update(dt: number): void { const f = Math.min(1, dt * 16), w = Math.min(1, dt * 7), was = this.x; this.x += (this.wantX - this.x) * w; this.tx += (this.wantTx - this.tx) * f; this.ty += (this.wantTy - this.ty) * f; this.push = Math.max(0, this.push - dt * 7); this.gait += Math.abs(this.x - was) * 0.06; this.draw(); }
  private draw(): void {
    const z = this.z, bob = Math.abs(Math.sin(this.gait)) * 5, y = this.y + bob; this.me.x = this.x; this.me.y = y; const hx = this.x + 34 * z, hy = y + 8 * z, dx = this.tx - hx, dy = this.ty - hy, l = Math.hypot(dx, dy) || 1, ux = dx / l, uy = dy / l, reach = l - 12 * (1 - this.push) - 4, tail = 46, ex = hx + ux * reach, ey = hy + uy * reach, a = (Math.atan2(uy, ux) * 180) / Math.PI;
    for (const [i, w] of this.wood.entries()) { w.x = hx + (ux * (reach - tail)) / 2; w.y = hy + (uy * (reach - tail)) / 2; w.angle = a; w.scaleX = (reach + tail + (i ? 0 : 6)) / 100; } for (const t of this.tip) { const o = (t.state.off as number[]) ?? [0, 0]; t.x = ex + o[0]; t.y = ey + o[1]; if (!t.state.off) t.angle = a - 90; }
    if (this.ribbon) { this.ribbon.x = hx + ux * reach * 0.72; this.ribbon.y = hy + uy * reach * 0.72 - 6; } if (this.hat) { this.hat.x = this.x - 3 * z; this.hat.y = y + 45 * z; }
  }
}
