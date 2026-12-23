// The Last Night of Tallow Hollow, two players over the net, without any drawing; check-together.mjs plays it over a
// bad line that is made up.
//
// Every machine moves and arms its own player and decides whether he is hit, from what it shows. The lead (the host of
// the room) moves the dead and shares about nineteen times a second how they stand. The other one, the follower, shows
// them a moment later, gliding from one report to the next, so that they never jump. His shots count at once on his own
// screen; they go to the lead with every report until the lead says that he has them, and until then they are taken
// off the health that the lead reports. Doors, candles, keys and everything else that is the same for both are deeds:
// sent as moves, done by both in the same order, never guessed.

import type { Room } from '../../../engine/api/net';
import { alive, CELL, cellOf, FOES, fresh, GUNS, mid, ORDER, RADIUS, TOUGH, World, type Act, type Area, type Ball, type Deed, type Foe, type Level, type Pact, type Player, type State } from './rules';

/** What is used of a room. */
export type Line = Pick<Room, 'now' | 'me' | 'peers' | 'send' | 'on' | 'share' | 'onShare' | 'onHost' | 'onGone' | 'onLine'>;
/** Beside the deeds of the rules: help someone up, start again from the last candle, leave the area. */
type Any = (Deed | { k: 'up'; s: number } | { k: 'again' } | { k: 'exit' }) & { e: number };
/** What is kept on the device, so that the page can be opened again in the middle of it. */
export interface Kept { at: number; seen: number; epoch: number; got: number; falls: number; state: State; mark: State }
/** The friend as he is shown. */
export interface Mate { here: boolean; name: string; x: number; z: number; yaw: number; pitch: number; hp: number; gun: number; armed: boolean; shots: number; lamp: boolean; helps: boolean; leaving: boolean; walked: number }

const EVERY = 1 / 19;
/** Seconds of help until somebody stands again, how near one has to be, and the health he gets. */
export const HELP = 2, NEAR = 2, RAISED = 40;
const STATES: Foe['state'][] = ['puddle', 'rise', 'idle', 'chase', 'wind', 'rest', 'stun', 'dead', 'throw', 'charge'];
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
const swing = (a: number, b: number, k: number): number => a + (((b - a + 540) % 360 + 360) % 360 - 180) * k;

/**
 * What two together have to face, by area. Weighed with check-together.mjs: two players of ordinary skill go down two or
 * three times in a level of normal darkness and help each other up. `more` is how many of the dead come to each of the
 * plan, `drips` how many of those are quick ones, `tough` their health, `sting` their blows, `haste` their steps.
 */
const NIGHT: Record<string, { more: number; drips: number; tough: number; sting: number; haste: number }> = {
  town: { more: 1.4, drips: 0.4, tough: 1.5, sting: 2.2, haste: 1.5 },
  works: { more: 1.15, drips: 0.5, tough: 1.3, sting: 2.3, haste: 1.5 },
  tower: { more: 1, drips: 0.3, tough: 1.2, sting: 1.5, haste: 1.3 },
};
/** The darkest night strikes harder already in the game for one. */
const DARK = 0.65;
/** Of the honey each finds a glass of his own, so there is less in it. */
const HONEY = 0.5;

