// What one sees of a song: the dark lane that grows light, and for each player two ropes, a drum and the lanterns.
// Every rope is a curve from the upper edge down to its straw ring above the drum; lanterns slide along it at an even speed.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import { lit, thump } from './effects';
import type { Hand, News, Note, Round } from './judge';
import { PAL } from './skin';

const STEPS = 60;
interface Point { x: number; y: number }
const LAMP = { L: ['lamp-l', 62, 62], R: ['lamp-r', 56, 70], B: ['lamp-b', 80, 74] } as const;

/** A rope as points at even distances. Index 0 is the ring, STEPS the far end. */
class Rope {
  private points: Point[] = [];
  readonly long: number;
  constructor(readonly ring: Point, bend: Point, far: Point) {
    const raw: Point[] = [], sum = [0];
    for (let i = 0; i <= 200; i++) {
      const a = i / 200, b = 1 - a;
      raw.push({ x: b * b * ring.x + 2 * a * b * bend.x + a * a * far.x, y: b * b * ring.y + 2 * a * b * bend.y + a * a * far.y });
      if (i) sum.push(sum[i - 1] + Math.hypot(raw[i].x - raw[i - 1].x, raw[i].y - raw[i - 1].y));
    }
    this.long = sum[200];
    for (let k = 0, i = 0; k <= STEPS; k++) { while (i < 199 && sum[i + 1] < (k / STEPS) * this.long) i++; this.points.push(raw[Math.min(200, k === STEPS ? 200 : i)]); }
  }
  /** `u` 0 at the ring, 1 at the far end, a little below 0 just past the ring. */
  at(u: number): Point {
    const p = this.points, f = u * STEPS, i = Math.max(0, Math.min(STEPS - 1, Math.floor(f))), a = p[i], b = p[i + 1], k = f - i;
    return { x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k };
  }
}

/** Where the lit lanterns end up: three garlands over the roofs. */
export const GARLAND: Point[] = [];
for (const [y, sag, from, to] of [[226, 34, -400, 400], [176, 40, -330, 330], [128, 36, -250, 250]]) for (let i = 0; i < 16; i++) { const a = i / 15, c = a * 2 - 1; GARLAND.push({ x: from + (to - from) * a, y: y - sag * (1 - c * c) }); }

export class Lane {
  private night: Actor;
  private slots: Actor[] = [];
  private shine = 0;
  constructor(private ctx: Ctx, drawGarlands = true) {
    ctx.world.spawn({ x: 0, y: 0, image: 'lane', size: { width: 1080, height: 608 }, layer: -20 });
    this.night = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 1700, height: 1000, color: PAL.night }, layer: -10 });
    this.night.alpha = 0.72;
    if (!drawGarlands) return;
    for (let i = 0; i + 1 < GARLAND.length; i++) if (i % 16 !== 15) line(ctx, GARLAND[i], GARLAND[i + 1], 1.5, '#5a659c90', -8);
    this.slots = GARLAND.map((p, i) => { const a = ctx.world.spawn({ ...p, y: p.y - 9, image: i % 2 ? 'lamp-r' : 'lamp-l', size: i % 2 ? { width: 18, height: 22 } : { width: 21, height: 21 }, layer: -7 }); a.alpha = 0; return a; });
  }
  /** `light` 0 to 1. The lane follows slowly, so it never flickers. */
  update(dt: number, light: number): void {
    this.shine += (light - this.shine) * Math.min(1, dt * 1.5);
    this.night.alpha = 0.72 - 0.42 * this.shine;
    const on = this.shine * this.slots.length;
    // From the middle outwards, one after the other.
    this.slots.forEach((a, i) => { a.alpha = Math.max(0, Math.min(1, on - ((i * 29) % this.slots.length))) * 0.95; });
  }
}

export function line(ctx: Ctx, a: Point, b: Point, width: number, color: string, layer: number): Actor {
  const long = Math.hypot(b.x - a.x, b.y - a.y), l = ctx.world.spawn({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, shape: { kind: 'rect', width: long + 1, height: width, color }, layer });
  l.angle = (Math.atan2(b.y - a.y, b.x - a.x) * 180) / Math.PI;
  return l;
}

