// Bramblepost, how the courier moves: running, jumping, vaulting, climbing, gliding, swimming, dodging, and the timing of
// every blow. No drawing and no foes in here; world.ts says what a blow meets. Steps of 1/60 s.

import { EDGE, type Ground } from './land';
import { inside, topOf, type Solid, type Solids } from './things';

export const STEP = 1 / 60;
export const WIDE = 0.36, TALL = 1.55;
/** This high the feet go up by themselves. */
const UP = 0.5;
/** From this rise per metre on the ground is a wall. */
export const STEEP = 1.2;
const WALK = 5.4, SPRINT = 7.8, CLIMB = 2.5, SWIM = 2.9, GLIDE = 8.2, SINK = 1.7, GRAVITY = 23, JUMP = 8.4;
/** Depth at which feet leave the bottom. */
export const FLOAT = 1.05;

export type State = 'walk' | 'air' | 'glide' | 'climb' | 'swim' | 'dodge' | 'swing' | 'charge' | 'horn' | 'hurt' | 'vault' | 'down';
export interface Wish { x: number; z: number; jump: boolean; hold: boolean; light: boolean; heavy: boolean; heavyHold: boolean; dodge: boolean; sprint: boolean; horn: boolean }
export const still = (): Wish => ({ x: 0, z: 0, jump: false, hold: false, light: false, heavy: false, heavyHold: false, dodge: false, sprint: false, horn: false });

/** A blow: seconds until it lands, until it has passed, until something else may follow, until it is over. */
export interface Blow { clip: string; from: number; to: number; free: number; end: number; lunge: number; reach: number; arc: number; hurt: number; push: number; heavy?: boolean }
export const BLOWS: Record<string, Blow> = {
  cut1: { clip: 'cut1', from: 0.09, to: 0.19, free: 0.27, end: 0.46, lunge: 5.2, reach: 2.2, arc: 75, hurt: 1, push: 3.4 },
  cut2: { clip: 'cut2', from: 0.08, to: 0.18, free: 0.26, end: 0.46, lunge: 5.2, reach: 2.2, arc: 75, hurt: 1, push: 3.4 },
  cut3: { clip: 'cut3', from: 0.15, to: 0.28, free: 0.44, end: 0.66, lunge: 7.4, reach: 2.6, arc: 100, hurt: 2, push: 7 },
  cleave: { clip: 'cleave', from: 0.12, to: 0.24, free: 0.46, end: 0.68, lunge: 5, reach: 2.7, arc: 60, hurt: 3, push: 6, heavy: true },
  whirl: { clip: 'whirl', from: 0.08, to: 0.42, free: 0.6, end: 0.8, lunge: 3.5, reach: 3.2, arc: 180, hurt: 4, push: 9, heavy: true },
  rush: { clip: 'rush', from: 0.1, to: 0.26, free: 0.36, end: 0.55, lunge: 11, reach: 2.5, arc: 45, hurt: 2, push: 6 },
  plunge: { clip: 'plunge', from: 0, to: 0.1, free: 0.3, end: 0.48, lunge: 0, reach: 2.7, arc: 180, hurt: 2, push: 6, heavy: true },
};
/** How long the heavy blow has to be held for the great one. */
export const FULL = 0.7;

export type HeroEvent = { t: 'step' | 'jump' | 'land' | 'vault' | 'dodge' | 'open' | 'fold' | 'grip' | 'splash' | 'stroke' | 'tired' | 'horn' | 'full' | 'leap' | 'gust'; hard?: number } | { t: 'blow'; name: string } | { t: 'fell'; hurt: number } | { t: 'sank' };

const clamp = (v: number, a: number, b: number): number => (v < a ? a : v > b ? b : v);
export const turnTo = (now: number, to: number, most: number): number => { const d = ((((to - now + 180) % 360) + 360) % 360) - 180; return now + clamp(d, -most, most); };
export const apart = (a: number, b: number): number => Math.abs((((a - b + 180) % 360) + 360) % 360 - 180);
const DEG = 180 / Math.PI;

