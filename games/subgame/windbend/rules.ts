// Windbend, the rules: how a motorbike goes, in steps of 1/60 second. No pictures and no sound, so that
// check-races.mjs can ride whole races by itself and every machine in an online race works out the same.
//
// A rider is moved by a Hands record and nothing else. Who fills it in is none of the rules' business: a player
// (hands.ts), the computer (rival.ts) or another machine, whose riders are not moved here at all but told (Told).

import { gap, GRIP, groundAt, markAt, numberAt, PULL, wrap, type Mark, type Track } from './track';

export const TICK = 1 / 60;
const G = 9.8;

/** What a rider does with the handlebars. */
export interface Hands {
  /** -1 left to 1 right. */
  steer: number;
  /** 0 to 1. */
  gas: number;
  brake: number;
  /** Let the rear wheel slide in a bend; in the air: a stunt. */
  slide: boolean;
}
export const IDLE: Hands = { steer: 0, gas: 0, brake: 0, slide: false };

export type BikeId = 'swift' | 'heron' | 'boar' | 'marten';
export interface Bike {
  id: BikeId;
  /** Metres per second. */
  top: number;
  /** Metres per second squared from a standstill. */
  push: number;
  /** Side pull compared with an ordinary tyre. */
  hold: number;
  /** How quickly it leans over, degrees per second. */
  tilt: number;
  /** Pushes others away. */
  weight: number;
  /** How quickly a slide builds up its burst. */
  flair: number;
}
export const BIKES: Record<BikeId, Bike> = {
  swift: { id: 'swift', top: 58.5, push: 17.5, hold: 1.05, tilt: 215, weight: 0.8, flair: 1 },
  heron: { id: 'heron', top: 60, push: 16, hold: 1, tilt: 185, weight: 1, flair: 1 },
  boar: { id: 'boar', top: 62.5, push: 14, hold: 0.95, tilt: 150, weight: 1.35, flair: 0.9 },
  marten: { id: 'marten', top: 59, push: 15.5, hold: 0.97, tilt: 195, weight: 0.95, flair: 1.35 },
};

export type News =
  | { what: 'jump' | 'slide' | 'grip' | 'off' | 'back' | 'crash' | 'up' | 'stunt' | 'draft' | 'lap' | 'done' | 'stall'; rider: number }
  | { what: 'land'; rider: number; hard: number }
  | { what: 'burst'; rider: number; power: number; from: 'slide' | 'stunt' | 'start' }
  | { what: 'wall'; rider: number; hard: number }
  | { what: 'touch'; rider: number; other: number };

export interface Rider {
  bike: Bike;
  /** Along and across the track, see track.ts. */
  s: number; d: number;
  /** Speed along where the bike points, metres per second. */
  v: number;
  /** Where the bike points, radians, seen from the direction of the road. */
  yaw: number;
  /** How far it leans, radians, positive to the right. */
  lean: number;
  /** Height over the surface and speed upwards. */
  up: number; vy: number;
  /** Seconds in the air, 0 on the ground. */
  air: number;
  /** Sideways push from walls and others, metres per second. */
  shove: number;
  /** -1, 0 or 1: the side to which a slide goes; how far the rear is out (radians); what it has built up, 0 to 1. */
  slide: number; out: number; charge: number;
  /** Seconds of extra push left. */
  burst: number;
  /** Rides in the calm air behind another bike, 0 to 1. */
  draft: number;
  /** Seconds since the stunt began, 0 without one. */
  stunt: number;
  /** Seconds left lying beside the bike. */
  down: number;
  /** Seconds after getting up in which nobody can touch this rider. */
  safe: number;
  /** Seconds of a wobbling front wheel. */
  shake: number;
  off: boolean;
  /** Rounds begun, 0 before the line is crossed for the first time. */
  lap: number;
  /** Race time at which each round ended. */
  laps: number[];
  /** Race time at the finish, 0 before. */
  time: number;
  /** How much the bike helps to steer, 0 to 1. */
  help: number;
  /** Hands of the last step, for the picture. */
  hands: Hands;
  /** Was the throttle opened at the right moment before the start? */
  ready: number;
  /** Seconds since the rider last steered. */
  idle: number;
}

