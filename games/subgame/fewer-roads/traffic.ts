// What moves on the map: the roads that grow and redden with their traffic, and the cars that drive on them.
import type { Actor, Ctx, Vec2 } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { AMBER, BRICK, GREEN, picture } from './art';
import { rgba } from './brush';
import { MAP, roadShape } from './plan';
import type { Day, Town, Way } from './rules';

const FINE = 1.2;
const FAST = rgba(GREEN), SLOW = rgba(AMBER), JAM = rgba(BRICK), LINE = rgba('#3b3346'), DASH = rgba('#fffaf0');

/** One road as its cells: where, which side, how far from the middle, how far along. */
interface Strip { cell: Int32Array; far: Float32Array; side: Uint8Array; along: Float32Array; wide: boolean }

/** The colour of a road that costs `extra` minutes more than an empty one. */
function heat(extra: number): [number, number, number] {
  const k = extra / 5, a = k < 1 ? FAST : SLOW, b = k < 1 ? SLOW : JAM, t = k < 1 ? k : Math.min(1, (k - 1) / 1.4);
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
}

export class Roads {
  private p: Pixels;
  private strips: Strip[] = [];
  readonly shapes: Vec2[][] = [];
  constructor(ctx: Ctx, private town: Town, readonly map: number, layer: number) {
    const cols = Math.round(MAP.width * FINE), rows = Math.round(MAP.height * FINE);
    this.p = pixels(ctx, { x: MAP.x, y: MAP.y, width: MAP.width, height: MAP.height, cols: cols, rows: rows, layer: layer, smooth: true });
    town.roads.forEach((_r, i) => this.lay(i));
  }
  private lay(i: number): void {
    const { cols, rows } = this.p, shape = roadShape(this.map, i, this.town), reach = 27 * FINE;
    this.shapes[i] = shape;
    const q = shape.map((v) => ({ x: (v.x - MAP.x + MAP.width / 2) * FINE, y: (MAP.y + MAP.height / 2 - v.y) * FINE }));
    const near = new Map<number, [number, number, number]>();
    for (let k = 0; k < q.length - 1; k++) {
      const a = q[k], b = q[k + 1], dx = b.x - a.x, dy = b.y - a.y, dd = dx * dx + dy * dy;
      for (let y = Math.max(0, Math.floor(Math.min(a.y, b.y) - reach)); y < Math.min(rows, Math.max(a.y, b.y) + reach); y++) for (let x = Math.max(0, Math.floor(Math.min(a.x, b.x) - reach)); x < Math.min(cols, Math.max(a.x, b.x) + reach); x++) {
        const u = x + 0.5 - a.x, v = y + 0.5 - a.y, t = Math.max(0, Math.min(1, (u * dx + v * dy) / dd)), d = Math.hypot(u - dx * t, v - dy * t);
        if (d > reach) continue;
        const c = y * cols + x, old = near.get(c);
        // Cars keep to the left: on the left of a road from its first house to its second lies side 0.
        if (!old || d < old[0]) near.set(c, [d, u * dy - v * dx > 0 ? 0 : 1, (k + t) / (q.length - 1)]);
      }
    }
    const n = near.size, s: Strip = { cell: new Int32Array(n), far: new Float32Array(n), side: new Uint8Array(n), along: new Float32Array(n), wide: this.town.roads[i][3] < 1 };
    let j = 0;
    for (const [c, [d, side, t]] of near) { s.cell[j] = c * 4; s.far[j] = d / FINE; s.side[j] = side; s.along[j] = t; j++; }
    this.strips[i] = s;
  }
  /** Paints all roads as they are now. */
  paint(day: Day, shut: readonly number[]): void {
    const { data } = this.p;
    for (const s of this.strips) for (let i = 0; i < s.cell.length; i++) data[s.cell[i] + 3] = 0;
    this.strips.forEach((s, r) => {
      const closed = shut.includes(r), slow = this.town.roads[r][3], load = [day.load[r * 2], day.load[r * 2 + 1]], tint = load.map((x) => closed ? [203, 190, 160] as [number, number, number] : heat(x * slow));
      const half = load.map((x) => closed ? 9 : s.wide ? 18 : 9.5 + Math.min(8, x * slow * 0.7)), dash = s.wide ? 0.052 : 0.075;
      for (let i = 0; i < s.cell.length; i++) {
        const d = s.far[i], h = half[s.side[i]], edge = h + 2.6 - d;
        if (edge <= 0) continue;
        const a = Math.min(1, edge * FINE), ink = Math.min(1, Math.max(0, (d - h) * FINE + 0.5)), c = tint[s.side[i]], shine = 1 + (1 - d / h) * 0.1;
        let red = c[0] * shine, green = c[1] * shine, blue = c[2] * shine;
        if (d < (s.wide ? 1.7 : 1) + 0.5 && !closed) { const on = s.wide ? (s.along[i] / dash) % 1 < 0.55 : true, k = on ? Math.min(1, (s.wide ? 1.7 : 1) + 0.5 - d) * (s.wide ? 0.95 : 0.35) : 0; red += (DASH[0] - red) * k; green += (DASH[1] - green) * k; blue += (DASH[2] - blue) * k; }
        red += (LINE[0] - red) * ink; green += (LINE[1] - green) * ink; blue += (LINE[2] - blue) * ink;
        const at = s.cell[i], u = data[at + 3] / 255, out = a + u * (1 - a), w = a / out;
        data[at] = Math.min(255, red * w + data[at] * (1 - w)); data[at + 1] = Math.min(255, green * w + data[at + 1] * (1 - w)); data[at + 2] = Math.min(255, blue * w + data[at + 2] * (1 - w)); data[at + 3] = out * 255;
      }
    });
    this.p.paint();
  }
  clear(): void { this.p.actor.kill(); }
  /** The road under a point, or -1. */
  at(x: number, y: number, reach = 36): number {
    let best = -1, low = reach;
    // Near a house several roads meet: there none is meant.
    this.shapes.forEach((s, i) => s.forEach((v, k) => { if (k < 4 || k > 20) return; const d = Math.hypot(v.x - x, v.y - y); if (d < low) { low = d; best = i; } }));
    return best;
  }
  middle(i: number): Vec2 { return this.shapes[i][12]; }
}

