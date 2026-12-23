// Blotter Rally, the rules: how a kart goes and what the things from the parcels do, in steps of 1/60 second. No pictures
// and no sound, so that check-races.mjs can drive whole races by itself.
//
// A kart is moved by a Hands record and nothing else: a player (hands.ts), the computer (rival.ts) or another machine, whose
// karts are not moved here at all but told (Told). Things thrown on the road run the same on every machine; whether one
// hits a kart is judged only where that kart is moved, and then told to the others (news 'hit').

import { FAST, gap, GRIP, groundAt, markAt, turning, wrap, type Ground, type Mark, type Track } from './track';

export const TICK = 1 / 60;
const G = 26;

export interface Hands {
  /** -1 left to 1 right. */
  steer: number;
  /** 0 to 1. */
  gas: number; brake: number;
  /** Hop and slide. */
  slide: boolean;
  /** Use the thing (true only in the step in which the button goes down), and backwards instead of forwards. */
  use: boolean; back: boolean;
}
export const IDLE: Hands = { steer: 0, gas: 0, brake: 0, slide: false, use: false, back: false };

export type KartId = 'light' | 'even' | 'heavy' | 'nimble';
export interface Kart {
  id: KartId;
  /** Metres per second; metres per second squared; turning, 1 is ordinary; how quickly a slide charges. */
  top: number; push: number; turn: number; flair: number;
  /** Pushes others away. */
  weight: number;
}
export const KARTS: Record<KartId, Kart> = {
  light: { id: 'light', top: 26.75, push: 18.5, turn: 1.05, flair: 1, weight: 0.75 },
  even: { id: 'even', top: 27.2, push: 17, turn: 1, flair: 1, weight: 1 },
  heavy: { id: 'heavy', top: 27.8, push: 14.5, turn: 0.95, flair: 0.95, weight: 1.45 },
  nimble: { id: 'nimble', top: 26.9, push: 17, turn: 1.02, flair: 1.3, weight: 0.9 },
};

/**
 * What comes out of a parcel. eraser: skids along the road and trips whom it meets; plane: a paper plane that flies to the
 * next one ahead; note: a sticky note on the road that sticks to a face; ink: a drop that spreads; band: a rubber band, one
 * strong push; clip: hooks on to the next one ahead and pulls; bubble: bubble wrap, pops instead of its driver; key: the
 * wind-up key, some seconds of unstoppable speed.
 */
export type Thing = 'eraser' | 'plane' | 'note' | 'ink' | 'band' | 'clip' | 'bubble' | 'key';
export const THINGS: Thing[] = ['eraser', 'plane', 'note', 'ink', 'band', 'clip', 'bubble', 'key'];
/** How often each comes, by how far one is behind the leader: near, some way, far, very far. */
const CHANCE: Record<Thing, [number, number, number, number]> = {
  note: [4, 2, 0, 0], ink: [4, 2, 0, 0], bubble: [3, 2, 1, 0], eraser: [3, 4, 2, 0], band: [1, 3, 4, 3], plane: [0, 3, 3, 2], clip: [0, 2, 4, 3], key: [0, 0, 1, 4],
};

/** Something thrown or laid on the road. */
export interface Drop { id: number; kind: 'eraser' | 'plane' | 'note' | 'ink'; by: number; s: number; d: number; up: number; v: number; side: number; age: number; aim: number }

export type News =
  | { what: 'hop' | 'slide' | 'off' | 'jump' | 'lap' | 'done' | 'draft' | 'stall' | 'free' | 'pop' | 'noted' | 'soaked' | 'keyed' | 'keyoff'; rider: number }
  | { what: 'land'; rider: number; hard: number }
  | { what: 'charge'; rider: number; level: number }
  | { what: 'burst'; rider: number; power: number; from: 'slide' | 'start' | 'dash' | 'band' | 'trick' | 'stars' }
  | { what: 'wall'; rider: number; hard: number }
  | { what: 'bump'; rider: number; other: number; hard: number }
  | { what: 'parcel'; rider: number; row: number; box: number }
  | { what: 'star'; rider: number; star: number; count: number }
  | { what: 'got'; rider: number; thing: Thing }
  | { what: 'use'; rider: number; thing: Thing; drop: Drop | null; aim: number }
  | { what: 'hit'; rider: number; drop: number; by: number; kind: Drop['kind'] | 'key' };

