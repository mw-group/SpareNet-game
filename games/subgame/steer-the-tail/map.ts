// The map of the town on a sheet: small beside the ride, large on the table before it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { corners, fit, HW, HY, VW, VX, type Call, type Node, type Part } from './city';
import type { Truck } from './drive';
import type { Panel } from './ui';
import { FIT } from './view';

export class MapView {
  private dot: Actor | null = null; private drawn: Actor[] = [];
  constructor(private ctx: Ctx, private p: Panel, private cx: number, private cy: number, readonly s: number, private call: Call, route: Node[], to: Node | null, level = 0, private up = 2) {
    prepare(ctx, ['pin', 'flag', 'shut', 'station']); const R = (x: number, y: number, w: number, h: number, c: string, l = 0): Actor => this.rect(x, y, w, h, c, l), fat = (w: number): number => (w - 6) * (s < 0.6 ? 2.6 : 2.2); p.plate(cx, cy, 474 * s, 510 * s, 'map', up); for (let i = 0; i < 5; i++) R(VX[i], 220, fat(VW[i]), 440 + 14, '#fbf4e2', 0.1); for (let j = 0; j < 6; j++) R(200, HY[j], 400 + 12, fat(HW[j]), '#fbf4e2', 0.1); if (s > 0.6) R(0, -12, 13, 26, '#fbf4e2', 0.1);
    for (const q of call.shut) this.shut(q); const y = call.yard; if (y) R(y.x, HY[y.j] + y.side * 15, 11, 24, PAL.gold, 0.15); this.route(route, level); const [u, v] = this.xy([0, 0]); p.picture(u, v - (s > 0.6 ? 30 : 0), 'station', s > 0.6 ? 50 : 30, s > 0.6 ? 50 : 30, up + 0.6); if (to) { const [x, z] = y ? this.at(y.x, HY[y.j] + y.side * 18) : this.xy(to); p.picture(x + (s > 0.6 ? 14 : 5), z + (s > 0.6 ? 14 : 6), 'flag', s > 0.6 ? 56 : 32, s > 0.6 ? 56 : 32, up + 0.7); }
  }
  private rect(x: number, y: number, w: number, h: number, c: string, l: number): Actor { const [u, v] = this.at(x, y), a = this.p.plate(0, 0, 4, 4, 'mark', 0); this.p.drop(a); return this.p.keep(this.ctx.world.spawn({ x: u, y: v, shape: { kind: 'rect', width: w * this.s, height: h * this.s, color: c }, layer: this.layer + l })); }
  private get layer(): number { return this.base + this.up; }
  private get base(): number { return (this.p as unknown as { base: number }).base; }
  private shut(q: Part): void { const k = +q[1], i = +q[3], [x, y] = q[0] === 'h' ? [(VX[i] + VX[i + 1]) / 2, HY[k]] : [VX[k], (HY[i] + HY[i + 1]) / 2], [u, v] = this.at(x, y); this.p.picture(u, v, 'shut', this.s > 0.6 ? 46 : 24, this.s > 0.6 ? 46 : 24, this.up + 0.5); }
  at(x: number, y: number): [number, number] { return [this.cx + (x - 200) * this.s, this.cy + (y - 214) * this.s]; }
  xy(n: Node): [number, number] { return this.at(VX[n[0]], HY[n[1]]); }
  /** The way as a red line, with the width of every bend on it. */
  route(r: Node[], level: number): void {
    for (const a of this.drawn) this.p.drop(a); this.drawn = []; const big = this.s > 0.6; for (let k = 1; k < r.length; k++) { const [x1, y1] = this.xy(r[k - 1]), [x2, y2] = this.xy(r[k]), w = big ? 11 : 6; this.drawn.push(this.p.keep(this.ctx.world.spawn({ x: (x1 + x2) / 2, y: (y1 + y2) / 2, shape: { kind: 'rect', width: Math.abs(x2 - x1) + w, height: Math.abs(y2 - y1) + w, color: PAL.red, radius: w / 2 }, layer: this.layer + 0.3 }))); }
    if (big) for (const c of corners(r)) { const [x, y] = this.xy(c.at), f = fit(c.w, level); this.drawn.push(this.p.keep(this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width: 62, height: 36, color: FIT[f], radius: 8 }, layer: this.layer + 0.8 })), this.p.text(x, y, c.w.toFixed(1), 27, { color: f === 'swing' ? PAL.black : '#ffffff' }, this.up + 0.9)); }
  }
  truck(t: Truck, hidden: boolean): void { if (hidden) { if (this.dot) this.dot.visible = false; return; } const [x, y] = this.at(t.x, t.y); this.dot ??= this.p.picture(x, y, 'pin', 30, 30, this.up + 1); this.dot.x = x; this.dot.y = y; }
}
