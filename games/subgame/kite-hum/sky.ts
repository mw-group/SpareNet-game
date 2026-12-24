// What hangs in the sky: lines, the string, the kite with its tail, and the picture a song leaves behind.

import type { Actor, Ctx } from '../../../engine/api/core';
import { DRIFT, pic, PICTURES, ready } from './art';
import { clamp, easeOut, Stage, Z } from './kit';
import { SONGS, type KiteId, type TailId } from './rules';
import { unpack, type Drawn } from './state';

export const STEP = 52, LEFT = -300, WIDE = 770;
export const Y = (h: number): number => -118 + (h - 1) * STEP;
export const INKS: Record<KiteId, string> = { paper: '#d2381c', swallow: '#1f4d86', carp: '#d8391f', dragonfly: '#b81f43', lantern: '#cf5a08', centipede: '#65309a', eagle: '#63361f', moon: '#b87b00' };

/** A drawn line made of short strokes. */
export class Trace {
  bits: { a: Actor; x0: number; y0: number; x1: number; y1: number }[] = []; private lx = NaN; private ly = 0;
  constructor(readonly s: Stage, readonly color: string, readonly thick: number, readonly layer: number, readonly alpha = 1) {}
  to(x: number, y: number, least = 9): void {
    if (Number.isNaN(this.lx)) { this.lx = x; this.ly = y; return; }
    if (Math.hypot(x - this.lx, y - this.ly) < least) return;
    const a = this.s.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 20, height: this.thick, color: this.color, radius: this.thick / 2 }, layer: this.layer }), b = { a: a, x0: this.lx, y0: this.ly, x1: x, y1: y };
    a.alpha = this.alpha; this.bits.push(b); this.put(b); this.lx = x; this.ly = y;
  }
  lift(): void { this.lx = NaN; }
  private put(b: Trace['bits'][number], k = 1): void { const dx = b.x1 - b.x0, dy = b.y1 - b.y0; b.a.x = (b.x0 + b.x1) / 2; b.a.y = (b.y0 + b.y1) / 2; b.a.angle = (Math.atan2(dy, dx) * 180) / Math.PI; b.a.scaleX = (Math.hypot(dx, dy) + (b.a.alpha < 0.98 ? 0.4 : this.thick * 0.4 * k)) / 20; b.a.scaleY = k; }
  fade(to: number, span = 0.6): void { const was = this.bits.map((b) => b.a.alpha); for (const b of this.bits) if (b.a.alive) { b.a.alpha *= 0.97; this.put(b); } void this.s.run(span, (k) => this.bits.forEach((b, i) => { if (b.a.alive) b.a.alpha = was[i] + (to - was[i]) * k; })).then(() => { if (to <= 0) this.kill(); }); }
  /** Moves every point by a rule, as when the line flies to its place in the picture. */
  bend(f: (x: number, y: number) => [number, number], span: number, thin = 1): void { const from = this.bits.map((b) => [b.x0, b.y0, b.x1, b.y1]); void this.s.run(span, (q) => { const k = easeOut(q); this.bits.forEach((b, i) => { if (!b.a.alive) return; const [x0, y0, x1, y1] = from[i], p = f(x0, y0), r = f(x1, y1); b.x0 = x0 + (p[0] - x0) * k; b.y0 = y0 + (p[1] - y0) * k; b.x1 = x1 + (r[0] - x1) * k; b.y1 = y1 + (r[1] - y1) * k; this.put(b, 1 + (thin - 1) * k); }); }); }
  dashed(): void { this.bits.forEach((b, i) => { if (i % 3 === 2) b.a.visible = false; }); }
  kill(): void { for (const b of this.bits) if (b.a.alive) b.a.kill(); this.bits = []; this.lx = NaN; }
}
/** Where a part of the picture lies on the screen. */
const K = 0.86, place = (x: number, y: number): [number, number] => [x * 0.92 + 70, y * K + 22];
/** The rule that takes a line from the field to its place at a part. */
export const homeOf = (song: number, n: number, mid: number) => (x: number, y: number): [number, number] => { const [cx, cy, w] = PICTURES[song][n].line, [px, py] = place(cx, cy); return [px + ((x - LEFT) / WIDE - 0.5) * w * K, py + (y - mid) * 0.17]; };
/** The picture of a song, part by part. */
export class Picture {
  parts: Actor[] = []; traces: Trace[] = [];
  constructor(readonly s: Stage, readonly song: number, layer: number, alpha: number) { PICTURES[song].forEach((p, n) => { const [x, y] = place(p.x, p.y), a = pic(s.ctx, `p-${SONGS[song].id}-${n}`, x, y, layer + n * 0.02, K); a.alpha = alpha; this.parts.push(a); }); }
  show(n: number, alpha: number, span = 1): void { const a = this.parts[n], was = a.alpha; void this.s.run(span, (k) => { if (a.alive) a.alpha = was + (alpha - was) * k; }); }
  /** The lines of an earlier flight, already in their places. */
  remember(d: Drawn, color: string, layer: number): void { d.lines.forEach((l, n) => { const h = unpack(l), t = new Trace(this.s, d.fits[n] ? color : '#5f5a6b', 4.6, layer, d.fits[n] ? 0.95 : 0.6), mid = h.reduce((a, v) => a + Y(v), 0) / h.length, f = homeOf(this.song, n, mid); h.forEach((v, i) => { const [x, y] = f(LEFT + (i / 23) * WIDE, Y(v)); t.to(x, y, 2); }); if (!d.fits[n]) t.dashed(); this.traces.push(t); }); }
  kill(): void { for (const a of this.parts) a.kill(); for (const t of this.traces) t.kill(); }
}