/** One player's place: ropes, rings, drum, sticks. `half` is half the width it may use. */
export class Place {
  private ropes: Record<Hand, Rope>;
  private rings: Record<Hand, Actor>;
  private sticks: Record<Hand, { a: Actor; beat: number }>;
  private shown = new Map<Note, Actor[]>();
  private pool = new Map<string, Actor[]>();
  private beads: Actor[] = [];
  private from = 0;
  readonly size: number;
  readonly drum: Point;
  constructor(private ctx: Ctx, private fire: Fx, readonly cx: number, half: number, private round: Round, private travel: number) {
    const s = (this.size = half > 300 ? 1 : 0.74), dx = 92 * s, y = -52;
    this.drum = { x: cx, y: -172 };
    const rope = (side: number): Rope => new Rope({ x: cx + side * dx, y }, { x: cx + side * half * 0.62, y: y + 20 }, { x: cx + side * half * 1.02, y: 214 });
    this.ropes = { L: rope(-1), R: rope(1) };
    const place = (side: Hand): Actor => {
      const r = this.ropes[side];
      // The rope runs above the way of the lanterns, which hang on it by their hooks.
      const up = (u: number): Point => { const p = r.at(u); return { x: p.x, y: p.y + 33 * s }; };
      for (let i = 0; i < 24; i++) line(ctx, up(i / 24), up((i + 1) / 24), 4 * s, '#c9a877', 2);
      const a = ctx.world.spawn({ ...r.ring, image: 'ring', size: { width: 92 * s, height: 92 * s }, layer: 4 });
      const back = ctx.world.spawn({ ...r.ring, shape: { kind: 'circle', radius: 36 * s, color: (side === 'L' ? PAL.left : PAL.right) + '30' }, layer: 3 });
      back.alpha = 1;
      return a;
    };
    ctx.world.spawn({ ...this.drum, image: 'drum', size: { width: 270 * s, height: 189 * s }, layer: 6 });
    this.rings = { L: place('L'), R: place('R') };
    const stick = (side: number): { a: Actor; beat: number } => ({ a: ctx.world.spawn({ x: cx + side * 120 * s, y: this.drum.y + 10 * s, image: 'stick', size: { width: 24 * s, height: 134 * s }, layer: 8 }), beat: 0 });
    this.sticks = { L: stick(-1), R: stick(1) };
    this.pose('L', 0); this.pose('R', 0);
  }

  ring(hand: Hand): Point { return this.ropes[hand].ring; }

  /** `k` 0 raised, 1 on the skin. The grip stays, the thick end comes down. */
  private pose(hand: Hand, k: number): void {
    const side = hand === 'L' ? -1 : 1, s = this.size, { a } = this.sticks[hand];
    const angle = (20 + 46 * k) * (Math.PI / 180), grip = { x: this.drum.x + side * 146 * s, y: this.drum.y - 46 * s + 10 * k * s };
    a.x = grip.x - side * Math.sin(angle) * 62 * s; a.y = grip.y + Math.cos(angle) * 62 * s;
    a.angle = side * angle * (180 / Math.PI);
  }

  /** The hand comes down, whether it met a lantern or not. */
  beat(hand: Hand): void { this.sticks[hand].beat = 1; this.fire.burst(thump(this.size), this.drum.x, this.drum.y + 34 * this.size, { layer: 7 }); }

  private take(image: string, w: number, h: number): Actor {
    const free = this.pool.get(image)?.pop(), a = free ?? this.ctx.world.spawn({ x: 0, y: 900, image, size: { width: w * this.size, height: h * this.size }, layer: 10 });
    a.visible = true; a.alpha = 1; a.scaleX = a.scaleY = 1; a.angle = 0;
    a.state.image = image;
    return a;
  }
  private give(a: Actor): void { a.visible = false; const k = a.state.image as string; (this.pool.get(k) ?? this.pool.set(k, []).get(k)!).push(a); }

