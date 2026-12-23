// Kite Cat, the rules: no pictures, no sound, so check-routes.mjs can fly by itself.
//
// z is the way along the valley, x to the right, y the height, all in metres. The kite always glides forward and
// sinks a little. Warm air carries it up, cold air over water pulls it down, a dive gives up height for speed.
// Nothing is thrown at the player: the only question is where to find the height for what comes next.

/** Air that rises (`lift` above 0) or falls, over a long patch of ground. */
export interface Air { lift: number; x: number; z: number; len: number; hw: number }
/** Something solid standing on the ground: a house, a tree. */
export interface Solid { kind: 'house' | 'tree' | 'mill'; x: number; z: number; hw: number; hl: number; h: number }
/** Hills across the whole valley with one pass: `h` high, `low` in the pass. */
export interface Ridge { z: number; h: number; low: number; x: number; hw: number }
/** A balloon at anchor; it goes up and down very slowly. */
export interface Balloon { x: number; z: number; y: number; swing: number; phase: number }
export interface Fish { x: number; y: number; z: number; got: boolean }
export interface Route { goal: number; airs: Air[]; solids: Solid[]; ridges: Ridge[]; balloons: Balloon[]; fish: Fish[] }

export const EDGE = 9; // the valley is this wide to each side
export const CEILING = 19;
export const START = 12;
export const SINK = 0.58;
export const SPEED = 9;
export const RIDGE_HALF = 1.6;
export const RINGS = [3.5, 7, 11]; // radii of the landing place
export const BALLOON = 1.7;
const BODY = 0.7; // half the width of the cat and the height it needs below itself

export type News = 'bump' | 'fish' | 'warm' | 'cold' | 'land';
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

/** Rising speed of the air at a place. It fades out softly at the sides and at both ends. */
export function airAt(t: Route, x: number, z: number): number {
  let v = 0;
  for (const a of t.airs) {
    if (z < a.z || z > a.z + a.len) continue;
    const side = clamp((a.hw - Math.abs(x - a.x)) / 0.8, 0, 1), end = clamp(Math.min(z - a.z, a.z + a.len - z) / 2, 0, 1);
    v += a.lift * side * end;
  }
  return v;
}
/** Height of a ridge above x: high, with a smooth way down into the pass. */
export function ridgeAt(r: Ridge, x: number): number { const k = clamp((Math.abs(x - r.x) - r.hw) / 1.6, 0, 1); return r.low + (r.h - r.low) * k * k * (3 - 2 * k); }
export const balloonY = (b: Balloon, time: number): number => b.y + Math.sin(time * 0.5 + b.phase) * b.swing;

export class Flight {
  time = 0;
  x = 0; y = START; z = 0;
  vx = 0; vy = 0; v = SPEED;
  /** Seconds until something can be hit again. */
  safe = 0;
  /** What the air does here, metres a second. */
  air = 0;
  fish = 0;
  state: 'fly' | 'down' = 'fly';
  readonly route: Route;
  constructor(route: Route, height = START) { this.route = route; this.y = height; }

  /** Ring of the landing place: 0 the middle, 2 the outside, 3 missed. */
  get ring(): number { const d = Math.hypot(this.x, this.z - this.route.goal), i = RINGS.findIndex((r) => d <= r); return i < 0 ? 3 : i; }

  /** `want` is the x to steer to, `dive` 0 to 1. */
  step(dt: number, want: number, dive: number): News[] {
    const news: News[] = [], t = this.route, before = this.air;
    if (this.state !== 'fly') return news;
    this.time += dt; this.safe -= dt;
    this.air = airAt(t, this.x, this.z);
    if (this.air > 1 && before <= 1) news.push('warm');
    if (this.air < -0.6 && before >= -0.6) news.push('cold');

    const gap = clamp(want, -EDGE, EDGE) - this.x, aim = Math.abs(gap) < 0.04 ? 0 : clamp(Math.sign(gap) * Math.sqrt(1.5 * 13 * Math.abs(gap)), -5.6, 5.6);
    this.vx += clamp(aim - this.vx, -13 * dt, 13 * dt);
    this.x = clamp(this.x + this.vx * dt, -EDGE, EDGE);
    let up = this.air - SINK - dive * 3.8;
    // Near the clouds the lift ends.
    if (up > 0) up *= clamp((CEILING - this.y) / 2, 0, 1);
    this.vy += (up - this.vy) * Math.min(1, dt * 3.2);
    this.v += (SPEED + dive * 2 - this.v) * Math.min(1, dt * 2);
    this.y += this.vy * dt;
    this.z += this.v * dt;

    for (const s of t.solids) if (Math.abs(this.z - s.z) < s.hl + 0.4 && Math.abs(this.x - s.x) < s.hw + BODY && this.y < s.h + BODY) this.hit(news, s.h, this.x >= s.x ? 1 : -1);
    for (const r of t.ridges) if (Math.abs(this.z - r.z) < RIDGE_HALF && this.y < ridgeAt(r, this.x) + BODY) this.hit(news, ridgeAt(r, this.x), this.x < r.x ? 1 : -1);
    for (const b of t.balloons) if (Math.hypot(this.x - b.x, this.y + 0.8 - balloonY(b, this.time), this.z - b.z) < BALLOON + 0.9) this.hit(news, 0, this.x >= b.x ? 1 : -1);
    for (const f of t.fish) if (!f.got && Math.abs(f.z - this.z) < 0.9 && Math.hypot(f.x - this.x, (f.y - this.y - 0.5) * 0.65) < 1.7) { f.got = true; this.fish++; news.push('fish'); }
    if (this.y <= 0.35) { this.y = 0.35; this.state = 'down'; news.push('land'); }
    return news;
  }

