// Paper Boats, the rules: no pictures, no sound, so check-streams.mjs can race by itself.
//
// A place on the water is s (metres down the stream, along its middle) and x (metres to the right of the middle).
// Every boat goes by itself; a racer only chooses the x to steer to. Boats are fast where the current is, slow
// when they are wet, and dry again in the sun. All four boats follow the same rules: nobody is pulled along.

export type Kind = 'rock' | 'pad' | 'duck';
/** Something to steer around: a stone, a lily pad (soft, only slows down) or a duck that swims to and fro. */
export interface Bar { kind: Kind; s: number; x: number; r: number; /** A duck swims this far to each side, starting at `phase`. */ swing: number; phase: number }
/** Water of its own kind: white water (fast and wet) or a sunny spot (dries). */
export interface Spot { sun: boolean; s: number; x: number; len: number; hw: number }
/** A small fall across the whole stream with one smooth tongue. */
export interface Fall { s: number; x: number; hw: number }
/** One metre of the stream. */
export interface Mark { x: number; z: number; /** Where the stream heads, radians to the right. */ turn: number; y: number; half: number; bend: number; /** Middle of the current. */ flow: number }
export interface Stream { marks: Mark[]; finish: number; bars: Bar[]; spots: Spot[]; falls: Fall[] }

export const FALL = 1.1; // height of a fall
const OWN = 5.8; // speed of a dry boat on still water
export const HULL = 0.55;
const ALL: readonly boolean[] = [true, true, true, true];

export type News =
  | { what: 'bump' | 'pad' | 'bank' | 'splash' | 'glide' | 'finish'; boat: number }
  | { what: 'knock'; boat: number; other: number };

export interface Boat {
  s: number; x: number; v: number; vx: number;
  /** 0 dry, 1 soaked. */
  wet: number;
  /** Seconds until something can hit it again. */
  safe: number;
  on: 'water' | 'white' | 'sun';
  /** Rides in the wake of another boat. */
  wake: boolean;
  /** Race time at the finish, 0 before. */
  time: number;
  /** Waxed paper takes up less water. */
  wax: boolean;
}

const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export function markAt(t: Stream, s: number): Mark {
  const i = clamp(s, 0, t.marks.length - 1.001), k = Math.floor(i), f = i - k, a = t.marks[k], b = t.marks[k + 1], m = (p: number, q: number): number => p + (q - p) * f;
  return { x: m(a.x, b.x), z: m(a.z, b.z), turn: m(a.turn, b.turn), y: a.y, half: m(a.half, b.half), bend: a.bend, flow: m(a.flow, b.flow) };
}
/** Speed of the water. */
export function flowAt(m: Mark, x: number): number { const d = (x - m.flow) / 1.7; return 1.5 + 4.6 * Math.exp(-d * d); }
export const duckAt = (b: Bar, time: number): number => b.x + Math.sin(time * 0.75 + b.phase) * b.swing;

export class Race {
  time = 0;
  readonly boats: Boat[] = [];
  readonly stream: Stream;

  /** `even`: all start side by side, for races between people. */
  constructor(stream: Stream, even = false) {
    this.stream = stream;
    // The player (0) starts in front and next to the middle, where the current runs.
    for (const slot of [2, 1, 0, 3]) this.boats.push({ s: even ? 3 : 4 - (slot % 2) * 2.2, x: (slot - 1.5) * 1.7, v: 0, vx: 0, wet: 0, safe: 0, on: 'water', wake: false, time: 0, wax: false });
  }

  /** Boats in the order of the race. */
  get order(): number[] { return this.boats.map((_, i) => i).sort((a, b) => { const p = this.boats[a], q = this.boats[b]; return p.time && q.time ? p.time - q.time : p.time ? -1 : q.time ? 1 : q.s - p.s; }); }