/** What feet and walls meet. */
export class Place {
  ground: Ground; solids: Solids;
  /** Columns of rising wind. */
  vents: { x: number; z: number; y: number }[] = [];
  /** How high the water stands. */
  sea = 0;
  constructor(ground: Ground, solids: Solids) { this.ground = ground; this.solids = solids; }
  /** The highest thing one can stand on here without climbing. `on` tells whether it is built. */
  floor(x: number, z: number, y: number): { y: number; built: boolean } {
    let best = this.ground.at(x, z), built = false;
    for (const s of this.solids.near(x, z)) {
      if (s.gone) continue;
      const [u, v] = inside(s, x, z);
      if (s.round ? Math.hypot(u, v) > s.a + 0.12 : Math.abs(u) > s.a + 0.12 || Math.abs(v) > s.b + 0.12) continue;
      const top = topOf(s, v);
      if (top <= y + UP && top > best) { best = top; built = true; }
    }
    return { y: best, built };
  }
  /** Moves a body out of everything it stands in; returns the wall it was pushed out of, with the way out. */
  push(p: { x: number; z: number }, y: number, wide: number, tall = TALL, up = UP): { s: Solid; nx: number; nz: number } | null {
    let hit: { s: Solid; nx: number; nz: number } | null = null, most = 0;
    for (const s of this.solids.near(p.x, p.z)) {
      if (s.gone || s.y0 >= y + tall) continue;
      const [u, v] = inside(s, p.x, p.z);
      let du = 0, dv = 0;
      if (s.round) {
        const d = Math.hypot(u, v), over = s.a + wide - d;
        if (over <= 0 || topOf(s, v) <= y + up) continue;
        if (d < 1e-4) du = over; else { du = (u / d) * over; dv = (v / d) * over; }
      } else {
        const ou = s.a + wide - Math.abs(u), ov = s.b + wide - Math.abs(v);
        if (ou <= 0 || ov <= 0 || topOf(s, v) <= y + up) continue;
        if (ou < ov) du = u < 0 ? -ou : ou; else dv = v < 0 ? -ov : ov;
      }
      const a = s.round ? 0 : s.ry / DEG, c = Math.cos(a), q = Math.sin(a), dx = du * c + dv * q, dz = dv * c - du * q, l = Math.hypot(dx, dz);
      p.x += dx; p.z += dz;
      if (l >= most) { most = l; hit = { s, nx: l ? dx / l : 1, nz: l ? dz / l : 0 }; }
    }
    return hit;
  }
}

export class Hero {
  x = 0; y = 0; z = 0; vx = 0; vy = 0; vz = 0;
  /** Degrees: 0 looks north. */
  yaw = 45;
  state: State = 'walk'; t = 0;
  seals = 5; most = 5; breath = 100; lungs = 100; blade = 0; horn = false;
  /** Seconds in which nothing can hurt. */
  safe = 0;
  blow = ''; private next = ''; private combo = 0; private comboFor = 0;
  charge = 0; grounded = true; built = false; private lastGround = 0; private jumpFor = 0; private rising = false;
  /** The wall that is climbed: a solid, or the land itself. */
  wall: { s: Solid | null; nx: number; nz: number } | null = null;
  private against = 0; private vaultFrom = { x: 0, y: 0, z: 0 }; private vaultTo = { x: 0, y: 0, z: 0 }; private vaultLong = 0.3;
  tired = false; private rest = 0; sprinting = false; hornWait = 0; walked = 0; private stepAt = 0; sliding = false; diving = false; private fallTop = 0;
  /** The last dry place, to come back to. */
  dry = { x: 0, y: 0, z: 0 }; private dryFor = 0;
  /** Where a blow or the eye is drawn to; set by the world. */
  aim: { x: number; z: number } | null = null;
  /** Jorun's clasp: once in a flight a gust lifts the kite. */
  clasp = false; private gusts = 1; gusting = 0;
  news: HeroEvent[] = [];
  place: Place;
  constructor(place: Place) { this.place = place; }

