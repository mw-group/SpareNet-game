// The rules: the roofs, the umbrella and its water, twelve foes, five bosses. No picture here; everything moves in steps of 1/60 second
// and in cells (one cell is half the girl's height), so that check.mjs can walk every road with a program.

import { LEVELS, type Level } from './roads';

export const DT = 1 / 60, G = 26, FULL = 6;
export interface Kit { ribs: number; cloth: number; shoes: number; flask: number; hearts: number }
export const bare = (): Kit => ({ ribs: 0, cloth: 0, shoes: 0, flask: 0, hearts: 0 });
/** Bones alone do little: they only count with three cells of water or more. */
export const strike = (k: Kit, water: number): number => 3.2 + water * (0.55 + 0.18 * k.cloth) + (water >= 3 ? 1.9 * k.ribs : 0);
export const jumpTall = (water: number): number => 3.1 * (1 - 0.06 * water);
export const walkFast = (water: number): number => 5.2 * (1 - 0.04 * water);
export const heartsOf = (k: Kit, gift = 0): number => 6 + 2 * k.hearts + gift;

/** 0 paper lantern, 1 boot, 2 oilcloth bat, 3 gutter beast, 4 laundry ghost, 5 tin bucket, 6 raincoat, 7 chimney, 8 lightning rod, 9 Mr. Fog, 10 sign hand, 11 rain cloud */
export interface Kind { hp: number; hurt: number; every: number; fast: number; near: number; fly?: number; wide: number; tall: number }
const K = (hp: number, hurt: number, every: number, fast: number, near: number, wide: number, tall: number, fly?: number): Kind => ({ hp: hp, hurt: hurt, every: every, fast: fast, near: near, wide: wide, tall: tall, fly: fly });
export const KINDS: Kind[] = [K(10, 1, 2.4, 1.5, 3.4, 1, 1.4, 0.9), K(16, 1, 2.2, 1.9, 1.7, 1.1, 1.4), K(12, 1, 1.7, 2.6, 3.5, 1.4, 0.9, 2.7), K(26, 2, 2.8, 0, 9, 1.4, 1.5), K(20, 1, 1.9, 2, 1.7, 1.2, 1.8, 0.7), K(32, 2, 2.8, 1.4, 2.2, 1.4, 1.6), K(26, 2, 2.2, 2, 1.8, 1, 2.1), K(36, 2, 2.7, 0.9, 2.6, 1.4, 2), K(30, 2, 2.6, 1, 9, 0.9, 2.3), K(36, 2, 2.1, 1.8, 1.8, 1.1, 2.1), K(50, 3, 3, 0, 4.4, 1.5, 2), K(44, 3, 2.8, 1.7, 1.2, 1.8, 1.2, 3.5)];
export const BOSSES = [{ hp: 120, hurt: 1, every: 2.2, wide: 3, tall: 5 }, { hp: 150, hurt: 2, every: 2.5, wide: 3, tall: 4 }, { hp: 230, hurt: 2, every: 2.3, wide: 3.4, tall: 4 }, { hp: 310, hurt: 3, every: 2.8, wide: 4, tall: 5 }, { hp: 420, hurt: 3, every: 2.6, wide: 5, tall: 3 }];
export const pay = (k: number): number => 2 + Math.floor(KINDS[k].hp / 6);

export interface Foe { id: number; k: number; x: number; y: number; hp: number; max: number; t: number; st: 'go' | 'wind' | 'act' | 'stun'; left: number; face: number; water: number; clear: number; base: number; vx: number; twice: boolean }
export interface Shot { x: number; y: number; vx: number; vy: number; k: 'spit' | 'flame' | 'drop' | 'wave' | 'cloth'; hurt: number; left: number; seen?: boolean }
export interface Bolt { x: number; left: number; hurt: number; done: boolean }
export interface Boss { k: number; x: number; y: number; hp: number; max: number; t: number; st: string; left: number; phase: number; off: number; aim: number }
export interface Thing { k: 'stream' | 'shelter' | 'tub' | 'curtain' | 'heat' | 'neon' | 'storm' | 'cask' | 'item' | 'crate' | 'plate' | 'hammer' | 'wall' | 'end'; x: number; y: number; w: number; n: number; m: number; left: number; gone: boolean; every: number; open: number }
export interface Ledge { x: number; y: number; w: number; sink: number; y0: number }
export interface Fight { x: number; to: number; foes: number[]; on: boolean; done: boolean; sent: number }
export interface Told { k: string; x: number; y: number; n: number }
export interface Input { x: number; y: number; jump: boolean; hit: boolean; hold: boolean }

export class World {
  h: number[] = []; dry: boolean[] = []; things: Thing[] = []; ledges: Ledge[] = []; winds: { x: number; to: number; v: number }[] = []; fights: Fight[] = []; foes: Foe[] = []; shots: Shot[] = []; bolts: Bolt[] = []; boss: Boss | null = null; told: Told[] = [];
  x = 2; y = 0; vx = 0; vy = 0; face = 1; ground = true; water = 0; pack = 0; hp: number; inv = 0; stun = 0; bound = 0; catching = false; floating = false; swing = 0; how: 'side' | 'up' | 'down' = 'side'; t = 0; over: '' | 'won' | 'down' = ''; coins = 0; item = false; pause = 0; back: [number, number];
  /** For the marks of the craft. */
  count = { emptyHits: 0, wetHits: 0, catches: 0, triple: 0, splash: 0, far: 0, buckets: 0, bucketOne: 0, lamps: 0, jet: 0, lost: 0 };
  private air = 0; private kicked = false; private wasJump = false; private wasHit = false; private wasHold = false; private held = 0; private safe: [number, number]; private id = 0; private from = 0; private drained = 0; private left0 = 0; private wait = 0; private rnd: () => number;
  constructor(readonly level: Level, readonly kit: Kit, readonly sunny = false, readonly gift = 0, seed = 1) {
    let s = seed * 7919 + 13; this.rnd = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; this.hp = this.full; this.build(); this.y = this.h[2]; this.safe = [2, this.y]; this.back = [2, this.y];
  }
  get full(): number { return heartsOf(this.kit, this.gift); }