/** The plan of an area with more of the dead in it. Always the same, so that both machines have the same list. */
export function crowd(area: Area): Area {
  const used = new Set([...area.foes, ...area.items, ...area.doors, area.start].map((o) => cellOf(o.x * CELL) + ',' + cellOf(o.z * CELL)));
  const free = (x: number, z: number): boolean => { const c = area.cells[z * area.w + x]; return !!c && x >= 0 && x < area.w && !!c.floor && !c.high && !used.has(x + ',' + z); };
  const { more, drips } = NIGHT[area.id], round: [number, number][] = [], extra: Area['foes'] = [];
  for (let x = -2; x <= 2; x++) for (let z = -2; z <= 2; z++) if (x || z) round.push([x, z]);
  round.sort((a, b) => Math.hypot(...a) - Math.hypot(...b));
  area.foes.forEach((f, i) => {
    if (f.kind === 'chandler') return;
    for (let n = Math.floor((i + 1) * more) - Math.floor(i * more); n > 0; n--) {
      const at = round.map(([x, z]) => [f.x + x, f.z + z]).find(([x, z]) => free(x, z));
      if (!at) return;
      used.add(at.join(','));
      const k = extra.length + 1, quick = f.kind === 'walker' && Math.floor(k * drips) > Math.floor((k - 1) * drips);
      extra.push({ ...f, x: at[0], z: at[1], kind: quick ? 'drip' : f.kind });
    }
  });
  return { ...area, foes: [...area.foes, ...extra] };
}

/** What somebody carries who joins in a later area without having played the ones before. */
export function kit(area: Area): Player | undefined {
  if (area.id === 'town') return undefined;
  const late = area.id === 'tower';
  return { x: 0, z: 0, yaw: 0, pitch: 0, hp: 100, guns: late ? ['pistol', 'coach', 'arc'] : ['pistol', 'coach'], gun: 'pistol', clip: { pistol: GUNS.pistol.clip, coach: GUNS.coach.clip, arc: 0 }, ammo: { pistol: 40, coach: 14, arc: late ? 110 : 0 }, keys: [], wait: 0, reload: 0 };
}

/** The place at the beginning for the player on this seat. */
export function begin(area: Area, level: Level, seat: number, from?: Player): State {
  const s = fresh(area, level, from ?? kit(area)), free = (x: number): boolean => { const c = area.cells[area.start.z * area.w + x]; return !!c.floor && !c.high; };
  if (seat) s.player.x = mid(area.start.x + (free(area.start.x + 1) ? 1 : -1));
  s.foes.forEach((f) => { if (f.kind === 'chandler') { f.hp *= BIG; f.wax *= 1.3; } else f.hp *= NIGHT[area.id].tough; });
  return s;
}
const BIG = 1.7;
/** Metres a second that nobody goes beyond; the Chandler charges at 9.5. */
const RUN = 12;

/** Reports of somebody else, shown a little late and evenly. */
export class Track<T> {
  buf: { at: number; v: T }[] = [];
  clock = 0;
  private late: number[] = [];
  push(at: number, v: T, now: number): boolean {
    if (this.buf.length && at <= this.buf[this.buf.length - 1].at) return false;
    this.buf.push({ at: at, v: v });
    this.late.push(now - at);
    if (this.late.length > 40) this.late.shift();
    return true;
  }
  /** Milliseconds between the report and its showing: longer than nine in ten of them take, and one may be lost. */
  get delay(): number { const l = [...this.late].sort((a, b) => a - b); return (l[Math.floor(l.length * 0.9)] ?? 100) + EVERY * 1000 * 1.25; }
  get newest(): { at: number; v: T } | undefined { return this.buf[this.buf.length - 1]; }
  /** Goes on by dt seconds; `reach` is called for every report whose time has come. */
  step(now: number, dt: number, reach: (v: T) => void): { a: T; b: T; k: number } | null {
    const { buf } = this;
    if (!buf.length) return null;
    const goal = now - this.delay, first = !this.clock;
    if (first || Math.abs(goal - this.clock) > 1500) this.clock = Math.max(goal, buf[0].at);
    else this.clock += dt * 1000 * clamp(1 + (goal - this.clock) / 400, 0.8, 1.25);
    this.clock = Math.min(this.clock, buf[buf.length - 1].at);
    if (first) reach(buf[0].v);
    while (buf.length > 1 && buf[1].at <= this.clock) { buf.shift(); reach(buf[0].v); }
    const a = buf[0], b = buf[1] ?? a;
    return { a: a.v, b: b.v, k: b === a ? 0 : clamp((this.clock - a.at) / (b.at - a.at), 0, 1) };
  }
  clear(): void { this.buf = []; this.clock = 0; }
}