  put(x: number, z: number, y?: number): void { this.x = x; this.z = z; this.y = y ?? this.place.floor(x, z, 999).y; this.vx = this.vy = this.vz = 0; this.fallTop = this.y; this.dry = { x, y: this.y, z }; this.to('walk'); this.grounded = true; }
  private to(s: State): void { this.state = s; this.t = 0; if (s !== 'climb') this.wall = null; if (s !== 'charge') this.charge = 0; }
  private get float(): number { return this.place.sea - FLOAT; }
  get speed(): number { return Math.hypot(this.vx, this.vz); }
  /** Whether a new deed may begin now. */
  private get free(): boolean { return this.state === 'walk' || (this.state === 'swing' && this.t >= BLOWS[this.blow].free) || (this.state === 'dodge' && this.t > 0.3) || (this.state === 'horn' && this.t > 0.42); }

  step(dt: number, w: Wish): void {
    this.t += dt; this.safe = Math.max(0, this.safe - dt); this.hornWait = Math.max(0, this.hornWait - dt); this.comboFor = Math.max(0, this.comboFor - dt); this.jumpFor = w.jump ? 0.13 : Math.max(0, this.jumpFor - dt);
    if (!this.comboFor && this.state !== 'swing') this.combo = 0;
    const len = Math.min(1, Math.hypot(w.x, w.z)), way = len > 0.05 ? Math.atan2(w.x, w.z) * DEG : this.yaw;
    this.sliding = false;
    this.deeds(w, len, way);
    switch (this.state) {
      case 'walk': this.walk(dt, w, len, way); break;
      case 'air': this.air(dt, w, len, way); break;
      case 'glide': this.glide(dt, len, way); break;
      case 'climb': this.climb(dt, w); break;
      case 'swim': this.swim(dt, len, way); break;
      case 'vault': { const k = Math.min(1, this.t / this.vaultLong), a = this.vaultFrom, b = this.vaultTo, up = Math.min(1, k * 1.6), on = clamp((k - 0.35) / 0.65, 0, 1); this.x = a.x + (b.x - a.x) * on; this.z = a.z + (b.z - a.z) * on; this.y = a.y + (b.y - a.y) * (1 - (1 - up) ** 2); if (k >= 1) { this.y = b.y; this.fallTop = this.y; this.grounded = true; this.to('walk'); } break; }
      case 'dodge': { const v = 11.5 * Math.max(0.25, 1 - (this.t / 0.42) ** 2); this.slide(dt, Math.sin(this.yaw / DEG) * v, Math.cos(this.yaw / DEG) * v); if (this.t >= 0.42) this.to('walk'); break; }
      case 'swing': this.swing(dt, w, len, way); break;
      case 'charge': {
        const before = this.charge; this.charge = Math.min(FULL, this.charge + dt);
        if (before < FULL && this.charge >= FULL) this.news.push({ t: 'full' });
        if (this.aim) this.face(this.aim, 500 * dt); else if (len > 0.1) this.yaw = turnTo(this.yaw, way, 300 * dt);
        this.slide(dt, w.x * 1.7, w.z * 1.7);
        if (this.state === 'charge' && !w.heavyHold) this.strike(this.charge >= FULL ? 'whirl' : 'cleave');
        break;
      }
      case 'horn': this.slide(dt, 0, 0); if (this.t >= 0.75) this.to('walk'); break;
      case 'hurt': this.slide(dt, this.vx * 0.9, this.vz * 0.9); if (this.t >= 0.36) this.to('walk'); break;
      case 'down': this.slide(dt, 0, 0); break;
    }
    if (this.grounded || this.state === 'climb') this.gusts = 1;
    // Breath comes back on firm ground.
    if (this.state === 'climb' || this.state === 'glide' || this.state === 'swim' || this.sprinting) this.rest = 0; else this.rest += dt;
    if (this.rest > 0.35 && (this.grounded || this.breath < 1)) this.breath = Math.min(this.lungs, this.breath + 42 * dt);
    if (this.breath <= 0 && !this.tired) { this.tired = true; this.news.push({ t: 'tired' }); }
    if (this.tired && this.breath > this.lungs * 0.35) this.tired = false;
    this.breath = Math.max(0, this.breath);
    const m = EDGE - 3; this.x = clamp(this.x, -m, m); this.z = clamp(this.z, -m, m);
    if (this.grounded && !this.built && this.state === 'walk' && this.y > this.place.sea + 0.4 && !this.sliding) { this.dryFor += dt; if (this.dryFor > 0.6) { this.dryFor = 0; this.dry = { x: this.x, y: this.y, z: this.z }; } }
  }

