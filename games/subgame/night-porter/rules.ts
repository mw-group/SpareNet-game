// Seven Keys Till Dawn, the rules without any picture: walking, the lift, what goes wrong in the house from hour to hour,
// what the porter may do about it, the seven lost things, the unrest of the house and how the night ends.
// check-night.mjs plays it.

import { boxOf, EYE, roomAt, ROOMS, SOLID, STOREY, THICK, WALL_BOXES, WAYS, type Box } from './plan';
import { LAIR, SPOTS, type Place, type Spot } from './spots';

export type Level = 0 | 1 | 2;
export const RADIUS = 0.27;
const REACH = 2.1, WALK = 2.1, HASTE = 3.7;
/** So much unrest and the house keeps you. */
export const LIMIT = [14, 9, 7];
/** Everybody plays this night; the others are for check-night.mjs. */
export const LEVEL: Level = 1;
/** The seven things, each belongs into the room of the same number. */
export const LOST = ['glasses', 'glove', 'photo', 'train', 'watch', 'score', 'ticket'];
/** The hours of the night; in the last one the guests stand in the lobby. */
export const HOURS = [22, 23, 0, 1, 2, 3, 4, 5];
export const LAST = 7;

/** What the hour brings besides things that are merely wrong, and how many of those. */
const ASKS: string[][] = [[], [], ['knock'], ['shoes', 'phone'], ['guest', 'ball'], ['blank', 'laid', 'guest'], ['name', 'guest', 'knock']];
const WRONGS = [0, 4, 3, 3, 3, 3, 3];
/** The first hour is always the same; it shows how the house should be. */
export const FIRST: [string, string][] = [['fire', 'off'], ['bolt', 'open'], ['candle2', 'on'], ['nightlamp3', 'on'], ['seat5', 'door']];

export interface Lying { what: number; at: number }
export interface State {
  level: Level; hour: number;
  x: number; z: number; yaw: number; pitch: number;
  /** Only what is not as it should be. */
  wrong: Record<string, string>;
  /** Those of them which the porter himself has changed. */
  mine: string[];
  /** Doors that stand open because the porter opened them; they fall shut by themselves. */
  ajar: string[];
  /** Lost things: not found yet, in the hand, back home. */
  lying: Lying[]; carried: number[]; home: number[];
  /** In which order the things turn up (and the guests stand at the desk), and where. */
  order: number[]; lairs: number[]; used: string[];
  unrest: number; mistakes: number; missed: number; fixed: number; time: number;
  /** The last hour: guests who got their own key, and how many have been served. */
  signed: number[]; stood: number;
  /** Which figure stands in the corridor. */
  who: number;
  over: '' | 'dawn' | 'stay' | 'eight' | 'down';
}
export type Event =
  | { t: 'do'; spot: Spot; to: string } | { t: 'right'; spot: Spot } | { t: 'ask'; spot: Spot } | { t: 'answer'; spot: Spot; good: boolean }
  | { t: 'bell'; left: number } | { t: 'lift' } | { t: 'ride'; to: number } | { t: 'arrive'; to: number } | { t: 'found'; what: number } | { t: 'home'; what: number } | { t: 'nothome' } | { t: 'choose'; room: string }
  | { t: 'door'; id: string; open: boolean } | { t: 'hour' } | { t: 'gone' } | { t: 'leave' } | { t: 'over' };
export interface Wish { x: number; z: number; yaw: number; pitch: number; run: boolean; use: boolean }
export interface Aim { spot?: Spot; lost?: Lying }

const RAD = Math.PI / 180;
const byId = new Map(SPOTS.map((s) => [s.id, s]));
export const spotOf = (id: string): Spot => byId.get(id)!;

/** A night kept from the time when one could choose goes on as the one night there is, the house as uneasy as it was. */
export function settled(s: State): State {
  if (s.level !== LEVEL) { s.unrest = Math.floor((s.unrest * LIMIT[LEVEL]) / LIMIT[s.level]); s.level = LEVEL; }
  return s;
}