export interface Rider {
  kart: Kart;
  /** Along and across the track, see track.ts. */
  s: number; d: number;
  /** Speed, metres per second; where the kart points and where it goes, radians, seen from the direction of the road. */
  v: number; yaw: number; way: number;
  up: number; vy: number; air: number;
  /** Sideways push from bumpers and others. */
  shove: number;
  /** The side to which it slides (0: it does not), the angle of its tail, seconds in the slide, and the level reached, 0 to 3. */
  slide: number; out: number; charge: number; level: number;
  burst: number; draft: number;
  /** Seconds left of: spinning round, a note on the face, the key, being pulled by a clip; not to be touched. */
  spin: number; note: number; key: number; hook: number; safe: number;
  /** Whom the clip has caught. */
  aim: number;
  bubble: boolean;
  /** What is held; `roll` seconds until it can be seen. */
  thing: Thing | null; roll: number;
  /** Star stickers collected towards the next push. */
  stars: number;
  /** Seconds since the last push of a marker stroke, so that each pushes once; since the button was last up. */
  dashed: number; held: boolean;
  off: boolean; ground: Ground;
  lap: number; laps: number[]; time: number;
  /** How much the kart helps to steer, 0 to 1. */
  help: number;
  hands: Hands; ready: number;
}

/** What another machine says about its kart. */
export interface Told { s: number; d: number; v: number; yaw: number; way: number; up: number; slide: number; out: number; level: number; burst: number; spin: number; note: number; key: number; hook: number; aim: number; bubble: boolean; thing: Thing | null; lap: number; time: number }

export const LENGTH = 1.9, WIDTH = 1.45;
/** Seconds in a slide at which the sparks change, and how long the push then lasts. */
export const LEVELS = [0.75, 1.6, 2.7], PUSH = [0.55, 1.05, 1.8];
/** Seconds until a taken parcel stands there again; how far left and right the parcels of a row stand. */
export const STARS = 5, STAR_BACK = 5;
export const PARCEL_BACK = 4, BOXES = [-0.62, -0.21, 0.21, 0.62];
export const SPIN = 1.15, NOTE = 3.2, KEY = 5, HOOK = 1.7;

const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
const near = (v: number, to: number, by: number): number => (v < to ? Math.min(to, v + by) : Math.max(to, v - by));

export class Race {
  /** Seconds since the start; negative while the count runs. */
  time = -3.4;
  readonly riders: Rider[] = [];
  /** Karts that another machine moves. */
  readonly told = new Set<number>();
  /** Karts that people drive: the computer's karts wait for them a little when far ahead. */
  people: number[] = [];
  drops: Drop[] = [];
  /** Until which race time each parcel is away, by row and place. */
  readonly away: number[][];
  /** The same for the stars; every machine only knows of the karts it moves. */
  readonly picked: number[];
  news: News[] = [];
  readonly track: Track;
  private made: number[] = []; private seed: number; private touched = new Map<number, number>();

