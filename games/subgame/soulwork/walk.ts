// How the ground carries a body: walls, steps, edges, falls, ladders and lifts. The fight says how fast and where to (vx, vz);
// only this file changes x, y and z.

import type { Body, Field, Link } from './types';
import { DEG } from './types';

/** As much pull as feels heavy without floating: metres per second, per second. */
const PULL = 19, FASTEST = 34;
/** What foes never step over, and from where on the hero falls instead of stepping down. */
const EDGE = 0.55;
/** Beyond this depth below the edge nobody gets up, and nobody waits for a floor. */
export const ABYSS = 28;
/** Metres of a fall that a breaking board takes away. */
const BREAKS = 1.5;
/** So far below the top the climb over it begins. */
const OVER = 0.9;
const RUNGS = 1.7, SLIDE = 4.2, LIFT = 2.4, SINKS = 1.2;

/** What a body does that hangs on a ladder or stands on a lift. */
export interface Ride { link: Link; up: boolean; /** 0 at the foot, 1 at the top. */ k: number; /** From where he steps onto it, seen from its middle, and how long that takes. */ step?: { x: number; y: number; z: number; long: number } }

export const long = (l: Link): number => Math.hypot(l.high[0] - l.low[0], l.high[1] - l.low[1], l.high[2] - l.low[2]);
/** Metres a second of a lift: a long one goes faster, so that nobody stands on it for more than some twelve seconds. */
/** One that sinks by itself takes its time, but never more than three quarters of a minute. */
export const pace = (l: Link): number => l.self ? Math.max(SINKS, long(l) / 45) : Math.max(LIFT, long(l) / 10.5);

export class Walk {
  /** The last places where the hero stood safely, newest first. What he loses lies there. */
  safe: { x: number; y: number; z: number }[] = [];
  ride: Ride | null = null;
  /** Where the last one went over an edge: the last ground under it. */
  brink: { x: number; y: number; z: number } | null = null;
  private field: Field; private safeT = 0; private strideT = 0;
  constructor(field: Field) { this.field = field; }

  /** Begin with a ladder or a lift, from the end that is nearer. */
  mount(b: Body, link: Link): void {
    const up = Math.abs(b.y - link.low[1]) < Math.abs(b.y - link.high[1]);
    this.ride = { link, up, k: up ? 0 : 1 };
    this.go(b, link.kind === 'ladder' ? 'climb' : 'lift'); b.vx = b.vz = 0; b.running = false;
    if (link.kind === 'ladder') { b.face = link.yaw; return; }
    // Two steps to the middle of it. Only then it sets out, and is there no later for that.
    const at = up ? link.low : link.high, x = b.x - at[0], z = b.z - at[2], d = Math.hypot(x, z); if (d < 0.15 || d > 2) return;
    this.ride.step = { x, y: b.y - at[1], z, long: Math.min(0.6, 0.12 + d / 3.2) }; if (d > 0.5) b.face = Math.atan2(-x, -z) * DEG;
  }
  private go(b: Body, way: Body['way']): void { b.way = way; b.wayT = 0; b.over = undefined; }

  /** Carries out what the body wants. `climb`: 1 up the ladder, -1 down, 0 hold; `fast` lets go and slides. */
  step(b: Body, dt: number, climb = 0, fast = false): void {
    const f = this.field, hero = b === f.hero;
    b.wayT += dt;
    if (b.way === 'ground') this.onGround(b, dt, hero);
    else if (b.way === 'fall') this.falls(b, dt);
    else if (b.way === 'climb') this.climbs(b, dt, climb, fast);
    else if (b.way === 'lift') this.rides(b, dt);
    if (hero && b.way === 'ground' && b.stance !== 'dead' && (this.safeT -= dt) <= 0) {
      this.safeT = 0.25; this.safe.unshift({ x: b.x, y: b.y, z: b.z }); if (this.safe.length > 4) this.safe.pop();
    }
  }