  // ───────── the road, from its short words ─────────
  private build(): void {
    let h = 0, wind = 0, wx = 0; const { level, sunny } = this, flat = (n: number, v = h, dry = !level.rain): void => { for (let i = 0; i < n; i++) { this.h.push(v); this.dry.push(dry); } }, put = (k: Thing['k'], x: number, o: Partial<Thing> = {}): void => { this.things.push({ k: k, x: x, y: h, w: 1, n: 0, m: 0, left: 0, gone: false, every: 0, open: 0, ...o }); }, casks = (): number => this.things.filter((t) => t.k === 'cask').length;
    // The foes come in the order of the table, mixed, in three fights; on a sunny day the other way round and fewer.
    const waves: number[][] = [[], [], []], all: number[] = [], rest = level.foes.map((f) => [...f]); while (rest.some((f) => f[1] > 0)) for (const f of rest) if (f[1]-- > 0) all.push(f[0]); if (sunny) { all.reverse(); all.length = Math.ceil(all.length * 0.7); } all.forEach((k, i) => waves[Math.min(2, Math.floor((i * 3) / all.length))].push(k));
    flat(5);
    for (const w of level.road.split(' ')) {
      const c = w[0], [a, b] = w.slice(1).split(':').map(Number), x = this.h.length;
      switch (c) {
        case 'u': h += a; break; case 'd': h -= a; break; case 'g': flat(a, -99); break; case 'n': flat(a, h, true); break;
        case 'e': flat(4); if (!sunny) put('stream', x + 2, { every: a || 0, n: b || 0 }); else if (casks() < 3) put('cask', x + 2, { n: [6, 2, 12][casks()] }); break;
        case 's': put('shelter', x + 2.5, { w: 5 }); flat(5, h, true); break; case 't': put('tub', x + 2, { w: 2, n: a }); flat(4); break; case 'b': put('curtain', x + 1.5); flat(3); break;
        case 'h': put('heat', x + a / 2, { w: a }); flat(a, h, true); break; case 'q': if (!sunny) put('neon', x + 2); flat(4); break; case 'z': put('storm', x + a / 2, { w: a }); flat(a); break;
        case 'k': flat(a, -99); this.ledges.push({ x: x + a / 2, y: h, w: Math.min(4, a - 2), sink: b, y0: h }); break; case 'l': this.ledges.push({ x: x - a, y: h + b, w: 3, sink: 0, y0: h + b }); break;
        case 'c': put('wall', x + 2, { y: h + 2.5, n: 2.4 }); this.ledges.push({ x: x + 2, y: h + 5, w: 2.4, sink: 0, y0: h + 5 }); put('item', x + 2, { y: h + 5, m: 2 }); flat(5); break;
        case 'a': this.fights.push({ x: x, to: x + a, foes: waves[this.fights.length] ?? [], on: false, done: false, sent: 0 }); flat(a); break;
        case 'W': if (wind) this.winds.push({ x: wx, to: x, v: wind }); wind = a; wx = x; break; case 'H': put('hammer', x - 2, { every: 6 }); break;
        case 'i': { const p = w.slice(1).split(':'), n = Number(p[1]); if (p[0] === 'break') { put('crate', x + 1, { n: n }); flat(3); } else if (p[0] === 'press') { put('plate', x + 1.5, { w: 2, n: n }); flat(3); } else if (p[0] === 'curtain') { put('item', x + 3, { m: 6, every: 1 }); put('curtain', x + 1.5, { m: 1 }); flat(4); } else put('item', x + n, { y: h + Number(p[2]), n: Number(p[3] ?? 0), m: Number(p[4] ?? 6) }); break; }
        default: flat(Number(w));
      }
    }
    if (wind) this.winds.push({ x: wx, to: this.h.length, v: wind }); if (sunny) for (const [i, q] of [0.1, 0.4, 0.7].entries()) if (casks() < 3 && casks() <= i) { let x = Math.floor(this.h.length * q); while (this.h[x] < -50 || this.h[x + 1] < -50 || this.h[x - 1] < -50) x++; put('cask', x + 0.5, { y: this.h[x], n: [6, 2, 12][i] }); }
    if (level.boss !== undefined) { const k = level.boss, X = this.h.length, dry = k !== 4 && !level.rain; flat(22, h, dry); if (k === 1) put('stream', X + 11); if (k === 3) { put('stream', X + 4, { every: 8 }); put('stream', X + 11, { every: 8, n: 4 }); } this.boss = { k: k, x: X + (k === 4 ? 11 : 18), y: h, hp: BOSSES[k].hp, max: BOSSES[k].hp, t: 2.6, st: 'wait', left: 0, phase: 0, off: 0, aim: 0 }; this.fights.push({ x: X, to: X + 22, foes: [], on: false, done: false, sent: 0 }); } else put('end', this.h.length + 3);
    flat(8);
  }
  hAt(x: number): number { const i = Math.floor(x); return i < 0 || i >= this.h.length ? 40 : this.h[i]; }
  private solids(): { x: number; w: number; y: number; tall: number }[] {
    const out: { x: number; w: number; y: number; tall: number }[] = []; for (const t of this.things) if (!t.gone && (t.k === 'tub' || t.k === 'curtain' && !t.m)) out.push({ x: t.x, w: t.w, y: t.y, tall: 6 }); else if (t.k === 'wall') out.push({ x: t.x, w: t.w, y: t.y, tall: t.n });
    for (const f of this.fights) if (f.on) for (const x of [f.x - 0.2, f.to + 0.2]) out.push({ x: x, w: 0.4, y: -90, tall: 200 }); return out;
  }
  /** Highest floor under the feet. */
  private floor(x: number, y: number): number { let f = -99; for (const q of [-0.36, 0.36]) { const v = this.hAt(x + q); if (v <= y + 0.02) f = Math.max(f, v); } for (const l of this.ledges) if (Math.abs(x - l.x) < l.w / 2 + 0.3 && l.y <= y + 0.08) f = Math.max(f, l.y); return f; }
  blocked(x: number, y: number): boolean { return this.hAt(x) > y + 0.05 || this.solids().some((s) => Math.abs(x - s.x) < s.w / 2 && y < s.y + s.tall && y + 0.7 > s.y); }
  get last(): Fight { return this.fights[this.fights.length - 1]; }
  windAt(x: number): number { return this.winds.find((w) => x >= w.x && x < w.to)?.v ?? (this.boss?.k === 4 && this.boss.phase === 1 && this.last.on ? -1 : 0); }
  /** Some streams run only now and then. */
  runs(t: Thing): boolean { return !this.sunny && (!t.every || (this.t + t.n) % t.every < t.every * 0.55); }
  /** How fast water runs into an open umbrella here, in cells a second. */
  flow(): number {
    let f = 0; const b = this.boss, wind = this.windAt(this.x); if (!this.sunny && !this.dry[Math.floor(this.x)] && b?.st !== 'suck') f = wind && Math.sign(wind) !== this.face ? 1 / 0.6 : 1; for (const t of this.things) if (!t.gone && Math.abs(t.x - this.x) < 1.3 && Math.abs(t.y - this.y) < 3 && (t.k === 'stream' && this.runs(t) || t.k === 'cask' && t.n > 0)) f = 3;
    if (b?.k === 0 && b.st !== 'gush' && b.hp > 0 && Math.abs(b.x - 2.2 - this.x) < 1.4) f = 3; if (b?.k === 2 && b.st === 'jet' && this.face > 0) f = 6; if (this.foes.some((q) => q.k === 11 && Math.abs(q.x - this.x) < 1.1)) f = Math.max(f, 1.4); return f;
  }

