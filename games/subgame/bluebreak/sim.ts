// Bluebreak, the rules: planes, shots, machines, bullets, things to pick up. Knows neither screen nor sound, so that
// check-stages.mjs can fly whole stages with it. It is stepped 60 times a second; what happened stands in `events`.

import { Bullets, OWN, type Extra } from './bullets';
import { ATTACKS, SHOTS, type Kind, type Stage, type Wave, type Way } from './stages';

export const STEP = 1 / 60;
/** Half the width and height of the field. */
export const FW = 360, FH = 680;
export type Level = 0 | 1 | 2;
/** Everybody flies at this level; the others are for check-stages.mjs. */
export const LEVEL: Level = 1;
/** What a level does: number of bullets, their speed, seconds between attacks, life of the machines. */
const COUNT = [0.62, 1, 1.3], SPEED = [0.8, 1, 1.14], WAIT = [1.45, 1, 0.84], TOUGH = [0.8, 1, 1.12];
/** Planes at the start, the one in the air among them. */
export const PLANES = [4, 3, 3];
export const BOTTLES = 3, MOST_BOTTLES = 5, MOST_POWER = 5;
/** Half the width of a plane that can be hit, and how close a bullet has to pass to count as a close call. */
export const HEART = 5, CLOSE = 30;
/** Seconds one may still open a bottle after being hit. */
const LATE = 0.12;
export type Badge = 0 | 1 | 2;

export interface Plane {
  id: number; x: number; y: number;
  /** In the air; false while it is being replaced or there is none left. */
  up: boolean;
  lives: number; bottles: number; badge: Badge; power: number;
  /** Seconds in which nothing can hurt it. */
  safe: number;
  back: number; doom: number; fire: number;
  /** How far it leans, -1 to 1. */
  lean: number;
  meter: number;
}
export interface Hand { x: number; y: number; dx: number; dy: number; slow: boolean; bomb: boolean }
export const STILL: Hand = { x: 0, y: 0, dx: 0, dy: 0, slow: false, bomb: false };

export interface Foe {
  id: number; kind: string; def: Kind; x: number; y: number; hp: number; full: number; age: number; r: number;
  way: Way; x0: number; y0: number; side: number; hold: number; gift: string;
  wait: number; shots: number; angle: number; spin: number; alive: boolean;
  /** Seconds since it was last hit. */
  sore: number;
  /** For the big ones: where it is going, and how fast. */
  tx: number; ty: number; pace: number;
}
export interface Item { id: number; what: string; x: number; y: number; vx: number; vy: number; age: number; alive: boolean }
export interface Happening { k: string; x: number; y: number; what?: string; n?: number }
/** An attack of a big machine: gives the seconds to wait until it goes on. */
export type Attack = (s: Sim, f: Foe) => Generator<number, void, unknown>;

export class Sim {
  readonly stage: number; readonly plan: Stage; readonly level: Level;
  t = 0;
  planes: Plane[] = [];
  readonly shots = new Bullets(300);
  readonly bullets = new Bullets(1400);
  foes: Foe[] = [];
  items: Item[] = [];
  events: Happening[] = [];
  score = 0; suns = 0; grazes = 0; losses = 0; downed = 0; opened = 0;
  state: 'waves' | 'warn' | 'boss' | 'fall' | 'clear' | 'lost' = 'waves';
  /** Seconds in this state. */
  since = 0;
  boss: Foe | null = null;
  phase = 0;
  /** Seconds until the big machine gives up this part of its shell by itself. */
  left = 0;
  /** The wave of a bottle: where it began and how wide it is now. */
  wave: { x: number; y: number; r: number } | null = null;
  private next = 0;
  private waves: Wave[];
  private queue: { at: number; wave: Wave; i: number }[] = [];
  private later: { at: number; fn: () => void }[] = [];
  private runs: { gen: Generator<number, void, unknown>; wait: number }[] = [];
  private ids = 1;
  private seed: number;

  constructor(stage: number, plan: Stage, level: Level, planes: Partial<Plane>[], seed: number, from = 0) {
    this.stage = stage; this.plan = plan; this.level = level; this.seed = seed >>> 0 || 1;
    this.planes = planes.map((p, i) => ({ id: i, x: planes.length > 1 ? (i ? 110 : -110) : 0, y: -FH - 60, up: true, lives: PLANES[level], bottles: BOTTLES, badge: i ? 1 : 0, power: 1, safe: 2.2, back: 0, doom: 0, fire: 0, lean: 0, meter: 0, ...p }) as Plane);
    this.waves = plan.waves;
    this.t = from;
    while (this.next < this.waves.length && this.waves[this.next].at < from) this.next++;
  }