  /** Buttons: what begins now, and what is kept in mind for the end of the running blow. */
  private deeds(w: Wish, len: number, way: number): void {
    const s = this.state;
    if (s === 'down' || s === 'hurt' || s === 'vault' || s === 'swim') return;
    if (w.light) { if (s === 'air' && !this.diving && this.y - this.place.ground.at(this.x, this.z) > 1.1) { this.diving = true; this.vy = Math.max(this.vy, 3.4); this.news.push({ t: 'leap' }); return; } if (s === 'glide') { this.fold(); return; } this.next = 'light'; }
    if (w.heavy) this.next = 'heavy';
    if (s === 'glide' && w.dodge && this.clasp && this.gusts > 0) { this.gusts--; this.gusting = 0.75; this.breath -= 8; if (len > 0.1) this.yaw = way; this.news.push({ t: 'gust' }); return; }
    if (w.dodge && (this.free || s === 'swing' || s === 'charge') && !this.tired) {
      if (len > 0.1) this.yaw = way;
      this.breath -= 12; this.to('dodge'); this.safe = Math.max(this.safe, 0.32); this.next = ''; this.news.push({ t: 'dodge' }); return;
    }
    if (!this.free) return;
    if (w.horn && this.horn && !this.hornWait) { if (this.aim) this.face(this.aim, 360); this.to('horn'); this.hornWait = 3; this.news.push({ t: 'horn' }); return; }
    if (this.next === 'light') {
      if (s === 'dodge') this.strike('rush'); else this.strike(['cut1', 'cut2', 'cut3'][this.combo % 3]);
    } else if (this.next === 'heavy') { this.next = ''; this.to('charge'); }
  }
  private strike(name: string): void {
    this.next = ''; this.blow = name; this.to('swing');
    this.combo = /^cut/.test(name) ? this.combo + 1 : 0;
    this.comboFor = BLOWS[name].end + 0.25;
    if (this.aim) this.face(this.aim, 360);
    this.news.push({ t: 'blow', name });
  }
  private face(p: { x: number; z: number }, most: number): void { this.yaw = turnTo(this.yaw, Math.atan2(p.x - this.x, p.z - this.z) * DEG, most); }
  private swing(dt: number, w: Wish, len: number, way: number): void {
    const b = BLOWS[this.blow], k = clamp(1 - this.t / b.to, 0, 1);
    // Nobody runs through the one he wants to hit.
    const room = this.aim ? clamp((Math.hypot(this.aim.x - this.x, this.aim.z - this.z) - 1.25) * 9, 0, 12) : 99, v = Math.min(room, b.lunge * k);
    if (!this.aim && len > 0.2 && this.t < b.from) this.yaw = turnTo(this.yaw, way, 700 * dt);
    this.slide(dt, Math.sin(this.yaw / DEG) * v, Math.cos(this.yaw / DEG) * v);
    if (this.state !== 'swing') return;
    if (this.t >= b.free && (len > 0.2 || this.jumpFor > 0)) this.to('walk');
    else if (this.t >= b.end) this.to('walk');
  }
  /** Hit by something. */
  hurt(n: number, fromX: number, fromZ: number, push = 7): boolean {
    if (this.safe > 0 || this.state === 'down') return false;
    this.seals = Math.max(0, this.seals - n);
    const dx = this.x - fromX, dz = this.z - fromZ, l = Math.hypot(dx, dz) || 1;
    this.vx = (dx / l) * push; this.vz = (dz / l) * push; this.next = ''; this.diving = false;
    this.safe = 1; this.to(this.seals > 0 ? 'hurt' : 'down');
    return true;
  }