/** What another machine says about its rider. */
export interface Told { s: number; d: number; v: number; yaw: number; lean: number; up: number; slide: number; out: number; burst: number; stunt: number; down: number; lap: number; time: number }

export const LENGTH = 2.15, WIDTH = 0.85;
/** Soft ground on both sides of the road before the fence stands. */
export const VERGE = 6;
export const STUNT = 0.75;
const LEAN = 0.95;

const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
const near = (v: number, to: number, by: number): number => (v < to ? Math.min(to, v + by) : Math.max(to, v - by));

/** The sharpest bend a bike can ride at speed v, 1/metre. */
export function sharpest(b: Bike, v: number, grip: number, sliding = false): number {
  return Math.min(0.09, ((PULL * b.hold * grip) / Math.max(v * v, 60)) * (sliding ? 1.3 : 1));
}

export class Race {
  /** Seconds since the start; negative while the lights count down. */
  time = -3.4;
  readonly riders: Rider[] = [];
  /** Riders that another machine moves. */
  readonly told = new Set<number>();
  /** Riders that people steer: the computer's riders wait for them a little when far ahead. */
  people: number[] = [];
  news: News[] = [];

  readonly track: Track;

  constructor(track: Track, bikes: BikeId[], helps: number[] = []) {
    this.track = track;
    bikes.forEach((id, i) => {
      // Two in a row, a little apart, behind the line.
      const back = 7 + i * 4.2, m = markAt(track, -back);
      this.riders.push({ bike: BIKES[id], s: wrap(-back, track.length), d: (i % 2 ? 1 : -1) * m.half * 0.4, v: 0, yaw: 0, lean: 0, up: 0, vy: 0, air: 0, shove: 0, slide: 0, out: 0, charge: 0, burst: 0, draft: 0, stunt: 0, down: 0, safe: 0, shake: 0, off: false, lap: 0, laps: [], time: 0, help: helps[i] ?? 0, hands: IDLE, ready: 0, idle: 0 });
    });
  }

  get over(): boolean { return this.riders.every((r) => r.time > 0); }
  /** Metres ridden since the line, over all rounds. */
  way(i: number): number { const r = this.riders[i]; return r.lap === 0 ? r.s - this.track.length : (r.lap - 1) * this.track.length + r.s; }
  /** Riders from the first to the last. */
  get order(): number[] {
    return this.riders.map((_, i) => i).sort((a, b) => { const p = this.riders[a].time, q = this.riders[b].time; return p && q ? p - q : p ? -1 : q ? 1 : this.way(b) - this.way(a); });
  }

  /** One step of all riders. The news of this step replace those of the last. */
  step(hands: (Hands | null)[]): News[] {
    this.news = [];
    this.time += TICK;
    this.riders.forEach((r, i) => { if (!this.told.has(i)) this.ride(r, i, hands[i] ?? IDLE); });
    this.meet();
    return this.news;
  }