  private onGround(b: Body, dt: number, hero: boolean): void {
    const g = this.field.ground, dx = b.vx * dt, dz = b.vz * dt;
    if (dx || dz) {
      // Never further at once than a wall is thick.
      const n = Math.ceil(Math.hypot(dx, dz) / 0.15);
      for (let i = 0; i < n; i++) {
        const to = g.move(b.x, b.z, b.y, dx / n, dz / n, b.r, (hero && !b.clings) || b.loose ? undefined : EDGE);
        const y = g.floorAt(to.x, to.z, b.y);
        if (y === null || y < b.y - EDGE) {
          if ((!hero || b.clings) && !b.loose) return;
          this.brink = { x: b.x, y: b.y, z: b.z }; b.x = to.x; b.z = to.z; b.from = b.y; b.vy = 0; this.go(b, 'fall');
          // Over the edge with a little less speed, so that one falls beside it and not far out.
          // Nothing slows him down out there: whoever is thrown over goes about as fast as one can run, a light one a little faster.
          const v = Math.hypot(b.vx, b.vz) * 0.75, k = v > 11 ? 0.75 * (11 + (v - 11) * 0.1) / v : 0.75;
          b.vx *= k; b.vz *= k; this.field.tell({ t: 'fell', who: b, deep: 0 });
          return;
        }
        b.x = to.x; b.z = to.z; b.y = y;
      }
      const pace = Math.hypot(b.vx, b.vz);
      if (b.stance === 'idle' && pace > 0.6 && (this.strideT -= dt * pace) <= 0 && hero) { this.strideT = b.running ? 2.1 : 1.45; this.field.tell({ t: 'step', who: b }); }
    } else {
      // What it stands on may have moved or broken.
      const y = g.floorAt(b.x, b.z, b.y);
      if (y === null || y < b.y - EDGE) { b.from = b.y; b.vy = 0; this.go(b, 'fall'); } else b.y = y;
    }
  }

  private falls(b: Body, dt: number): void {
    const g = this.field.ground, was = b.y, x = b.x, z = b.z;
    b.vy = Math.min(FASTEST, b.vy + PULL * dt); b.y -= b.vy * dt;
    const to = g.move(b.x, b.z, b.y, b.vx * dt, b.vz * dt, b.r); b.x = to.x; b.z = to.z;
    // The highest floor below where the feet were.
    let y = g.floorAt(b.x, b.z, was - 0.5);
    // Going against a slope or a low step the floor there may lie a little higher than the feet were: else one sinks into it. Over an
    // edge there is no floor so near below, and what the edge pushes back out does not count: he falls.
    const dx = b.x - x, dz = b.z - z, up = dx * b.vx + dz * b.vz > 0 ? g.floorAt(b.x, b.z, was) : null, low = up === null || up === y ? null : g.floorAt(x, z, was - 0.5);
    if (low !== null && up !== null && up - low <= Math.max(0.5, Math.hypot(dx, dz) * 1.3)) y = up;
    if (y !== null && b.y <= y) {
      b.y = y; b.vx = b.vz = b.vy = 0; const deep = b.from - y; this.go(b, 'ground');
      if (deep > 0.9) this.field.tell({ t: 'landed', who: b, deep });
    } else if (b.from - b.y > ABYSS) { b.vx = b.vz = b.vy = 0; this.go(b, 'still'); this.field.tell({ t: 'landed', who: b, deep: b.from - b.y }); }
  }