  constructor(track: Track, karts: KartId[], helps: number[] = [], seed = 1) {
    this.track = track; this.seed = (seed * 7919 + 17) >>> 0;
    this.away = track.plan.parcels.map(() => BOXES.map(() => -9));
    this.picked = (track.plan.stars ?? []).map(() => -9);
    karts.forEach((id, i) => {
      // Two in a row, behind the line.
      const back = 6 + Math.floor(i / 2) * 5 + (i % 2) * 2, m = markAt(track, -back);
      this.riders.push({ kart: KARTS[id], s: wrap(-back, track.length), d: (i % 2 ? 1 : -1) * m.half * 0.42, v: 0, yaw: 0, way: 0, up: 0, vy: 0, air: 0, shove: 0, slide: 0, out: 0, charge: 0, level: 0, burst: 0, draft: 0, spin: 0, note: 0, key: 0, hook: 0, safe: 0, aim: -1, bubble: false, thing: null, roll: 0, stars: 0, dashed: 9, held: false, off: false, ground: 'road', lap: 0, laps: [], time: 0, help: helps[i] ?? 0, hands: IDLE, ready: 0 });
      this.made.push(0);
    });
  }

  private chance(): number { this.seed = (Math.imul(this.seed, 1103515245) + 12345) >>> 0; return (this.seed >>> 8) / 16777216; }
  get over(): boolean { return this.riders.every((r) => r.time > 0); }
  /** Metres driven since the line, over all rounds. */
  way(i: number): number { const r = this.riders[i]; return r.lap === 0 ? r.s - this.track.length : (r.lap - 1) * this.track.length + r.s; }
  /** Karts from the first to the last. */
  get order(): number[] {
    return this.riders.map((_, i) => i).sort((a, b) => { const p = this.riders[a].time, q = this.riders[b].time; return p && q ? p - q : p ? -1 : q ? 1 : this.way(b) - this.way(a); });
  }

  /** One step of all. The news of this step replace those of the last. */
  step(hands: (Hands | null)[]): News[] {
    this.news = [];
    this.time += TICK;
    this.riders.forEach((r, i) => { if (!this.told.has(i)) this.drive(r, i, hands[i] ?? IDLE); });
    this.meet();
    this.fly();
    return this.news;
  }

