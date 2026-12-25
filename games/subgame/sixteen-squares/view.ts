// Sixteen Squares of Me, a course on the screen: sky, far houses, ground, signs, and the camera that glides along.
import type { Actor } from '../../../engine/api/core';
import { ART, AREAS, blend, INK, ME_H, U } from './art';
import { clamp, L, type Stage } from './kit';
import type { Course, Place } from './run';

/** Units of the screen to one square. */
export const C = 24;
/** The ground lies this many squares below the middle of the screen. */
export const LOW = 6.6;
export const maxOf = (p: Place): number => p.item[0] === 'cat' ? 4 : p.item[0] === 'shaft' ? p.item[1] * 4 : 16;

export class View {
  readonly s: Stage; readonly course: Course; readonly area: number;
  cx = 0; cy = 0;
  private things: { a: Actor; x: number; y: number }[] = [];
  private far: Actor[] = []; private sky: Actor;
  private streaks: { a: Actor; w: number; u: number; v: number }[] = [];
  readonly signs: { p: Place; need: number; max: number; x: number; plate: Actor; mark: Actor | null; ok: Actor }[] = [];
  readonly flags: Actor[] = []; readonly bits: Actor[] = []; readonly gate: Actor;
  private marks: Actor[] = [];

  constructor(s: Stage, course: Course, area: number) {
    this.s = s; this.course = course; this.area = area;
    const { world } = s.ctx, a = AREAS[area];
    this.sky = s.pic('sky-' + area, 0, 0, L.back);
    for (let i = 0; i < 2; i++) this.far.push(s.pic('far-' + area, 0, 0, L.back + 1));
    for (const b of course.blocks) {
      if (b.hi > 150) { // A building that hangs over the way.
        const w = Math.round((b.x1 - b.x0) * C / U) * U, h = 38 * C; this.put(world.spawn({ x: 0, y: 0, layer: L.map + 2, image: s.art.piece('mass-' + area, w, h, 'lrb') }), (b.x0 + b.x1) / 2, b.lo + 19); continue;
      }
      for (let x = Math.max(b.x0, -14); x < b.x1; x += 40) { const x1 = Math.min(b.x1, x + 40), w = Math.max(U, Math.round((x1 - x) * C / U) * U); this.put(world.spawn({ x: 0, y: 0, layer: L.map + 1, image: s.art.piece('top-' + area, w, 240, (x === b.x0 ? 'l' : '') + (x1 === b.x1 ? 'r' : '') + 't') }), (x + x1) / 2, b.hi - 5); this.put(world.spawn({ x: 0, y: 0, layer: L.map + 0.5, shape: { kind: 'rect', width: w, height: 900, color: a.deep } }), (x + x1) / 2, b.hi - 10 - 18.75); }
    }
    for (const p of course.places) {
      if (p.item[0] === 'gap') { const n = Math.round((p.x1 - p.x0) * C / U) + 2, W = ART['water-' + area], X = (p.x0 + p.x1) / 2; this.put(world.spawn({ x: 0, y: 0, layer: L.map, image: s.art.make(`water-${area}-${n}`, n, W.h, U, W.draw) }), X, p.y - 8.6); this.put(world.spawn({ x: 0, y: 0, layer: L.map, shape: { kind: 'rect', width: n * U, height: 700, color: blend(a.far, area === 3 ? '#ffffff' : a.deep, 0.35) } }), X, p.y - 9.8 - 14.6); continue; }
      if (p.item[0] === 'wind') {
        for (let i = 0; i < 16; i++) { const q = s.pic('streak', 0, 0, L.map + 6); this.streaks.push({ a: q, w: course.places.indexOf(p), u: s.ctx.random.next(), v: i / 16 }); }
        const x = p.x0 - 2.4, n = p.item[1]; this.signs.push({ p: p, need: n, max: 16, x: x, plate: this.put(s.pic('board', 0, 0, L.map + 3), x, p.y + 17 * U / C), mark: this.put(s.sign(0, 0, String(n), 44, INK, L.map + 4), x, p.y + 22.6 * U / C), ok: this.tick(x, p.y + 34 * U / C) });
      }
      if (p.item[0] === 'shaft' || p.item[0] === 'cat') { const x = p.x0 - (p.item[0] === 'cat' ? 2.6 : 4.4), m = maxOf(p); this.signs.push({ p: p, need: 0, max: m, x: x, plate: this.put(s.pic('gauge-' + m, 0, 0, L.map + 3), x, p.y + 20 * U / C), mark: null, ok: this.tick(x, p.y + 40 * U / C) }); }
    }
    for (const f of course.flags) this.flags.push(this.put(s.pic('flag-0', 0, 0, L.map + 3), f.x, f.y + 16 * U / C));
    for (const b of course.bits) this.bits.push(this.put(s.pic('bit', 0, 0, L.map + 7), b.x, b.y));
    this.gate = this.put(s.pic('gate', 0, 0, L.map + 3), course.goal + 3, course.goalY + 30 * U / C);
    for (let i = 0; i < 9; i++) { const m = world.spawn({ x: 0, y: 0, layer: L.map + 3, shape: { kind: 'rect', width: 34, height: 6, color: '#fff6e0' } }); m.alpha = 0; this.marks.push(m); }
  }
  private tick(x: number, y: number): Actor { const t = this.put(this.s.pic('tick', 0, 0, L.map + 5), x + 0.9, y); t.visible = false; return t; }
  put(a: Actor, x: number, y: number): Actor { this.things.push({ a: a, x: x, y: y }); return a; }
  at(x: number, y: number): [number, number] { return [(x - this.cx) * C, (y - this.cy) * C]; }
  /** Moves the camera and everything with it. */
  look(x: number, y: number, t: number): void {
    const half = this.s.ctx.screen.full.width / 2 / C + 1; this.cx = clamp(x, -12 + half, Math.max(-12 + half, this.course.end - half)); this.cy = y;
    for (const q of this.things) { if (!q.a.alive) continue; const X = (q.x - this.cx) * C, off = Math.abs(X) - q.a.width / 2 > half * C; q.a.x = off ? 5000 : X; q.a.y = (q.y - this.cy) * C; }
    const w = 1920, s0 = -((this.cx * C * 0.22) % w); this.far.forEach((a, i) => { a.x = s0 + (i ? w : 0) - (s0 > 0 ? w : 0); a.y = -150 - this.cy * 2; }); this.sky.x = 0;
    for (const q of this.streaks) { const p = this.course.places[q.w], u = (q.u + t * (0.9 + q.v * 0.5)) % 1; const [X, Y] = this.at(p.x1 - u * (p.x1 - p.x0), p.y + 0.6 + q.v * 15); q.a.x = X; q.a.y = Y; q.a.alpha = 0.85 * Math.min(1, Math.min(u, 1 - u) * 6); }
  }
  /** What the signs say about a body of n squares. */
  judge(n: number): void { for (const g of this.signs) g.ok.visible = n >= g.need && n <= g.max; }
  /** Fine lines on a wall: how high each jump of a body of n squares would reach. */
  notch(p: Place | null, feet: number, n: number, high: (n: number) => number): void {
    let y = feet; this.marks.forEach((m, i) => { const h = p && p.item[0] === 'wall' ? p.y + p.item[1] : 0; if (n - i < 2 || !p || y >= h) { m.alpha = 0; return; } y += high(n - i); if (y >= h) { m.alpha = 0; return; } const [X, Y] = this.at(p.x0 + 0.85, y); m.x = X; m.y = Y; m.alpha = 0.75; });
  }
}
export const FEET = (ME_H / 2 - 1) * U;