  private ride(r: Rider, i: number, want: Hands): void {
    const t = this.track, dt = TICK, m = markAt(t, r.s), say = (n: News): void => { this.news.push(n); };
    // After the finish the bike rolls on by itself.
    let h = r.time ? { ...want, gas: Math.min(want.gas, 0.45), slide: false } : want;
    // The riding aid also takes the speed out before a bend that would be too sharp for it.
    if (r.help && this.time > 0 && !r.air && !r.down) {
      let pace = 99;
      for (let k = 1; k < 5; k++) pace = Math.min(pace, numberAt(t.pace, r.s + r.v * k * 0.14));
      // Who does not steer at all is taken home safely, but slowly.
      r.idle = Math.abs(want.steer) > 0.1 ? 0 : r.idle + dt;
      const fast = r.v - pace * Math.sqrt(r.bike.hold) * (0.96 - 0.2 * clamp(r.idle - 2, 0, 1));
      if (fast > 0) h = { ...h, gas: Math.min(h.gas, clamp(1 - fast * 0.5, 0, 1)), brake: Math.max(h.brake, clamp((fast - 1.5) * 0.22, 0, 0.9)) };
    }
    r.hands = h;
    r.safe = Math.max(0, r.safe - dt); r.shake = Math.max(0, r.shake - dt); r.burst = Math.max(0, r.burst - dt);
    if (this.time < 0) {
      // Opening the throttle in the last moment, but not before it, gives a quick start.
      if (h.gas > 0.5) r.ready += dt; else r.ready = 0;
      return;
    }
    if (this.time < dt * 1.5 && r.ready > 0.08) { if (r.ready < 0.62) { r.burst = 1; say({ what: 'burst', rider: i, power: 0.6, from: 'start' }); } else if (r.ready > 1.6) { r.shake = 0.7; say({ what: 'stall', rider: i }); } }
    if (r.down > 0) {
      r.down -= dt; r.v = near(r.v, 0, 26 * dt); this.move(r, i, m, 0);
      if (r.down <= 0) { r.down = 0; r.d = clamp(r.d, -m.half * 0.5, m.half * 0.5); r.yaw = r.lean = r.shove = 0; r.v = 14; r.safe = 2; say({ what: 'up', rider: i }); }
      return;
    }

    const b = r.bike, ground = groundAt(t, r.s), away = Math.abs(r.d) - m.half, off = away > 0.2 && r.air === 0;
    if (off !== r.off) { r.off = off; say({ what: off ? 'off' : 'back', rider: i }); }
    const grip = GRIP[ground] * (off ? 0.72 : 1);

    // ── speed ──
    const slope = r.air ? 0 : -m.rise * G * 0.55;
    const more = (r.burst > 0 ? 7.5 : 0) + r.draft * 5;
    const top = (b.top + more) * (off ? 0.5 : 1) * (r.shake ? 0.85 : 1);
    if (r.air === 0) {
      let a = h.gas * b.push * (0.82 + 0.18 * grip) * Math.max(-1.2, 1 - (r.v / top) ** 2) * (r.burst > 0 ? 1.7 : 1) + slope;
      if (r.v > top) a = Math.min(a, 0) - (r.v - top) * (off ? 2.2 : 0.9);
      a -= h.brake * 19 * (0.5 + 0.5 * grip) + (1 - h.gas) * (1.2 + r.v * 0.035) + Math.abs(r.out) * 5;
      r.v = clamp(r.v + a * dt, 0, 90);
    } else r.v = Math.max(0, r.v - 0.6 * dt);

    // ── lean and bend ──
    let steer = clamp(h.steer, -1, 1);
    const sharp = sharpest(b, r.v, grip, r.slide !== 0);
    // The helping hand: the bike follows most of the bend by itself, the rider says how far to the side it should
    // point, and it turns away from the fence. In a slide the rider has it alone.
    if (r.help && !r.air && !r.slide) {
      const ahead = markAt(t, r.s + r.v * 0.2), point = steer * 0.34 - (away > -1.6 ? Math.sign(r.d) * clamp((away + 1.6) * 0.09, 0, 0.26) : 0);
      const own = (ahead.bend * 0.62 + ((point - r.yaw) * 2.6) / Math.max(r.v, 9)) / sharp;
      steer = clamp(steer * (1 - r.help) + own * r.help, -1, 1);
    }
    if (r.slide && !r.time) steer = clamp(r.slide * 0.62 + steer * 0.55, -1, 1);
    const goal = steer * LEAN * clamp(r.v / 16, 0.12, 1), rate = ((b.tilt * Math.PI) / 180) * (1.12 - 0.42 * clamp(r.v / 60, 0, 1)) * (r.air ? 0.25 : 1);
    // The bike comes over quickly and settles softly.
    r.lean = near(r.lean, goal, Math.min(rate * dt, Math.abs(goal - r.lean) * 9 * dt + 0.0005));
    const over = Math.tan(clamp(r.lean, -1.2, 1.2)) / Math.tan(LEAN), bank = Math.sign(r.lean) * m.bank * 0.45;
    let bend = clamp(over * (r.v < 16 ? 1 / clamp(r.v / 16, 0.12, 1) : 1), -1, 1) * sharp * (1 + bank);
    if (r.shake) bend += Math.sin(this.time * 17) * 0.004 * r.shake;

    // ── slides ──
    if (r.air === 0) {
      if (!r.slide && h.slide && Math.abs(h.steer) > 0.25 && r.v > 17 && !off) { r.slide = Math.sign(h.steer); r.charge = 0; say({ what: 'slide', rider: i }); }
      if (r.slide && (!h.slide || r.v < 13 || off)) this.end(r, i, off || r.v < 13);
      if (r.slide) r.charge = Math.min(1, r.charge + dt * 0.62 * b.flair * (0.45 + 0.55 * clamp(h.steer * r.slide, 0, 1)) * clamp(r.v / 30, 0.5, 1.15));
      r.out = near(r.out, r.slide * (0.2 + 0.2 * clamp(h.steer * r.slide, 0, 1)), (r.slide ? 1.5 : 2.4) * dt);
    }

    this.move(r, i, m, bend);
    this.fly(r, i, h, m);
    this.fence(r, i);
  }