/** A kite in the air with its string and its tail. */
export class Aloft {
  body: Actor; x = LEFT; y = 0; turn = 0; loop = 0; private cord: Actor[] = []; private tail: Actor[] = []; private at: { x: number; y: number }[] = []; private past: number[] = []; private lean = 0;
  /** Where the feather goes while the wind hums. */
  learn: number | null = null;
  constructor(readonly s: Stage, readonly id: KiteId, readonly kind: TailId | null, readonly hand: () => { x: number; y: number }, scale = 0.9) {
    const c = s.ctx; for (let i = 0; i < 16; i++) this.cord.push(c.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 20, height: 4, color: '#3d3844' }, layer: Z.tree - 1 }));
    if (kind) for (let i = 0; i < 9; i++) { this.tail.push(pic(c, 't-' + kind, 0, 0, Z.tree + 0.1, kind === 'bell' ? 0.95 : 1)); this.at.push({ x: LEFT - i * 20, y: 0 }); }
    this.body = pic(c, 'k-' + id, LEFT, 0, Z.tree + 1, scale);
  }
  /** Every frame: the place, whether the string is pulled, and how much of its strength is left. */
  set(x: number, y: number, dt: number, held: boolean, power: number): void {
    const vy = (y - this.y) / Math.max(dt, 0.004); this.x = x; this.y = y; this.lean += (clamp(vy * 0.045, -26, 26) - this.lean) * Math.min(1, dt * 10); this.loop = Math.max(0, this.loop - dt * 2.2);
    const q = this.loop * 6.283, r = this.loop > 0 ? 26 : 0; this.body.x = x + Math.sin(q) * r; this.body.y = y + (this.loop > 0 ? (1 - Math.cos(q)) * r : 0) + (held ? 0 : Math.sin(this.s.ctx.time.now * 2.2) * 3); this.body.angle = this.lean + (this.loop > 0 ? -this.loop * 360 : 0);
    const h = this.hand(), sag = held ? 10 + (100 - power) * 0.06 : 78, n = this.cord.length, p = (k: number): [number, number] => [h.x + (this.body.x - h.x) * k, h.y + (this.body.y - 10 - h.y) * k - Math.sin(Math.PI * k) * sag];
    this.cord.forEach((a, i) => { const [x0, y0] = p(i / n), [x1, y1] = p((i + 1) / n); a.x = (x0 + x1) / 2; a.y = (y0 + y1) / 2; a.angle = (Math.atan2(y1 - y0, x1 - x0) * 180) / Math.PI; a.scaleX = (Math.hypot(x1 - x0, y1 - y0) + 1.5) / 20; a.scaleY = held ? 0.75 : 1.15; });
    this.past.unshift(y); this.past.length = Math.min(this.past.length, 150);
    let fx = this.body.x - 26, fy = this.body.y - 34;
    this.at.forEach((b, i) => {
      if (this.kind === 'ribbon' && held) { b.x = this.body.x - 34 - i * 24; b.y += ((this.past[Math.min(this.past.length - 1, Math.round(((i + 1) * 0.2) / Math.max(dt, 0.004)))] ?? y) - 20 - b.y) * Math.min(1, dt * 14); }
      else if (this.learn !== null) { b.x += (this.body.x - 30 - i * 21 - b.x) * Math.min(1, dt * 8); b.y += (y + (this.learn - y) * ((i + 1) / 9) - b.y) * Math.min(1, dt * 9); }
      else { b.x -= dt * 60; b.y -= dt * (26 + 22 * Math.sin(this.s.ctx.time.now * 3 + i * 0.8)); const d = Math.hypot(b.x - fx, b.y - fy) || 1, k = 20 / d; if (d > 20) { b.x = fx + (b.x - fx) * k; b.y = fy + (b.y - fy) * k; } }
      const a = this.tail[i]; a.x = b.x; a.y = b.y; a.angle = this.kind === 'bell' ? 0 : (Math.atan2(fy - b.y, fx - b.x) * 180) / Math.PI; fx = b.x; fy = b.y;
    });
  }
  settle(x: number, y: number): void { this.x = x; this.y = y; this.at.forEach((b, i) => { b.x = x - 60 - i * 21; b.y = y - 40; }); }
  veil(a: number, cord = a): void { this.body.alpha = a; for (const t of this.tail) t.alpha = a; for (const c of this.cord) c.alpha = cord; }
  tint(low: boolean): void { this.cord.forEach((c, i) => { c.visible = !low || i % 2 === 0; }); }
}
/** The sky, the hill and what drifts through the air of a season. */
export function outdoors(s: Stage, season: number, far = 0): { land: Actor; sky: Actor } {
  const c = s.ctx, sky = pic(c, 'sky' + season, 0, 0, Z.back), land = pic(c, 'land' + season, 0, -240 + far, Z.thing), d = DRIFT[season]; let wait = 0;
  c.audio.loop('air' + season, { volume: 0.42 });
  s.each((dt) => { wait -= dt; if (wait > 0) return; wait = season === 3 ? 0.11 : season === 1 ? 0.8 : 0.45; s.fx.burst({ look: d.look, count: 1, life: [6, 9], speed: season === 1 ? [10, 26] : [55, 95], angle: season === 1 ? 20 : -35, spread: 34, size: season === 3 ? [9, 7] : [15, 11], color: [...d.color], pickColor: true, alpha: [0, 0.9, 0.9, 0], spin: [20, 80] }, c.random.range(-760, 500), season === 1 ? c.random.range(-260, 200) : 390); });
  return { land: land, sky: sky };
}
export const cloth = (s: Stage, then: () => void): void => { const a = s.box(0, 0, 2600, 1800, '#fbf6ea', Z.top + 5); void s.wait(0.05).then(() => { then(); void s.run(0.6, (k) => { a.alpha = 1 - k; }).then(() => a.kill()); }); };
export function warm(ctx: Ctx, names: string[]): void { for (const n of names) ready(ctx, n); }
