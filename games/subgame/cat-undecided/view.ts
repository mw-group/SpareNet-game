// The Cat Has Not Decided, a house as it is seen: lit rooms with a tail in each, dark ones, cat flaps between them.
import type { Actor } from '../../../engine/api/core';
import { clamp, easeBack, easeOut, L, type Stage } from './kit';
import { rooms, type House } from './rules';
import { hear } from './sounds';

const WALL = 12;
interface Cell { x: number; y: number; back: Actor; tail: Actor; lit: boolean; up: number; mark: Actor | null; phase: number }
export class View {
  readonly cells: Cell[] = [];
  readonly q: number;
  readonly mask: number[];
  private s: Stage; private cat: number;
  private extra: Actor[] = []; private house: Actor; private flaps: Actor[] = [];

  /** Stands on `base`, middle `cx`, at most w wide and h high (without the roof). */
  constructor(s: Stage, h: House, cat: number, cx = 0, base = -160, w = 684, tall = 604) {
    this.s = s; this.cat = cat;
    const q = this.q = Math.floor(Math.min((w - WALL * (h.cols + 1)) / h.cols, (tall - WALL * (h.rows + 1)) / h.rows, 206)), W = h.cols * q + (h.cols + 1) * WALL, H = h.rows * q + (h.rows + 1) * WALL;
    this.house = s.ctx.world.spawn({ x: cx, y: base + H / 2 + 85, image: s.art.house(h.cols, h.rows, q, q, WALL), layer: L.house });
    this.mask = Array.from({ length: h.cols * h.rows }, (_v, i) => h.cards.reduce((m, c) => (c.kind < 7 && c.yes >> i & 1 ? m | 1 << c.kind : m), 0));
    for (let i = 0; i < h.cols * h.rows; i++) {
      const x = cx - W / 2 + WALL + q / 2 + (i % h.cols) * (q + WALL), y = base + H - WALL - q / 2 - Math.floor(i / h.cols) * (q + WALL), back = s.ctx.world.spawn({ x: x, y: y, image: s.art.room(this.mask[i], false), layer: L.room }), t = s.pic('tail-' + cat, x + 6 * q / 160, y - 72 * q / 160, L.tail, q / 160 * 1.12);
      back.scaleX = back.scaleY = q / 160;
      this.cells.push({ x: x, y: y, back: back, tail: t, lit: true, up: 1, mark: null, phase: i * 2.4 });
    }
    for (const [a, b] of h.doors) { const p = this.cells[a], o = this.cells[b], side = b - a === 1; this.flaps.push(s.pic(side ? 'flap-h' : 'flap-v', (p.x + o.x) / 2, side ? p.y - 72 * q / 160 + 26 : (p.y + o.y) / 2, L.door, clamp(q / 140, 0.8, 1.1))); }
    s.each((dt) => {
      for (const c of this.cells) {
        if (!c.tail.alive) return;
        c.up = clamp(c.up + (c.lit ? dt * 3.2 : -dt * 6), 0, 1);
        c.tail.visible = c.up > 0; const k = q / 160 * 1.12;
        c.tail.scaleX = k * (0.6 + 0.4 * c.up); c.tail.scaleY = k * (c.lit ? easeBack(c.up) : c.up);
        c.tail.angle = 9 * Math.sin(s.ctx.time.now * 1.5 + c.phase) + 3 * Math.sin(s.ctx.time.now * 3.1 + c.phase * 2);
      }
    });
  }
  /** Lights exactly these rooms, one after the other. */
  async show(m: number, quick = false): Promise<void> {
    const change = this.cells.map((_c, i) => i).filter((i) => this.cells[i].lit !== !!(m >> i & 1));
    if (!change.length) return;
    const step = Math.min(0.09, 0.7 / change.length);
    change.forEach((i, k) => { void this.s.run(0.01, () => undefined, quick ? 0 : k * step).then(() => { const c = this.cells[i], on = !!(m >> i & 1); if (c.lit === on || !c.back.alive) return; c.lit = on; c.back.setImage(this.s.art.room(this.mask[i], !on)); if (!quick) hear(this.s.ctx, on ? 'off' : 'tail', { rate: on ? 1.3 : 0.9 + k * 0.06, volume: 0.6 }); }); });
    await this.s.wait(quick ? 0.05 : 0.25 + change.length * step);
  }
  /** Which rooms would say yes and which no. */
  marks(yes: number, no: number): void {
    this.cells.forEach((c, i) => { const n = yes >> i & 1 ? 'yes' : no >> i & 1 ? 'no' : ''; if (c.mark) { c.mark.kill(); c.mark = null; } if (n) c.mark = this.s.pic(n, c.x + this.q * 0.31, c.y - this.q * 0.24, L.mark, clamp(this.q / 150, 0.8, 1)); });
  }
  /** Paws run from the rooms of `from` through the flaps into new ones. */
  async slip(from: number, to: number, doors: [number, number][]): Promise<void> {
    const runs = doors.flatMap(([a, b]) => [[a, b], [b, a]]).filter(([a, b]) => from >> a & 1 && !(from >> b & 1) && to >> b & 1);
    if (runs.length) hear(this.s.ctx, 'slip');
    for (const [a, b] of runs) for (let k = 0; k < 4; k++) {
      const p = this.cells[a], o = this.cells[b], e = 0.2 + k * 0.2, side = Math.abs(a - b) === 1, dx = side ? 0 : (k % 2 ? 8 : -8), dy = side ? -this.q * 0.36 + (k % 2 ? 8 : 0) : 0, w = this.s.pic('paw', p.x + (o.x - p.x) * e + dx, p.y + (o.y - p.y) * e + dy, L.mark - 1, 1);
      w.setImage(this.s.art.need(e > 0.5 ? 'paw-light' : 'paw')); w.angle = Math.atan2(o.y - p.y, o.x - p.x) * 180 / Math.PI - 90; w.alpha = 0;
      void this.s.run(1.1, (q) => { w.alpha = Math.min(1, q * 8, (1 - q) * 3); }, k * 0.13).then(() => w.kill());
    }
    await this.s.wait(runs.length ? 0.6 : 0.1); await this.show(to);
  }
  /** The cat itself sits in a room. */
  sit(i: number, happy: boolean): Actor {
    const c = this.cells[i], k = this.q / 160 * 1.02, a = this.s.pic('sit-' + this.cat, c.x, c.y - 72 * this.q / 160, L.tail + 1, k), y = a.y + 64 * k;
    c.lit = false; c.back.setImage(this.s.art.room(this.mask[i], false)); a.y = y;
    void this.s.run(0.35, (e) => { a.scaleY = k * easeBack(e); a.scaleX = k * (0.8 + 0.2 * easeOut(e)); a.y = y - 64 * k * (1 - easeBack(e)); });
    if (happy) this.s.each(() => { if (a.alive) a.angle = 1.5 * Math.sin(this.s.ctx.time.now * 2); });
    this.extra.push(a);
    return a;
  }
  /** Back to a house in which everything is possible in `m`. */
  reset(m: number): void { for (const a of this.extra) if (a.alive) a.kill(); this.extra = []; this.marks(0, 0); this.cells.forEach((c, i) => { c.lit = !!(m >> i & 1); c.back.setImage(this.s.art.room(this.mask[i], !c.lit)); }); }
  at(x: number, y: number): number { return this.cells.findIndex((c) => Math.abs(x - c.x) < this.q / 2 && Math.abs(y - c.y) < this.q / 2); }
  kill(): void { for (const a of [...this.extra, this.house, ...this.flaps, ...this.cells.flatMap((c) => [c.back, c.tail, ...(c.mark ? [c.mark] : [])])]) if (a.alive) a.kill(); }
  get lit(): number { return this.cells.reduce((m, c, i) => (c.lit ? m | 1 << i : m), 0); }
}
export const only = (m: number): number => rooms(m)[0];
