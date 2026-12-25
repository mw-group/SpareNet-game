// The map in the hand: moved with one finger, turned and enlarged with two, by keys or by gamepad. The same piece
// is used before the race (drawing a way), in it, after it (the red line) and for setting one's own flags.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { pic } from './art';
import { onHill, onSheet, show, type Hold, type Sheet } from './sheet';
import { sk, write } from './ui';
import type { P } from './world';

export interface Mark { image: string; at: P; size?: number; /** Turns with the hill instead of standing upright. */ alpha?: number }
export class MapView {
  v: Hold; private px: Pixels; private frame: Actor; private gold: Actor; private marks: { a: Actor; m: Mark }[] = []; private nums: { a: Actor; at: P }[] = []; private dirty = 2; private open = true; private aim: Actor; aiming = false;
  private f = new Map<number, { x: number; y: number; sx: number; sy: number; t: number; moved: boolean; done: boolean }>(); private pair: { d: number; a: number; zoom: number; turn: number } | null = null; private scale: number; private slow = 0; lo = 0.8; hi = 7;
  /** A tap or a click; a finger held still for 0.3 s; a finger that draws. */
  onTap: ((p: P) => void) | null = null; onHold: ((p: P) => void) | null = null; onDraw: ((p: P, first: boolean) => void) | null = null;
  constructor(readonly ctx: Ctx, public sheet: Sheet, readonly x: number, readonly y: number, readonly w: number, readonly h: number, readonly layer: number, v: Partial<Hold> = {}) {
    this.v = { x: 0, y: 0, zoom: 2.2, turn: 0, ...v }; this.scale = ctx.input.device === 'touch' ? 0.8 : 1; this.px = pixels(ctx, { x, y, width: w, height: h, cols: Math.round(w * this.scale), rows: Math.round(h * this.scale), layer, smooth: true });
    this.frame = sk.panel({ x, y, width: w + 14, height: h + 14, style: 'frame', layer: layer - 0.5 }); this.gold = sk.panel({ x, y, width: w + 22, height: h + 22, style: 'fits', layer: layer - 0.4 }); this.gold.visible = false; this.aim = ctx.world.spawn({ x, y, image: pic(ctx, 'cross'), layer: layer + 3 }); this.aim.visible = false;
  }
  /** Zoom at which all these places fit. */
  fit(pts: P[]): void { const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]), a = Math.min(...xs), b = Math.max(...xs), c = Math.min(...ys), d = Math.max(...ys); this.v = { x: (a + b) / 2, y: (c + d) / 2, zoom: Math.min(3, (this.w - 110) / (b - a + 1), (this.h - 110) / (d - c + 1)), turn: 0 }; this.touch(); }
  touch(): void { this.dirty = 2; this.place(); }
  get visible(): boolean { return this.open; }
  set visible(on: boolean) { this.open = on; this.px.visible = on; this.frame.visible = on; if (!on) { this.gold.visible = false; this.aim.visible = false; this.f.clear(); this.pair = null; } else this.touch(); this.place(); }
  set fits(on: boolean) { this.gold.visible = on && this.open; }
  setMarks(list: Mark[]): void { for (const m of this.marks) m.a.kill(); this.marks = list.map((m) => { const a = this.ctx.world.spawn({ x: 0, y: 0, image: pic(this.ctx, m.image), layer: this.layer + 2 }); a.scaleX = a.scaleY = m.size ?? 1; a.alpha = m.alpha ?? 1; return { a, m }; }); this.place(); }
  /** The numbers of the flags: always upright and of one size, however the map is turned or enlarged. */
  setFlags(list: P[]): void { for (const n of this.nums) n.a.kill(); this.nums = list.map((at, i) => ({ at, a: write(this.ctx, 0, 0, String(i + 1), 28, '#8a2c96', this.layer + 1, { outline: { color: '#fffef8', width: 7 } }) })); this.place(); }
  private place(): void { for (const { a, at } of this.nums) { const q = onSheet(this.v, at), d = 6.4 * this.v.zoom + 13; const dx = q[0] + d > this.w / 2 - 16 ? -d : d, dy = q[1] + d > this.h / 2 - 16 ? -d : d; a.x = this.x + q[0] + dx; a.y = this.y + q[1] + dy; a.visible = this.open && Math.abs(q[0] + dx) < this.w / 2 - 16 && Math.abs(q[1] + dy) < this.h / 2 - 16; } for (const { a, m } of this.marks) { const q = onSheet(this.v, m.at); a.x = this.x + q[0]; a.y = this.y + q[1]; a.visible = this.open && Math.abs(q[0]) < this.w / 2 - 14 && Math.abs(q[1]) < this.h / 2 - 14; } }
  has(x: number, y: number): boolean { return this.open && Math.abs(x - this.x) < this.w / 2 && Math.abs(y - this.y) < this.h / 2; }
  zoomBy(k: number): void { this.v.zoom = Math.max(this.lo, Math.min(this.hi, this.v.zoom * k)); this.touch(); }
  turnBy(r: number): void { this.v.turn += r; this.touch(); }
  pan(dx: number, dy: number): void { const p = onHill(this.v, [-dx, -dy]); this.v.x = Math.max(this.sheet.x0, Math.min(this.sheet.x0 + this.sheet.w / this.sheet.s, p[0])); this.v.y = Math.max(this.sheet.y1 - this.sheet.h / this.sheet.s, Math.min(this.sheet.y1, p[1])); this.touch(); }
  /** What lies under the cross. */
  centre(): P { return [this.v.x, this.v.y]; }
  update(dt: number): void {
    if (!this.open) return; const { input } = this.ctx, list = input.pointers.filter((p) => this.f.has(p.id) || (p.pressed && this.has(p.x, p.y)));
    for (const p of list) if (p.pressed && !this.f.has(p.id)) { this.f.set(p.id, { x: p.x, y: p.y, sx: p.x, sy: p.y, t: 0, moved: false, done: false }); if (this.f.size === 2) this.pair = null; }
    const now = list.filter((p) => p.down), hill = (x: number, y: number): P => onHill(this.v, [x - this.x, y - this.y]);
    if (now.length >= 2) { const [a, b] = now, d = Math.hypot(b.x - a.x, b.y - a.y), ang = Math.atan2(b.y - a.y, b.x - a.x); if (!this.pair) this.pair = { d, a: ang, zoom: this.v.zoom, turn: this.v.turn }; else { this.v.zoom = Math.max(this.lo, Math.min(this.hi, (this.pair.zoom * d) / Math.max(20, this.pair.d))); this.v.turn = this.pair.turn - (ang - this.pair.a); this.touch(); } for (const p of now) { const f = this.f.get(p.id)!; f.x = p.x; f.y = p.y; f.moved = f.done = true; } }
    else {
      this.pair = null; for (const p of list) {
        const f = this.f.get(p.id)!; f.t += dt; if (!f.moved && Math.hypot(p.x - f.sx, p.y - f.sy) > 11) { f.moved = true; if (this.onDraw && !f.done) this.onDraw(hill(f.sx, f.sy), true); }
        if (p.down) { if (f.moved && !f.done) { if (this.onDraw) this.onDraw(hill(p.x, p.y), false); else this.pan(p.x - f.x, p.y - f.y); } else if (!f.done && this.onHold && input.device === 'touch' && f.t >= 0.3) { f.done = true; this.onHold(hill(p.x, p.y)); } f.x = p.x; f.y = p.y; }
        else if (!f.moved && !f.done) { if (this.onTap) this.onTap(hill(p.x, p.y)); else if (this.onHold && input.device !== 'touch') this.onHold(hill(p.x, p.y)); }
      }
    }
    for (const p of input.pointers) if (!p.down) this.f.delete(p.id); for (const id of [...this.f.keys()]) if (!input.pointers.some((p) => p.id === id)) this.f.delete(id);
    if (this.aim.visible !== this.aiming) this.aim.visible = this.aiming;
    if (this.dirty) { const t = performance.now(), fine = this.dirty === 1; if (fine || this.slow <= 0) { show(this.sheet, this.v, this.px.data, this.px.cols, this.px.rows, this.scale, fine); this.px.paint(); const ms = performance.now() - t; this.slow = fine ? 0 : ms > 24 ? 1 : 0; this.dirty--; } else { this.slow--; } }
  }
  kill(): void { for (const m of this.marks) m.a.kill(); this.marks = []; for (const n of this.nums) n.a.kill(); this.nums = []; this.px.visible = false; this.frame.kill(); this.gold.kill(); this.aim.kill(); this.open = false; }
}