/** One of the dead in a report: number, place in centimetres, direction, state, its time, health, wax, phase, whom it goes for (a seat). */
type Row = [id: number, x: number, z: number, yaw: number, state: number, t: number, hp: number, wax: number, phase: number, goes: number];
interface Night { e: number; f: Row[]; d: number[]; b: number[]; o: number[][] }
/** What a machine shares: its player, the last act of the other one it has done, its own acts not yet known to be done, and the lead also the dead. */
interface Report { /** The round it belongs to: a late one from the area before must not lay the dead of the next one to rest. */ r: number; p: number[]; n: number; a: Act[]; w?: Night }

export class Together implements Pact {
  lead: boolean;
  /** null once the line is lost for good or the friend never was there: then everything is decided here. */
  line: Line | null;
  readonly world: World;
  readonly seat: number;
  readonly mate: Mate = { here: false, name: '', x: 0, z: 0, yaw: 0, pitch: 0, hp: 100, gun: 0, armed: false, shots: 0, lamp: false, helps: false, leaving: false, walked: 0 };
  /** How far the help is, 0 to 1, and whether the friend lies near enough. */
  help = 0;
  near = false;
  over: '' | 'exit' = '';
  falls = 0;
  /** Seconds without a word from the friend although his line is up. */
  silent = 0;
  /** Told when both start again from the last candle, and when a candle keeps the place. */
  again: () => void = () => undefined;

  private start: number;
  private seen = 0;
  private epoch = 0;
  /** The newest act of the friend that was done here. */
  private got = 0;
  private count = 0;
  private mine: Act[] = [];
  private sent = 0;
  private mark: State;
  private due = 0;
  private body: Player;
  private poses = new Track<number[]>();
  private nights = new Track<Report>();
  private known = false;
  private lying = 0;
  private asked = 0;

  constructor(world: World, line: Line | null, start: number, kept: Kept | null) {
    this.world = world; this.line = line; this.start = start;
    this.seat = line?.me.seat ?? 0;
    this.lead = line?.me.host ?? true;
    world.pact = this; world.big = BIG; world.honey = HONEY;
    world.s.told ??= [];
    this.body = JSON.parse(JSON.stringify(world.s.player)) as Player;
    this.mark = kept?.mark ?? world.copy();
    if (kept) { this.seen = kept.seen; this.epoch = kept.epoch; this.got = kept.got; this.falls = kept.falls; }
    if (!line) return;
    let read = 0;
    // After the page was opened again all deeds come once more; those that are in what was kept are skipped.
    line.on('d', (d, from) => { if (++read <= this.seen) return; this.seen = read; this.done(d as Any, from.seat); });
    line.onShare((r, from, at) => { if (from.seat !== this.seat) this.hear(r as Report, at); });
    line.onHost(() => { if (line.me.host) this.take(); else this.lead = false; });
    line.onLine((l) => { if (l === 'lost') { this.line = null; this.take(); } });
  }
  keep(): Kept { return { at: this.start, seen: this.seen, epoch: this.epoch, got: this.got, falls: this.falls, state: this.world.copy(), mark: this.mark }; }
  /** The dead laid to rest by both. */
  get rested(): number { return this.world.s.foes.filter((f) => f.state === 'dead').length; }