  private end(r: Rider, i: number, lost: boolean): void {
    if (!lost && r.charge > 0.3) { r.burst = Math.max(r.burst, 0.35 + r.charge * 1.25); this.news.push({ what: 'burst', rider: i, power: r.charge, from: 'slide' }); } else this.news.push({ what: 'grip', rider: i });
    r.slide = 0; r.charge = 0;
  }

  private move(r: Rider, i: number, m: Mark, bend: number): void {
    const t = this.track, dt = TICK, along = r.v * Math.cos(r.yaw) / Math.max(0.4, 1 - r.d * m.bend) * dt;
    if (r.air) bend *= 0.15;
    r.yaw = clamp(r.yaw + bend * r.v * dt - m.bend * along, -1.3, 1.3);
    r.shove = near(r.shove, 0, (4 + Math.abs(r.shove) * 3) * dt);
    r.d += (r.v * Math.sin(r.yaw) + r.shove) * dt;
    const was = r.s;
    r.s = wrap(r.s + along, t.length);
    if (r.s < was - t.length / 2) {
      if (r.lap > 0 && !r.time) { r.laps.push(this.time); this.news.push({ what: r.lap >= t.plan.laps ? 'done' : 'lap', rider: i }); if (r.lap >= t.plan.laps) r.time = this.time; }
      r.lap++;
    } else if (along < 0 && r.s > was + t.length / 2) r.lap--;
  }

  /** Ramps and crests: when the road falls away faster than the bike does, it flies. */
  private fly(r: Rider, i: number, h: Hands, was: Mark): void {
    const dt = TICK, m = markAt(this.track, r.s), climb = (m.y - was.y) / dt;
    if (r.air === 0) {
      const throwUp = was.rise * r.v;
      if (throwUp - G * 1.9 * dt - climb > 1.6 && r.v > 15) { r.vy = throwUp; r.up = 0.02; r.air = dt; r.stunt = 0; if (r.slide) { r.slide = 0; r.charge = 0; } this.news.push({ what: 'jump', rider: i }); }
      return;
    }
    r.air += dt;
    r.vy -= G * 1.9 * dt;
    r.up += r.vy * dt - (m.y - was.y);
    if (h.slide && !r.stunt && r.up > 0.35) { r.stunt = dt; this.news.push({ what: 'stunt', rider: i }); } else if (r.stunt) r.stunt += dt;
    if (r.up > 0) return;
    const hard = clamp((climb - r.vy) / 16, 0, 1), long = r.air;
    r.up = 0; r.air = 0; r.vy = 0;
    this.news.push({ what: 'land', rider: i, hard });
    if (r.stunt && r.stunt < STUNT) { r.v *= 0.72; r.shake = 0.9; } else if (r.stunt) { r.burst = Math.max(r.burst, 1.1); this.news.push({ what: 'burst', rider: i, power: 0.8, from: 'stunt' }); }
    r.stunt = 0;
    if (long > 0.35 && Math.abs(r.yaw) > 0.45) { r.v *= 0.8; r.shake = 0.6; }
  }