  /** Moves over the ground with a wanted speed, pushed by walls, and follows the ground down. */
  private slide(dt: number, vx: number, vz: number): { s: Solid; nx: number; nz: number } | null {
    const k = this.state === 'walk' ? Math.min(1, dt * (Math.hypot(vx, vz) > this.speed ? 13 : 16)) : 1;
    this.vx += (vx - this.vx) * k; this.vz += (vz - this.vz) * k;
    const old = { x: this.x, z: this.z }, g = this.place.ground;
    this.x += this.vx * dt; this.z += this.vz * dt;
    const hit = this.place.push(this, this.y, WIDE);
    // A steep piece of land ahead is a wall.
    if (!this.built && this.state !== 'walk') { const s = g.slope(this.x, this.z), l = Math.hypot(s.x, s.z); if (l > STEEP && this.vx * s.x + this.vz * s.z > 0) { this.x = old.x; this.z = old.z; } }
    this.feet(dt);
    return hit;
  }
  private feet(dt: number): void {
    const f = this.place.floor(this.x, this.z, this.y);
    this.built = f.built;
    if (f.y < this.float) { if (this.y < this.float + 0.35 && f.y < this.float - 0.1) { this.dive(0); return; } }
    if (f.y >= this.y - 0.42) { this.y += (f.y - this.y) * Math.min(1, dt * 22); if (Math.abs(f.y - this.y) > 0.35) this.y = f.y; this.grounded = true; this.lastGround = 0; this.fallTop = this.y; } else { this.grounded = false; this.vy = 0; this.fallTop = this.y; this.to('air'); this.rising = false; }
  }
  private walk(dt: number, w: Wish, len: number, way: number): void {
    const g = this.place.ground;
    this.sprinting = w.sprint && len > 0.6 && !this.tired;
    if (this.sprinting) this.breath -= 9 * dt;
    const v = (this.sprinting ? SPRINT : WALK) * len * (this.y < this.place.sea - 0.25 ? clamp(1 + (this.y - this.place.sea) * 0.6, 0.5, 1) : 1);
    if (len > 0.05) this.yaw = turnTo(this.yaw, way, (this.speed < 1 ? 900 : 620) * dt);
    let vx = w.x * v / Math.max(len, 0.001), vz = w.z * v / Math.max(len, 0.001);
    if (this.jumpFor > 0 && !(this.sliding && this.tired)) { this.jump(); return; }
    if (!this.built) {
      const s = g.slope(this.x, this.z), l = Math.hypot(s.x, s.z);
      if (l > STEEP) {
        const up = len > 0.2 ? (vx * s.x + vz * s.z) / l / Math.max(0.1, Math.hypot(vx, vz)) : 0;
        if (up > 0.35 && !this.tired && this.breath > 4) { this.grip(null, -s.x / l, -s.z / l); return; }
        // Too steep to stand: down one goes, steering a little.
        this.sliding = true; const q = 6.5 + l; vx = (-s.x / l) * q + vx * 0.35; vz = (-s.z / l) * q + vz * 0.35; this.yaw = turnTo(this.yaw, Math.atan2(-s.x, -s.z) * DEG, 400 * dt);
      } else if (l > 0.3) { const up = (vx * s.x + vz * s.z) / l; if (up > 0) { const k = 1 - clamp((l - 0.3) * 0.42, 0, 0.35); vx *= k; vz *= k; } }
    }
    const hit = this.slide(dt, vx, vz);
    if (this.state !== 'walk') return;
    // Pressed against a wall for a moment: over it if it is low, up it if not.
    if (hit && len > 0.4 && (vx * hit.nx + vz * hit.nz) / Math.max(0.1, Math.hypot(vx, vz)) < -0.55) { this.against += dt; if (this.against > 0.09) this.wallAt(hit); } else this.against = 0;
    const moved = this.speed * dt; this.walked += moved; this.stepAt += moved;
    if (this.stepAt > (this.sprinting ? 2.5 : 1.75) && !this.sliding) { this.stepAt = 0; this.news.push({ t: 'step' }); }
  }
  /** What to do with a wall: vault onto it, or hold on to it. */
  private wallAt(hit: { s: Solid; nx: number; nz: number }): boolean {
    const top = this.over(hit, 1.75);
    if (top !== null) { this.vault(top, hit); return true; }
    if (hit.s.slick || this.tired || this.breath < 4 || hit.s.y1 < this.y + 1) return false;
    this.grip(hit.s, hit.nx, hit.nz); return true;
  }
  /** Height of a place to stand behind the edge of a wall, if it is not higher than `reach` above the feet. */
  private over(hit: { nx: number; nz: number }, reach: number): number | null {
    const x = this.x - hit.nx * (WIDE + 0.45), z = this.z - hit.nz * (WIDE + 0.45), y = this.place.floor(x, z, this.y + reach - UP).y;
    if (y < this.y + 0.3) return null;
    const p = { x, z }; const block = this.place.push(p, y, 0.1);
    return block && Math.hypot(p.x - x, p.z - z) > 0.25 ? null : y;
  }
  private vault(y: number, hit: { nx: number; nz: number }): void {
    this.vaultFrom = { x: this.x, y: this.y, z: this.z }; this.vaultTo = { x: this.x - hit.nx * (WIDE + 0.45), y, z: this.z - hit.nz * (WIDE + 0.45) };
    this.vaultLong = 0.24 + (y - this.y) * 0.1; this.yaw = Math.atan2(-hit.nx, -hit.nz) * DEG; this.vx = this.vz = this.vy = 0; this.against = 0; this.diving = false; this.to('vault'); this.news.push({ t: 'vault' });
  }
  private jump(): void { this.jumpFor = 0; this.vy = JUMP; this.rising = true; this.grounded = false; this.lastGround = 9; this.fallTop = this.y; this.to('air'); this.news.push({ t: 'jump' }); }

