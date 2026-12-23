// How an aeroplane flies. No pictures here, and nothing by chance: the same start and the same hands on the
// controls always give the same flight, so whole missions can be flown by a program (check-missions.mjs).
//
// Metres, seconds, degrees at the edges and radians inside. x east, y up, z north.

import { SKIN, solidAt, type SolidKind } from './bump';
import { ground, type Field } from './world';

export type V3 = [number, number, number];
export type PlaneId = 'clover' | 'walnut' | 'pepper';

/** What a type of aeroplane is like, in the numbers a pilot would ask for. */
export interface PlaneType {
  id: PlaneId;
  /** Slowest speed that still carries it, clean (m/s), and the fastest level flight. */
  stall: number; top: number;
  /** Pull of the propeller at a standstill (m/s²). */
  pull: number;
  /** Metres forward for one metre down without engine. */
  glide: number;
  /** Fastest roll (degrees per second) and how quickly it answers. */
  roll: number; answer: number;
  /** How far the stick moves the wing's angle (degrees). */
  pitch: number;
  /** Steepest sink the wheels take (m/s). */
  gear: number;
  /** Height of the middle above the ground when it stands, and how its nose points then. */
  stand: number; sit: number;
  /** Half the span, for bumping into things. */
  half: number;
  /** Speed for the approach. */
  approach: number;
}
export const PLANES: Record<PlaneId, PlaneType> = {
  clover: { id: 'clover', stall: 21, top: 64, pull: 4.6, glide: 11, roll: 75, answer: 4.5, pitch: 13, gear: 4.6, stand: 1.35, sit: 1, half: 5.2, approach: 30 },
  walnut: { id: 'walnut', stall: 27, top: 76, pull: 4.1, glide: 13, roll: 42, answer: 2.4, pitch: 11, gear: 5.4, stand: 2.1, sit: 0, half: 9, approach: 37 },
  pepper: { id: 'pepper', stall: 26, top: 98, pull: 7.8, glide: 9, roll: 170, answer: 7, pitch: 16, gear: 3.8, stand: 1.25, sit: 3, half: 4.2, approach: 37 },
};

/** What the hands do: each -1 to 1; `throttle` and `brake` 0 to 1. Stick right rolls right, `lift` raises the nose. */
export interface Hands { roll: number; lift: number; rudder: number; throttle: number; brake: number; flaps: 0 | 1 | 2; trim: number }
export const FREE: Hands = { roll: 0, lift: 0, rudder: 0, throttle: 0, brake: 0, flaps: 0, trim: 0 };

export interface Wind { /** Degrees it comes from, and how hard (m/s). */ from: number; speed: number; /** Unrest of the air, 0 to 1. */ rough: number }
export const CALM: Wind = { from: 0, speed: 0, rough: 0 };

/** How a flight ends early: down on the water, a landing too hard for the wheels, or a crash, which destroys the aeroplane. */
export type End = null | 'sea' | 'hard' | 'crash';
export interface Touch { sink: number; bank: number; field: Field | null; onStrip: boolean; /** Metres from the middle line. */ off: number }

const G = 9.81, RAD = Math.PI / 180, STEP = 1 / 120;
const CL0 = 0.28, SLOPE = 0.074, BREAK = 15.5;
const dot = (a: V3, b: V3): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const add = (a: V3, b: V3, k: number): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
const unit = (a: V3): V3 => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const clamp = (v: number, a: number, b: number): number => Math.min(b, Math.max(a, v));

/** Lift of the wing at an angle in degrees: it grows evenly, then breaks away. */
export function liftAt(deg: number, flaps: number): number {
  const base = CL0 + flaps * 0.24, edge = BREAK - flaps * 1.2, top = base + SLOPE * edge;
  if (deg > edge) return Math.max(0.55, top - (deg - edge) * 0.085);
  if (deg < -12) return Math.min(-0.35, base - SLOPE * 12 + (-12 - deg) * 0.06);
  return base + SLOPE * deg;
}
const TOPLIFT = liftAt(BREAK, 0);