  // ── deeds ──
  ask(d: Deed | { k: 'up'; s: number } | { k: 'again' } | { k: 'exit' }): void {
    const all = { ...d, e: this.epoch } as Any;
    if (this.line) this.line.send('d', all); else this.done(all, this.seat);
  }
  private done(d: Any, from: number): void {
    // Asked for before both went back to the candle: it did not happen.
    if (d.e !== this.epoch || this.over) return;
    const { world } = this, p = world.s.player;
    if (d.k === 'again') {
      this.epoch++; this.falls++;
      this.mine = []; this.nights.clear(); this.lying = 0; this.help = 0;
      world.back(this.mark);
      this.again();
    } else if (d.k === 'up') { if (d.s === this.seat && p.hp <= 0) { p.hp = RAISED; world.events.push({ t: 'up' }); } }
    else if (d.k === 'exit') this.over = 'exit';
    else {
      const candle = d.k === 'item' && world.area.items[d.i].what === 'candle' && !world.s.told?.includes(d.i);
      world.done(d);
      if (!candle) return;
      this.mark = world.copy();
      // Both go on from here, also the one who was elsewhere.
      if (from !== this.seat && this.known) Object.assign(this.mark.player, { x: this.body.x, z: this.body.z, yaw: this.body.yaw, pitch: 0 });
      Object.assign(this.mark.player, { wait: 0, reload: 0 });
    }
  }

  // ── acts ──
  act(a: Act): void {
    const last = this.mine[this.mine.length - 1];
    // The arc lamp works at every step: one act for each report is enough.
    if (last && last[0] > this.sent && last[1] === a[0] && last[2] === a[1] && ((a[0] === 1 && !a[3] && !a[4] && !last[4]) || a[0] === 2 || a[0] === 3)) { last[3] += a[2]; return; }
    this.count = Math.max(this.count + 1, Math.floor(((this.line?.now() ?? 0) - this.start) / 10));
    this.mine.push([this.count, ...a]);
  }
  private act2([n, kind, ...v]: Act): void {
    if (n <= this.got) return;
    this.got = n;
    const { world } = this, f = world.s.foes[v[0]];
    if (kind === 0) world.noise(v[0], v[1], v[2]);
    else if (kind === 1) world.harm(f, v[1], null, v[3], { x: v[4], z: v[5] }, v[2] > 0);
    else if (kind === 2) world.wear(v[0], v[1]);
    else if (kind === 3 && alive(f)) world.melt(f, v[1]);
  }

  // ── reports ──
  private report(): Report {
    const { s } = this.world, p = s.player, r = (v: number): number => Math.round(v), arc = this.lamp;
    const flags = (arc ? 1 : 0) + (this.help > 0 ? 2 : 0) + (this.world.leaving ? 4 : 0) + (p.guns.length ? 8 : 0);
    this.sent = this.count;
    const all: Report = { r: this.start, p: [r(p.x * 100), r(p.z * 100), r(p.yaw * 10), r(p.pitch * 10), Math.ceil(p.hp), ORDER.indexOf(p.gun), s.shots, flags], n: this.got, a: this.mine.map((a) => a.map((v, i) => (i > 1 ? r(v * 100) / 100 : v))) };
    if (!this.lead) return all;
    // Who still stands where the plan puts him needs no word.
    const rows = s.foes.filter((f) => { const q = this.world.area.foes[f.id]; return f.state !== 'puddle' && f.state !== 'dead' && (f.state !== 'idle' || Math.hypot(f.x - mid(q.x), f.z - mid(q.z)) > 0.02); });
    all.w = {
      e: this.epoch, d: s.foes.filter((f) => f.state === 'dead').map((f) => f.id), b: Object.keys(s.worn!).map(Number).filter((i) => this.world.broken(i)),
      f: rows.map((f): Row => [f.id, r(f.x * 100), r(f.z * 100), r(f.yaw), STATES.indexOf(f.state), r(f.t * 100), r(f.hp * 10), r(f.wax * 10), f.phase, f.goes ? 1 - this.seat : this.seat]),
      o: s.balls.map((b) => [b.id ?? 0, ...[b.x, b.y, b.z, b.vx, b.vy, b.vz, b.to[0], b.to[1], b.t].map((v) => r(v * 100))]),
    };
    return all;
  }
  /** The arc lamp burns; the scene says so. */
  lamp = false;