  // ───────── one step ─────────
  step(q: Input): void {
    if (this.over) return; if (this.pause > 0) { this.pause -= DT; return; } const dt = DT; this.t += dt; this.inv = Math.max(0, this.inv - dt); this.stun = Math.max(0, this.stun - dt); this.bound = Math.max(0, this.bound - dt); this.swing = Math.max(0, this.swing - dt); const free = this.stun <= 0, wind = this.windAt(this.x), level = Math.floor(this.water + 1e-6);
    this.catch(q, free, dt);
    // Hitting. A full umbrella needs a moment longer.
    const hit = q.hit && !this.wasHit; this.wasHit = q.hit; if (hit && free && this.bound <= 0 && this.swing <= 0.05 && !this.catching) this.blow(q, level);
    // Walking and the wind; a light umbrella is carried, three cells of water stand.
    const slow = this.catching ? 0 : this.ground && this.swing > 0.12 ? 0.35 : 1, top = (this.ground ? walkFast(this.water) : this.floating ? 3.1 : 4.2 * (1 - 0.04 * this.water)) * slow; let want = free ? q.x * top : 0; if (wind && this.water < 3) { if (Math.sign(q.x) === -Math.sign(wind) && this.ground) want *= 0.25; want += wind * (this.floating ? 3.4 : (3 - this.water) * 0.75) * (this.catching ? 0 : 1) * (this.sunny ? 0.35 : 1); } this.vx += Math.max(-46 * dt, Math.min(46 * dt, want - this.vx)); if (q.x && free && this.swing <= 0) this.face = q.x > 0 ? 1 : -1;
    // Jump, kick, float.
    this.air = this.ground ? 0 : this.air + dt; const jump = q.jump && !this.wasJump; this.wasJump = q.jump;
    if (jump && free && this.air < 0.09 && !this.catching) { this.vy = Math.sqrt(2 * G * jumpTall(this.water)); this.ground = false; this.air = 1; this.kicked = false; this.left0 = this.x; this.tell('jump', this.x, this.y, level); }
    else if (jump && free && !this.ground && !this.kicked && this.kit.shoes && this.water <= 2.01) { const side = this.blocked(this.x + 0.62, this.y + 0.6) ? 1 : this.blocked(this.x - 0.62, this.y + 0.6) ? -1 : 0; if (side) { this.kicked = true; this.vy = Math.sqrt(2 * G * 2.9); this.vx = -side * 2; this.tell('kick', this.x, this.y); } }
    this.floating = !this.ground && free && q.jump && this.vy <= 0 && this.water < 0.5 && this.swing <= 0; this.vy -= G * dt; if (this.floating) this.vy = Math.max(this.vy, this.lift()); this.vy = Math.max(this.vy, -17);
    let nx = this.x + this.vx * dt; const d = Math.sign(this.vx); if (d && (this.blocked(nx + d * 0.4, this.y) || this.blocked(nx + d * 0.4, this.y + 1.2))) { nx = this.x; this.vx = 0; } this.x = Math.max(0.6, nx); if (this.vy > 0 && this.solids().some((s) => s.y > this.y + 1 && Math.abs(this.x - s.x) < s.w / 2 + 0.3 && this.y + 1.95 > s.y && this.y + 1.95 < s.y + 0.6)) this.vy = 0;
    const f = this.floor(this.x, this.y); let ny = this.y + this.vy * dt; if (this.vy <= 0 && ny <= f) { ny = f; if (!this.ground) { this.ground = true; this.land(f, level); } this.vy = 0; } else if (this.ground) { if (f < this.y - 0.12) this.ground = false; else { ny = f; this.vy = 0; } } this.y = ny;
    if (this.ground && [-0.9, 0, 0.9].every((v) => this.hAt(this.x + v) === this.y)) this.safe = [this.x, this.y]; if (this.y < this.low() - 9) { this.water = 0; [this.x, this.y] = this.safe; this.vx = this.vy = 0; this.ground = true; this.inv = 0; this.harm(1, this.x + 1); this.vx = 0; this.tell('fell', this.x, this.y); }
    this.places(dt); this.war(dt); if (this.boss) this.chief(this.boss, dt); this.fly(dt);
  }
  /** Hold: the umbrella upside down. A short press: everything out, forward. */
  private catch(q: Input, free: boolean, dt: number): void {
    if (q.hold && !this.wasHold) this.held = 0; if (q.hold) this.held += dt; const before = this.catching; this.catching = free && q.hold && this.held > 0.16 && this.ground && this.swing <= 0; if (this.catching && !before) this.from = this.water;
    if (this.catching) { const f = this.flow(), was = Math.floor(this.water); if (f > 0) { const add = Math.min(FULL - this.water, f * dt); this.water += add; const cask = this.things.find((t) => t.k === 'cask' && !t.gone && Math.abs(t.x - this.x) < 1.3); if (cask) cask.n = Math.max(0, cask.n - add); if (this.water >= FULL) this.pack = Math.min(this.kit.flask, this.pack + f * dt); if (this.boss?.st === 'jet') this.count.jet = 1; } else if (this.held > 0.5) { const n = Math.min(this.pack, 4 * dt, FULL - this.water); this.pack -= n; this.water += n; } if (Math.floor(this.water + 1e-6) > was) this.tell('drip', this.x, this.y, Math.floor(this.water + 1e-6)); }
    if (before && !this.catching && this.water - this.from > 0.4) this.count.catches++; if (!q.hold && this.wasHold && this.held <= 0.16 && free) this.splash(); this.wasHold = q.hold;
  }
  private low(): number { let m = 99; for (let i = Math.max(0, Math.floor(this.x) - 9); i < Math.min(this.h.length, this.x + 9); i++) if (this.h[i] > -50) m = Math.min(m, this.h[i]); return m > 90 ? 0 : m; }
  /** The last boss breathes upward: an empty umbrella rises. */
  private lift(): number { const b = this.boss; return b?.k === 4 && b.phase === 2 && b.st === 'lift' && Math.abs(this.x - b.x) < 5 ? 4.2 : -1.5; }
  private land(f: number, level: number): void {
    if (this.how === 'down' && this.swing > 0) { this.stun = Math.max(this.stun, 0.3); this.swing = 0; if (this.kit.ribs >= 2 && level >= 3) for (const q of this.foes) if (Math.abs(q.x - this.x) < 3.2 && q.y < f + 1) this.push(q, Math.sign(q.x - this.x) || 1, 1.2); this.tell('slam', this.x, f, level); } else this.tell('land', this.x, f, level); if (this.hAt(this.x) === f && Math.abs(this.x - this.left0) >= 5.5) this.count.far++; this.left0 = this.x;
  }
  private blow(q: Input, level: number): void {
    this.how = q.y > 0.5 ? 'up' : q.y < -0.5 && !this.ground ? 'down' : 'side'; this.swing = 0.3 + 0.03 * level; if (this.how === 'down') { this.vy = -15; this.swing = 1; } const power = strike(this.kit, level) * (this.how === 'down' ? 1.2 : 1), reach = this.how === 'side' ? 2.1 : 1.6, cx = this.x + (this.how === 'side' ? this.face * 1.1 : 0); let n = 0, dead = 0; this.count[level ? 'wetHits' : 'emptyHits']++; this.tell('swing', this.x, this.y, level);
    const near = (x: number, y: number, w: number, tall: number): boolean => Math.abs(x - cx) < w / 2 + reach / 2 + 0.2 && y < this.y + (this.how === 'up' ? 4.4 : 2.3) && y + tall > this.y - (this.how === 'down' ? 6 : 0.4);
    for (const f of [...this.foes]) {
      const arm = f.k === 10 && f.st === 'act'; if (!near(f.x + (arm ? f.face * 1.8 : 0), f.y, KINDS[f.k].wide + (arm ? 3.6 : 0), KINDS[f.k].tall)) continue; if (f.k === 10 && f.st !== 'act' && f.st !== 'stun') { this.tell('clang', f.x, f.y); continue; } const p = f.k === 5 && level < 5 ? power / 2 : power; f.hp -= p; n++; this.tell('hit', f.x, f.y + 1, p); this.push(f, this.face, level >= 3 ? 1 : 0.35); if (f.st === 'wind') { f.st = 'go'; f.t = KINDS[f.k].every * 0.7; } if (this.how === 'up' && this.kit.ribs >= 4 && level >= 3 && !KINDS[f.k].fly) { f.y += 1.6; f.st = 'stun'; f.left = 0.9; }
      if (f.hp <= 0) { dead++; if (f.k === 5 && !f.twice) this.count.bucketOne++; this.die(f); } else f.twice = true;
    }
    if (dead >= 3) this.count.triple = 1; const b = this.boss; if (b && b.hp > 0 && this.last.on && !(b.k === 4 && b.phase === 2) && near(b.x, b.y, BOSSES[b.k].wide, BOSSES[b.k].tall)) { if (b.k === 3 && b.off <= 0) this.tell('clang', b.x, b.y + 2); else { b.hp -= power * (b.k === 3 ? 3 : 1); n++; this.tell('hit', b.x - 1, this.y + 1.4, power); if (b.k === 4) { const lim = b.phase === 0 ? 280 : 140; if (b.hp <= lim) { b.hp = lim; b.phase++; b.st = 'wait'; b.t = 2.4; this.tell('phase', b.x, b.y, b.phase); } } else if (b.hp <= 0) this.win(); } }
    for (const t of this.things) if (!t.gone && (t.k === 'tub' || t.k === 'crate' || t.k === 'curtain') && Math.abs(t.x - cx) < t.w / 2 + reach / 2 + 0.2 && Math.abs(t.y - this.y) < 3) { n++; if (t.k === 'curtain' || t.k === 'tub' && this.sunny && level < t.n) { if (++t.open >= 3) { t.gone = true; this.tell(t.k === 'tub' ? 'broke' : 'curtain', t.x, t.y); } else this.tell('flap', t.x, t.y); } else if (level >= t.n) { t.gone = true; this.tell('broke', t.x, t.y, t.n); if (t.k === 'crate') this.found(t); } else this.tell('clang', t.x, t.y, t.n); }
    if (n) { this.water = Math.max(0, this.water - 1); this.pause = level >= 3 ? 0.08 : 0.04; }
  }
  private splash(): void {
    const w = this.water; if (w < 0.5) { this.tell('nothing', this.x, this.y); return; } this.water = 0; this.tell('splash', this.x, this.y, Math.round(w)); let n = 0; const fan = this.kit.cloth >= 2, far = fan ? 5.6 : 5, inside = (x: number, y: number): boolean => { const d = (x - this.x) * this.face; return d > -0.6 && d < far && Math.abs(y - this.y) < (fan ? 3.6 : 2.6); };
    for (const f of [...this.foes]) if (inside(f.x, f.y)) { n++; if (f.k === 0) { this.die(f); continue; } this.push(f, this.face, 2); f.st = 'stun'; f.left = f.k === 7 || f.k === 8 ? 3 : this.kit.cloth >= 3 ? 1.6 : 0.6; f.water = 0; if (f.k === 9) f.clear = 5; } if (n >= 4) this.count.splash = 1;
    for (const t of this.things) if (!t.gone) { if (t.k === 'curtain' && inside(t.x, t.y)) { t.gone = true; this.tell('curtain', t.x, t.y); } if (t.k === 'neon' && inside(t.x, t.y)) { t.open = 4; this.tell('off', t.x, t.y); } if (t.k === 'heat' && t.open <= 0 && Math.abs(this.y - t.y) < 3 && this.x + this.face * far > t.x - t.w / 2 && this.x < t.x + t.w / 2) { t.open = 6; this.tell('hiss', Math.max(this.x + 1, t.x - t.w / 2), t.y); } }
    const b = this.boss; if (b?.k === 3 && b.hp > 0 && inside(b.x - 1.4, this.y)) { b.off = 4; this.count.lamps++; this.tell('off', b.x, b.y); }
  }
  private push(f: Foe, d: number, by: number): void { if (KINDS[f.k].fast > 0) f.vx = d * by * 5; }
  private die(f: Foe): void { this.foes.splice(this.foes.indexOf(f), 1); this.coins += this.sunny ? 0 : pay(f.k); if (f.k === 5) this.count.buckets++; this.tell('dead', f.x, f.y, f.k); }
  harm(n: number, from: number): void { if (this.inv > 0 || this.over) return; this.hp -= n; this.count.lost += n; this.inv = 1.1; this.stun = 0.25; this.vx = -(Math.sign(from - this.x) || this.face) * 5; this.catching = false; this.tell('ouch', this.x, this.y, n); if (this.hp <= 0) { this.hp = 0; this.over = 'down'; this.tell('down', this.x, this.y); } }
  /** Back at the last eaves with all hearts; fights already won stay won, the coins stay too. */
  again(): void { this.over = ''; this.hp = this.full; [this.x, this.y] = this.back; this.vx = this.vy = 0; this.water = 0; this.inv = 1.5; this.stun = this.bound = 0; this.ground = true; this.shots = []; this.bolts = []; this.foes = []; for (const f of this.fights) if (f.on) { f.on = false; f.sent = 0; } const b = this.boss; if (b) { b.hp = b.max; b.phase = b.off = 0; b.st = 'wait'; b.t = 2.6; } }
  private tell(k: string, x: number, y: number, n = 0): void { this.told.push({ k: k, x: x, y: y, n: n }); }
  private found(t: { x: number; y: number }): void { this.item = true; this.tell('item', t.x, t.y); }
  private win(): void { this.over = 'won'; const b = this.level.boss; if (b !== undefined) this.item = true; if (!this.sunny) this.coins += b !== undefined ? 40 + 30 * b : 12; this.tell('won', this.x, this.y); }