  private climbs(b: Body, dt: number, climb: number, fast: boolean): void {
    const r = this.ride; if (!r) { this.go(b, 'ground'); return; }
    const l = r.link, all = long(l);
    if (b.over !== undefined) {
      // Up with the arms first, then forward onto the ledge; docs in figure.ts (climb-off).
      const t = b.over += dt, [x, y, z] = this.top; b.y = y - OVER * (1 - Math.min(1, t / 0.5)); const k = Math.min(1, Math.max(0, (t - 0.3) / 0.4)); b.x = l.low[0] + (x - l.low[0]) * k; b.z = l.low[2] + (z - l.low[2]) * k;
      if (t >= 0.8) this.off(b, this.top); return;
    }
    r.k += (climb < 0 && fast ? -SLIDE : climb * RUNGS) * dt / all; if (climb) r.up = climb > 0;
    b.y = l.low[1] + (l.high[1] - l.low[1]) * Math.min(1, Math.max(0, r.k));
    // The body hangs at the foot of the ladder, in the plane of its rungs.
    b.x += (l.low[0] - b.x) * Math.min(1, dt * 12); b.z += (l.low[2] - b.z) * Math.min(1, dt * 12);
    if (climb > 0 && l.high[1] - b.y <= OVER) { b.over = 0; this.top = this.ledge(l); } else if (r.k <= 0 && climb < 0) this.off(b, l.low);
  }
  private top: [number, number, number] = [0, 0, 0];
  /** Where one stands after climbing over: just inside the edge, on the way to the upper end. */
  private ledge(l: Link): [number, number, number] {
    const dx = l.high[0] - l.low[0], dz = l.high[2] - l.low[2], d = Math.hypot(dx, dz) || 1;
    for (let s = 0.4; s < d; s += 0.1) { const y = this.field.ground.floorAt(l.low[0] + dx * s / d, l.low[2] + dz * s / d, l.high[1] + 0.3); if (y !== null && Math.abs(y - l.high[1]) < 0.4) { const k = Math.min(1, (s + 0.3) / d); return [l.low[0] + dx * k, l.high[1], l.low[2] + dz * k]; } }
    return l.high;
  }
  private rides(b: Body, dt: number): void {
    const r = this.ride; if (!r) { this.go(b, 'ground'); return; }
    const l = r.link, s = r.step, off = s ? Math.max(0, 1 - b.wayT / s.long) : 0, since = Math.max(0, b.wayT - (s?.long ?? 0));
    // Only a slow one makes up for the steps, little by little: a fast one would pull the eye along.
    const most = s && pace(l) <= LIFT ? Math.min(1.4, 1 / Math.max(0.1, 1 - s.long * LIFT / long(l))) : 1, v = pace(l) * (1 + (most - 1) * Math.min(1, since));
    // It starts and stops softly, a fast one over a longer way.
    const near = Math.min(1, 0.25 + Math.min(since, (r.up ? 1 - r.k : r.k) * long(l) / v) * 1.5 * LIFT / v);
    if (!off) r.k = Math.min(1, Math.max(0, r.k + (r.up ? 1 : -1) * v * near * dt / long(l)));
    b.x = l.low[0] + (l.high[0] - l.low[0]) * r.k; b.y = l.low[1] + (l.high[1] - l.low[1]) * r.k; b.z = l.low[2] + (l.high[2] - l.low[2]) * r.k;
    if (s) { b.x += s.x * off; b.y += s.y * off; b.z += s.z * off; b.vx = off ? -s.x / s.long : 0; b.vz = off ? -s.z / s.long : 0; }
    if (r.k !== (r.up ? 1 : 0)) return;
    this.off(b, r.up ? l.high : l.low);
    // What one sits in stays where it is: he stands up out of it, a step forward.
    if (l.one) { const s = r.up ? 1 : -1, x = (l.high[0] - l.low[0]) * s, z = (l.high[2] - l.low[2]) * s, n = Math.hypot(x, z) || 1, to = this.field.ground.move(b.x, b.z, b.y, x / n, z / n, b.r); b.x = to.x; b.z = to.z; b.face = Math.atan2(x, z) * DEG; }
  }
  private off(b: Body, at: [number, number, number]): void {
    this.ride = null; b.x = at[0]; b.y = this.field.ground.floorAt(at[0], at[2], at[1] + 0.3) ?? at[1]; b.z = at[2]; b.vx = b.vz = 0; this.go(b, 'ground');
  }

  /** What it stood on breaks: wood gives way slowly and takes some of the fall. */
  through(b: Body): void { b.from = b.y - BREAKS; b.vy = 0; b.vx *= 0.4; b.vz *= 0.4; this.go(b, 'fall'); this.field.tell({ t: 'fell', who: b, deep: 0 }); }

  /** Letting go of a ladder: a blow does that. */
  drop(b: Body): void { this.ride = null; b.from = b.y; b.vy = 0; b.vx = -Math.sin(b.face / DEG) * 1.2; b.vz = -Math.cos(b.face / DEG) * 1.2; this.go(b, 'fall'); }

  /** Set down somewhere at once. */
  put(b: Body, x: number, y: number, z: number, face: number): void {
    this.ride = null; b.x = x; b.z = z; b.y = this.field.ground.floorAt(x, z, y + 0.3) ?? y; b.face = face; b.vx = b.vz = b.vy = 0; b.from = b.y; this.go(b, 'ground');
    if (b === this.field.hero) this.safe = [{ x: b.x, y: b.y, z: b.z }];
  }
}