export class Plane {
  readonly type: PlaneType;
  p: V3 = [0, 0, 0]; v: V3 = [0, 0, 0];
  /** Directions of nose, right wing and roof. */
  f: V3 = [0, 0, 1]; r: V3 = [1, 0, 0]; u: V3 = [0, 1, 0];
  /** Turning: roll right, nose up, nose right (radians per second). */
  w: V3 = [0, 0, 0];
  power = 0; engine = true; fuel = 1;
  onGround = false; end: End = null; time = 0;
  /** What it crashed into, and where. */
  struck: { kind: SolidKind | 'land' | 'sea'; at: V3 } | null = null;
  /** Set in the step in which the wheels met the ground; cleared by whoever reads it. */
  touch: Touch | null = null;
  /** Air speed, wing angle (degrees), load in g, and whether the wing has let go. */
  air = 0; angle = 0; load = 1; stalled = false; slip = 0;
  private readonly kl: number; private readonly cd: number; private readonly kd: number;
  private gust: V3 = [0, 0, 0];

  constructor(id: PlaneId) {
    const t = (this.type = PLANES[id]);
    // From the pilot's numbers to those of the formulas.
    this.kl = G / (TOPLIFT * t.stall ** 2);
    this.cd = (t.pull * 0.34) / (this.kl * t.top ** 2);
    this.kd = 1 / (4 * t.glide ** 2 * this.cd);
  }

  get heading(): number { return (Math.atan2(this.f[0], this.f[2]) / RAD + 360) % 360; }
  get pitch(): number { return Math.asin(clamp(this.f[1], -1, 1)) / RAD; }
  /** Lean to the right. */
  get bank(): number { return Math.atan2(-this.r[1], this.u[1]) / RAD; }
  get climb(): number { return this.v[1]; }
  get speed(): number { return Math.hypot(this.v[0], this.v[2]); }
  /** Height of the wheels over what lies below. */
  get above(): number { return this.p[1] - this.type.stand - ground(this.p[0], this.p[2]).y; }