  private places(dt: number): void {
    for (const l of this.ledges) if (l.sink) { const on = this.ground && Math.abs(this.x - l.x) < l.w / 2 + 0.3 && Math.abs(this.y - l.y) < 0.12, to = on && this.water >= l.sink ? l.y0 - 2.4 : l.y0; l.y += Math.max(-1.1 * dt, Math.min(1.1 * dt, to - l.y)); if (on) this.y = l.y; }
    for (const t of this.things) {
      if (t.gone) continue; const dx = Math.abs(t.x - this.x), here = dx < t.w / 2 + 0.3 && Math.abs(this.y - t.y) < 2.6; if (t.open > 0 && (t.k === 'heat' || t.k === 'neon')) t.open -= dt;
      switch (t.k) {
        case 'shelter': if (here && this.ground && !t.n) { t.n = 1; this.back = [t.x, t.y]; this.hp = this.full; this.tell('shelter', t.x, t.y); } break;
        case 'heat': if (here && t.open <= 0) { this.drained += dt; if (this.drained >= 4) { this.drained = 0; if (this.water >= 1) { this.water -= 1; this.tell('steam', this.x, this.y); } } } break;
        case 'neon': if (here && t.open <= 0) this.harm(1, t.x + (this.x < t.x ? 1 : -1)); break;
        case 'storm': if (dx < t.w / 2 + 1 && (t.left -= dt) <= 0) { t.left = 2.1; const x = Math.max(t.x - t.w / 2, Math.min(t.x + t.w / 2, this.x + (this.rnd() - 0.3) * 3)); this.bolts.push({ x: x, left: 1.2, hurt: 1, done: false }); this.tell('ring', x, t.y); } break;
        case 'item': if (dx < 0.95 && Math.abs(this.y - t.y) < 1.4 && !(t.every && this.things.some((q) => q.k === 'curtain' && q.m && !q.gone))) { if (this.water >= t.n - 0.01 && this.water < t.m + 0.99) { t.gone = true; this.found(t); } else if (this.t > t.left) { t.left = this.t + 3; this.tell('needs', t.x, t.y, this.water < t.n ? t.n : -1 - t.m); } } break;
        case 'plate': if (here && this.ground) { if (this.water >= t.n - 0.01) { t.gone = true; this.tell('press', t.x, t.y); this.found(t); } } break;
        case 'end': if (this.x > t.x && this.fights.every((f) => f.done)) this.win();
      }
    }
    // A bolt only looks for an open umbrella.
    for (const b of this.bolts) { b.left -= dt; if (b.left <= 0 && !b.done) { b.done = true; this.tell('bolt', b.x, this.hAt(b.x)); if (b.hurt && Math.abs(b.x - this.x) < 1.2 && (this.catching || this.floating || this.swing > 0)) this.harm(b.hurt, b.x); } } this.bolts = this.bolts.filter((b) => b.left > -0.5);
  }