  /** A soft bump: it costs height, pushes aside and lifts just over the edge of what was hit. */
  private hit(news: News[], top: number, side: number): void {
    if (top) this.y += Math.max(0, Math.min(top + BODY - this.y, 0.25));
    if (this.safe > 0) return;
    this.safe = 1.2;
    this.v = 3; this.vx = side * 3.5; this.vy = -1.2;
    news.push('bump');
  }
}

/** Hangs the fish where a careful pilot passes, so that they show a good way and not a dead end. */
export function hangFish(t: Route): Route {
  const first = t.fish.map((h) => h.x);
  // The fish draw the pilot a little, so his way is flown again with the fish where he passed before.
  for (let round = 0; round < 4; round++) {
    let q = 17, i = 0;
    const f = new Flight(t), a = new Autopilot({ pause: 0.15, sloppy: 0, ahead: 45 }, () => (q = (q * 48271) % 2147483647) / 2147483647);
    const seen = t.fish.map((h) => ({ x: h.x, y: h.y }));
    while (f.state === 'fly' && f.z < t.goal) {
      a.think(f, 1 / 60); f.step(1 / 60, a.want, a.dive);
      for (; i < seen.length && f.z >= t.fish[i].z; i++) seen[i] = { x: round ? f.x : first[i] + (f.x - first[i]) * 0.75, y: Math.min(CEILING - 1, f.y + 0.5) };
    }
    t.fish.forEach((h, k) => { h.x = seen[k].x; h.y = seen[k].y; h.got = false; });
  }
  return t;
}

/** Flies by itself, seeing only what is ahead, like the player. */
export class Autopilot {
  want = 0;
  dive = 0;
  private next = 0;
  readonly skill: { pause: number; sloppy: number; ahead: number };
  private rnd: () => number;
  constructor(skill: { pause: number; sloppy: number; ahead: number }, rnd: () => number) { this.skill = skill; this.rnd = rnd; }

  think(f: Flight, dt: number): void {
    if ((this.next -= dt) > 0) return;
    const { skill: s, rnd } = this, t = f.route;
    this.next = s.pause * (0.7 + rnd() * 0.6);
    let best = -1e9;
    for (let x = -EDGE; x <= EDGE; x += 0.5) {
      let v = -Math.abs(x - f.x) * 0.12 - Math.abs(x) * 0.02;
      const thirst = clamp((CEILING - 2 - f.y) / 8, 0.15, 1.4);
      for (const a of t.airs) if (a.z + a.len > f.z + 1 && a.z < f.z + s.ahead) { const near = Math.abs(x - a.x) < a.hw - 0.5 ? 1 : 0; v += near * a.lift * thirst * (1.3 - clamp((a.z - f.z) / s.ahead, 0, 1)); }
      const glide = (z: number): number => f.y - (SINK * (z - f.z)) / SPEED;
      for (const o of t.solids) if (o.z + o.hl > f.z && o.z - o.hl < f.z + 20 && Math.abs(x - o.x) < o.hw + 1.1 && glide(o.z) < o.h + 1.2) v -= 14;
      for (const r of t.ridges) if (r.z > f.z - 1 && r.z < f.z + 34 && glide(r.z) < ridgeAt(r, x) + 1.1) v -= 20 * (1.2 - (r.z - f.z) / 40);
      for (const b of t.balloons) if (b.z > f.z - 1 && b.z < f.z + 24 && Math.abs(x - b.x) < BALLOON + 1.4 && Math.abs(glide(b.z) + 0.8 - b.y) < BALLOON + b.swing + 1.2) v -= 14;
      for (const q of t.fish) if (!q.got && q.z > f.z + 1 && q.z < f.z + s.ahead && Math.abs(q.y - 0.5 - glide(q.z)) < 1.8 && Math.abs(x - q.x) < 1) v += 1.6;
      if (v > best) { best = v; this.want = x; }
    }
    this.want += (rnd() - 0.5) * s.sloppy;
    // Comes down so that the gliding path ends in the middle of the landing place.
    const left = t.goal - f.z, rate = f.y / Math.max(0.5, left / SPEED);
    this.dive = (left < 45 || (left < 75 && rate > 2.4)) && !t.airs.some((a) => a.lift > 0 && a.z > f.z) ? clamp((rate - SINK) / 3.8 + (rnd() - 0.5) * s.sloppy * 0.08, 0, 1) : 0;
    if (left < 40 || this.dive) this.want = (rnd() - 0.5) * s.sloppy;
  }
}