  private drive(r: Rider, i: number, want: Hands): void {
    const t = this.track, dt = TICK, m = markAt(t, r.s), say = (n: News): void => { this.news.push(n); }, k = r.kart;
    const h = r.time ? { ...want, gas: Math.min(want.gas, 0.5), slide: false, use: false } : want;
    r.hands = h;
    for (const n of ['burst', 'spin', 'note', 'hook', 'safe'] as const) r[n] = Math.max(0, r[n] - dt);
    if (r.key) { r.key = Math.max(0, r.key - dt); if (!r.key) say({ what: 'keyoff', rider: i }); }
    r.dashed += dt;
    if (this.time < 0) {
      // Gas in the last moment, but not before it, gives a quick start.
      if (h.gas > 0.5) r.ready += dt; else r.ready = 0;
      return;
    }
    if (this.time < dt * 1.5 && r.ready > 0.08) { if (r.ready < 0.62) { r.burst = 1; say({ what: 'burst', rider: i, power: 0.6, from: 'start' }); } else if (r.ready > 1.6) { r.spin = 0.7; say({ what: 'stall', rider: i }); } }

    const ground = (r.ground = groundAt(t, r.s, r.d)), away = Math.abs(r.d) - m.half, off = away > 0.3 && !r.air && ground !== 'plank';
    if (off && !r.off) say({ what: 'off', rider: i });
    r.off = off;
    const strong = r.key > 0, grip = strong || r.air ? 1 : GRIP[ground];
    if (ground === 'dash' && !r.air && r.dashed > 1) { r.dashed = 0; r.burst = Math.max(r.burst, 0.9); say({ what: 'burst', rider: i, power: 0.7, from: 'dash' }); }

    // ── speed ──
    const push = r.burst > 0 || strong, top = (k.top + (strong ? 9 : r.burst > 0 ? 7 : 0) + r.draft * 2.5 + (r.hook > 0 ? 7 : 0)) * (push && ground !== 'glue' ? 1 : off ? 0.62 : FAST[ground]) * (r.note > 0 ? 0.92 : 1);
    if (!r.air) {
      let a = (r.spin ? 0 : Math.max(h.gas, strong ? 1 : 0) * k.push * (push || r.hook ? 2 : 1)) * Math.max(-1, 1 - (r.v / top) ** 2) * 1.35 - m.rise * 6;
      if (r.v > top) a = Math.min(a, 0) - (r.v - top) * (off || ground === 'glue' ? 4 : 1.6);
      if (r.spin) a -= 13; else a -= h.brake * 24 + (1 - h.gas) * 3;
      if (r.slide) a -= 0.8;
      r.v = clamp(r.v + a * dt, 0, 48);
    }

    // ── turning ──
    let steer = r.spin ? 0 : clamp(h.steer, -1, 1);
    // The helping hand: it follows most of the bend by itself and brings back whoever has left the paper; the driver says the rest.
    if (r.help && !r.slide && !r.air && !r.spin) {
      const b = markAt(t, r.s + r.v * 0.25).bend * r.v, w = turning(r.v), over = Math.abs(r.d) - m.half - 0.4, edge = over > 0 ? -Math.sign(r.d) * Math.min(0.9, 0.1 + over * 0.3) : 0;
      const own = clamp((b * 0.85 - r.yaw * (Math.abs(h.steer) > 0.15 ? 1.1 : 2.6)) / w + edge, -1, 1);
      // The further the nose already points across the road, the less the same way is answered: no zigzag.
      const across = clamp(1 - (r.yaw * Math.sign(steer)) / 0.75, 0.15, 1);
      steer = clamp(steer * (1 - r.help + r.help * 0.8 * across) + own * r.help, -1, 1);
    }
    let rate = steer * turning(r.v) * k.turn * clamp(r.v / 7, 0, 1) * (r.air ? 0.35 : 1);
    // ── slides: a hop, then the tail comes round ──
    if (h.slide && !r.held && !r.air && !r.spin && r.v > 9) { r.vy = 3.4; r.up = 0.01; r.air = dt; say({ what: 'hop', rider: i }); }
    r.held = h.slide;
    if (!r.slide && h.slide && !r.spin && r.v > 12 && Math.abs(h.steer) > 0.3 && (!r.air || r.air > 0.05) && !off) { r.slide = Math.sign(h.steer); r.charge = 0; r.level = 0; say({ what: 'slide', rider: i }); }
    if (r.slide) {
      const inward = h.steer * r.slide;
      if (!h.slide || r.v < 9 || r.spin || (off && away > 1.2)) this.end(r, i, !h.slide && !r.spin);
      else {
        rate = r.slide * (1.28 + 0.72 * inward) * k.turn * clamp(r.v / 14, 0.5, 1);
        // The helping hand keeps the slide on the road's own bend; the driver opens or closes it.
        if (r.help) { const need = markAt(t, r.s + r.v * 0.2).bend * r.v * r.slide - r.yaw * r.slide * 1.8; rate += r.slide * (clamp(need + 0.55 * inward, 0.25, 2.1) - rate * r.slide) * r.help * 0.8; }
        if (!r.air) r.charge += dt * k.flair * (0.8 + 0.35 * Math.max(0, inward));
        const l = LEVELS.filter((q) => r.charge > q).length; if (l > r.level) { r.level = l; say({ what: 'charge', rider: i, level: l }); }
      }
    }
    r.out = near(r.out, r.slide ? r.slide * (0.42 + 0.16 * h.steer * r.slide) : 0, (r.slide ? 3.2 : 4) * dt);
    this.move(r, i, m, rate, grip);
    this.leap(r, i, h, m);
    this.bumper(r, i);

    // ── parcels and what was in them ──
    if (!r.time) t.plan.parcels.forEach((at, row) => {
      if (Math.abs(gap(t.length, r.s, at)) > 1.5 || r.up > 1.6) return;
      BOXES.forEach((q, box) => { if (this.away[row][box] < this.time && Math.abs(r.d - q * m.half) < 1.45) { this.away[row][box] = this.time + PARCEL_BACK; say({ what: 'parcel', rider: i, row, box }); if (!r.thing) { r.thing = this.draw(i); r.roll = 1.1; } } });
    });
    // Five star stickers make one push.
    if (!r.time) t.plan.stars?.forEach((q, n) => {
      if (this.picked[n] > this.time || Math.abs(gap(t.length, r.s, q.s)) > 1.4 || Math.abs(r.d - q.d) > 1.35 || r.up > 1.4) return;
      this.picked[n] = this.time + STAR_BACK; r.stars++; say({ what: 'star', rider: i, star: n, count: r.stars });
      if (r.stars >= STARS) { r.stars = 0; r.burst = Math.max(r.burst, 1.2); say({ what: 'burst', rider: i, power: 0.7, from: 'stars' }); }
    });
    if (r.roll > 0) { r.roll -= dt; if (r.roll <= 0) { r.roll = 0; say({ what: 'got', rider: i, thing: r.thing! }); } }
    if (h.use && r.thing && !r.roll && !r.spin) this.use(r, i, h.back);
  }