  /** `wants` holds the x each boat steers to. A boat that is not `own` is moved by another machine (link.ts): it only gets the state of its place here. */
  step(dt: number, wants: number[], own: readonly boolean[] = ALL): News[] {
    const news: News[] = [], { stream: t } = this;
    this.time += dt;
    this.boats.forEach((b, i) => {
      const m = markAt(t, b.s);
      b.safe -= dt;
      const soak = b.wax ? 0.35 : 1;
      b.on = 'water';
      for (const p of t.spots) if (b.s > p.s && b.s < p.s + p.len && Math.abs(b.x - p.x) < p.hw) b.on = p.sun ? 'sun' : 'white';
      b.wake = this.boats.some((o) => o !== b && o.s > b.s + 1 && o.s < b.s + 6 && Math.abs(o.x - b.x) < 0.8);
      if (!own[i]) return;
      b.wet = clamp(b.wet + dt * (b.on === 'sun' ? -0.75 : b.on === 'white' ? 0.3 * soak : -0.008), 0, 1);
      const goal = OWN * (1 - 0.42 * b.wet) + flowAt(m, b.x) + (b.on === 'white' ? 2.4 : 0) + (b.wake ? 1 : 0);
      b.v += clamp(goal - b.v, -7 * dt, 5 * dt);

      const push = 26 - 9 * b.wet, reach = 6 - 1.6 * b.wet, edge = m.half - HULL, gap = clamp(wants[i], -edge, edge) - b.x;
      const aim = Math.abs(gap) < 0.05 ? 0 : clamp(Math.sign(gap) * Math.sqrt(1.6 * push * Math.abs(gap)), -reach, reach);
      b.vx += clamp(aim - b.vx, -push * dt, push * dt);
      b.x += b.vx * dt;
      if (Math.abs(b.x) > edge) {
        if (Math.abs(b.vx) > 2.5 && b.safe <= 0) { news.push({ what: 'bank', boat: i }); b.v *= 0.7; b.safe = 0.6; }
        b.x = Math.sign(b.x) * edge; b.vx = 0;
      }
      const before = b.s;
      // The inner side of a bend is the shorter way.
      b.s += (b.v * dt) / (1 - m.bend * b.x);

      for (const f of t.falls) if (before < f.s && b.s >= f.s) {
        if (Math.abs(b.x - f.x) < f.hw) { b.v += 3.5; news.push({ what: 'glide', boat: i }); }
        else { b.v *= 0.72; b.wet = Math.min(1, b.wet + 0.3 * soak); news.push({ what: 'splash', boat: i }); }
      }
      for (const o of t.bars) {
        if (Math.abs(o.s - b.s) > o.r + HULL) continue;
        const ox = o.kind === 'duck' ? duckAt(o, this.time) : o.x, ds = b.s - o.s, dx = b.x - ox, near = o.r + HULL * 0.8;
        if (ds * ds + dx * dx > near * near) continue;
        if (o.kind === 'pad') { b.v = Math.max(4.2, b.v - 26 * dt); if (b.safe <= 0) { b.safe = 0.7; news.push({ what: 'pad', boat: i }); } continue; }
        // Pushed off to the side the boat is on.
        b.x = ox + (dx >= 0 ? 1 : -1) * Math.sqrt(Math.max(0, near * near - ds * ds));
        b.vx = (dx >= 0 ? 1 : -1) * 2;
        if (b.safe > 0) continue;
        b.safe = 0.9; b.v *= 0.35; b.wet = Math.min(1, b.wet + 0.16 * soak);
        news.push({ what: 'bump', boat: i });
      }
      if (!b.time && b.s >= t.finish) { b.time = this.time; news.push({ what: 'finish', boat: i }); }
    });
    // Boats push each other aside, both the same. Each machine moves only its own.
    for (let i = 0; i < 4; i++) for (let j = i + 1; j < 4; j++) {
      const a = this.boats[i], b = this.boats[j], dx = b.x - a.x, ds = b.s - a.s;
      if (!own[i] && !own[j]) continue;
      if (Math.abs(ds) > 1.7 || Math.abs(dx) > 0.95) continue;
      const side = dx >= 0 ? 1 : -1, much = (0.95 - Math.abs(dx)) / 2;
      if (Math.abs(a.vx - b.vx) > 2.2 && a.safe <= 0 && b.safe <= 0) { news.push({ what: 'knock', boat: i, other: j }); a.safe = b.safe = 0.4; }
      const q = markAt(t, a.s).half - HULL;
      if (own[i]) { a.vx -= side * dt * 12; a.x = clamp(a.x - side * much, -q, q); }
      if (own[j]) { b.vx += side * dt * 12; b.x = clamp(b.x + side * much, -q, q); }
    }
    return news;
  }
}

