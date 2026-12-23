// What one sees of a song: the dark lane that grows light, and for each player two ropes, a drum and the lanterns.
// Every rope is a curve from the upper edge down to its straw ring above the drum; lanterns slide along it at an even speed.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import { lit, thump } from './effects';
import type { Hand, News, Note, Round } from './judge';
import { LIGHTS } from './lights';
import { PAL } from './skin';

const STEPS = 60;
interface Point { x: number; y: number }
const LAMP = { L: ['lamp-l', 82, 82], R: ['lamp-r', 74, 92], B: ['lamp-b', 106, 98] } as const;
/** The rope runs this far above the way of the lanterns, which hang on it by their hooks. */
const HANG = 43;
/** Seconds in which the thin circle closes on its ring. */
const CLOSING = 0.6;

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

/** Where the lit lanterns end up: three garlands of sixteen in the sky. Two players leave less room for them, and in the menus one
 * garland along the upper edge keeps clear of the words. */
const ROWS = [[[250, 24, 175], [204, 28, 265], [164, 24, 330]], [[196, 20, 420], [168, 26, 330], [142, 26, 190]], [[268, 8, 470]]];
const garlands = (rows: number): Point[] => ROWS[rows].flatMap(([y, sag, wide]) => Array.from({ length: 16 }, (_, i) => { const c = (i / 15) * 2 - 1; return { x: wide * c, y: y - sag * (1 - c * c) }; }));

/** The light at which each house, the stalls and the river come alive, in the order of lights.ts. */
const COMES = [0.03, 0.07, 0.11, 0.16, 0.2, 0.25, 0.29, 0.34, 0.38, 0.42, 0.47, 0.52];
/** Who comes out to listen: place, picture, looking the other way, and from which light on. */
type Guest = [x: number, y: number, image: string, width: number, height: number, turned: boolean, from: number];
const GUESTS: Guest[][] = [
  [[-222, -212, 'folk-a', 90, 130, false, 0.1], [230, -206, 'folk-b', 104, 139, false, 0.18], [-318, -222, 'folk-c', 104, 104, false, 0.27], [322, -212, 'folk-a', 90, 130, true, 0.36], [-420, -204, 'folk-b', 104, 139, true, 0.45], [420, -222, 'folk-c', 104, 104, true, 0.55]],
  [[-52, -214, 'folk-a', 82, 118, false, 0.1], [50, -208, 'folk-b', 96, 128, false, 0.2], [-422, -222, 'folk-c', 96, 96, false, 0.32], [424, -216, 'folk-a', 82, 118, true, 0.45]],
];
const soft = (v: number): number => { const k = Math.max(0, Math.min(1, v)); return k * k * (3 - 2 * k); };