  private end(r: Rider, i: number, good: boolean): void {
    if (good && r.level) { r.burst = Math.max(r.burst, PUSH[r.level - 1]); this.news.push({ what: 'burst', rider: i, power: r.level / 3, from: 'slide' }); }
    // The nose keeps the direction in which the kart was seen to point.
    r.yaw += r.out * 0.45; r.slide = 0; r.charge = 0; r.level = 0;
  }

  private move(r: Rider, i: number, m: Mark, rate: number, grip: number): void {
    const t = this.track, dt = TICK, along = (r.v * Math.cos(r.way) / Math.max(0.35, 1 - r.d * m.bend)) * dt;
    r.yaw = clamp(r.yaw + rate * dt - m.bend * along, -1.5, 1.5);
    r.way -= m.bend * along;
    // The wheels bring the way round to where the kart points: at once on paper, lazily on ink.
    r.way += (r.yaw - r.way) * (1 - Math.exp(-(r.slide ? 7 : 11) * grip * (r.air ? 0.3 : 1) * dt));
    // A kart cannot turn round for good.
    if (Math.abs(r.yaw) > 1.2) r.yaw = near(r.yaw, 0, dt * 1.5);
    r.shove = near(r.shove, 0, (6 + Math.abs(r.shove) * 4) * dt);
    r.d += (r.v * Math.sin(r.way) + r.shove) * dt;
    const was = r.s;
    r.s = wrap(r.s + along, t.length);
    if (r.s < was - t.length / 2) {
      if (r.lap > 0 && !r.time) { r.laps.push(this.time); this.news.push({ what: r.lap >= t.plan.laps ? 'done' : 'lap', rider: i }); if (r.lap >= t.plan.laps) { r.time = this.time; r.thing = null; } }
      r.lap++;
    } else if (along < 0 && r.s > was + t.length / 2) r.lap--;
  }

  /** Hops, ramps and crests. */
  private leap(r: Rider, i: number, h: Hands, was: Mark): void {
    const dt = TICK, m = markAt(this.track, r.s), climb = (m.y - was.y) / dt;
    if (!r.air) {
      const up = was.rise * r.v;
      if (up - G * dt - climb > 1.8 && r.v > 9) { r.vy = Math.min(up, 11); r.up = 0.02; r.air = dt; this.news.push({ what: 'jump', rider: i }); }
      return;
    }
    r.air += dt; r.vy -= G * dt; r.up += r.vy * dt - (r.air > dt * 1.5 ? m.y - was.y : 0);
    if (r.up > 0) return;
    const hard = clamp((climb - r.vy) / 14, 0, 1), long = r.air;
    r.up = 0; r.air = 0; r.vy = 0;
    this.news.push({ what: 'land', rider: i, hard });
    // Landing out of a real jump with the slide button held gives a push.
    if (long > 0.55 && h.slide) { r.burst = Math.max(r.burst, 0.8); this.news.push({ what: 'burst', rider: i, power: 0.6, from: 'trick' }); }
  }