  news(n: News): void {
    if (n.kind === 'hit') {
      const lamps = this.shown.get(n.note) ?? [], color = n.note.hand === 'B' ? PAL.gold : n.hand === 'L' ? PAL.left : PAL.right;
      this.shown.delete(n.note);
      lamps.forEach((a, i) => {
        const hand: Hand = n.note.hand === 'B' ? (i ? 'R' : 'L') : n.hand, r = this.ring(hand), to = GARLAND[(n.index * 29 + i * 7) % GARLAND.length];
        this.fire.burst(lit(color, n.grade === 'perfect', this.size * (n.note.hand === 'B' ? 1.3 : 1)), r.x, r.y, { layer: 12 });
        a.x = r.x; a.y = r.y;
        // Lit, it lets go of the rope and rises to the garlands.
        void a.tween({ x: to.x, y: to.y, scaleX: 0.3, scaleY: 0.3 }, 0.75, 'in-out').then(() => this.give(a));
      });
    } else if (n.kind === 'miss') {
      const lamps = this.shown.get(n.note) ?? [];
      this.shown.delete(n.note);
      // Unlit, it goes on down into the dark.
      for (const a of lamps) void a.tween({ y: a.y - 90 * this.size, alpha: 0, scaleX: 0.7, scaleY: 0.7 }, 0.4, 'in').then(() => this.give(a));
    } else if (n.kind === 'roll') {
      for (const hand of ['L', 'R'] as Hand[]) { const r = this.ring(hand); this.fire.burst(lit('#ff8fc0', false, this.size * 0.8), r.x, r.y, { layer: 12 }); }
    }
  }

  /** Puts every lantern where it is at second `t` of the song. */
  update(dt: number, t: number): void {
    const { notes, rolls } = this.round.chart, put = (a: Actor, hand: Hand, at: number): void => { const p = this.ropes[hand].at((at - t) / this.travel); a.x = p.x; a.y = p.y; };
    while (this.from < notes.length && notes[this.from].grade) this.from++;
    for (let i = this.from; i < notes.length && notes[i].t < t + this.travel; i++) {
      const n = notes[i];
      if (n.grade) continue;
      let lamps = this.shown.get(n);
      if (!lamps) { const [image, w, h] = LAMP[n.hand]; lamps = [this.take(image, w, h)]; if (n.hand === 'B') lamps.push(this.take(image, w, h)); this.shown.set(n, lamps); for (const a of lamps) a.layer = 10 + 1 - i / 2000; }
      const sides: Hand[] = n.hand === 'B' ? ['L', 'R'] : [n.hand], far = (n.t - t) / this.travel;
      lamps.forEach((a, k) => { put(a, sides[k], n.t); a.alpha = Math.min(1, (1 - far) * 6); });
    }
    let used = 0;
    for (const r of rolls) {
      if (r.end < t || r.t > t + this.travel) continue;
      for (let at = r.t; at <= r.end + 0.001; at += 0.11) {
        if (at < t || at > t + this.travel) continue;
        for (const hand of ['L', 'R'] as Hand[]) {
          const a = (this.beads[used] ??= this.ctx.world.spawn({ x: 0, y: 900, image: 'bead', size: { width: 30 * this.size, height: 30 * this.size }, layer: 9 }));
          used++; a.visible = true; put(a, hand, at); a.alpha = Math.min(1, (1 - (at - t) / this.travel) * 6);
        }
      }
    }
    for (let i = used; i < this.beads.length; i++) this.beads[i].visible = false;
    for (const hand of ['L', 'R'] as Hand[]) {
      const s = this.sticks[hand], ring = this.rings[hand];
      if (s.beat > 0) { s.beat = Math.max(0, s.beat - dt * 6.5); this.pose(hand, Math.min(1, s.beat * 1.35)); ring.scaleX = ring.scaleY = 1 + 0.07 * s.beat; }
    }
  }
}