export function fresh(level: Level, random: () => number): State {
  const mix = (n: number): number[] => { const a = Array.from({ length: n }, (_, i) => i); for (let i = n - 1; i > 0; i--) { const k = Math.floor(random() * (i + 1)); [a[i], a[k]] = [a[k], a[i]]; } return a; };
  const order = mix(LOST.length);
  // The first lost thing lies in the lounge, where the fire has to be lit anyway.
  return {
    level: level, hour: 0, x: 13, z: 1.6, yaw: 0, pitch: 0, wrong: Object.fromEntries(FIRST), mine: [], ajar: [], lying: [{ what: order[0], at: 0 }], carried: [], home: [], order: order, lairs: [0, ...mix(LAIR.length).filter((i) => i !== 0)], used: [],
    unrest: 0, mistakes: 0, missed: 0, fixed: 0, time: 0, signed: [], stood: 0, who: 0, over: '',
  };
}

export class World {
  s: State;
  events: Event[] = [];
  /** Seconds left in the lift, and where it goes. */
  ride: { t: number; to: number } | null = null;
  /** How far each door and gate stands open, 0 to 1. */
  open: Record<string, number> = {};
  /** The guest who has been met and goes his way. */
  walker: { spot: Spot; x: number; z: number; ry: number; t: number } | null = null;
  private random: () => number;
  constructor(s: State, random: () => number) {
    this.s = s; this.random = random;
    for (const w of WAYS) this.open[w.id] = w.kind === 'gate' || this.isOpen(w.id) ? 1 : 0;
  }

  state(sp: Spot): string { return this.s.wrong[sp.id] ?? sp.right; }
  /** Where a thing stands now. */
  place(sp: Spot): Place { return sp.off[this.s.wrong[sp.id] ?? ''] ?? sp; }
  isOpen(door: string): boolean { return this.s.ajar.includes(door) || this.s.wrong[door] === 'open'; }
  get storey(): number { return Math.floor(this.s.x / STOREY); }
  get room(): string { return roomAt(this.s.x, this.s.z); }
  /** Everything that is not right. */
  get left(): Spot[] { return Object.keys(this.s.wrong).map(spotOf); }