  // ───────── foes ─────────
  private spawn(k: number, f: Fight): void { const q = KINDS[k], n = f.sent++, x = k === 10 ? f.to - 1.2 : k === 3 ? f.x + (n % 2 ? 4 : f.to - f.x - 3) : n % 2 && this.x - 7 > f.x + 1 ? this.x - 7 : f.to - 1.5, y = this.hAt(x); this.foes.push({ id: ++this.id, k: k, x: x, y: y + (q.fly ?? 0), hp: q.hp, max: q.hp, t: q.every * (0.6 + 0.5 * this.rnd()), st: 'go', left: 0, face: -1, water: 0, clear: 0, base: y, vx: 0, twice: false }); this.tell('come', x, y, k); }
  private war(dt: number): void {
    this.wait -= dt; for (const f of this.fights) { if (f.done) continue; if (!f.on) { if (this.x < f.x + 1.5 || this.x > f.to) continue; f.on = true; f.sent = 0; this.tell('fight', f.x, 0); } if (this.boss && f === this.last) continue; if (f.sent < f.foes.length) { if (this.foes.length < [2, 2, 3, 3, 3][this.level.zone] && this.wait <= 0) { this.spawn(f.foes[f.sent], f); this.wait = 1.8; } } else if (!this.foes.length) { f.done = true; f.on = false; this.tell('clear', this.x, this.y); } }
    for (const f of [...this.foes]) this.foe(f, dt);
  }
  private foe(f: Foe, dt: number): void {
    const k = KINDS[f.k], dx = this.x - f.x, d = Math.abs(dx), area = this.fights.find((q) => q.on), home = f.base + (k.fly ?? 0), put = (x: number): void => { if (area) x = Math.max(area.x + 0.8, Math.min(area.to - 0.8, x)); if (Math.abs(this.hAt(x) - f.base) < 0.6) f.x = x; }; f.clear = Math.max(0, f.clear - dt); f.t -= dt; if (Math.abs(f.vx) > 0.1) { put(f.x + f.vx * dt); f.vx *= Math.exp(-5 * dt); }
    if (f.st === 'stun') { f.left -= dt; if (!k.fly) f.y = Math.max(f.base, f.y - 5 * dt); if (f.left <= 0) { f.st = 'go'; f.t = Math.max(f.t, 0.8); f.y = home; } return; } if (f.st === 'wind') { f.left -= dt; if (f.left <= 0) { f.st = 'act'; f.left = f.k === 10 ? 1.1 : f.k === 2 ? 0.7 : 0.35; this.act(f); } return; }
    if (f.st === 'act') { f.left -= dt; if (f.k === 2) { put(f.x + f.face * 7 * dt); f.y = home - 2.3 * Math.sin((1 - f.left / 0.7) * Math.PI); if (Math.abs(f.x - this.x) < 0.9 && f.y < this.y + 1.7 && f.y + 0.9 > this.y) this.harm(k.hurt, f.x); } else if (f.k === 1) f.y = f.base + 1.2 * Math.sin(Math.min(1, 1 - f.left / 0.35) * Math.PI); if (f.left <= 0) { f.st = 'go'; f.t = k.every; f.y = home; } return; }
    f.face = dx > 0 ? 1 : -1; f.y += (home - f.y) * Math.min(1, 6 * dt); let to = f.k === 11 ? this.x : this.x - f.face * k.near * 0.72, fast = k.fast;
    // The raincoat catches water too, and gets as heavy as the girl.
    if (f.k === 6) { fast *= 1 - 0.07 * f.water; const s = this.things.find((t) => t.k === 'stream' && area && t.x > area.x && t.x < area.to && this.runs(t)); if (f.water < 5) { if (s) { to = s.x; if (Math.abs(f.x - s.x) < 0.9) { f.water = Math.min(6, f.water + 2 * dt); fast = 0; } } else if (!this.sunny && d > 4) { f.water = Math.min(6, f.water + 0.7 * dt); fast *= 0.3; } } }
    for (const g of this.foes) if (g.id < f.id && Math.abs(g.x - f.x) < 0.9 && !KINDS[g.k].fly === !k.fly) to = f.x + (f.x >= g.x ? 1.2 : -1.2); const go = to - f.x; if (Math.abs(go) > 0.12) put(f.x + Math.sign(go) * Math.min(Math.abs(go), fast * dt)); if (f.k === 11 && d < 1.1 && !this.catching && this.water > 0) this.water = Math.min(FULL, this.water + 0.35 * dt);
    if (f.t <= 0 && d < k.near + 0.4 && this.y - f.base < 4.5) { f.st = 'wind'; f.left = f.k === 5 ? 0.75 : f.k === 10 ? 0.9 : 0.55; this.tell('wind', f.x, f.y, f.k); }
  }
  private act(f: Foe): void {
    const k = KINDS[f.k], dx = this.x - f.x, d = Math.abs(dx), low = this.y < f.base + 1.5, ahead = Math.sign(dx) === f.face || d < 0.6; this.tell('act', f.x, f.y, f.k);
    if (f.k === 0) this.shots.push({ x: f.x, y: f.y + 0.7, vx: f.face * 3.6, vy: 2.2, k: 'flame', hurt: 1, left: 2 }); else if (f.k === 3) this.shots.push({ x: f.x + f.face, y: f.base + 0.9, vx: f.face * 6, vy: 0, k: 'spit', hurt: 2, left: 2.4 }); else if (f.k === 8) { this.bolts.push({ x: this.x, left: 1.2, hurt: 2, done: false }); this.tell('ring', this.x, this.y); } else if (f.k === 11) this.shots.push({ x: f.x, y: f.y, vx: 0, vy: 0, k: 'drop', hurt: 3, left: 2 });
    else if (f.k !== 2 && d < k.near + 0.35 && low && ahead) { if (f.k === 7 && this.water >= 1) { this.water -= 1; this.tell('steam', this.x, this.y); } if (f.k === 4 && this.water < 1 && this.inv <= 0) { this.bound = 1.5; this.tell('bound', this.x, this.y); } this.harm(f.k === 6 && f.water < 2 ? 1 : k.hurt, f.x); }
  }
  private fly(dt: number): void {
    for (const s of this.shots) {
      s.left -= dt; s.x += s.vx * dt; s.y += s.vy * dt; if (s.k === 'flame' || s.k === 'drop') s.vy -= (s.k === 'flame' ? 7 : 9) * dt; if (s.y < this.hAt(s.x) - 0.05 && s.k !== 'wave') s.left = 0; if (Math.abs(s.x - this.x) > 0.65 || s.y > this.y + (s.k === 'wave' ? 0.7 : 1.9) || s.y + (s.k === 'cloth' ? 1.1 : 0.5) < this.y) continue;
      if (this.catching && (s.k === 'spit' || s.k === 'drop')) { this.water = Math.min(FULL, this.water + (s.k === 'spit' ? 2 : 6)); this.tell('drip', this.x, this.y, Math.floor(this.water)); s.left = 0; continue; } if (this.inv > 0) continue; if (s.k === 'cloth' && this.water < 2) { this.bound = 2.4; this.tell('bound', this.x, this.y); } this.harm(s.hurt, s.x); s.left = 0;
    } this.shots = this.shots.filter((s) => s.left > 0);
  }