export class Lane {
  readonly garland: Point[];
  private lights: Actor[];
  private whole: Actor;
  private slots: Actor[];
  private guests: { a: Actor; y: number; from: number; here: number; turn: number }[];
  private boats: { a: Actor; from: number; x: number; far: number; slow: number }[];
  private shine = 0;
  private clock = 0;
  /** `players` 0 is the lane behind a menu. */
  constructor(ctx: Ctx, players = 0) {
    const see = (image: string, x: number, y: number, width: number, height: number, layer: number): Actor => { const a = ctx.world.spawn({ x, y, image, size: { width, height }, layer }); a.alpha = 0; return a; };
    see('dark', 0, 0, 1080, 608, -20).alpha = 1;
    this.lights = LIGHTS.map(([x, y, w, h], i) => see('glow-' + i, x, y, w, h, -19));
    this.whole = see('lane', 0, 0, 1080, 608, -18);
    this.boats = [see('boat', 0, -92, 50, 34, -17), see('boat', 0, -112, 34, 23, -17)].map((a, i) => ({ a, from: 0.3 + i * 0.28, x: i ? 300 : 262, far: i ? 46 : 52, slow: i ? 0.07 : 0.09 }));
    this.guests = GUESTS[players === 2 ? 1 : 0].map(([x, y, image, w, h, turned, from], i) => { const a = see(image, x, y, w, h, 2); if (turned) a.scaleX = -1; return { a, y, from, here: 0, turn: i % 2 }; });
    const all = (this.garland = garlands([2, 0, 1][players]));
    for (let i = 0; i + 1 < all.length; i++) if (i % 16 !== 15) line(ctx, all[i], all[i + 1], 1.5, '#5a659c90', -8);
    this.slots = all.map((p, i) => (i % 2 ? see('lamp-r', p.x, p.y - 11, 23, 29, -7) : see('lamp-l', p.x, p.y - 11, 27, 27, -7)));
  }
  /** `light` 0 to 1, `beat` the beat of the song that the listeners nod to. The lane follows slowly, so nothing flickers. */
  update(dt: number, light: number, beat = 0): void {
    this.clock += dt;
    const now = (this.shine += (light - this.shine) * Math.min(1, dt * 1.5));
    this.lights.forEach((a, i) => { a.alpha = soft((now - COMES[i]) / 0.05); });
    // Between the houses it stays dark until the whole lane is awake.
    this.whole.alpha = soft((now - 0.55) / 0.35);
    for (const b of this.boats) { b.a.alpha = soft((now - b.from) / 0.06); b.a.x = b.x + Math.sin(this.clock * b.slow) * b.far; }
    for (const g of this.guests) {
      // They come up the steps, take their place and nod along, one every two beats.
      g.here = Math.max(0, Math.min(1, g.here + (now >= g.from ? dt : now < g.from - 0.05 ? -dt : 0) / 1.4));
      g.a.alpha = soft(g.here * 1.6);
      g.a.y = g.y - 46 * (1 - soft(g.here)) + 2.5 * (1 - Math.cos((beat + g.turn) * Math.PI));
    }
    const on = now * this.slots.length;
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
  private rings: Record<Hand, { ring: Actor; back: Actor; halo: Actor }>;
  private sticks: Record<Hand, { a: Actor; beat: number }>;
  private shown = new Map<Note, Actor[]>();
  private pool = new Map<string, Actor[]>();
  private beads: Actor[] = [];
  private from = 0;
  readonly size: number;
  readonly drum: Point;
  constructor(private ctx: Ctx, private fire: Fx, readonly cx: number, half: number, private round: Round, private travel: number, private garland: Point[]) {
    const s = (this.size = half > 300 ? 1 : 0.74), dx = 112 * s, y = s < 1 ? -44 : -28;
    this.drum = { x: cx, y: -172 };
    const rope = (side: number): Rope => new Rope({ x: cx + side * dx, y }, { x: cx + side * half * 0.62, y: y + 20 }, { x: cx + side * half * 1.02, y: 158 });
    this.ropes = { L: rope(-1), R: rope(1) };
    const place = (side: Hand): { ring: Actor; back: Actor; halo: Actor } => {
      const r = this.ropes[side], up = (u: number): Point => { const p = r.at(u); return { x: p.x, y: p.y + HANG * s }; };
      for (let i = 0; i < 24; i++) line(ctx, up(i / 24), up((i + 1) / 24), 4 * s, '#c9a877', 2);
      const back = ctx.world.spawn({ ...r.ring, shape: { kind: 'circle', radius: 49 * s, color: side === 'L' ? PAL.left : PAL.right }, layer: 3 });
      back.alpha = 0.2;
      const ring = ctx.world.spawn({ ...r.ring, image: 'ring', size: { width: 122 * s, height: 122 * s }, layer: 4 });
      const halo = ctx.world.spawn({ ...r.ring, image: side === 'L' ? 'halo-l' : 'halo-r', size: { width: 122 * s, height: 122 * s }, layer: 5 });
      halo.alpha = 0;
      return { ring, back, halo };
    };
    ctx.world.spawn({ ...this.drum, image: 'drum', size: { width: 296 * s, height: 207 * s }, layer: 6 });
    this.rings = { L: place('L'), R: place('R') };
    const stick = (side: number): { a: Actor; beat: number } => ({ a: ctx.world.spawn({ x: cx + side * 120 * s, y: this.drum.y + 10 * s, image: 'stick', size: { width: 26 * s, height: 142 * s }, layer: 8 }), beat: 0 });
    this.sticks = { L: stick(-1), R: stick(1) };
    this.pose('L', 0); this.pose('R', 0);
  }

  ring(hand: Hand): Point { return this.ropes[hand].ring; }

  /** `k` 0 raised, 1 on the skin. The grip stays, the thick end comes down. */
  private pose(hand: Hand, k: number): void {
    const side = hand === 'L' ? -1 : 1, s = this.size, { a } = this.sticks[hand];
    const angle = (20 + 46 * k) * (Math.PI / 180), grip = { x: this.drum.x + side * 158 * s, y: this.drum.y - 46 * s + 10 * k * s };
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
        const hand: Hand = n.note.hand === 'B' ? (i ? 'R' : 'L') : n.hand, r = this.ring(hand), to = this.garland[(n.index * 29 + i * 7) % this.garland.length];
        this.fire.burst(lit(color, n.grade === 'perfect', this.size * (n.note.hand === 'B' ? 1.3 : 1)), r.x, r.y, { layer: 12 });
        a.x = r.x; a.y = r.y;
        // Lit, it lets go of the rope and rises to the garlands.
        void a.tween({ x: to.x, y: to.y, scaleX: 0.32, scaleY: 0.32 }, 0.75, 'in-out').then(() => this.give(a));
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
          const a = (this.beads[used] ??= this.ctx.world.spawn({ x: 0, y: 900, image: 'bead', size: { width: 40 * this.size, height: 40 * this.size }, layer: 9 }));
          used++; a.visible = true; put(a, hand, at); a.alpha = Math.min(1, (1 - (at - t) / this.travel) * 6);
        }
      }
    }
    for (let i = used; i < this.beads.length; i++) this.beads[i].visible = false;
    for (const hand of ['L', 'R'] as Hand[]) {
      const s = this.sticks[hand], { ring, back, halo } = this.rings[hand];
      if (s.beat > 0) { s.beat = Math.max(0, s.beat - dt * 6.5); this.pose(hand, Math.min(1, s.beat * 1.35)); ring.scaleX = ring.scaleY = 1 + 0.07 * s.beat; }
      // The sign for the eye: a thin circle closes on the ring and reaches it on the beat, and the ring fills with light.
      let next: Note | undefined;
      for (let i = this.from; i < notes.length && notes[i].t < t + CLOSING; i++) if (!notes[i].grade && notes[i].t > t - 0.05 && (notes[i].hand === hand || notes[i].hand === 'B')) { next = notes[i]; break; }
      const near = next ? 1 - Math.max(0, next.t - t) / CLOSING : 0;
      halo.alpha = 0.9 * near;
      halo.scaleX = halo.scaleY = 1.9 - 0.9 * near;
      const want = 0.2 + 0.45 * Math.max(0, near * 2 - 1);
      back.alpha += (want - back.alpha) * Math.min(1, dt * 14);
    }
  }
}