  private air(dt: number, w: Wish, len: number, way: number): void {
    this.sprinting = false; this.lastGround += dt;
    if (this.jumpFor > 0) { if (this.lastGround < 0.12 && !this.rising) { this.jump(); return; } if (this.t > 0.12 && !this.diving && !this.tired && this.y - this.place.floor(this.x, this.z, this.y).y > 0.9) { this.jumpFor = 0; this.to('glide'); this.vy = Math.max(this.vy * 0.3, -3); this.news.push({ t: 'open' }); return; } }
    if (this.rising && (!w.hold || this.vy <= 0)) { this.rising = false; if (this.vy > 3.4 && !w.hold) this.vy = 3.4; }
    this.vy = Math.max(-34, this.vy - GRAVITY * (this.diving && this.vy < 1 ? 2.6 : this.vy < 0 ? 1.12 : 1) * dt);
    const v = this.diving ? 1.5 : Math.max(WALK, Math.min(SPRINT, this.speed)), k = Math.min(1, dt * (len > 0.1 ? 4.5 : 1.2));
    this.vx += (w.x * v - this.vx) * k; this.vz += (w.z * v - this.vz) * k;
    if (len > 0.1) this.yaw = turnTo(this.yaw, way, 420 * dt);
    this.fly(dt);
  }
  /** Through the air: walls, ledges, ground, water. */
  private fly(dt: number): void {
    const px = this.x, pz = this.z, g = this.place.ground;
    this.x += this.vx * dt; this.z += this.vz * dt; this.y += this.vy * dt;
    this.fallTop = Math.max(this.fallTop, this.y);
    const hit = this.place.push(this, this.y, WIDE, TALL, 0.15), dot = hit ? this.vx * hit.nx + this.vz * hit.nz : 0;
    if (hit) {
      if (dot < 0) { this.vx -= dot * hit.nx; this.vz -= dot * hit.nz; }
      if (dot < -1.2 && !this.diving && this.vy < 6 && this.wallAt(hit)) return;
    }
    // Land that rises into one from the side.
    const y = g.at(this.x, this.z);
    if (y > this.y + 0.3) {
      const s = g.slope(this.x, this.z), l = Math.hypot(s.x, s.z) || 1;
      if (l > STEEP) { this.x = px; this.z = pz; if (!this.diving && !this.tired && this.breath > 4 && this.vx * s.x + this.vz * s.z > 0.5) { this.grip(null, -s.x / l, -s.z / l); return; } this.vx *= 0.2; this.vz *= 0.2; }
    }
    const f = this.place.floor(this.x, this.z, this.y + (this.vy <= 0 ? -this.vy * dt : 0));
    if (f.y < this.float && this.y <= this.float + 0.2) { this.dive(-this.vy); return; }
    if (this.y <= f.y && this.vy <= 0.5) {
      const hard = -this.vy, fell = this.fallTop - f.y; this.y = f.y; this.vy = 0; this.grounded = true; this.built = f.built; this.lastGround = 0; this.fallTop = this.y;
      const plunge = this.diving; this.diving = false;
      if (this.state === 'glide') this.news.push({ t: 'fold' });
      this.to('walk'); this.news.push({ t: 'land', hard });
      if (plunge) { this.strike('plunge'); return; }
      if (hard > 21 && fell > 9) this.news.push({ t: 'fell', hurt: hard > 28 ? 2 : 1 });
    }
  }
  private fold(): void { this.to('air'); this.rising = false; this.lastGround = 9; this.fallTop = this.y; this.news.push({ t: 'fold' }); }
  private glide(dt: number, len: number, way: number): void {
    if (this.jumpFor > 0 && this.t > 0.15) { this.jumpFor = 0; this.fold(); return; }
    if (this.breath <= 0) { this.fold(); return; }
    let lift = 0;
    for (const c of this.place.vents) { const d = Math.hypot(this.x - c.x, this.z - c.z); if (d < 4 && this.y < c.y + 30) lift = Math.max(lift, Math.min(1, (4 - d) / 1.5) * Math.min(1, (c.y + 30 - this.y) / 5)); }
    if (!lift) this.breath -= 5.5 * dt;
    if (len > 0.1) this.yaw = turnTo(this.yaw, way, 130 * dt);
    this.gusting = Math.max(0, this.gusting - dt); const gust = this.gusting > 0, v = gust ? 13.5 : GLIDE * (0.35 + 0.65 * len), k = Math.min(1, dt * (gust ? 6 : 2.6));
    this.vx += (Math.sin(this.yaw / DEG) * v - this.vx) * k; this.vz += (Math.cos(this.yaw / DEG) * v - this.vz) * k;
    this.vy += ((gust ? 9 : lift ? -SINK + lift * 9 : -SINK) - this.vy) * Math.min(1, dt * 5);
    this.fallTop = this.y;
    this.fly(dt);
  }