  private hear(r: Report, at: number): void {
    if (r.r !== this.start) return;
    const now = this.line!.now();
    this.silent = 0;
    if (!this.poses.push(at, r.p, now)) return;
    this.known = true;
    const [x, z, yaw, pitch, hp, gun] = r.p;
    Object.assign(this.body, { x: x / 100, z: z / 100, yaw: yaw / 10, pitch: pitch / 10, hp: hp, gun: ORDER[gun] });
    if (this.lead) for (const a of r.a) this.act2(a);
    else if (r.w) this.nights.push(at, r, now);
  }

  /** A report of the lead comes to its time. */
  private reach(r: Report): void {
    const { world } = this, { s } = world, w = r.w!;
    if (w.e !== this.epoch) return;
    this.mine = this.mine.filter((a) => a[0] > r.n);
    /** What was done here and the lead did not know yet. */
    const off = (id: number, kind: number): number => this.mine.reduce((v, a) => v + (a[1] === kind && a[2] === id ? a[3] : 0), 0);
    for (const [id, , , , st, t, hp10, wax10, phase, goes] of w.f) {
      const f = s.foes[id], k = FOES[f.kind], old = f.state, now = STATES[st], hp = hp10 / 10 - off(id, 1), wax = wax10 / 10 - off(id, 3);
      if (hp <= 0 && old === 'dead') continue;
      const at = { x: s.player.x - f.x, z: s.player.z - f.z }, d = Math.hypot(at.x, at.z), me = f.goes === 0;
      if (old !== now) {
        if (now === 'rise') world.events.push({ t: 'rise', foe: id });
        else if (old === 'idle') world.events.push({ t: 'wake', foe: id });
        if (old === 'wind' && now === 'rest' && f.kind !== 'wick') {
          world.events.push({ t: 'swing', foe: id });
          if (me && d < k.reach + RADIUS + (f.kind === 'chandler' ? 0.4 : 0.25) && world.sees(f.x, f.z, s.player.x, s.player.z)) world.wound(k.hurt, f.x, f.z);
        } else if (old === 'throw' && now === 'rest') world.events.push({ t: 'throw', x: f.x, z: f.z });
        else if (old === 'charge' && now === 'rest' && me && d < 2.4) world.wound(k.hurt * 1.2, f.x, f.z);
        else if (old === 'charge' && now === 'stun') world.events.push({ t: 'burst', x: f.x, z: f.z });
      }
      if (phase > f.phase) world.events.push({ t: 'phase', phase: phase });
      if (f.wax > 0 && wax <= 0) world.events.push({ t: 'crack', foe: id });
      if (hp < f.hp - 1) world.events.push({ t: 'sore', foe: id });
      Object.assign(f, { state: now, t: t / 100, hp: hp, wax: Math.max(0, wax), phase: phase, goes: goes === this.seat ? 0 : 1 });
    }
    for (const id of w.d) if (s.foes[id].state !== 'dead') { s.foes[id].hp = 0; world.die(s.foes[id]); }
    for (const i of w.b) if (!world.broken(i)) {
      const q = world.area.props[i];
      world.break(i);
      s.worn![i] = TOUGH[q.what];
      if (q.what === 'barrel') world.burst(mid(q.x), mid(q.z), true);
    }
    for (const [id, ...v] of w.o) {
      if (id <= this.ball) continue;
      this.ball = id;
      const [x, y, z, vx, vy, vz, tx, tz, t] = v.map((q) => q / 100);
      s.balls.push({ id: id, x: x, y: y, z: z, vx: vx, vy: vy, vz: vz, to: [tx, tz], t: t } satisfies Ball);
    }
  }
  private ball = 0;