  // ───────── Walking ─────────
  /** What stands in the way besides walls and furniture. */
  solids(): Box[] {
    const list: Box[] = [];
    for (const w of WAYS) if ((w.kind === 'door' || w.kind === 'gate') && this.open[w.id] < 0.6) list.push({ x0: w.x, x1: w.x + w.wide, z0: w.z - 0.05, z1: w.z + 0.05 });
    for (const sp of SPOTS) if (sp.size) { const p = this.place(sp); list.push(boxOf(p.x, p.z, p.ry, sp.size)); }
    return list;
  }
  /** Moves the porter and pushes him out of whatever is solid. */
  private slide(dx: number, dz: number): void {
    const { s } = this, more = this.solids(), n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / 0.08));
    for (let i = 0; i < n; i++) {
      s.x += dx / n; s.z += dz / n;
      for (let again = 0; again < 2; again++) for (const list of [SOLID, more]) for (const b of list) {
        const px = Math.max(b.x0, Math.min(b.x1, s.x)), pz = Math.max(b.z0, Math.min(b.z1, s.z)), ax = s.x - px, az = s.z - pz, d = Math.hypot(ax, az);
        if (d >= RADIUS) continue;
        if (d > 1e-6) { s.x = px + (ax / d) * RADIUS; s.z = pz + (az / d) * RADIUS; continue; }
        // Something was put down on top of him: out by the nearest side.
        const [far, ox, oz] = [[s.x - b.x0, -1, 0], [b.x1 - s.x, 1, 0], [s.z - b.z0, 0, -1], [b.z1 - s.z, 0, 1]].sort((p, q) => p[0] - q[0])[0];
        s.x += ox * (far + RADIUS); s.z += oz * (far + RADIUS);
      }
    }
  }
  /** No wall and no shut door lies between two places. */
  sees(x0: number, z0: number, x1: number, z1: number): boolean {
    const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 0.1);
    for (let i = 1; i < n; i++) {
      const x = x0 + ((x1 - x0) * i) / n, z = z0 + ((z1 - z0) * i) / n;
      if (WALL_BOXES.some((b) => x > b.x0 && x < b.x1 && z > b.z0 && z < b.z1)) return false;
      if (WAYS.some((w) => (w.kind === 'door' || w.kind === 'gate') && this.open[w.id] < 0.5 && x > w.x && x < w.x + w.wide && Math.abs(z - w.z) < THICK / 2)) return false;
    }
    return true;
  }

  // ───────── Hands ─────────
  /** Whether anything can be done here now. */
  can(sp: Spot): boolean {
    if (sp.sort === 'ask' || sp.sort === 'mend') return sp.id in this.s.wrong;
    if (sp.kind === 'table') return this.s.carried.length > 0;
    // Whoever has drawn the bolt can go; not before the night has begun.
    if (sp.kind === 'exit') return this.s.hour > 0 && this.s.wrong.bolt === 'open';
    if (sp.kind === 'door') return !this.s.wrong['knock' + sp.room];
    return true;
  }
  /** What the porter looks at and could touch. */
  aim(): Aim | null {
    const { s } = this, a = s.yaw * RAD, p = s.pitch * RAD, fx = Math.sin(a), fz = Math.cos(a);
    let best = 0.86, got: Aim | null = null;
    const look = (q: Place, more: number, what: Aim): void => {
      const dx = q.x - s.x, dy = q.y - EYE, dz = q.z - s.z, flat = Math.hypot(dx, dz), d = Math.hypot(flat, dy);
      if (flat > REACH + more) return;
      // Up and down counts less than left and right, because thumbs seldom look down.
      const ahead = flat < 0.45 ? 0.93 : (dx * fx + dz * fz) / flat, score = ahead - Math.abs(Math.atan2(dy, flat) - p) * 0.07 - d * 0.01;
      if (score <= best) return;
      const k = 1 - Math.min(0.3, flat * 0.6) / Math.max(flat, 0.01);
      if (this.sees(s.x, s.z, s.x + dx * k, s.z + dz * k)) { best = score; got = what; }
    };
    for (const sp of SPOTS) { const q = this.place(sp); if (Math.abs(q.x - s.x) < 4 && Math.abs(q.z - s.z) < 4 && this.can(sp)) look(q, sp.kind === 'guest' ? 1.4 : 0.1, { spot: sp }); }
    for (const l of s.lying) look(LAIR[l.at], 0.3, { lost: l });
    return got;
  }
  use(): void {
    const at = this.aim(), { s } = this;
    if (!at || this.ride) return;
    if (at.lost) { s.lying = s.lying.filter((l) => l !== at.lost); s.carried.push(at.lost.what); this.events.push({ t: 'found', what: at.lost.what }); return; }
    const sp = at.spot!;
    if (sp.sort === 'ask') this.events.push({ t: 'ask', spot: sp });
    else if (sp.kind === 'bell') this.events.push({ t: 'bell', left: this.left.length });
    else if (sp.kind === 'exit') this.events.push({ t: 'leave' });
    else if (sp.kind === 'lift') this.events.push({ t: 'lift' });
    else if (sp.kind === 'table') { if (s.carried.length > 1) this.events.push({ t: 'choose', room: sp.room }); else this.lay(s.carried[0], sp.room); }
    else if (sp.kind === 'door') {
      const was = this.isOpen(sp.id);
      this.events.push({ t: 'door', id: sp.id, open: !was });
      if (!was) s.ajar.push(sp.id);
      else { s.ajar = s.ajar.filter((d) => d !== sp.id); if (sp.id in s.wrong) this.mend(sp); }
    } else if (sp.id in s.wrong) { this.events.push({ t: 'do', spot: sp, to: sp.right }); this.mend(sp); }
    else { s.wrong[sp.id] = sp.wrong[0]; s.mine.push(sp.id); this.events.push({ t: 'do', spot: sp, to: sp.wrong[0] }); }
  }
  private mend(sp: Spot): void {
    const { s } = this;
    delete s.wrong[sp.id];
    // Putting back what one has changed oneself is no merit.
    if (s.mine.includes(sp.id)) { s.mine = s.mine.filter((m) => m !== sp.id); return; }
    s.fixed++; this.events.push({ t: 'right', spot: sp });
  }
  /** Lay a lost thing on the bedside table of a room. */
  lay(what: number, room: string): boolean {
    const { s } = this;
    if (String(what + 1) !== room) { this.events.push({ t: 'nothome' }); return false; }
    s.carried = s.carried.filter((w) => w !== what); s.home.push(what);
    this.calm();
    this.events.push({ t: 'home', what: what });
    return true;
  }
  private calm(): void { this.s.unrest = Math.max(0, this.s.unrest - 1); }
  private stir(n: number): void { const { s } = this; s.unrest += n; if (s.unrest >= LIMIT[s.level]) this.end('eight'); }
  end(how: State['over']): void { if (!this.s.over) { this.s.over = how; this.events.push({ t: 'over' }); } }
  /** An answer as the house rules want it, or another. */
  answer(sp: Spot, good: boolean): void {
    const { s } = this;
    if (!(sp.id in s.wrong)) return;
    delete s.wrong[sp.id];
    if (good) s.fixed++; else s.mistakes++;
    this.events.push({ t: 'answer', spot: sp, good: good });
    if (sp.kind === 'guest') this.walker = { spot: sp, x: sp.x, z: sp.z, ry: sp.ry, t: 0 };
    if (!good) this.stir(s.level === 2 ? 2 : 1);
  }
  /** Whether the hour may pass: in the first one, everything has to be done. */
  get may(): boolean { return this.s.hour > 0 || !this.left.length; }
  /** The bell has been rung and the hour passes. */
  pass(): void {
    const { s } = this, left = this.left.length;
    if (!this.may) return;
    if (left) { s.missed += left; this.stir(left); if (s.over) return; } else this.calm();
    s.hour++;
    if (s.hour < LAST) this.bring();
    else { s.wrong = {}; s.mine = []; s.ajar = []; s.stood = 0; s.signed = []; }
    this.events.push({ t: 'hour' });
  }
  /** What the new hour brings. */
  private bring(): void {
    const { s } = this, pick = (list: Spot[]): Spot | undefined => list[Math.floor(this.random() * list.length)];
    const free = (sp: Spot): boolean => !(sp.id in s.wrong) && !s.used.includes(sp.id);
    const mark = (sp: Spot | undefined, how?: string): void => { if (sp) { s.wrong[sp.id] = how ?? sp.wrong[Math.floor(this.random() * sp.wrong.length)]; s.used.push(sp.id); } };
    for (const kind of ASKS[s.hour]) {
      const all = SPOTS.filter((q) => q.kind === kind && free(q)), near = (q: Spot): boolean => this.left.some((o) => o.sort === 'ask' && o.room === q.room && Math.abs(o.x - q.x) < 3);
      mark(pick(all.filter((q) => !near(q))) ?? pick(all));
      if (kind === 'guest') s.who++;
    }
    // Something on every storey, and rather not twice the same or twice in one room.
    const n = WRONGS[s.hour] + s.level, first = Math.floor(this.random() * 3);
    for (let i = 0; i < n; i++) {
      const kinds = new Set(this.left.map((q) => q.kind)), rooms = new Set(this.left.map((q) => q.room));
      const all = SPOTS.filter((q) => (q.sort === 'switch' || q.sort === 'mend') && free(q) && ROOMS[q.room].storey === (first + i) % 3 && !s.wrong['knock' + q.room] && !s.wrong['shoes' + q.room]);
      const other = all.filter((q) => !rooms.has(q.room));
      mark(pick(other.filter((q) => !kinds.has(q.kind))) ?? pick(other) ?? pick(all));
    }
    s.lying.push({ what: s.order[s.hour], at: s.lairs[s.hour] });
  }

  // ───────── The last hour ─────────
  /** The guest who stands at the desk now gets the key of a room; it is his or it is not. */
  sign(room: number): boolean {
    const { s } = this, good = room === s.order[s.stood];
    if (good) s.signed.push(room);
    s.stood++;
    if (s.stood >= LOST.length) this.end(s.signed.length === LOST.length && s.home.length === LOST.length ? 'dawn' : 'stay');
    return good;
  }

  // ───────── One step ─────────
  go(to: number): void { if (this.ride || to === this.storey) return; this.ride = { t: 4.2, to: to }; this.events.push({ t: 'ride', to: to }); }
  step(dt: number, w: Wish): void {
    const { s } = this;
    if (s.over) return;
    s.time += dt;
    s.yaw = (((s.yaw + w.yaw) % 360) + 360) % 360; s.pitch = Math.max(-75, Math.min(70, s.pitch + w.pitch));
    const len = Math.hypot(w.x, w.z);
    if (len > 0.05) { const a = s.yaw * RAD, v = ((w.run ? HASTE : WALK) * dt) / Math.max(1, len); this.slide((w.x * Math.cos(a) + w.z * Math.sin(a)) * v, (w.z * Math.cos(a) - w.x * Math.sin(a)) * v); }
    this.lift(dt); this.doors(dt); this.pass_by(dt);
    // A guest who stands in the corridor is met at the latest when one comes near.
    const met = this.left.find((sp) => sp.kind === 'guest' && Math.hypot(sp.x - s.x, sp.z - s.z) < 2.5 && this.room === sp.room);
    if (met) this.events.push({ t: 'ask', spot: met });
    else if (w.use) this.use();
  }
  private lift(dt: number): void {
    if (!this.ride) return;
    const before = this.ride.t;
    this.ride.t -= dt;
    if (before > 1.4 && this.ride.t <= 1.4) this.s.x += (this.ride.to - this.storey) * STOREY;
    if (this.ride.t <= 0) { this.events.push({ t: 'arrive', to: this.ride.to }); this.ride = null; }
  }
  private doors(dt: number): void {
    const { s } = this;
    for (const o of WAYS) {
      if (o.kind !== 'door' && o.kind !== 'gate') continue;
      const want = o.kind === 'gate' ? (this.ride ? 0 : 1) : this.isOpen(o.id) ? 1 : 0, now = this.open[o.id];
      if (now !== want) this.open[o.id] = Math.abs(want - now) < dt * 1.7 ? want : now + Math.sign(want - now) * dt * 1.7;
      // Doors fall shut behind the porter; those that stand open by themselves do not.
      if (o.kind === 'door' && now === 1 && s.ajar.includes(o.id) && this.room !== o.a && Math.hypot(o.x + 0.5 - s.x, o.z - s.z) > 1.9) { s.ajar = s.ajar.filter((d) => d !== o.id); this.events.push({ t: 'door', id: o.id, open: false }); }
    }
  }
  /** The guest turns and goes along the corridor past the porter, until nobody looks any more. */
  private pass_by(dt: number): void {
    const g = this.walker, { s } = this;
    if (!g) return;
    const way = g.spot.ry > 0 ? 1 : -1;
    g.t += dt;
    g.ry = g.spot.ry + 180 * way * Math.min(1, g.t / 1.6);
    if (g.t > 1.6) { g.x -= way * 0.8 * dt; g.z += (8.5 - g.z) * Math.min(1, dt); }
    const seen = this.room === g.spot.room && Math.hypot(g.x - s.x, g.z - s.z) < 9 && Math.cos(Math.atan2(g.x - s.x, g.z - s.z) - s.yaw * RAD) > 0.5;
    if ((g.t > 5 && !seen) || g.t > 24) { this.events.push({ t: 'gone' }); this.walker = null; }
  }
  copy(): State { return JSON.parse(JSON.stringify(this.s)) as State; }
}
