// The Gear and Clock Shop, the plate with its pins: gears that sit, hang or run, and everything that turns with the key.
import type { Actor } from '../../../engine/api/core';
import { INK, IVORY } from './art';
import { L, type Stage } from './kit';
import { fit, runs, turns, type Clock, type Seat } from './rules';

export const PX = 20, PY = 40;
interface Part { gear: Actor; under: Actor; gleam: Actor; label: Actor; slot: number; n: number; up: number }
const RAD = Math.PI / 180;

export class Movement {
  readonly c: Clock; readonly seat: Seat; /** Pixels of radius for one tooth. */ t = 4; pins: [number, number][] = []; parts: Part[] = []; /** Turns of the key since the gears were last changed. */ main = 0; /** Turns a second just now. */ speed = 0; shaft: number[] = [];
  private s: Stage; private marks: Actor[] = []; private jewels: Actor[] = []; private glow: Actor; private calm = 0;
  constructor(s: Stage, c: Clock, seat: Seat) { this.s = s; this.c = c; this.seat = seat; this.glow = s.pic('seat', 0, 0, L.jewel + 1); this.glow.visible = false; this.lay(); this.build(); s.each((dt) => this.tick(dt)); }
  get count(): number { return this.c.meet ? 3 : this.c.holes.length + 1; }
  /** Which pin a slot is on. */
  pin(slot: number): number { return this.c.meet ? slot : (slot + 1) >> 1; }
  slotsAt(k: number): number[] { return this.seat.map((_, i) => i).filter((i) => this.pin(i) === k); }
  private lay(): void {
    const c = this.c; if (c.meet) { this.t = c.id === 'smiths' ? 5.6 : 4.1; this.pins = [-235, 0, 235].map((x) => [PX + x, PY + 40]); this.shaft = [0, 0, 0]; return; }
    const all = [...c.tray, ...(c.fixed?.map((q) => q[1]) ?? [])], big = (p: number): number => c.id === 'free' ? Math.max(this.seat[2 * p] ?? 34, this.seat[2 * p + 1] ?? 34) : Math.max(...all.filter((n) => all.includes(c.holes[p] - n))), at: [number, number][] = [[0, 0]], r: number[] = [];
    c.holes.forEach((h, p) => { const a = c.way[p] * RAD, d = h || 60; at.push([at[p][0] + Math.cos(a) * d, at[p][1] + Math.sin(a) * d]); }); for (let k = 0; k < at.length; k++) r.push(Math.max(k ? big(k - 1) : 0, k < c.holes.length ? big(k) : 0) * 0.94);
    const x0 = Math.min(...at.map((q, i) => q[0] - r[i])), x1 = Math.max(...at.map((q, i) => q[0] + r[i])), y0 = Math.min(...at.map((q, i) => q[1] - r[i])), y1 = Math.max(...at.map((q, i) => q[1] + r[i])); this.t = Math.min(c.id === 'free' ? 4.4 : 5.6, 735 / (x1 - x0), 590 / (y1 - y0));
    this.pins = at.map(([x, y]) => [PX + (x - (x0 + x1) / 2) * this.t, PY + (y - (y0 + y1) / 2) * this.t]); if (this.shaft.length !== at.length) this.shaft = at.map(() => 0);
  }
  /** Everything anew after a change. */
  build(): void {
    const s = this.s, c = this.c; if (c.id === 'free') this.lay(); for (const p of this.parts) for (const a of [p.gear, p.under, p.gleam, p.label]) a.kill(); for (const a of [...this.marks, ...this.jewels]) a.kill(); this.parts = []; this.marks = []; this.main = 0;
    this.jewels = this.pins.map(([x, y]) => s.pic('shaft', x, y, L.jewel, Math.max(0.42, Math.min(0.86, this.t * 0.2))));
    if (!c.meet) c.holes.forEach((h, p) => { const [x, y] = this.pins[p], [u, v] = this.pins[p + 1], a = Math.atan2(v - y, u - x), m = Math.hypot(u - x, v - y); const line = s.ctx.world.spawn({ x: (x + u) / 2, y: (y + v) / 2, layer: L.plate + 1, shape: { kind: 'rect', width: m, height: 5, color: '#4a463c', radius: 2 } }); line.angle = a / RAD; line.alpha = 0.7; this.marks.push(line); if (fit(c, this.seat, p) !== 0 && h) { const nx = -Math.sin(a), ny = Math.cos(a), o = ny > 0 ? 30 : -30, tx = (x + u) / 2 + nx * o, ty = (y + v) / 2 + ny * o; this.marks.push(s.sheet(tx, ty, 78, 46, L.label + 1), s.sign(tx, ty + 2, String(h), 34, INK, L.label + 2)); } });
    this.seat.forEach((n, i) => {
      const k = this.pin(i), [x, y] = this.pins[k], drives = !c.meet && i % 2 === 0;
      if (n === null) { this.marks.push(s.pic('spot', x, y, L.plate + 2, c.meet ? 0.75 : drives ? 0.42 : 0.64)); return; }
      const p = c.meet ? i : i >> 1, f = c.meet ? 0 : fit(c, this.seat, p), up = f > 0 && !drives ? 1 : 0, layer = L.gear + (c.meet ? 0 : p * 5) + (up ? 3 : 0), g = s.ctx.world.spawn({ x: x, y: y, layer: layer + 1, image: s.art.gear(n, this.t) }), un = s.pic('under', x + 5 + up * 14, y - 9 - up * 20, layer, n * this.t / 84), gl = s.pic('gleam', x, y, layer + 2, n * this.t / 100); if (up) g.scaleX = g.scaleY = 1.05;
      const both = !c.meet && this.slotsAt(k).filter((q) => this.seat[q] !== null).length > 1, ly = y + (both ? drives ? 42 : -42 : -44); this.parts.push({ gear: g, under: un, gleam: gl, slot: i, n: n, up: up, label: s.sign(x, ly, String(n), 32, IVORY, L.label, INK) });
    }); this.spin();
  }
  choose(slot: number, on: boolean): void { this.glow.visible = on; if (!on) return; const [x, y] = this.pins[this.pin(slot)], k = this.c.meet ? 0.75 : slot % 2 ? 0.66 : 0.44; this.glow.x = x; this.glow.y = y; this.glow.scaleX = this.glow.scaleY = k; }
  /** Turns of a pin since the last change, counted from the key. */
  turned(k: number): number { if (this.c.meet) return this.seat[k] ? Math.floor(this.main) / this.seat[k]! : 0; const q = turns(this.c, this.seat, k); return q ? this.main * q[0] / q[1] : 0; }
  get works(): boolean { return this.c.meet ? this.seat.every((n) => n !== null) : runs(this.c, this.seat); }
  private spin(): void {
    const c = this.c; if (c.meet) { this.seat.forEach((n, k) => { if (n) this.shaft[k] = 90 - this.main * 360 / n; }); }
    else { this.shaft[0] = this.main * 360 * (!c.same && c.holes.length % 2 ? 1 : -1); for (let p = 0; p < c.holes.length && fit(c, this.seat, p) === 0; p++) { const a = this.seat[2 * p]!, b = this.seat[2 * p + 1]!, [x, y] = this.pins[p], [u, v] = this.pins[p + 1], f = Math.atan2(v - y, u - x) / RAD; this.shaft[p + 1] = f + 180 - 180 / b + (f - this.shaft[p]) * a / b; } }
    for (const p of this.parts) { const k = this.pin(p.slot), q = c.meet ? null : turns(c, this.seat, k), v = Math.abs(this.speed * (q ? q[0] / q[1] : 0)), fast = v > 2.2; p.gear.angle = fast ? this.calm * 24 : this.shaft[k]; p.gear.alpha = fast ? 0.82 : 1; }
  }
  private tick(dt: number): void { this.calm += dt; if (this.speed) { this.main += this.speed * dt; this.spin(); } this.glow.angle = this.calm * 14; }
  /** The nearest pin to a point, within reach. */
  near(x: number, y: number, reach: number): number { let b = -1, d = reach; this.pins.forEach(([u, v], k) => { const e = Math.hypot(u - x, v - y); if (e < d) { d = e; b = k; } }); return b; }
  /** The gear under a finger: the one on top. */
  hit(x: number, y: number): number { let b = -1, top = -1; for (const p of this.parts) { const [u, v] = this.pins[this.pin(p.slot)], e = Math.hypot(u - x, v - y); if (e < Math.max(44, p.n * this.t) && p.gear.layer > top) { top = p.gear.layer; b = p.slot; } } return b; }
}