  /** The dead between two reports. */
  private glide(a: Report, b: Report, k: number, most = Infinity): void {
    if (a.w!.e !== this.epoch) return;
    const next = new Map(b.w!.f.map((q) => [q[0], q]));
    for (const q of a.w!.f) {
      const f = this.world.s.foes[q[0]], n = next.get(q[0]) ?? q;
      if (f.state === 'dead') continue;
      // A longer way, after a gap in the line, is run through and not jumped over.
      const dx = (q[1] + (n[1] - q[1]) * k) / 100 - f.x, dz = (q[2] + (n[2] - q[2]) * k) / 100 - f.z, d = Math.hypot(dx, dz), part = d > most ? most / d : 1;
      f.walked += d * part;
      f.x += dx * part; f.z += dz * part; f.yaw = swing(q[3], n[3], k);
    }
  }

  /** This machine moves the dead from now on, from where they are shown. */
  private take(): void {
    if (this.lead) return;
    for (const { v } of this.nights.buf.slice(1)) { this.reach(v); this.glide(v, v, 0); }
    this.nights.clear(); this.mine = [];
    this.lead = true;
  }

  /** Once for every picture, before the steps of the rules. `holds`: the use button is held down. */
  update(dt: number, holds: boolean): void {
    const { world, line, mate, body } = this, p = world.s.player, now = line?.now() ?? 0;
    const peer = line?.peers.find((q) => q.seat !== this.seat);
    mate.here = !!peer?.here && this.known;
    this.silent = mate.here ? this.silent + dt : 0;
    if (peer) mate.name = peer.name;
    world.mate = mate.here ? body : null;
    // Who is left alone cannot be helped up, so for him the dead are as they are in the game for one.
    const { sting, haste } = NIGHT[world.area.id], pair = !!peer?.here;
    world.sting = pair ? sting * (world.s.level === 2 ? DARK : 1) : 1; world.haste = pair ? haste : 1;
    const at = this.poses.step(now, dt, () => undefined);
    if (at) {
      const { a, b, k } = at, x = (a[0] + (b[0] - a[0]) * k) / 100, z = (a[1] + (b[1] - a[1]) * k) / 100, far = Math.hypot(x - mate.x, z - mate.z);
      if (far < 3) mate.walked += far;
      Object.assign(mate, { x: x, z: z, yaw: swing(a[2] / 10, b[2] / 10, k), pitch: (a[3] + (b[3] - a[3]) * k) / 10, hp: a[4], gun: a[5], shots: a[6], lamp: !!(a[7] & 1), helps: !!(a[7] & 2), leaving: !!(a[7] & 4), armed: !!(a[7] & 8) });
    }
    if (!this.lead) { const n = this.nights.step(now, dt, (r) => this.reach(r)); if (n) this.glide(n.a, n.b, n.k, dt * RUN); }

    // Helping the friend up: stay near and hold on.
    this.near = mate.here && body.hp <= 0 && p.hp > 0 && Math.hypot(body.x - p.x, body.z - p.z) < NEAR;
    this.help = this.near && holds ? this.help + dt / HELP : 0;
    if (this.help >= 1) { this.help = 0; this.ask({ k: 'up', s: 1 - this.seat }); }

    this.asked = Math.max(0, this.asked - dt);
    if (this.lead && !this.over && world.s.over !== 'won') {
      // A friend who is there but not heard yet (this page was just opened again) counts as there.
      const alone = !peer?.here, down = p.hp <= 0 && (alone || (this.known && body.hp <= 0));
      this.lying = down ? this.lying + dt : 0;
      if (this.lying > 1.6 && !this.asked) { this.asked = 1.5; this.ask({ k: 'again' }); }
      // Nobody is left behind.
      const flags = this.poses.newest?.v[7] ?? 0;
      if (world.leaving && (alone || (this.known && flags & 4 && body.hp > 0)) && !this.asked) { this.asked = 1.5; this.ask({ k: 'exit' }); }
    }

    this.due -= dt;
    if (line && this.due <= 0) { this.due = Math.max(-EVERY, this.due) + EVERY; line.share(this.report()); }
  }
}
export const gunOf = (m: Mate): (typeof ORDER)[number] => ORDER[m.gun] ?? 'pistol';
