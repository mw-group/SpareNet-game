// The law of the sea, without pictures: what is lit moves. Angles in degrees round the tower, counter-clockwise, 0 to the
// right; `f` is how far out something is, 1 at the rim and 0 at the pier.
import { BOATS, type BoatKind, type Night, type RockKind, type SeaKind } from './nights';

export const BEAM = 24, REACH = 2, WAKE = 2.2, LOOK = 0.5, SWIM = 0.55, PUSH = 5, SCARED = 6, ASLEEP = 6, SHY = 1.5, HIDE = 8, PATIENCE = 40;
export interface Boat { id: number; kind: BoatKind; at: number; a: number; got: number; need: number; worth: number; scared: number; dark: number; lit: boolean; blocked: boolean; state: 'later' | 'coming' | 'home' | 'gone'; end: number }
export interface Rock { id: number; kind: RockKind; a: number; f: number; count: number; lit: boolean; mood: 'sleep' | 'look' | 'swim' | 'hide' | 'horn'; t: number; target: Boat | null; from: { a: number; f: number } }
export interface Lamp { speed: number; need: number; horns: number }
export type News = { what: 'come' | 'home' | 'gone'; boat: Boat; chain?: number } | { what: 'wake' | 'bump' | 'moved' | 'hide' | 'hush'; rock: Rock; boat?: Boat | null };
export interface Mirror { a: number; f: number; lit: boolean }