  /** Put it somewhere: heading, nose up (degrees), speed along the nose. */
  place(p: V3, heading: number, speed = 0, pitch = 0): void {
    const a = heading * RAD, b = pitch * RAD;
    this.p = [...p]; this.f = [Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)];
    this.r = [Math.cos(a), 0, -Math.sin(a)]; this.u = unit(cross(this.f, this.r));
    this.v = [this.f[0] * speed, this.f[1] * speed, this.f[2] * speed];
    this.w = [0, 0, 0]; this.end = null; this.struck = null; this.touch = null; this.onGround = speed < 1; this.air = speed; this.stalled = false;
  }
  /** Standing at the start of a strip, `end` 1 for the far end looking back. */
  park(f: Field, end: 0 | 1 = 0, in_ = 30): void {
    const a = f.heading * RAD, s = end ? 1 : -1, d = f.length / 2 - in_;
    this.place([f.x + Math.sin(a) * d * s, f.y + this.type.stand, f.z + Math.cos(a) * d * s], end ? (f.heading + 180) % 360 : f.heading, 0, this.type.sit);
  }

  /** The moving air at the aeroplane: steady wind, weaker near the ground, and slow waves of unrest. */
  windAt(w: Wind): V3 {
    const high = clamp(0.45 + this.above / 120, 0.45, 1), a = (w.from + 180) * RAD, t = this.time;
    const s = w.speed * high, g = w.rough * high;
    this.gust = [
      g * (Math.sin(t * 0.9 + this.p[0] * 0.011) * 1.5 + Math.sin(t * 2.1 + 1.7) * 0.8),
      g * (Math.sin(t * 1.2 + this.p[2] * 0.013 + 0.6) * 1.2 + Math.sin(t * 2.7 + 0.3) * 0.6),
      g * (Math.sin(t * 0.7 + this.p[2] * 0.009 + 2.1) * 1.5 + Math.sin(t * 1.9 + 4.2) * 0.8)];
    return [Math.sin(a) * s + this.gust[0], this.gust[1], Math.cos(a) * s + this.gust[2]];
  }

  /** One sixtieth of a second. */
  step(h: Hands, wind: Wind): void { for (let i = 0; i < 2 && !this.end; i++) this.half(h, wind); }

  private half(h: Hands, wind: Wind): void {
    const t = this.type, dt = STEP;
    this.time += dt;
    const want = this.engine && this.fuel > 0 ? clamp(h.throttle, 0, 1) : 0;
    this.power += (want - this.power) * Math.min(1, dt * 1.8);
    if (this.engine) this.fuel = Math.max(0, this.fuel - this.power * dt * 0.00035);

    const wv = this.windAt(wind), a: V3 = [this.v[0] - wv[0], this.v[1] - wv[1], this.v[2] - wv[2]];
    const V = (this.air = Math.max(0.01, Math.hypot(a[0], a[1], a[2])));
    const ahead = dot(a, this.f), up = dot(a, this.u), side = dot(a, this.r);
    const alpha = (this.angle = V < 3 ? 0 : clamp(Math.atan2(-up, Math.max(0.1, ahead)) / RAD, -40, 60)), beta = (this.slip = V < 3 ? 0 : Math.atan2(side, Math.max(0.1, ahead)));
    const edge = BREAK - h.flaps * 1.2;
    this.stalled = !this.onGround && V > 3 && alpha > edge;
    const q = this.kl * V * V, cl = liftAt(alpha, h.flaps);
    // Close to the ground the air under the wing carries a little better.
    const low = clamp(1 - this.above / (t.half * 2), 0, 1);
    let cd = this.cd + this.kd * cl * cl * (1 - 0.45 * low) + [0, 0.018, 0.05][h.flaps] + beta * beta * 0.9;
    if (alpha > edge) cd += (alpha - edge) * 0.02;
    const back: V3 = [a[0] / V, a[1] / V, a[2] / V];
    // Lift stands square to the flow, in the plane of nose and roof.
    const liftDir = unit(cross(back, this.r));
    const pull = t.pull * this.power * Math.max(0, 1 - (0.66 * V) / t.top);
    let acc: V3 = [0, -G, 0];
    acc = add(acc, liftDir, q * cl); acc = add(acc, back, -q * cd); acc = add(acc, this.f, pull); acc = add(acc, this.r, -q * 0.75 * beta);
    this.load = this.onGround ? 1 : (q * cl) / G;

    // Turning. Everything answers better the faster the air flows.
    const flow = clamp(V / (t.stall * 1.35), 0, 1.5), sq = flow * flow;
    const soft = this.stalled ? 0.4 : 1;
    const drop = this.stalled ? (this.r[1] > 0.02 ? -1 : this.r[1] < -0.02 ? 1 : beta >= 0 ? -1 : 1) * Math.min(1.1, (alpha - edge) * 0.12) : 0;
    const rollTo = h.roll * t.roll * RAD * Math.min(1.1, flow) * soft - beta * 0.9 * flow + drop;
    this.w[0] += (rollTo - this.w[0]) * Math.min(1, dt * t.answer * Math.max(0.3, flow));
    const calmAngle = 3.2 + h.trim * 9 - h.flaps * 2.2;
    const aim = clamp(calmAngle + h.lift * t.pitch, -9, edge + 5);
    this.w[1] += ((aim - alpha) * RAD * 7.5 * sq - this.w[1] * (1.2 + 3.4 * flow)) * dt;
    // The flight path itself bends; the nose goes with it.
    const bend = V > 5 ? (dot(acc, liftDir) / V) * 0.85 : 0;
    this.w[2] += ((beta * 5.5 + h.rudder * 0.95) * sq - this.w[2] * (1 + 2.6 * flow)) * dt;

    this.v = add(this.v, acc, dt);
    if (this.onGround) this.roll(h, dt);
    this.p = add(this.p, this.v, dt);
    this.turn(this.w[0] * dt, (this.w[1] + (this.onGround ? 0 : bend)) * dt, this.w[2] * dt);
    this.meet(h);
  }

  private turn(roll: number, up: number, right: number): void {
    const { f, r, u } = this;
    let nf = add(add(f, u, up), r, right);
    let nr = add(add(r, u, -roll), f, -right);
    nf = unit(nf); nr = unit(add(nr, nf, -dot(nr, nf)));
    this.f = nf; this.r = nr; this.u = unit(cross(nf, nr));
  }

  /** Wheels on the ground: they roll ahead easily, hardly sideways, and are steered with the rudder. */
  private roll(h: Hands, dt: number): void {
    const flat = unit([this.f[0], 0, this.f[2]]), side: V3 = [flat[2], 0, -flat[0]];
    let go = this.v[0] * flat[0] + this.v[2] * flat[2], slide = this.v[0] * side[0] + this.v[2] * side[2];
    const on = ground(this.p[0], this.p[2]).on;
    const drag = (on === 'strip' ? 0.12 : on === 'turf' ? 0.45 : 1.3) + h.brake * 4.2 * (on === 'strip' ? 1 : 0.75);
    if (go > 0) go = Math.max(0, go - drag * dt); else go = Math.min(0, go + drag * dt);
    slide *= Math.max(0, 1 - dt * 7);
    this.v[0] = flat[0] * go + side[0] * slide; this.v[2] = flat[2] * go + side[2] * slide;
    // With a little gas it turns almost on the spot.
    const steer = Math.max(clamp(go / 4, 0, 1), Math.min(0.7, this.power * 3)) * (go < 14 ? 1 : 14 / go);
    this.w[2] += (h.rudder * 0.85 * steer - this.w[2]) * Math.min(1, dt * 6);
    this.w[0] = 0;
    this.turn(-this.bank * RAD * Math.min(1, dt * 7), 0, 0);
  }

  private meet(h: Hands): void {
    const t = this.type, g = ground(this.p[0], this.p[2]), floor = g.y + t.stand;
    if (this.bump()) return;
    if (this.p[1] > floor + 0.02) {
      if (this.onGround && this.p[1] > floor + 0.12) this.onGround = false;
      return;
    }
    const sink = -this.v[1];
    if (g.on === 'sea') {
      this.p[1] = floor;
      // Flat and slow it stays afloat until the boat comes.
      if (sink > 7 || Math.abs(this.bank) > 40 || this.pitch < -14) this.crash('sea', [this.p[0], 0, this.p[2]]); else this.end = 'sea';
      return;
    }
    if (!this.onGround) {
      const off = g.field ? this.across(g.field) : 0;
      this.touch = { sink, bank: this.bank, field: g.field, onStrip: g.on === 'strip', off };
      const slope = this.slope();
      if (sink > t.gear || Math.abs(this.bank) > 28 || this.pitch < -9 || slope > 0.16) {
        if (sink > t.gear + 4 || Math.abs(this.bank) > 50 || this.pitch < -16 || (slope > 0.16 && this.speed > 12)) this.crash('land', [this.p[0], g.y, this.p[2]]); else this.end = 'hard';
        return;
      }
      this.onGround = true;
      // A firm landing springs back a little.
      this.v[1] = sink > 2.2 ? (sink - 1.6) * 0.32 : 0;
      this.w[0] *= 0.3; this.w[1] *= 0.3;
    } else {
      if (g.on === 'land' && this.slope() > 0.2 && this.speed > 5) { if (this.speed > 14) this.crash('land', [this.p[0], g.y, this.p[2]]); else this.end = 'hard'; return; }
      if (this.v[1] < 0) this.v[1] = 0;
    }
    this.p[1] = Math.max(this.p[1], floor);
    // The nose wheel comes down gently and does not go through the ground.
    const nose = this.pitch;
    if (nose < t.sit) { this.turn(0, (t.sit - nose) * RAD * 0.2, 0); this.w[1] = Math.max(0, this.w[1]); }
    else if (this.air < t.stall * 0.8 && nose > t.sit) this.turn(0, -Math.min(nose - t.sit, 0.12) * RAD, 0);
    if (nose > 14) { this.turn(0, (14 - nose) * RAD * 0.2, 0); this.w[1] = Math.min(0, this.w[1]); }
    void h;
  }
  private crash(kind: SolidKind | 'land' | 'sea', at: V3): void { this.end = 'crash'; this.struck = { kind, at }; }
  /** Nose, wings and tail against everything that stands about. A step is shorter than a metre, so nothing is jumped over. */
  private bump(): boolean {
    const { p, f, r, u } = this;
    for (const [n, q] of SKIN[this.type.id].entries()) {
      const at: V3 = [p[0] + r[0] * q[0] + u[0] * q[1] + f[0] * q[2], p[1] + r[1] * q[0] + u[1] * q[1] + f[1] * q[2], p[2] + r[2] * q[0] + u[2] * q[1] + f[2] * q[2]];
      const s = solidAt(at[0], at[1], at[2]);
      if (s) {
        // Rolling slowly up to a wall only stops it.
        if (this.onGround && this.speed < 7) { this.p = add(this.p, this.v, -1.5 * STEP); this.v = [0, 0, 0]; return false; }
        this.crash(s.kind, at);
        return true;
      }
      if (n < 4 && !this.onGround && this.speed > 12) {
        const g = ground(at[0], at[2]);
        if (g.on === 'land' && at[1] < g.y - 0.4) { this.crash('land', [at[0], g.y, at[2]]); return true; }
      }
    }
    return false;
  }
  private slope(): number { const e = 8, [x, , z] = this.p; return Math.hypot(ground(x + e, z).y - ground(x - e, z).y, ground(x, z + e).y - ground(x, z - e).y) / (2 * e); }
  private across(f: Field): number { const a = f.heading * RAD; return (this.p[0] - f.x) * Math.cos(a) - (this.p[2] - f.z) * Math.sin(a); }

  /** Everything that changes, for going back to a moment. */
  save(): unknown { return JSON.parse(JSON.stringify({ p: this.p, v: this.v, f: this.f, r: this.r, u: this.u, w: this.w, power: this.power, engine: this.engine, fuel: this.fuel, onGround: this.onGround, time: this.time, air: this.air })); }
  load_(s: unknown): void { Object.assign(this, JSON.parse(JSON.stringify(s))); this.end = null; this.struck = null; this.touch = null; this.stalled = false; }

  /** Wing angle that carries the weight at this speed, bank and flap setting (degrees). */
  carry(flaps: number, g = 1): number {
    const cl = (G * g) / (this.kl * Math.max(12, this.air) ** 2);
    return clamp((cl - CL0 - flaps * 0.24) / SLOPE, -6, BREAK - flaps * 1.2 - 2.5);
  }
  /** Where the stick must be for a wing angle. */
  stickFor(angle: number, flaps: number, trim: number): number { return clamp((angle - 3.2 - trim * 9 + flaps * 2.2) / this.type.pitch, -1, 1); }
}

