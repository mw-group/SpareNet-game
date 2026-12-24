// Echo Lap, what a race looks like: the ground rolls down, cars, plates, gates, wind. The camera looks north and only moves along the lap.
import type { Actor } from '../../../engine/api/core';
import { COAT, INK } from './art';
import { ACROSS, PX, tile, tiles } from './ground';
import { L, type Stage } from './kit';
import { half, middle, plateX, type Race, slope, type Track, WIND } from './rules';

/** Where the own car stands on the picture. */
export const BASE = -350;
interface Thing { a: Actor; s: number; x: number; fn?: (a: Actor, y: number) => void }
interface Ghost { a: Actor; n: Actor; streaks: Actor[]; seen: number }

export class RoadView {
  private s: Stage; private t: Track; private no: number; private grounds: Actor[] = []; private things: Thing[] = []; private ghosts = new Map<number, Ghost>(); private own: Actor; private lit = -1; private dark: Actor[] = []; private ask = 0; private wet: Actor[] = [];
  private turned = 0; private sail = 0; private gates: { bar: Actor; open: number }[] = []; private down: number[] = []; readonly base: number;
  constructor(s: Stage, t: Track, no: number, base = BASE) {
    this.s = s; this.t = t; this.no = no; this.base = base;
    for (let i = 0; i < 5; i++) this.grounds.push(s.ctx.world.spawn({ x: 0, y: 0, image: this.ground(i), layer: L.back }));
    const put = (name: string, at: number, x: number, layer: number, k = 1, fn?: (a: Actor, y: number) => void): Actor => { const a = s.pic(name, 0, 0, layer, k); this.things.push({ a: a, s: at, x: x, fn: fn }); return a; };
    put('line', 0, middle(t, 0), L.line, Math.min(1.1, half(t, 0) / 218)); t.pools?.forEach(([a, o]) => put('pool', a, middle(t, a) + o, L.line));
    t.crates?.forEach(([a, o]) => put('crate', a, middle(t, a) + o, L.plate));
    t.plates?.forEach((p, i) => { const k = Math.min(3, p.key), face = put('plate-' + k, p.at, plateX(t, i), L.plate); this.down.push(-1); this.things[this.things.length - 1].fn = (a) => { a.setImage(s.art.need((s.ctx.time.now < this.down[i] ? 'down-' : 'plate-') + k)); }; void face; });
    t.tunnels?.forEach(([a, l]) => { for (const q of [a, a + l]) put('portal', q, middle(t, q), L.over); });
    (t.splits ?? []).forEach((q, i) => {
      const m = middle(t, q.at + 1), x = m + q.side * 94, k = Math.min(3, q.key);
      if (q.kind === 'table') { const a = put('table', q.at + q.len / 2, middle(t, q.at + q.len / 2) + q.side * 94, L.line, 0.52); this.gates.push({ bar: a, open: 0 }); return; }
      if (q.kind === 'mill') { const c = q.at + q.len * 0.3, a = put('sails', c, middle(t, c) + q.side * 210, L.over, 1.05); this.gates.push({ bar: a, open: 0 }); return; }
      put('sign-' + k, q.at - 1, m + q.side * 190, L.plate, 1.1);
      if (q.kind === 'bridge') { put('bridge', q.at + q.len / 2, middle(t, q.at + q.len / 2) + q.side * 94, L.line, 1); }
      const bar = put('bar-' + k, q.at + 0.6, x, L.plate + 2, 1); this.gates.push({ bar: bar, open: 0 }); void i;
    });
    // Things beside the road, always the same for a track
    for (let k = 0, at = 6; at < t.long - 4; k++, at += 9 + (k * 7) % 11) { const side = (k * 5 + no) % 3 ? (k % 2 ? 1 : -1) : k % 4 < 2 ? 1 : -1, m = middle(t, at), w = half(t, at), room = 380 - (side > 0 ? m : -m) - w; if (room < 74 || t.plates?.some((p) => Math.abs(p.at - at) < 7 && p.side === side) || t.splits?.some((q) => Math.abs(q.at - at) < 9 || q.kind === 'mill' && Math.abs(q.at + q.len * 0.3 - at) < 22)) continue; put(`side-${t.land}-${(k * 3 + (k >> 2)) % 3}`, at, m + side * (w + 26 + Math.min(room - 40, 54 + (k * 31) % 60)), L.plate - 2, 0.86 + ((k * 13) % 5) * 0.05); }
    this.own = s.pic('car-0', 0, base, L.car + 2, 0.86);
    if (t.dark) { this.dark.push(s.ctx.world.spawn({ x: 0, y: 0, image: s.art.make('night-1', 760, 1460, 0.25, (b) => { const p = b.scale, img = b as unknown as { ink: Float32Array; w: number; h: number }; void p; for (let y = 0; y < img.h; y++) for (let x = 0; x < img.w; x++) { const u = (x / img.w - 0.5) * 760, v = (0.5 - y / img.h) * 1460 - base, d = Math.hypot(u / 1.05, Math.max(0, v - 60) / 2.1, Math.min(0, v - 60) / 0.9), a = 0.93 * Math.min(1, Math.max(0, (d - 130) / 170)), i = (y * img.w + x) * 4; img.ink[i] = 0.015 * a; img.ink[i + 1] = 0.02 * a; img.ink[i + 2] = 0.11 * a; img.ink[i + 3] = a; } }), layer: L.night })); }
  }
  private ground(n: number): string { const c = tiles(this.t), k = ((n % c) + c) % c, name = `land-${this.no}-${k}`; if (!this.s.art.has(name)) { const { pixels, h } = tile(this.t, k, this.no); this.s.art.raw(name, pixels, ACROSS, h); } return name; }
  /** Gives the memory of the ground back. */
  leave(): void { for (let i = 0; i < tiles(this.t); i++) this.s.art.forget(`land-${this.no}-${i}`); }
  /** Paints one more piece; true when all are there. */
  prepare(): boolean { const c = tiles(this.t); if (this.ask < c) this.ground(this.ask++); return this.ask >= c; }
  press(plate: number): void { this.down[plate] = this.s.ctx.time.now + 0.5; }
  light(until: number): void { this.lit = until; }
  /** Where the car is now, between two steps of the rules, so that it rolls evenly on every screen. */
  private here = 0;
  y(s: number, _r?: Race): number { let d = s - this.here; const l = this.t.long; if (d > l / 2) d -= l; if (d < -l / 2) d += l; return this.base + d * PX; }
  update(r: Race, dt: number, ahead = 0): void {
    this.here = r.s + (r.over ? 0 : r.v * ahead);
    const t = this.t, long = t.long / tiles(t), k0 = Math.floor((this.here - (this.base + 700) / PX) / long);
    this.grounds.forEach((g, i) => { const k = k0 + i, y = this.base + ((k + 0.5) * long - this.here) * PX; g.visible = y - long * PX / 2 < 720; if (g.visible) { g.setImage(this.ground(k)); g.y = y; } });
    for (const q of this.things) { const y = this.y(q.s, r); q.a.visible = y > -960 && y < 960; if (!q.a.visible) continue; q.a.x = q.x; q.a.y = y; q.fn?.(q.a, y); }
    // Wet patches of earlier laps
    while (this.wet.length < r.wet.length) this.wet.push(this.s.pic('wet', 0, 0, L.line + 1)); r.wet.forEach((q, i) => { const a = this.wet[i], y = this.y(q.s, r); a.visible = y > -780 && y < 780; a.x = middle(t, q.s) + q.x; a.y = y; });
    (t.splits ?? []).forEach((q, i) => {
      const g = this.gates[i], free = r.free(i), y = g.bar.y; g.open += ((q.kind === 'table' ? 0 : free ? 1 : 0) - g.open) * Math.min(1, dt * 9);
      if (q.kind === 'table') { this.turned += (r.turned - this.turned) * Math.min(1, dt * 6); g.bar.angle = 90 - this.turned * 90; }
      else if (q.kind === 'mill') { if (r.until[i] <= r.time) this.sail = -(r.time % 6) / 6 * 360; g.bar.angle += (((this.sail - g.bar.angle) % 360 + 540) % 360 - 180) * Math.min(1, dt * 12); }
      else { g.bar.angle = -q.side * 82 * g.open; g.bar.x = middle(t, q.at + 1) + q.side * (94 + 62 * g.open); g.bar.y = y + 58 * g.open; }
    });
    // Echoes
    const seen = new Set<number>();
    for (const e of r.echoes) {
      if (!e.on) continue; seen.add(e.no); let g = this.ghosts.get(e.no);
      if (!g) { const i = e.no === 0 ? 8 : 1 + (e.no - 1) % 7; g = { a: this.s.pic('car-' + i, 0, 0, L.car, 0.86), n: this.s.sign(0, 0, e.no ? String(e.no) : '', 27, INK, L.car + 1), streaks: [0, 1, 2, 3].map(() => this.s.pic('streak', 0, 0, L.car - 1)), seen: 0 }; this.ghosts.set(e.no, g); }
      g.seen = Math.min(1, g.seen + dt * 5); const x = r.echoX(e), es = e.s + ((e.lap.s[e.i + 1] ?? e.s) - e.s) * ahead * 60, y = this.y(es, r), on = y < 800 && y > -800, turn = -Math.atan(slope(t, Math.min(t.long, e.s)) / PX) * 57 * 0.8; g.a.visible = g.n.visible = on; g.a.x = g.n.x = x; g.a.y = y; g.n.y = y - 10; g.a.angle = turn; g.a.alpha = 0.9 * g.seen; g.a.scaleX = g.a.scaleY = 0.86 * (0.6 + 0.4 * g.seen);
      const d = es - this.here, near = d > WIND[0] - 2 && d < WIND[1] + 14, mine = d > WIND[0] && d < WIND[1] && Math.abs(x - r.x) < 46;
      g.streaks.forEach((q, i) => { const u = (r.time * 1.9 + i * 0.25) % 1; q.visible = on && near; q.x = x + [-26, 18, -8, 30][i]; q.y = y - 70 - u * 250; q.alpha = (mine ? 0.95 : 0.4) * Math.sin(u * Math.PI); q.scaleY = mine ? 1.3 : 0.9; });
    }
    for (const [n, g] of this.ghosts) if (!seen.has(n)) { g.a.kill(); g.n.kill(); for (const q of g.streaks) q.kill(); this.ghosts.delete(n); }
    const o = this.own; o.x = r.x; o.y = this.base; o.angle = -Math.atan(slope(t, r.s) / PX) * 57 * 0.8; const hurt = r.hurt > 0 && r.v < 26 ? 0.92 : 1; o.scaleX = 0.86 * hurt; o.scaleY = 0.86 * (hurt < 1 ? 0.88 : r.draft > 0.3 || r.swing > 0 ? 1.05 : 1); if (r.slip > 0) o.angle += 9 * Math.sin(r.time * 9);
    for (const a of this.dark) { const to = r.s < this.lit ? 0.12 : 1; a.alpha += (to - a.alpha) * Math.min(1, dt * 4); }
  }
}
export const coat = (no: number): string => COAT[no === 0 ? 8 : 1 + (no - 1) % 7];