  // ───────── five bosses ─────────
  private chief(b: Boss, dt: number): void {
    const f = this.last; if (!f.on || b.hp <= 0) return; const B = BOSSES[b.k], dx = this.x - b.x, d = Math.abs(dx), g = this.hAt(f.x + 1), say = (k: string): void => this.tell(k, b.x, b.y), wait = (t: number): void => { b.st = 'wait'; b.t = t; }, set = (st: string, left: number): void => { b.st = st; b.left = left; }; b.t -= dt; b.left -= dt; b.off = Math.max(0, b.off - dt); const every = B.every * (b.hp < b.max * 0.4 ? 0.88 : 1), ready = b.st === 'wait' && b.t <= 0;
    if (b.k === 0) {
      // The tap king drips; before a gush he holds his breath for 1.2 seconds and nothing runs.
      if (ready) { set('gush', 1.2); say('breath'); } else if (b.st === 'gush' && b.left <= 0) { wait(every); say('gush'); if (d < 4.4 && this.y < g + 1.6) this.harm(B.hurt, b.x); this.shots.push({ x: b.x - 3, y: g, vx: -7, vy: 0, k: 'wave', hurt: 1, left: 2.6 }); }
    } else if (b.k === 1) {
      // The washing lines sway through the yard and throw sheets.
      b.x += (f.x + 11 + 7.5 * Math.sin(this.t * 0.45) - b.x) * Math.min(1, dt * 1.5); if (ready) { set('flap', 0.7); say('breath'); } else if (b.st === 'flap' && b.left <= 0) { wait(every); say('gush'); const s = dx > 0 ? 1 : -1; for (const v of b.hp < b.max / 2 ? [s, -s] : [s]) this.shots.push({ x: b.x + v, y: g + 0.1, vx: v * 5.2, vy: 0, k: 'cloth', hurt: 1, left: 3 }); }
    } else if (b.k === 2) {
      // The dragon opens its mouth, half a second later comes the jet; an umbrella held against it is full in a second.
      if (ready) { set('open', 0.6); say('breath'); } else if (b.st === 'open' && b.left <= 0) { set('jet', 1.2); say('gush'); } else if (b.st === 'jet') { if (!(this.catching && this.face > 0) && this.x < b.x - 0.5 && this.y < g + 1.9) this.harm(B.hurt, b.x); if (b.left <= 0) { set('low', 2.4); say('low'); } } else if (b.st === 'low' && b.left <= 0) { wait(every); if (d < 2.6) this.harm(1, b.x); }
    } else if (b.k === 3) {
      if (b.off > 0) { b.st = 'dark'; return; } if (b.st === 'dark') { wait(1.4); say('on'); if (d < 3) this.vx = -9; } else if (ready) { set('aim', 0.8); b.aim = this.x; say('breath'); } else if (b.st === 'aim' && b.left <= 0) { wait(every); say('gush'); this.bolts.push({ x: b.aim, left: 0.01, hurt: 0, done: false }); if (Math.abs(this.x - b.aim) < 1.5 && this.y < g + 2.6) this.harm(B.hurt, b.aim); } if (d < 2.1 && b.st !== 'dark' && b.t < 1.1) this.harm(1, b.x);
    } else {
      // The rain itself: first it drinks the water away, then it blows, at last it can only be untied from above with an empty umbrella.
      const low = b.st === 'low', tx = b.phase === 2 ? f.x + 11 : Math.max(f.x + 3, Math.min(f.to - 3, low ? b.x : this.x)), ty = g + (low ? 0.7 : b.phase === 2 ? 7 : 4.6); b.x += (tx - b.x) * Math.min(1, dt * 0.9); b.y += (ty - b.y) * Math.min(1, dt * 3.2); const drop = (n: number): void => { say('gush'); this.bolts.push({ x: b.aim, left: 0.01, hurt: 0, done: false }); if (Math.abs(this.x - b.aim) < 1.7) this.harm(n, b.aim); };
      if (b.phase < 2) { if (ready) { b.aim = this.x; if (b.phase === 0 && Math.floor(this.t / 9) % 2) set('suck', 1.6); else set('aim', 1); say('breath'); } else if (b.st === 'suck') { this.water = Math.max(0, this.water - 1.2 * dt); if (b.left <= 0) { set('low', 2.6); say('low'); } } else if (b.st === 'aim' && b.left <= 0) { drop(B.hurt); set('low', b.phase ? 3 : 2.6); } else if (low && b.left <= 0) wait(every); }
      else if (ready) { set('lift', 5.5); say('lift'); } else if (b.st === 'lift') { if (this.y > g + 5.2 && d < 2.6) { b.hp -= 47; this.tell('untie', b.x, b.y, Math.max(0, Math.ceil(b.hp / 47))); wait(2.6); if (b.hp <= 0) this.win(); } else if (b.left <= 0) { b.aim = this.x; set('aim', 1); } } else if (b.st === 'aim' && b.left <= 0) { drop(2); wait(1.4); }
    }
  }
}
/** The same road without rain. Where a boss stood, its neighbours now sit in the sun. */
export function road(i: number, sunny: boolean): Level { const l = LEVELS[i]; if (!sunny || l.boss === undefined) return l; return { zone: l.zone, rain: false, road: '6 e a16 s 4 u1 e a16 g6 3 a16 3', foes: LEVELS[i - 1].foes }; }
export { LEVELS };