// ───────── The helping hand ─────────

/** Turns simple wishes into stick and rudder: how far to lean and how steeply to climb. Also flies the test pilot. */
export class Helper {
  private hold: number | null = null;
  private sum = 0;
  /** `x` and `y` are the player's stick, -1 to 1; with it let go the wings come level and the height is kept. */
  fly(p: Plane, x: number, y: number, h: Hands, dt = 1 / 60): Hands {
    const steepest = p.type.id === 'walnut' ? 38 : 48;
    if (p.onGround) { this.hold = null; this.sum = 0; return { ...h, roll: 0, rudder: clamp(x + h.rudder, -1, 1), lift: y > 0 ? y * 0.75 : 0, trim: 0 }; }
    // Too slow for climbing: the nose comes down by itself before the wing lets go.
    const slow = p.type.stall * (1 - h.flaps * 0.08), room = clamp((p.air / slow - 1.12) / 0.38, 0, 1);
    let path: number;
    // With the power off low over the ground, letting go means: settle down softly.
    if (Math.abs(y) <= 0.06 && h.throttle < 0.08 && p.above < 25) { this.hold = null; path = -5; }
    else if (Math.abs(y) > 0.06) { this.hold = null; path = y > 0 ? y * (p.type.id === 'pepper' ? 20 : 14) : y * 24; } else {
      this.hold ??= p.p[1] + p.climb * 1.2;
      path = clamp((this.hold - p.p[1]) * 0.35 - p.climb * 0.25, -8, 8);
    }
    path = Math.min(path, -4 + Math.max(room, p.above < 6 ? 0.2 : 0) * 24);
    // Nor does it dive into the ground, nor into the land that rises ahead.
    const over = (t: number): number => p.p[1] + p.v[1] * t * 0.5 - p.type.stand - ground(p.p[0] + p.v[0] * t, p.p[2] + p.v[2] * t).y;
    path = Math.max(path, -(2.4 + Math.max(0, Math.min(p.above, over(1.5), over(3))) * 0.11));
    // Close to the ground the wings stay nearly level, whatever the stick says.
    return this.steer(p, x * steepest * clamp(p.above / 45, 0.22, 1), path, h, dt);
  }
  /** Lean to `bank` and follow a path that rises by `path` degrees. */
  steer(p: Plane, bank: number, path: number, h: Hands, dt = 1 / 60): Hands {
    const now = Math.atan2(p.climb, Math.max(5, p.speed)) / RAD, lean = clamp(p.bank, -75, 75);
    // Close to the ground the sink is softened, so that a landing with a steady hand is a good one.
    const high = p.above;
    if (high < 14 && path < 0) path = Math.max(path, (-Math.atan2(0.5 + high * 0.28, Math.max(12, p.speed)) / RAD));
    const miss = clamp(path - now, -14, 14);
    this.sum = clamp(this.sum + miss * dt * 0.5, -5, 5);
    const angle = p.carry(h.flaps, 1 / Math.max(0.45, Math.cos(lean * RAD))) + miss * 0.62 + this.sum;
    const edge = BREAK - h.flaps * 1.2 - 2;
    const roll = clamp((bank - p.bank) * 0.045 * (75 / p.type.roll) ** 0.5 - p.w[0] * 0.35, -1, 1);
    return { ...h, roll, lift: p.stickFor(Math.min(angle, edge), h.flaps, 0), rudder: clamp(h.rudder * 0.8 + p.slip * 1.5, -1, 1), trim: 0 };
  }
}