  private bumper(r: Rider, i: number): void {
    const m = markAt(this.track, r.s), end = m.half + m.soft - WIDTH / 2;
    if (Math.abs(r.d) < end) return;
    const side = Math.sign(r.d), hit = (r.v * Math.sin(r.way) + r.shove) * side;
    r.d = side * end;
    if (hit <= 0) return;
    const hard = clamp(hit / 13, 0, 1);
    if (hard > 0.06) this.news.push({ what: 'wall', rider: i, hard });
    // Rubber: it throws back and takes only a little of the speed.
    r.v *= 1 - 0.4 * hard * (r.key ? 0.3 : 1); r.way = -side * Math.abs(r.way) * 0.35; r.yaw = near(r.yaw, -side * 0.08, 0.12 + 0.5 * hard); r.shove = -side * (1.5 + 5 * hard);
    if (r.slide === side && hard > 0.35) this.end(r, i, false);
  }

  /** Karts bounce off each other; the heavier one less. */
  private meet(): void {
    const n = this.riders.length, L = this.track.length;
    for (let i = 0; i < n; i++) {
      const a = this.riders[i];
      let calm = false;
      for (let j = 0; j < n; j++) {
        if (i === j) continue;
        const b = this.riders[j], ds = gap(L, a.s, b.s), dd = b.d - a.d;
        if (ds > 2.5 && ds < 15 && Math.abs(dd) < 1.6 && b.v > 15 && a.v > 15 && !a.air) calm = true;
        if (j < i || Math.abs(ds) > LENGTH || Math.abs(dd) > WIDTH || Math.abs(a.up - b.up) > 1.3) continue;
        const mineA = !this.told.has(i), mineB = !this.told.has(j);
        if (a.key > 0 !== b.key > 0) { if (a.key > 0) { if (mineB) this.trip(j, 'key', -1, i); } else if (mineA) this.trip(i, 'key', -1, j); }
        const side = dd === 0 ? (i % 2 ? 1 : -1) : Math.sign(dd), all = a.kart.weight + b.kart.weight, deep = WIDTH - Math.abs(dd), pa = b.kart.weight / all, pb = a.kart.weight / all;
        const rush = Math.abs((a.v * Math.sin(a.way) + a.shove) - (b.v * Math.sin(b.way) + b.shove)), force = 3.2 + Math.min(6, rush * 0.8), fresh = Math.abs(ds) < LENGTH * 0.7;
        if (fresh) { if (mineA) { a.d -= side * deep * pa * 0.6; a.shove = clamp(a.shove - side * force * pa * 1.3, -8, 8); } if (mineB) { b.d += side * deep * pb * 0.6; b.shove = clamp(b.shove + side * force * pb * 1.3, -8, 8); } }
        const [back, front, mb, mf] = ds > 0 ? [a, b, mineA, mineB] : [b, a, mineB, mineA], more = back.v - front.v;
        if (!fresh && more > 0) { if (mb) back.v -= more * 0.6 * (front.kart.weight / all); if (mf) front.v += more * 0.7 * (back.kart.weight / all); }
        const pair = i * 8 + j; if (this.time - (this.touched.get(pair) ?? -9) > 0.35) this.news.push({ what: 'bump', rider: i, other: j, hard: clamp((rush + Math.abs(more)) / 12, 0, 1) });
        this.touched.set(pair, this.time);
      }
      if (this.told.has(i)) continue;
      const was = a.draft;
      a.draft = near(a.draft, calm && !a.off ? 1 : 0, (calm ? 0.9 : 0.9) * TICK);
      if (a.draft >= 0.7 && was < 0.7) this.news.push({ what: 'draft', rider: i });
    }
  }