  // ───────── Tools of the attacks ─────────
  random(): number { let t = (this.seed = (this.seed + 0x6d2b79f5) >>> 0); t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  range(a: number, b: number): number { return a + this.random() * (b - a); }
  /** The plane an attack at this place is meant for. */
  prey(x: number, y: number): Plane {
    let best = this.planes[0], far = 1e9;
    for (const p of this.planes) if (p.up) { const d = Math.hypot(p.x - x, p.y - y); if (d < far) { far = d; best = p; } }
    return best;
  }
  aim(x: number, y: number): number { const p = this.prey(x, y); return Math.atan2(p.y - y, p.x - x); }
  /** One bullet. */
  one(look: number, x: number, y: number, angle: number, speed: number, more?: Extra): void {
    const k = SPEED[this.level];
    this.bullets.add(look, x, y, angle, speed * k, more?.to !== undefined ? { ...more, to: more.to * k } : more);
  }
  /** `n` bullets evenly around, the first at `from`. */
  ring(look: number, x: number, y: number, n: number, speed: number, from = 0, more?: Extra): void {
    const m = Math.max(3, Math.round(n * COUNT[this.level]));
    for (let i = 0; i < m; i++) this.one(look, x, y, from + (i / m) * Math.PI * 2, speed, more);
  }
  /** `n` bullets over `arc` radians around `angle`. */
  fan(look: number, x: number, y: number, angle: number, n: number, arc: number, speed: number, more?: Extra): void {
    const m = Math.max(1, n < 4 ? n : Math.round(n * COUNT[this.level]));
    for (let i = 0; i < m; i++) this.one(look, x, y, angle + (m > 1 ? (i / (m - 1) - 0.5) * arc : 0), speed, more);
  }
  /** `n` bullets one behind the other. */
  row(look: number, x: number, y: number, angle: number, n: number, slow: number, fast: number, more?: Extra): void {
    const m = Math.max(2, Math.round(n * COUNT[this.level]));
    for (let i = 0; i < m; i++) this.one(look, x, y, angle, slow + ((fast - slow) * i) / (m - 1), more);
  }
  after(seconds: number, fn: () => void): void { this.later.push({ at: this.t + seconds, fn: fn }); }
  tell(k: string, x = 0, y = 0, what?: string, n?: number): void { this.events.push({ k: k, x: x, y: y, what: what, n: n }); }
  get two(): boolean { return this.planes.length > 1; }

  // ───────── One step ─────────
  step(hands: Hand[]): void {
    const dt = STEP;
    this.t += dt; this.since += dt;
    if (this.later.length) { const due = this.later.filter((l) => l.at <= this.t); if (due.length) { this.later = this.later.filter((l) => l.at > this.t); for (const l of due) l.fn(); } }
    this.planes.forEach((p, i) => this.fly(p, hands[i] ?? STILL, dt));
    this.course(dt);
    for (const f of this.foes) this.move(f, dt);
    this.steer(dt);
    this.shots.step(dt, FW + 20, FH + 20);
    this.bullets.step(dt, FW + 46, FH + 46);
    this.strike();
    this.sweep(dt);
    this.pick(dt);
    this.hurt(dt);
    if (this.foes.some((f) => !f.alive)) this.foes = this.foes.filter((f) => f.alive);
    if (this.items.some((f) => !f.alive)) this.items = this.items.filter((f) => f.alive);
  }

  private fly(p: Plane, h: Hand, dt: number): void {
    if (p.back > 0) {
      p.back -= dt;
      if (p.back <= 0) { p.up = true; p.x = this.two ? (p.id ? 110 : -110) : 0; p.y = -FH - 60; p.safe = 3; }
      return;
    }
    if (!p.up) return;
    p.safe = Math.max(0, p.safe - dt);
    // A new plane comes in from below by itself.
    if (p.y < -FH + 150 && p.safe > 1.6) p.y += 330 * dt;
    const v = h.slow ? 210 : 430, l = Math.max(1, Math.hypot(h.x, h.y)), far = Math.hypot(h.dx, h.dy), k = far > 40 ? 40 / far : 1;
    const mx = (h.x / l) * v * dt + h.dx * k, my = (h.y / l) * v * dt + h.dy * k;
    p.x = Math.max(-FW + 26, Math.min(FW - 26, p.x + mx));
    if (p.y > -FH + 60 || my > 0) p.y = Math.min(FH - 110, p.y + my);
    if (p.safe <= 1.6 || p.y >= -FH + 150) p.y = Math.max(-FH + 60, p.y);
    p.lean += (Math.max(-1, Math.min(1, mx / 5)) - p.lean) * 0.18;
    if (h.bomb) this.open(p);
    p.fire -= dt;
    if (p.fire <= 0 && this.state !== 'clear' && this.state !== 'fall') { p.fire += 0.1; if (p.fire < 0) p.fire = 0; this.shoot(p); }
  }

  /** Damage of the own shots, by the colour of their picture on the sheet. */
  static readonly HARM = [1, 0.62, 0.8, 1];
  private shoot(p: Plane): void {
    const up = Math.PI / 2, n = p.power, y = p.y + 40, s = this.shots;
    if (p.badge === 0) { const c = n + 1; for (let i = 0; i < c; i++) { const o = i - (c - 1) / 2; s.add(OWN, p.x + o * 13, y - Math.abs(o) * 7, up, 1150); } }
    else if (p.badge === 1) { const c = n + 2; for (let i = 0; i < c; i++) { const o = i - (c - 1) / 2; s.add(OWN + 2, p.x + o * 7, y - Math.abs(o) * 4, up - o * 0.115, 1000); } }
    else {
      s.add(OWN, p.x - 8, y, up, 1100); if (n > 2) s.add(OWN, p.x + 8, y, up, 1100);
      const c = Math.ceil((n + 2) / 2);
      for (let i = 0; i < c; i++) { const o = i % 2 ? 1 : -1; s.add(OWN + 1, p.x + o * 30, y - 24, up - o * (0.45 + 0.3 * (i >> 1)), 760); }
    }
    this.tell('shot', p.x, p.y);
  }
  /** The swallows turn towards the nearest machine. */
  private steer(dt: number): void {
    const s = this.shots;
    for (let i = 0; i < s.top; i++) {
      if (!s.on[i] || s.look[i] !== OWN + 1) continue;
      let best: Foe | null = null, far = 520 * 520;
      for (const f of this.foes) { if (f.y > FH - 20) continue; const dx = f.x - s.x[i], dy = f.y - s.y[i], d = dx * dx + dy * dy; if (d < far) { far = d; best = f; } }
      if (!best) continue;
      let d = Math.atan2(best.y - s.y[i], best.x - s.x[i]) - s.angle[i];
      d = Math.atan2(Math.sin(d), Math.cos(d));
      const a = (s.angle[i] += Math.max(-7 * dt, Math.min(7 * dt, d)));
      s.vx[i] = Math.cos(a) * s.speed[i]; s.vy[i] = Math.sin(a) * s.speed[i];
    }
  }

  // ───────── The course of a stage ─────────
  private go(state: Sim['state']): void { this.state = state; this.since = 0; }
  private course(dt: number): void {
    if (this.state === 'waves') {
      while (this.next < this.waves.length && this.waves[this.next].at <= this.t) { const w = this.waves[this.next++]; for (let i = 0; i < (w.n ?? 1); i++) this.queue.push({ at: w.at + i * (w.gap ?? 0.4), wave: w, i: i }); }
      const due = this.queue.filter((q) => q.at <= this.t);
      if (due.length) { this.queue = this.queue.filter((q) => q.at > this.t); for (const q of due) this.enter(q.wave, q.i); }
      if (this.t >= this.plan.until && !this.queue.length) { this.go('warn'); this.tell('warn'); }
    } else if (this.state === 'warn') {
      if (this.since > 2.6) { this.go('boss'); this.big(); }
    } else if (this.state === 'boss') this.command(dt);
    else if (this.state === 'fall') {
      const b = this.boss!;
      b.y -= 26 * dt;
      if (this.since > 2.2) { b.alive = false; this.go('clear'); this.tell('clear', b.x, b.y); }
    }
  }
  private enter(w: Wave, i: number): void {
    const def = this.plan.kinds[w.kind], side = w.side ?? (w.x < 0 ? 1 : -1), odd = w.mirror && i % 2 ? -1 : 1;
    const x = (w.x + (w.dx ?? 0) * i) * odd;
    this.foes.push({
      id: this.ids++, kind: w.kind, def: def, x: x, y: w.way === 'arc' ? (w.y ?? 420) : FH + 70, hp: def.hp * TOUGH[this.level] * (this.two ? 1.6 : 1), full: def.hp, age: 0, r: def.r,
      way: w.way, x0: x, y0: (w.y ?? 380) + (w.dy ?? 0) * i, side: side * odd, hold: w.hold ?? 6, gift: i === (w.n ?? 1) - 1 ? w.gift ?? '' : '',
      wait: (def.first ?? 1) + (i % 3) * 0.17, shots: 0, angle: 0, spin: 0, alive: true, sore: 9, tx: 0, ty: 0, pace: 1,
    });
  }
  private move(f: Foe, dt: number): void {
    f.age += dt; f.sore += dt;
    if (f === this.boss) { const k = 1 - Math.pow(0.12, dt * f.pace); f.x += (f.tx - f.x) * k; f.y += (f.ty - f.y) * k; return; }
    const v = f.def.speed;
    if (f.way === 'fall') { f.y -= v * dt; f.x = f.x0 + Math.sin(f.age * 1.5) * 46 * f.side; }
    else if (f.way === 'drop') f.y -= v * dt;
    else if (f.way === 'dive') { f.y -= (f.age < 1.1 ? v : v * Math.min(2.6, 1 + (f.age - 1.1) * 2)) * dt; if (f.age > 0.7 && f.y > 0) f.x += Math.max(-110 * dt, Math.min(110 * dt, this.prey(f.x, f.y).x - f.x)); }
    else if (f.way === 'arc') { f.x += f.side * v * 1.35 * dt; f.y = f.y0 - 130 * Math.sin(Math.min(1, Math.abs(f.x - f.x0) / 820) * Math.PI); }
    else if (f.age < f.hold) { f.y += (f.y0 - f.y) * (1 - Math.pow(0.05, dt)); f.x = f.x0 + Math.sin(f.age * 0.9) * 26 * f.side; }
    else { f.y += Math.min(320, (f.age - f.hold) * 200) * dt; }
    if (f.y < -FH - 80 || f.y > FH + 130 || f.x < -FW - 130 || f.x > FW + 130) { f.alive = false; return; }
    // Machines that are low, or right on top of a plane, hold their fire: nobody is shot from behind or at arm's length.
    const shot = SHOTS[f.kind];
    if (!shot || this.state === 'fall' || this.state === 'clear') return;
    f.wait -= dt;
    if (f.wait > 0) return;
    if (f.y < -160 || f.y > FH - 30 || Math.abs(f.x) > FW - 6) { f.wait = 0.1; return; }
    const p = this.prey(f.x, f.y);
    if (Math.hypot(p.x - f.x, p.y - f.y) < 150) { f.wait = 0.2; return; }
    if (f.def.times && f.shots >= f.def.times) return;
    shot(this, f);
    f.shots++; f.wait += (f.def.every ?? 2) * WAIT[this.level];
    if ((f.def.every ?? 2) > 0.7) this.tell('spray', f.x, f.y);
  }

  // ───────── The big machine ─────────
  private big(): void {
    const def = this.plan.boss;
    this.foes.push(this.boss = { id: this.ids++, kind: 'boss' + this.stage, def: { hp: 1, r: def.r, speed: 0, points: 20000 }, x: 0, y: FH + 260, hp: 1, full: 1, age: 0, r: def.r, way: 'hover', x0: 0, y0: 0, side: 1, hold: 0, gift: '', wait: 0, shots: 0, angle: 0, spin: 0, alive: true, sore: 9, tx: 0, ty: 380, pace: 0.9 });
    this.phase = -1;
    this.shed(2.4);
  }
  /** The next part of the shell. */
  private shed(pause: number): void {
    const b = this.boss!, def = this.plan.boss.phases[++this.phase];
    this.runs = [];
    if (!def) { this.fell(); return; }
    b.full = b.hp = def.hp * TOUGH[this.level] * (this.two ? 1.6 : 1);
    b.pace = 1; b.tx = 0; b.ty = 380;
    this.left = 48 + pause;
    this.runs = def.attacks.map(([name, ...n], i) => ({ gen: ATTACKS[name](...n)(this, b), wait: pause + i * 0.4 }));
  }
  private command(dt: number): void {
    this.left -= dt;
    for (const r of this.runs) { r.wait -= dt; while (r.wait <= 0) { const n = r.gen.next(); if (n.done) { r.wait = 1e9; break; } r.wait += Math.max(STEP, n.value * WAIT[this.level]); } }
    if (this.left <= 0) { this.wipe(); this.tell('shift', this.boss!.x, this.boss!.y); this.shed(1.5); }
  }
  private fell(): void {
    const b = this.boss!;
    this.wipe(); this.later = [];
    this.downed++; this.score += 20000 * this.stage;
    for (const f of this.foes) if (f !== b) this.kill(f);
    for (let i = 0; i < 26; i++) this.give('sun', b.x + this.range(-150, 150), b.y + this.range(-110, 110));
    this.tell('fall', b.x, b.y);
    this.go('fall');
  }
  /** Every bullet turns into a little sun, or into nothing when there are many. */
  private wipe(x = 0, y = 0, r = 1e9): void {
    const b = this.bullets;
    for (let i = 0; i < b.top; i++) if (b.on[i] && (b.x[i] - x) ** 2 + (b.y[i] - y) ** 2 < r * r) { this.tell('melt', b.x[i], b.y[i]); if (this.random() < 0.12 && this.items.length < 70) this.give('sun', b.x[i], b.y[i]); this.score += 10; b.drop(i); }
  }

  // ───────── Hits ─────────
  private strike(): void {
    const s = this.shots;
    for (const f of this.foes) {
      if (!f.alive || f.y > FH + 20 || (f === this.boss && this.state !== 'boss')) continue;
      const boss = f === this.boss, r = f.r + 10, r2 = r * r;
      let harm = 0, x = 0, y = 0;
      for (let i = 0; i < s.top; i++) {
        if (!s.on[i]) continue;
        const dx = s.x[i] - f.x, dy = s.y[i] - f.y;
        if (dx * dx + dy * dy > r2) continue;
        harm += Sim.HARM[s.look[i] - OWN]; x = s.x[i]; y = s.y[i]; s.drop(i);
      }
      if (!harm) continue;
      this.score += Math.round(harm * 10);
      this.tell('hit', x, y);
      // While the shell closes again the machine takes little.
      this.harm(f, boss && this.runs[0]?.wait > 0.9 && this.left > 47 ? harm * 0.2 : harm);
    }
  }
  private harm(f: Foe, n: number): void {
    f.hp -= n; f.sore = 0;
    if (f.hp > 0) return;
    if (f !== this.boss) { this.kill(f); return; }
    if (this.state !== 'boss') return;
    this.wipe();
    this.score += 5000 * this.stage;
    if (this.phase + 1 < this.plan.boss.phases.length) { this.tell('shift', f.x, f.y); this.give(this.phase % 2 ? 'bomb' : 'badge', f.x, f.y - 60); }
    for (let i = 0; i < 10; i++) this.give('sun', f.x + this.range(-120, 120), f.y + this.range(-80, 80));
    this.shed(1.7);
  }
  private kill(f: Foe): void {
    f.alive = false; this.downed++;
    this.score += f.def.points;
    this.tell(f.full > 100 ? 'crash' : 'pop', f.x, f.y, f.kind, f.def.points);
    for (let i = 0; i < Math.min(9, 1 + Math.floor(f.full / 9)); i++) this.give('sun', f.x + this.range(-24, 24), f.y + this.range(-24, 24));
    if (f.gift) this.give(f.gift, f.x, f.y);
  }
  private hurt(dt: number): void {
    for (const p of this.planes) {
      if (!p.up) continue;
      if (p.doom > 0) { p.doom -= dt; if (p.doom <= 0) this.lose(p); continue; }
      if (this.state === 'fall' || this.state === 'clear') continue;
      let hit = this.bullets.touch(p.x, p.y, HEART, CLOSE, (i) => { this.grazes++; this.score += 50; this.fill(p, 0.45); this.tell('graze', this.bullets.x[i], this.bullets.y[i]); }) >= 0;
      if (!hit) for (const f of this.foes) if ((f.x - p.x) ** 2 + (f.y - p.y) ** 2 < (f.r * 0.62 + HEART) ** 2) { hit = true; break; }
      if (!hit || p.safe > 0) continue;
      // Easy: a bottle opens by itself.
      if (this.level === 0 && p.bottles > 0) this.open(p); else p.doom = LATE;
    }
  }
  private lose(p: Plane): void {
    p.up = false; p.doom = 0; p.lives--; this.losses++;
    this.tell('ouch', p.x, p.y, '', p.id);
    this.wipe(p.x, p.y, 260);
    if (p.lives > 0) { p.back = 1; p.power = Math.max(1, p.power - 1); p.bottles = Math.max(p.bottles, 2); this.give('badge', p.x, Math.max(-200, p.y + 160)); }
    else if (!this.planes.some((q) => q.up || q.back > 0)) { this.go('lost'); this.tell('over'); }
  }

  // ───────── Bottles and gifts ─────────
  open(p: Plane): void {
    if (p.bottles <= 0 || this.wave || !p.up || this.state === 'fall' || this.state === 'clear') return;
    p.bottles--; p.doom = 0; p.safe = Math.max(p.safe, 2.6); this.opened++;
    this.wave = { x: p.x, y: p.y, r: 30 };
    this.tell('bomb', p.x, p.y);
  }
  private sweep(dt: number): void {
    const w = this.wave;
    if (!w) return;
    const old = w.r;
    w.r += 1500 * dt;
    this.wipe(w.x, w.y, w.r);
    for (const f of this.foes) { const d = Math.hypot(f.x - w.x, f.y - w.y); if (f.alive && d >= old - 30 && d < w.r) this.harm(f, f === this.boss ? 90 : 70); }
    if (w.r > 1500) this.wave = null;
  }
  fill(p: Plane, n: number): void {
    p.meter += n;
    if (p.meter < 100) return;
    p.meter -= 100;
    if (p.bottles < MOST_BOTTLES) p.bottles++; else this.score += 10000;
    this.tell('gift', p.x, p.y);
  }
  private badges = 0;
  give(what: string, x: number, y: number): void {
    const a = this.range(0.6, 2.5), sun = what === 'sun';
    if (what === 'badge') what = ['it-needle', 'it-fan', 'it-seek'][(this.badges++ + this.stage) % 3]; else if (!sun) what = 'it-' + what;
    this.items.push({ id: this.ids++, what: what, x: Math.max(-FW + 40, Math.min(FW - 40, x)), y: y, vx: sun ? Math.cos(a) * 60 : x > 0 ? -70 : 70, vy: sun ? Math.sin(a) * 110 : 40, age: 0, alive: true });
  }
  private pick(dt: number): void {
    for (const it of this.items) {
      it.age += dt;
      const sun = it.what === 'sun', p = this.prey(it.x, it.y), dx = p.x - it.x, dy = p.y - it.y, d = Math.hypot(dx, dy);
      if (p.up && (d < (sun ? 130 : 84) || this.state === 'fall' || this.state === 'clear')) { const v = 520 * dt; it.x += (dx / (d || 1)) * Math.min(v, d); it.y += (dy / (d || 1)) * Math.min(v, d); }
      else {
        it.vy = Math.max(sun ? -150 : -85, it.vy - 170 * dt);
        it.x += it.vx * dt; it.y += it.vy * dt;
        if (sun) it.vx *= 0.98;
        if (Math.abs(it.x) > FW - 34) { it.vx = -it.vx; it.x = Math.sign(it.x) * (FW - 34); }
      }
      if (it.y < -FH - 40) it.alive = false;
      else if (p.up && d < 34) { it.alive = false; this.take(p, it); }
    }
  }
  private take(p: Plane, it: Item): void {
    this.score += it.what === 'sun' ? 100 : 1000;
    if (it.what === 'sun') { this.suns++; this.fill(p, 1.3); this.tell('sun', it.x, it.y); return; }
    if (it.what === 'it-bomb') { if (p.bottles < MOST_BOTTLES) p.bottles++; else this.score += 10000; this.tell('gift', p.x, p.y); return; }
    if (it.what === 'it-heart') { p.lives++; this.tell('gift', p.x, p.y); return; }
    const badge = ['it-needle', 'it-fan', 'it-seek'].indexOf(it.what) as Badge;
    if (p.power === MOST_POWER && badge === p.badge) this.score += 4000;
    p.power = Math.min(MOST_POWER, p.power + 1);
    p.badge = badge;
    this.tell('power', p.x, p.y);
  }
}