/** How somebody steers. */
export interface Nature {
  /** Seconds between two looks at the water, and metres looked ahead. */
  pause: number; ahead: number;
  /** Metres the aim is off. */
  sloppy: number;
  /** What draws it: the current, the sun (when wet), white water, and how much it minds things in the way. */
  current: number; sun: number; white: number; care: number;
  /** Mean seconds between two mistakes; a mistake lasts about a second and a half. */
  slip: number;
}

/** A racer that is not a person. It sees only what is on the water ahead, like the player. */
export class Pilot {
  want = 0;
  /** Seconds left of a mistake: it looks somewhere else and holds a wrong course. */
  dreaming = 0;
  private next = 0;
  readonly nature: Nature;
  private rnd: () => number;
  constructor(nature: Nature, rnd: () => number) { this.nature = nature; this.rnd = rnd; }

  think(race: Race, me: number, dt: number): number {
    const { nature: n, rnd } = this, b = race.boats[me], t = race.stream;
    this.next -= dt;
    this.dreaming -= dt;
    if (this.dreaming > 0) return this.want;
    if (rnd() < dt / n.slip && race.time > 3) {
      this.dreaming = 1.1 + rnd() * 0.8;
      // Drifts towards a stone if there is one near, else anywhere.
      const bad = t.bars.find((o) => o.s > b.s + 5 && o.s < b.s + 18);
      this.want = bad ? bad.x : (rnd() - 0.5) * 9;
      return this.want;
    }
    if (this.next > 0) return this.want;
    this.next = n.pause * (0.7 + rnd() * 0.6);
    const m = markAt(t, b.s + 5), far = markAt(t, b.s + n.ahead * 0.7), edge = Math.min(m.half, far.half) - HULL;
    let best = -1e9, to = b.x;
    for (let x = -edge; x <= edge + 0.01; x += 0.45) {
      let v = -Math.abs(x - b.x) * 0.22 + n.current * (flowAt(m, x) + flowAt(far, x)) * 0.5 + m.bend * x * 9;
      for (const o of t.bars) {
        const d = o.s - b.s;
        if (d < -o.r || d > n.ahead) continue;
        const ox = o.kind === 'duck' ? duckAt(o, race.time + d / Math.max(5, b.v)) : o.x, near = o.r + HULL + 0.25 - Math.abs(x - ox);
        if (near > 0) v -= (o.kind === 'pad' ? 3 : 7) * n.care * Math.min(1, near * 2) * (1.15 - d / n.ahead);
        // Not through something that lies between here and there.
        else if (d < 7 && (x - ox) * (b.x - ox) < 0) v -= 5 * n.care;
      }
      for (const p of t.spots) if (p.s < b.s + n.ahead && p.s + p.len > b.s + 1 && Math.abs(x - p.x) < p.hw - 0.2) v += p.sun ? n.sun * b.wet * 7 : n.white * (1.6 - b.wet * 2.4);
      for (const f of t.falls) if (f.s > b.s && f.s < b.s + n.ahead && Math.abs(x - f.x) > f.hw - 0.25) v -= 5 * n.care;
      for (const o of race.boats) if (o !== b && o.s > b.s && o.s < b.s + 4 && Math.abs(o.x - x) < 0.9 && o.v < b.v - 1) v -= 2;
      if (v > best) { best = v; to = x; }
    }
    this.want = to + (rnd() - 0.5) * n.sloppy;
    return this.want;
  }
}