  private grip(s: Solid | null, nx: number, nz: number): void { this.to('climb'); this.wall = { s, nx, nz }; this.vx = this.vy = this.vz = 0; this.against = 0; this.grounded = false; this.yaw = Math.atan2(-nx, -nz) * DEG; this.news.push({ t: 'grip' }); }
  private boost = 0;
  /** How fast the climber moves over the wall: aside and up. */
  climbing = { x: 0, y: 0 };
  private climb(dt: number, w: Wish): void {
    const wall = this.wall!, up = -(w.x * wall.nx + w.z * wall.nz), side = w.x * -wall.nz + w.z * wall.nx, moving = Math.hypot(up, side) > 0.15;
    this.breath -= (moving ? 10.5 : 3) * dt; this.boost = Math.max(0, this.boost - dt);
    if (this.breath <= 0 || w.dodge) { this.vx = wall.nx * 2.2; this.vz = wall.nz * 2.2; this.vy = 0; this.fold(); return; }
    if (this.jumpFor > 0 && this.t > 0.15) {
      this.jumpFor = 0;
      if (up < -0.3) { this.vx = wall.nx * 6; this.vz = wall.nz * 6; this.vy = 6.5; this.yaw += 180; this.fold(); this.news.push({ t: 'jump' }); return; }
      if (this.breath > 14) { this.breath -= 14; this.boost = 0.28; this.news.push({ t: 'leap' }); }
    }
    const v = CLIMB, rise = this.boost > 0 ? 8 : up * v, across = this.boost > 0 ? 0 : side * v * 0.85;
    this.walked += (Math.abs(rise) + Math.abs(across)) * dt; this.stepAt += (Math.abs(rise) + Math.abs(across)) * dt;
    if (this.stepAt > 1.1) { this.stepAt = 0; this.news.push({ t: 'grip' }); }
    this.climbing.x = across; this.climbing.y = rise;
    if (!wall.s) {
      const g = this.place.ground, s = g.slope(this.x, this.z), l = Math.hypot(s.x, s.z);
      if (l > 0.01) { wall.nx += (-s.x / l - wall.nx) * Math.min(1, dt * 9); wall.nz += (-s.z / l - wall.nz) * Math.min(1, dt * 9); const m = Math.hypot(wall.nx, wall.nz) || 1; wall.nx /= m; wall.nz /= m; }
      const k = rise / Math.sqrt(1 + l * l);
      this.x += (-wall.nx * k - wall.nz * across) * dt; this.z += (-wall.nz * k + wall.nx * across) * dt;
      const hit = this.place.push(this, this.y, WIDE);
      this.y = g.at(this.x, this.z); this.fallTop = this.y;
      this.yaw = Math.atan2(-wall.nx, -wall.nz) * DEG;
      if (l < STEEP * 0.82 || (up < -0.3 && l < STEEP)) { this.grounded = true; this.to('walk'); this.vx = -wall.nx * 2; this.vz = -wall.nz * 2; } else if (hit && this.wallAt(hit)) return;
      if (this.y < this.float) this.dive(0);
      return;
    }
    const s = wall.s;
    this.y += rise * dt; this.x += -wall.nz * across * dt; this.z += wall.nx * across * dt; this.fallTop = this.y;
    // Held close to the wall; round towers turn the climber with them.
    this.x -= wall.nx * 0.05; this.z -= wall.nz * 0.05;
    const hit = this.place.push(this, this.y, WIDE, TALL, 0.1);
    if (hit && hit.s === s) { wall.nx = hit.nx; wall.nz = hit.nz; this.yaw = Math.atan2(-hit.nx, -hit.nz) * DEG; } else if (hit && !hit.s.slick) { this.wall = { s: hit.s, nx: hit.nx, nz: hit.nz }; } else if (s.gone || this.t > 0.05) {
      // Beyond the end of the wall.
      if (this.y >= s.y1 - 0.15) { const top = this.over(wall, 1.2); if (top !== null) { this.vault(top, wall); return; } }
      this.fold(); return;
    }
    const top = up > 0.1 || this.boost > 0 ? this.over(wall, 1.15) : null;
    if (top !== null && top > this.y + 0.3) { this.vault(top, wall); return; }
    const f = this.place.floor(this.x, this.z, this.y);
    if (this.y <= f.y + 0.02) { this.y = f.y; if (up < -0.2) { this.grounded = true; this.to('walk'); } }
  }