  // ───────── things ─────────

  /** The next one ahead of rider i who is still driving, or -1. */
  ahead(i: number, reach = 999): number { let best = -1, far = reach; this.riders.forEach((r, j) => { if (j === i || r.time) return; const g = this.way(j) - this.way(i); if (g > 1 && g < far) { far = g; best = j; } }); return best; }

  private draw(i: number): Thing {
    const lead = Math.max(...this.riders.map((r, j) => (r.time ? -9 : this.way(j)))), far = lead - this.way(i), last = this.riders.length - 1 - this.order.indexOf(i);
    const c = far < 14 ? 0 : far < 55 ? 1 : far < 120 ? 2 : 3, col = last === 0 && c ? Math.min(3, c + (far > 80 ? 1 : 0)) : c;
    const all = THINGS.map((k) => CHANCE[k][col]); let q = this.chance() * all.reduce((a, b) => a + b, 0);
    for (let k = 0; k < all.length; k++) { q -= all[k]; if (q < 0) return THINGS[k]; }
    return 'band';
  }

  private use(r: Rider, i: number, back: boolean): void {
    const thing = r.thing!; r.thing = null;
    const id = i * 1000 + this.made[i]++, side = r.d, L = this.track.length;
    let drop: Drop | null = null, aim = -1;
    if (thing === 'eraser') drop = { id, kind: 'eraser', by: i, s: wrap(r.s + (back ? -2.4 : 2.4), L), d: side, up: 0, v: back ? -16 : r.v + 17, side: back ? 0 : r.v * Math.sin(r.way) * 0.6, age: 0, aim: -1 };
    else if (thing === 'plane') drop = { id, kind: 'plane', by: i, s: wrap(r.s + 2.4, L), d: side, up: 1.1, v: Math.max(36, r.v + 12), side: 0, age: 0, aim: this.ahead(i) };
    else if (thing === 'note' || thing === 'ink') drop = { id, kind: thing, by: i, s: wrap(r.s + (back || thing === 'ink' ? -2.6 : -2.6), L), d: side, up: 0, v: 0, side: 0, age: 0, aim: -1 };
    else if (thing === 'band') { r.burst = Math.max(r.burst, 1.7); r.v = Math.max(r.v, 22); this.news.push({ what: 'burst', rider: i, power: 1, from: 'band' }); }
    else if (thing === 'clip') { aim = this.ahead(i, 90); if (aim < 0) { r.burst = Math.max(r.burst, 0.8); } else { r.hook = HOOK; r.aim = aim; } }
    else if (thing === 'bubble') r.bubble = true;
    else { r.key = KEY; r.spin = 0; r.note = 0; this.news.push({ what: 'keyed', rider: i }); }
    if (drop) this.lay(drop);
    this.news.push({ what: 'use', rider: i, thing, drop: drop && { ...drop }, aim });
  }
  /** Put a thing on the road; also those that other machines tell of. */
  lay(d: Drop): void { if (!this.drops.some((q) => q.id === d.id)) this.drops.push(d); if (this.drops.length > 24) this.drops.shift(); }
  gone(id: number): void { this.drops = this.drops.filter((d) => d.id !== id); }