interface Car { trip: number; arcs: number[]; leg: number; t: number; side: number; actor: Actor; way: number }

export class Cars {
  private all: Car[] = [];
  /** How fast the hands of the clock go: seconds of play for a minute on the road. */
  pace = 0.42;
  constructor(ctx: Ctx, private town: Town, private roads: Roads, private day: Day, private shut: readonly number[], layer: number, count = 66) {
    const total = town.trips.reduce((s, t) => s + t[2], 0);
    town.trips.forEach(([, , n], trip) => {
      const mine = Math.max(8, Math.round(n / total * count)), [w, h] = picture(ctx, 'car' + trip);
      for (let i = 0; i < mine; i++) {
        const car: Car = { trip: trip, arcs: [], leg: 0, t: 0, side: ctx.random.range(-1, 1), actor: ctx.world.spawn({ x: 0, y: 0, image: 'car' + trip, size: { width: w, height: h }, layer: layer + trip * 0.1 }), way: -1 };
        this.all.push(car);
        this.start(car);
        // Spread over the whole way, as thick as the minutes on each road.
        let min = ctx.random.next() * car.arcs.reduce((s, a) => s + day.time[a], 0);
        while (min > day.time[car.arcs[car.leg]] && car.leg < car.arcs.length - 1) min -= day.time[car.arcs[car.leg++]];
        car.t = Math.min(0.99, min / day.time[car.arcs[car.leg]]);
        this.place(car);
      }
    });
  }
  /** A car leaves home and takes the way that has too few cars for what the day says. */
  private start(car: Car): void {
    const { ways, flow } = this.day, mine = this.all.filter((c) => c.trip === car.trip), total = this.town.trips[car.trip][2];
    let best = -1, need = -Infinity;
    ways.forEach((w, i) => {
      if (w.trip !== car.trip || flow[i] < 0.02) return;
      // Cars on a long way stay longer, but the shares counted here are those of drivers, not of minutes: all used ways take equally long.
      const lack = flow[i] / total * mine.length - mine.filter((c) => c !== car && c.way === i).length;
      if (lack > need) { need = lack; best = i; }
    });
    car.way = best; car.arcs = ways[best].arcs; car.leg = 0; car.t = 0;
  }
  /** New traffic: cars before a shut road look for another way at the next corner, the others change when they start again. */
  change(day: Day, shut: readonly number[]): void {
    const same = this.shut.length === shut.length && this.shut.every((r) => shut.includes(r));
    this.day = day; this.shut = shut.slice();
    if (same) return;
    for (const c of this.all) {
      const key = c.arcs.join(), found = day.ways.findIndex((w) => w.trip === c.trip && w.arcs.join() === key);
      c.way = found;
      if (!c.arcs.slice(c.leg + 1).some((a) => shut.includes(a >> 1))) continue;
      const here = c.arcs[c.leg], [a, b] = this.town.roads[here >> 1], at = here & 1 ? a : b, rest = this.quickest(at, this.town.trips[c.trip][1]);
      if (rest) { c.arcs = [here, ...rest]; c.leg = 0; } else c.arcs = c.arcs.slice(0, c.leg + 1);
    }
  }
  private quickest(from: number, to: number): number[] | null {
    const cost = new Array<number>(9).fill(Infinity), by = new Array<number>(9).fill(-1), done = new Set<number>();
    cost[from] = 0;
    for (;;) {
      let at = -1;
      for (let i = 0; i < 9; i++) if (!done.has(i) && cost[i] < Infinity && (at < 0 || cost[i] < cost[at])) at = i;
      if (at < 0) return null;
      if (at === to) break;
      done.add(at);
      this.town.roads.forEach(([a, b], r) => {
        if (this.shut.includes(r) || (a !== at && b !== at)) return;
        const arc = r * 2 + (a === at ? 0 : 1), next = a === at ? b : a, c = cost[at] + this.day.time[arc];
        if (c < cost[next]) { cost[next] = c; by[next] = arc; }
      });
    }
    const arcs: number[] = [];
    for (let at = to; at !== from;) { const arc = by[at]; arcs.unshift(arc); at = this.town.roads[arc >> 1][arc & 1 ? 1 : 0]; }
    return arcs;
  }
  private place(c: Car): void {
    const arc = c.arcs[c.leg], shape = this.roads.shapes[arc >> 1], back = arc & 1, u = Math.min(23.999, Math.max(0, (back ? 1 - c.t : c.t) * 24)), i = Math.floor(u), p = shape[i], q = shape[i + 1], k = u - i;
    const dx = (q.x - p.x) * (back ? -1 : 1), dy = (q.y - p.y) * (back ? -1 : 1), far = Math.hypot(dx, dy), wide = this.town.roads[arc >> 1][3] < 1, lane = wide ? 9 + c.side * 3 : 6 + c.side * 2.5;
    c.actor.x = p.x + (q.x - p.x) * k - dy / far * lane; c.actor.y = p.y + (q.y - p.y) * k + dx / far * lane;
    c.actor.angle = Math.atan2(dy, dx) * 180 / Math.PI;
    // Out of the gate and into it.
    const start = c.leg === 0 ? Math.min(1, c.t * 7) : 1, end = c.leg === c.arcs.length - 1 ? Math.min(1, (1 - c.t) * 7) : 1;
    c.actor.alpha = Math.min(start, end);
  }
  tick(dt: number): void {
    for (const c of this.all) {
      c.t += dt / (this.day.time[c.arcs[c.leg]] * this.pace);
      if (c.t >= 1) { c.t = 0; c.leg++; if (c.leg >= c.arcs.length) this.start(c); }
      this.place(c);
    }
  }
  /** Only one group in full colour; -1 shows all. */
  only(trip: number): void { for (const c of this.all) c.actor.visible = trip < 0 || c.trip === trip; }
}

/** Points along a whole way, evenly spaced, for showing it as a dotted line. */
export function dotsOn(roads: Roads, way: Way, step: number, lane: number): Vec2[] {
  const out: Vec2[] = [];
  let rest = step / 2;
  for (const arc of way.arcs) {
    const s = roads.shapes[arc >> 1], p = arc & 1 ? s.slice().reverse() : s;
    for (let i = 0; i < p.length - 1; i++) {
      const dx = p[i + 1].x - p[i].x, dy = p[i + 1].y - p[i].y, far = Math.hypot(dx, dy);
      while (rest < far) { out.push({ x: p[i].x + dx / far * rest - dy / far * lane, y: p[i].y + dy / far * rest + dx / far * lane }); rest += step; }
      rest -= far;
    }
  }
  return out;
}