  private dive(hard: number): void { this.to('swim'); this.diving = false; this.y = this.float; this.vy = 0; this.grounded = false; this.news.push({ t: 'splash', hard }); }
  private swim(dt: number, len: number, way: number): void {
    this.breath -= (len > 0.1 ? 5 : 2) * dt;
    if (len > 0.1) this.yaw = turnTo(this.yaw, way, 260 * dt);
    const k = Math.min(1, dt * 3.5); this.vx += (Math.sin(this.yaw / DEG) * SWIM * len - this.vx) * k; this.vz += (Math.cos(this.yaw / DEG) * SWIM * len - this.vz) * k;
    this.x += this.vx * dt; this.z += this.vz * dt; this.y = this.fallTop = this.float;
    const hit = this.place.push(this, this.y, WIDE, TALL, 0.4), g = this.place.ground;
    if (hit && len > 0.3) { const top = this.over(hit, 2.3); if (top !== null) { this.vault(top, hit); return; } }
    const y = g.at(this.x, this.z);
    if (y > this.float + 0.05) {
      const s = g.slope(this.x, this.z), l = Math.hypot(s.x, s.z);
      if (l > STEEP) { if (len > 0.3 && !this.tired) this.grip(null, -s.x / l, -s.z / l); } else { this.y = y; this.grounded = true; this.built = false; this.to('walk'); return; }
    }
    this.stepAt += this.speed * dt; if (this.stepAt > 2.6) { this.stepAt = 0; this.news.push({ t: 'stroke' }); }
    if (this.breath <= 0) { const d = this.dry; this.put(d.x, d.z, d.y); this.breath = this.lungs * 0.5; this.news.push({ t: 'sank' }); }
  }
}