export const turn = (from: number, to: number): number => ((((to - from + 180) % 360) + 360) % 360) - 180;
export const off = (a: number, b: number): number => Math.abs(turn(a, b));
/** The same numbers for the same seed, so that a night comes again as it was. */
export function dice(seed: number): () => number { let s = (seed * 2654435761 + 12345) >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export class Sea {
  time = 0;
  beam = 90;
  aim = 90;
  width = BEAM;
  boats: Boat[] = [];
  rocks: Rock[] = [];
  mirrors: Mirror[] = [];
  moon: number | null = null;
  tide = 0;
  double = false;
  home = 0;
  lost = 0;
  score = 0;
  woken = 0;
  horns: number;
  news: News[] = [];
  readonly endless: SeaKind | null;
  readonly seconds: number;
  private lamp: Lamp;
  private chain = 0;
  private lastHome = -99;
  private rnd: () => number;
  private ids = 0;
  private nextBoat = 1;
  private nextRock = 0;
  private nextHorn = 60;
  constructor(lamp: Lamp, what: { night: Night; seed: number } | { sea: SeaKind; seed: number }) {
    this.lamp = lamp; this.horns = lamp.horns; this.rnd = dice(what.seed + 11);
    if ('night' in what) { this.endless = null; this.seconds = what.night.seconds; this.plan(what.night); }
    else {
      this.endless = what.sea; this.seconds = Infinity; this.width = what.sea === 'narrow' ? 16 : what.sea === 'double' ? 13 : BEAM; this.double = what.sea === 'double';
      if (what.sea === 'moon') this.moon = 200;
    }
    this.step(0);
  }
  // ───────── Setting out the night ─────────
  private boat(kind: BoatKind, at: number, a: number): Boat { const b: Boat = { id: this.ids++, kind, at, a: (a + 360) % 360, got: 0, need: BOATS[kind].need * this.lamp.need, worth: BOATS[kind].worth, scared: 0, dark: 0, lit: false, blocked: false, state: 'later', end: 0 }; this.boats.push(b); return b; }
  private rock(kind: RockKind, a: number, f: number): Rock { const r: Rock = { id: this.ids++, kind, a, f, count: 0, lit: false, mood: 'sleep', t: 0, target: null, from: { a, f } }; this.rocks.push(r); return r; }
  /** Room for a new boat: away from the others of its time, or so near that one beam holds both. */
  private place(at: number, gap = 15): number {
    let best = 0, far = -1;
    const near = this.boats.filter((b) => b.state !== 'home' && b.state !== 'gone' && Math.abs(b.at - at) < 24);
    for (let i = 0; i < 40; i++) { const a = this.rnd() * 360, d = Math.min(180, ...near.map((b) => off(b.a, a)), ...this.mirrors.map((m) => off(m.a, a))); if (d >= gap) return a; if (d > far) { far = d; best = a; } }
    return best;
  }
  private plan(n: Night): void {
    this.tide = n.tide ?? 0; if (n.moon) this.moon = 200;
    for (let i = 0; i < (n.mirrors ?? 0); i++) this.mirrors.push({ a: i ? 160 : 20, f: 0.86, lit: false });
    const list: BoatKind[] = []; (['row', 'ferry'] as const).forEach((k) => { for (let i = 0; i < (n.boats[k] ?? 0); i++) list.push(k); });
    for (let i = list.length - 1; i > 0; i--) { const j = Math.floor(this.rnd() * (i + 1)); [list[i], list[j]] = [list[j], list[i]]; }
    if (list[0] === 'ferry') { list.shift(); list.splice(2, 0, 'ferry'); }
    for (let i = 0; i < (n.boats.dinghy ?? 0) / 3; i++) list.splice(2 + Math.floor((list.length - 2) * (0.25 + i * 0.45)), 0, 'dinghy');
    if (n.boats.ship) list.splice(Math.floor(list.length * 0.45), 0, 'ship');
    // The last ones come early enough to be brought home.
    const last = n.seconds - 17, k = list.length;
    let prev: Boat | null = null;
    list.forEach((kind, i) => {
      const at = i < 2 ? i * 2.5 : 2.5 + ((last - 2.5) * (i - 1)) / (k - 2);
      const twin: boolean = prev !== null && i % 3 === 2 && kind !== 'dinghy' && prev.kind !== 'dinghy', a: number = i === 0 && k === 4 ? 62 : twin ? prev!.a + (this.rnd() < 0.5 ? -1 : 1) * (15 + this.rnd() * 7) : this.place(at, 26);
      if (kind === 'dinghy') for (let j = 0; j < 3; j++) prev = this.boat('dinghy', at + j * 0.6, a + (j - 1) * 7.5); else prev = this.boat(kind, at, a);
    });
    let q = 0;
    for (const kind of ['stone', 'twin', 'shy'] as const) for (let i = 0; i < (n.rocks[kind] ?? 0); i++) { const r = this.rock(kind, 0, 0.62 + ((q * 0.37) % 1) * 0.3); if (kind === 'shy') { r.a = this.rnd() * 360; r.f = 0.45; } else this.settle(r, q); q++; }
  }
  /** Is there a way to light the boat and leave the rocks in the dark? Degrees of room for the beam. */
  room(boat: number, rocks = this.rocks): number {
    let run = 0, best = 0; const half = this.width / 2;
    for (let c = -half - REACH; c <= half + REACH; c += 0.5) { if (rocks.some((r) => r.kind !== 'shy' && r.mood !== 'hide' && off(r.a, boat + c) <= half)) run = 0; else { run += 0.5; if (run > best) best = run; } }
    return best;
  }
  /** A rock lies down near a boat's way, but every boat keeps a way of being lit alone. */
  private settle(r: Rock, nth = 0): void {
    const soon = this.boats.filter((b) => b.state === 'coming' || (b.state === 'later' && b.at < this.time + 30 + nth * 12)), others = this.rocks.filter((o) => o !== r && o.kind !== 'shy');
    let best = r.a, good = -1;
    for (let i = 0; i < 60; i++) {
      const b = soon.length ? soon[Math.floor(this.rnd() * soon.length)] : null, a = b ? b.a + (this.rnd() < 0.5 ? -1 : 1) * (7 + this.rnd() * 8) : this.rnd() * 360;
      if (others.some((o) => off(o.a, a) < 11) || this.mirrors.some((m) => off(m.a, a) < 12 || off(m.a + 180, a) < 9)) continue;
      const open = Math.min(20, ...soon.map((s) => this.room(s.a, [...others, { ...r, a, mood: 'sleep' }])));
      if (open > good) { good = open; best = a; }
      if (open >= 5) break;
    }
    r.a = (best + 360) % 360; r.mood = 'sleep'; r.count = 0; r.t = 0;
  }
  // ───────── The light ─────────
  /** Every light on the water: middle, half its width. The moon does not wake anybody. */
  beams(): { a: number; half: number; moon?: boolean }[] {
    const out: { a: number; half: number; moon?: boolean }[] = [{ a: this.beam, half: this.width / 2 }];
    if (this.double) out.push({ a: this.beam + 180, half: this.width / 2 });
    for (const m of this.mirrors) if (m.lit) out.push({ a: m.a + 180, half: 7 });
    if (this.moon !== null) out.push({ a: this.moon, half: 10, moon: true });
    return out;
  }
  /** The horn puts the wakest rock in the light to sleep again. */
  horn(): Rock | null {
    if (this.horns <= 0) return null;
    const r = this.rocks.filter((q) => q.kind !== 'shy' && (q.mood === 'look' || (q.mood === 'sleep' && q.lit))).sort((p, q) => (q.mood === 'look' ? 9 : q.count) - (p.mood === 'look' ? 9 : p.count))[0];
    if (!r) return null;
    this.horns--; r.mood = 'horn'; r.t = ASLEEP; r.count = 0; r.target = null; this.news.push({ what: 'hush', rock: r }); return r;
  }
  get over(): boolean { return this.endless ? this.lost >= 5 : this.time >= this.seconds || this.boats.every((b) => b.state === 'home' || b.state === 'gone'); }
  /** `moving`: whether somebody steers; the beam goes to `aim` as fast as the turntable allows and stops there. */
  step(dt: number): void {
    this.time += dt;
    const go = turn(this.beam, this.aim), most = this.lamp.speed * dt; this.beam = (this.beam + Math.max(-most, Math.min(most, go)) + 360) % 360;
    if (this.moon !== null) this.moon = (this.moon + 3 * dt) % 360;
    for (const m of this.mirrors) m.lit = off(m.a, this.beam) <= this.width / 2;
    if (this.endless) this.more();
    const lights = this.beams();
    for (const b of this.boats) {
      if (b.state === 'later') { if (b.at > this.time) continue; b.state = 'coming'; this.news.push({ what: 'come', boat: b }); }
      if (b.state !== 'coming') continue;
      b.lit = lights.some((l) => off(l.a, b.a) <= l.half + REACH); b.scared = Math.max(0, b.scared - dt);
      const f = 1 - b.got / b.need;
      b.blocked = this.rocks.some((r) => r.kind === 'shy' && r.mood === 'sleep' && off(r.a, b.a) < 8 && r.f < f && f - r.f < 0.24);
      if (b.lit && !b.scared) { b.dark = 0; if (!b.blocked) b.got += dt; } else { if (!b.lit) { b.dark += dt; if (this.tide) b.a = (b.a + this.tide * dt + 360) % 360; } }
      if (b.got >= b.need) { b.state = 'home'; b.end = this.time; this.home += b.worth; this.chain = this.time - this.lastHome < 6 ? this.chain + 1 : 1; this.lastHome = this.time; this.score += 100 * b.worth + Math.min(300, 50 * (this.chain - 1)); this.news.push({ what: 'home', boat: b, chain: this.chain }); }
      else if (this.endless && b.dark > PATIENCE) this.leave(b);
    }
    for (const r of this.rocks) this.stir(r, dt, lights);
  }
  private leave(b: Boat): void { b.state = 'gone'; b.end = this.time; this.lost++; this.news.push({ what: 'gone', boat: b }); }
  private stir(r: Rock, dt: number, lights: { a: number; half: number; moon?: boolean }[]): void {
    r.lit = r.mood !== 'hide' && lights.some((l) => !l.moon && off(l.a, r.a) <= l.half);
    if (r.mood === 'horn') { r.t -= dt; if (r.t <= 0) r.mood = 'sleep'; return; }
    if (r.mood === 'hide') { r.t -= dt; if (r.t <= 0) { if (r.kind === 'shy') { r.mood = 'sleep'; r.count = 0; r.a = this.place(this.time, 20); } else this.settle(r); this.news.push({ what: 'moved', rock: r }); } return; }
    if (r.kind === 'shy') {
      if (r.lit) { r.count += dt; if (r.count >= SHY) { r.mood = 'hide'; r.t = HIDE; r.count = 0; this.news.push({ what: 'hide', rock: r }); } return; }
      r.count = 0;
      // It walks where nobody looks: towards the nearest boat that is still outside of it.
      let to: Boat | null = null; for (const b of this.boats) if (b.state === 'coming' && 1 - b.got / b.need > r.f && (!to || off(b.a, r.a) < off(to.a, r.a))) to = b;
      if (to) { const d = turn(r.a, to.a); r.a = (r.a + Math.max(-4 * dt, Math.min(4 * dt, d)) + 360) % 360; }
      return;
    }
    if (r.mood === 'look') { r.t -= dt; if (r.t <= 0) { if (r.target) { r.mood = 'swim'; r.t = SWIM; r.from = { a: r.a, f: r.f }; } else { r.mood = 'hide'; r.t = 1.2; } } return; }
    if (r.mood === 'swim') {
      r.t -= dt; const b = r.target!, k = 1 - Math.max(0, r.t) / SWIM, f = 1 - b.got / b.need; r.a = (r.from.a + turn(r.from.a, b.a) * k * 0.8 + 360) % 360; const f0 = r.from.f; r.f = f0 + (Math.max(0.15, f - 0.1) - f0) * k * 0.8;
      if (r.t <= 0) {
        if (b.state === 'coming') { const low = b.got < 2.5 * (b.need / BOATS[b.kind].need); b.got = Math.max(0, b.got - PUSH * (b.need / BOATS[b.kind].need)); b.scared = SCARED; this.news.push({ what: 'bump', rock: r, boat: b }); if (low) this.leave(b); }
        r.mood = 'hide'; r.t = 1.2; r.f = r.from.f; r.target = null;
      }
      return;
    }
    r.count = r.lit ? r.count + dt : Math.max(0, r.count - dt * 0.5);
    if (r.count < WAKE) return;
    this.woken++; r.mood = 'look'; r.t = LOOK; r.count = 0; r.target = null;
    for (const b of this.boats) if (b.state === 'coming' && off(b.a, r.a) <= 45 && (!r.target || off(b.a, r.a) < off(r.target.a, r.a))) r.target = b;
    if (r.kind === 'twin') for (const o of this.rocks) if (o !== r && o.kind === 'twin' && o.mood === 'sleep') o.count = Math.min(WAKE - 0.2, o.count + 1);
    this.news.push({ what: 'wake', rock: r, boat: r.target });
  }
  /** The long night brings more and more. */
  private more(): void {
    const t = this.time;
    if (t >= this.nextRock) { const n = this.rocks.length; if (n < 9) { const r = this.rock(n % 4 === 3 ? 'shy' : n % 4 === 1 || n % 4 === 2 ? 'twin' : 'stone', this.rnd() * 360, 0.62 + this.rnd() * 0.3); if (r.kind === 'shy') r.f = 0.45; else this.settle(r); } this.nextRock += 30; }
    if (t >= this.nextBoat) {
      const x = this.rnd(), a = this.place(t, 14);
      if (t > 60 && x < 0.12) for (let j = 0; j < 3; j++) this.boat('dinghy', t + j * 0.6, a + (j - 1) * 7.5); else this.boat(t > 90 && x > 0.94 ? 'ship' : t > 40 && x > 0.82 ? 'ferry' : 'row', t, a);
      this.nextBoat = t + Math.max(2.4, 9 - t / 36) * (t > 60 && x < 0.12 ? 2 : 1);
    }
    if (t >= this.nextHorn) { this.horns = Math.min(3, this.horns + 1); this.nextHorn += 60; }
  }
}