  private fence(r: Rider, i: number): void {
    const m = markAt(this.track, r.s), end = m.half + VERGE - WIDTH / 2;
    if (Math.abs(r.d) < end) return;
    const side = Math.sign(r.d), hit = r.v * Math.sin(r.yaw) * side + r.shove * side;
    r.d = side * end;
    if (hit <= 0) return;
    const hard = clamp(hit / 14, 0, 1);
    if (hit > (r.help ? 17 : 13.5) && r.v > 24 && !r.safe) { this.fall(r, i); return; }
    if (hard > 0.05) this.news.push({ what: 'wall', rider: i, hard });
    r.v *= 1 - 0.35 * hard; r.yaw = -side * 0.06 - r.yaw * 0.12; r.shove = -side * (1 + 4 * hard);
    if (r.slide) this.end(r, i, true);
  }

  private fall(r: Rider, i: number): void {
    r.down = 1.7; r.slide = 0; r.charge = 0; r.out = 0; r.burst = 0; r.draft = 0; r.stunt = 0; r.air = 0; r.up = 0; r.vy = 0; r.v = Math.min(r.v, 30); r.yaw = 0; r.shove = -Math.sign(r.d) * 3;
    this.news.push({ what: 'crash', rider: i });
  }

  /** Bikes push each other aside and pull each other along. */
  private meet(): void {
    const n = this.riders.length, L = this.track.length;
    for (let i = 0; i < n; i++) {
      const a = this.riders[i];
      let calm = false;
      for (let j = 0; j < n; j++) {
        if (i === j) continue;
        const b = this.riders[j], ds = gap(L, a.s, b.s), dd = b.d - a.d;
        if (!a.down && !b.down && ds > 2.5 && ds < 26 && Math.abs(dd) < 1.35 && b.v > 25 && a.v > 25 && !a.air) calm = true;
        if (j < i || a.down || b.down || a.safe || b.safe || Math.abs(ds) > LENGTH || Math.abs(dd) > WIDTH || Math.abs(a.up - b.up) > 1.2) continue;
        // Beside each other they part to the sides; from behind, the one behind loses the speed it has too much.
        const side = dd === 0 ? (i % 2 ? 1 : -1) : Math.sign(dd), all = a.bike.weight + b.bike.weight, deep = WIDTH - Math.abs(dd), mineA = !this.told.has(i), mineB = !this.told.has(j);
        const pa = mineB ? b.bike.weight / all : 1, pb = mineA ? a.bike.weight / all : 1;
        if (mineA) { a.d -= side * deep * 0.5 * pa; a.shove -= side * 2.4 * pa; }
        if (mineB) { b.d += side * deep * 0.5 * pb; b.shove += side * 2.4 * pb; }
        const [back, front, mine] = ds > 0 ? [a, b, mineA] : [b, a, mineB];
        if (Math.abs(ds) > LENGTH * 0.55 && back.v > front.v && mine) back.v = Math.max(front.v * 0.97, back.v - 0.5);
        this.news.push({ what: 'touch', rider: i, other: j });
      }
      if (this.told.has(i)) continue;
      const was = a.draft;
      a.draft = near(a.draft, calm && !a.off ? 1 : 0, (calm ? 1.1 : 0.7) * TICK);
      if (a.draft >= 0.6 && was < 0.6) this.news.push({ what: 'draft', rider: i });
    }
  }

  /** Those still on the way when nobody waits for them any longer: the time they would have needed. */
  close(): void {
    const all = this.track.length * this.track.plan.laps;
    this.riders.forEach((r, i) => { if (!r.time) r.time = this.time + Math.max(0.5, (all - this.way(i)) / 44); });
  }

  /** Put a rider where another machine says it is. */
  tell(i: number, w: Told): void { const r = this.riders[i]; this.told.add(i); Object.assign(r, w); r.air = w.up > 0.05 ? Math.max(r.air, TICK) : 0; }
}
/** For the picture: the direction in which a rider points, in the world. */
export const heading = (m: Mark, r: Rider): number => m.turn + r.yaw + r.out;