  /** Things move and meet karts. */
  private fly(): void {
    const t = this.track, L = t.length, dt = TICK;
    for (const d of this.drops) {
      d.age += dt;
      if (d.kind === 'eraser') {
        const m = markAt(t, d.s), end = m.half + m.soft - 0.5;
        d.side -= m.bend * d.v * Math.abs(d.v) * dt * 0.75; d.s = wrap(d.s + d.v * dt, L); d.d += d.side * dt;
        if (Math.abs(d.d) > end) { d.d = Math.sign(d.d) * end; d.side = -Math.sign(d.d) * Math.max(2.5, Math.abs(d.side) * 0.7); }
        d.v *= 1 - 0.13 * dt;
      } else if (d.kind === 'plane') {
        const o = d.aim >= 0 ? this.riders[d.aim] : null, far = o ? gap(L, d.s, o.s) : 99;
        const goal = o && far > -4 && far < 30 ? o.d : 0.0; d.d += clamp(goal - d.d, -9 * dt, 9 * dt);
        d.up = near(d.up, o && far < 9 && far > -4 ? 0.5 + o.up : 1.7, 3 * dt); d.s = wrap(d.s + d.v * dt, L);
      }
    }
    this.drops = this.drops.filter((d) => d.age < (d.kind === 'eraser' ? 5 : d.kind === 'plane' ? 7 : 40));
    this.riders.forEach((r, i) => {
      // The clip lets go when it has pulled its owner alongside.
      if (r.hook > 0 && !this.told.has(i) && r.aim >= 0) { const g = this.way(r.aim) - this.way(i), o = this.riders[r.aim]; if (g < 1.5) { r.hook = 0; r.burst = Math.max(r.burst, 0.35); this.news.push({ what: 'free', rider: i }); } else if (g < 12 && !r.spin) r.d += clamp((o.d > 0 ? o.d - 2.2 : o.d + 2.2) - r.d, -3 * dt, 3 * dt); }
      if (this.told.has(i) || r.time) return;
      for (const d of this.drops) {
        if (d.by === i && d.age < (d.kind === 'eraser' ? 0.5 : d.kind === 'plane' ? 9 : 1)) continue;
        const wide = d.kind === 'ink' ? 1.5 + 0.7 * Math.min(1, d.age) : d.kind === 'note' ? 1.35 : 1.25, high = d.kind === 'ink' || d.kind === 'note' ? 0.35 : 1.5;
        if (Math.abs(gap(L, r.s, d.s)) > (d.kind === 'ink' ? 1.9 : 1.5) || Math.abs(r.d - d.d) > wide || Math.abs(r.up - d.up) > high + (d.kind === 'plane' ? 0.6 : 0)) continue;
        if (r.safe && (d.kind === 'ink' || d.kind === 'note')) continue;
        this.trip(i, d.kind, d.id, d.by); break;
      }
    });
  }
  private trip(i: number, kind: Drop['kind'] | 'key', drop: number, by: number): void {
    const r = this.riders[i];
    if (kind === 'key' && r.safe) return;
    if (drop >= 0 && kind !== 'ink') this.gone(drop);
    this.news.push({ what: 'hit', rider: i, drop: kind === 'ink' ? -1 : drop, by, kind });
    if (r.key || r.safe) return;
    if (r.bubble) { r.bubble = false; r.safe = 1.2; this.news.push({ what: 'pop', rider: i }); return; }
    if (kind === 'note') { r.note = NOTE; r.safe = 0.5; this.news.push({ what: 'noted', rider: i }); return; }
    if (r.slide) this.end(r, i, false);
    r.spin = kind === 'ink' ? 0.8 : SPIN; r.safe = r.spin + 1.4; r.burst = 0; r.hook = 0;
    if (kind === 'ink') { r.v *= 0.8; this.news.push({ what: 'soaked', rider: i }); } else r.v *= 0.6;
  }

  /** Those still on the way when nobody waits for them any longer: the time they would have needed. */
  close(): void {
    const all = this.track.length * this.track.plan.laps;
    this.riders.forEach((r, i) => { if (!r.time) r.time = this.time + Math.max(0.5, (all - this.way(i)) / 23); });
  }
  /** Put a kart where another machine says it is. */
  tell(i: number, w: Told): void { const r = this.riders[i]; this.told.add(i); Object.assign(r, w); r.off = Math.abs(w.d) > markAt(this.track, w.s).half + 0.3 && w.up < 0.05; r.ground = groundAt(this.track, w.s, w.d); if (r.ground === 'plank') r.off = false; r.air = w.up > 0.05 ? Math.max(r.air, TICK) : 0; }
}
