// Twelve stretches of water crossed on stilts, without any drawing. Lengths in metres, times in seconds.
// How tall you are is how many joints of bamboo are under each foot: that is life, reach and trouble at once.

export type BeastId = 'frog' | 'heron' | 'turtle' | 'gnat' | 'croc';
export const BEAST_IDS: BeastId[] = ['frog', 'heron', 'turtle', 'gnat', 'croc'];
export const JOINT = 0.7, BODY = 1.5, TALLEST = 7, STONE = 4, LONG = 14, STEP = STONE + LONG;

/** `hp` blows of strength 1; `every`: seconds between two attacks when it is neither keen nor bored. */
export interface Beast { hp: number; armour: number; every: number; tell: number; go: number; rest: number; far: number; pace: number; reach: number; keen: number[] }
export const BEASTS: Record<BeastId, Beast> = {
  // keen[h]: how much oftener it attacks somebody h joints tall
  frog: { hp: 5, armour: 0, every: 1.9, tell: 0.55, go: 0.36, rest: 0.55, far: 2.1, pace: 1.3, reach: 0.85, keen: [3, 3, 2, 0.9, 0.4, 0.22, 0.2, 0.2] },
  heron: { hp: 6, armour: 0, every: 1.9, tell: 0.62, go: 0.16, rest: 0.6, far: 2, pace: 1, reach: 2.9, keen: [0.1, 0.1, 0.2, 0.8, 1.6, 2, 2.2, 2.4] },
  turtle: { hp: 5, armour: 1.3, every: 3.2, tell: 0.8, go: 1.1, rest: 0.8, far: 3, pace: 0.6, reach: 0.75, keen: [1, 1, 1, 1, 1, 1, 1, 1] },
  gnat: { hp: 5, armour: 0, every: 2.1, tell: 0.5, go: 0.34, rest: 0.4, far: 1.8, pace: 2, reach: 0.8, keen: [1, 1, 1, 1, 1, 1, 1, 1] },
  croc: { hp: 16, armour: 0, every: 1.9, tell: 0.9, go: 0.22, rest: 0.8, far: 2.2, pace: 1, reach: 3.3, keen: [3, 3, 2, 0.9, 0.4, 0.22, 0.2, 0.2] },
};
/** One stretch between two stones: at least `min` joints for the depth, at most `max` under what hangs there. */
export interface Part { min: number; max: number; beasts: BeastId[]; canes: number }
const LETTER: Record<string, BeastId> = { f: 'frog', h: 'heron', t: 'turtle', g: 'gnat', c: 'croc' };
const parts = (s: string): Part[] => s.split(' ').map((p) => { const m = /^(\d)(?:-(\d))?([fhtgc]*)(\+*)$/.exec(p); if (!m) throw new Error('part ' + p); return { min: +m[1], max: m[2] ? +m[2] : TALLEST, beasts: [...m[3]].map((c) => LETTER[c]), canes: m[4].length }; });
export type Roof = 'willow' | 'bridge' | 'vine';
/** `rush`: how much oftener everything attacks here. */
export interface Water { n: number; rush: number; joints: number; sun: number; flag: number; roof: Roof; parts: Part[] }
const water = (n: number, rush: number, joints: number, sun: number, flag: number, roof: Roof, s: string): Water => ({ n, rush, joints, sun, flag, roof, parts: parts(s) });
export const WATERS: Water[] = [
  water(1, 1.5, 4, 80, 6, 'willow', '1f 1f 2f+ 2f+ 2f 1f'),
  water(2, 1.6, 4, 95, 5, 'bridge', '1-2f 3+ 2 1f 1-2f 1-2f 3f'),
  water(3, 3, 4, 100, 5, 'willow', '1f 2f 1h 3-4f+ 1h 1-2f 2-4+'),
  water(4, 2, 4, 130, 3, 'vine', '1-2ff 2 1g+ 1f+ 1f+ 2 2g 1-1ff'),
  water(5, 1.7, 5, 130, 7, 'willow', '1f 1h+ 2h 3-4t 2t 1t+ 4f+ 2f+'),
  water(6, 1.7, 5, 165, 5, 'bridge', '1tg+ 2gh+ 3g+ 4th 4ht 2-2g+ 1t+ 3g+ 3h'),
  water(7, 2.8, 5, 125, 7, 'vine', '1f 2-4f+ 4+ 3-3tg+ 3-4t+ 3-3f+ 3-4f+ 4f 5f'),
  water(8, 1.6, 5, 175, 5, 'willow', '1-2h+ 2-4hg+ 2-4t 3-4h+ 1-1f+ 3-4tg 3-4hg 3-4th 2 3+'),
  water(9, 3.2, 5, 140, 8, 'bridge', '1tf 5fh+ 1+ 1f+ 3-3t+ 3h+ 1t+ 3-3+ 2hf 1-3+'),
  water(10, 3.4, 5, 150, 8, 'vine', '1g+ 2-4+ 1tg+ 3+ 3-4+ 2-3tf+ 1g 3-4g+ 3hg 3-4ff+ 2fh+'),
  water(11, 2, 5, 195, 9, 'willow', '1ch 1-2c+ 4c 4c+ 5hf 2c 3hf+ 3-3tt+ 5hf+ 1c++ 5c'),
  water(12, 1.4, 5, 235, 10, 'bridge', '1-1g+ 3-4cc+ 6tc+ 6g+ 6fc 2-4g+ 1-2f+ 3-4t+ 5cf+ 3-4fg+ 1-2g+ 2fg+ 3c+ 4+'),
];

/** What the town gives for joints of bamboo. */
export type GearId = 'soles' | 'light' | 'rings' | 'basket';
export const GEAR: Record<GearId, number[]> = { soles: [8, 16, 24], light: [0, 14], rings: [12, 16, 24], basket: [12] };
export type Gear = Record<GearId, number>;
export const NO_GEAR: Gear = { soles: 0, light: 0, rings: 0, basket: 0 };
export const packMost = (g: Gear): number => 3 + (g.basket ? 2 : 0);
/** Being tall slows: 0 on the water, less with light bamboo. */
const weight = (h: number, g: Gear): number => (h - 1) * (1 - 0.4 * g.light);
export const POWER = [0, 1, 1.4, 1.8, 2.3, 2.9, 3.4, 4];
export const paceOf = (h: number, g: Gear): number => 3.3 - 0.21 * weight(h, g);
export const kickOf = (h: number, g: Gear): { at: number; free: number; long: number; reach: number; power: number } => ({ at: 0.13 + 0.022 * weight(h, g), free: 0.2 + 0.07 * weight(h, g), long: 0.52 + 0.11 * weight(h, g), reach: 2.3 + 0.1 * h, power: POWER[h] + 0.28 * g.rings });
export const stepOf = (h: number, g: Gear): { wait: number; long: number; safe: number; far: number } => ({ wait: 0.022 * weight(h, g), long: 0.36 + 0.03 * weight(h, g), safe: 0.4 - 0.022 * weight(h, g) + 0.045 * g.soles, far: 2.1 - 0.1 * weight(h, g) });
export const blow = (id: BeastId, h: number, g: Gear): number => { const p = kickOf(h, g).power; if (id === 'turtle') return Math.max(0.5, p - BEASTS.turtle.armour); return id === 'gnat' && h < 3 ? p * 0.45 : p; };
/** From this height on a heron's beak takes two joints at once. */
export const HIGH = 4;
export const FIX = 0.7, SHOAL = 14, SAFE = 0.9;
/** After lost tries everybody gets more sun and a spare joint or two. */
export const help = (fails: number): { sun: number; joints: number } => ({ sun: Math.min(45, fails * 15), joints: Math.min(2, fails) });

export interface Foe { id: BeastId; x: number; home: number; part: number; hp: number; most: number; mood: 'wait' | 'idle' | 'tell' | 'go' | 'rest' | 'sit'; t: number; cool: number; dir: number; from: number; to: number; aimed: boolean; done: boolean; pain: number }
export interface Cane { x: number; part: number; there: boolean }
export type News = 'kick' | 'hit' | 'weak' | 'sat' | 'step' | 'snap' | 'fall' | 'rise' | 'cane' | 'full' | 'join' | 'part' | 'low' | 'short' | 'shoal' | 'stone' | 'tell' | 'miss' | 'cry' | 'pass' | 'wait' | 'home' | 'lost' | 'dark' | 'enter';
export interface Told { what: News; x: number; n?: number; id?: BeastId }
export interface Wish { x: number; kick?: boolean; step?: boolean; add?: boolean; take?: boolean }

export class Wade {
  readonly water: Water; readonly gear: Gear; readonly most: number;
  x = 1.2; h: number; pack = 0; pile: number[]; face = 1; sun: number; readonly sunMost: number; time = 0;
  mood: 'walk' | 'kick' | 'step' | 'fix' | 'down' | 'home' | 'lost' = 'walk'; t = 0; safe = 0; private struck = false; private fixing = 0; private stepDir = 1; private waited = 0;
  foes: Foe[] = []; canes: Cane[] = []; news: Told[] = []; shoals = new Set<number>(); private lastTell = -9; private fly: { part: number; t: number } | null = null; private flown = new Set<number>(); target: Foe | null = null;
  kicks = 0; steps = 0; broken: number[] = []; private seen = -1; private readonly dice: () => number;
  constructor(w: Water, gear: Gear, dice: () => number, fails = 0) {
    this.dice = dice;
    this.water = w; this.gear = gear; this.most = packMost(gear); this.h = w.joints; this.pack = Math.min(this.most, help(fails).joints); this.sun = this.sunMost = w.sun + help(fails).sun; this.pile = w.parts.map(() => 0); this.pile.push(0);
    w.parts.forEach((p, i) => this.fill(p, i));
  }
  private fill(p: Part, i: number): void {
    const x0 = i * STEP + STONE; p.beasts.forEach((id, k) => { const x = x0 + LONG * (p.beasts.length > 1 ? 0.42 + 0.34 * k : 0.55); this.foes.push({ id, x, home: x, part: i, hp: BEASTS[id].hp, most: BEASTS[id].hp, mood: 'wait', t: 0, cool: 1, dir: -1, from: x, to: x, aimed: false, done: false, pain: 0 }); });
    for (let k = 0; k < p.canes; k++) this.canes.push({ x: x0 + (p.beasts.length ? LONG - 1.6 - k * 1.6 : LONG * 0.55 + k * 1.8), part: i, there: true });
  }
  /** For the night without an end. */
  grow(p: Part): void { this.water.parts.push(p); this.pile.push(0); this.fill(p, this.water.parts.length - 1); }
  tell(what: News, o: Omit<Told, 'what' | 'x'> & { x?: number } = {}): void { this.news.push({ what, x: o.x ?? this.x, ...o } as Told); }
  get total(): number { return this.h + this.pack; }
  /** The stone under the feet, or -1 out on the water. */
  get stone(): number { const i = Math.floor(this.x / STEP); return this.x - i * STEP <= STONE ? i : -1; }
  get part(): number { return Math.floor(this.x / STEP); }
  get end(): number { return this.water.parts.length * STEP; }
  get flying(): number { return this.fly ? this.fly.t : -1; }
  busy(i = this.part): Foe[] { return this.foes.filter((f) => f.part === i && f.mood !== 'sit'); }
  min(i: number): number { return this.shoals.has(i) ? 1 : this.water.parts[i]?.min ?? 1; }

  step(dt: number, w: Wish): void {
    if (this.mood === 'home' || this.mood === 'lost') return;
    this.time += dt; this.safe = Math.max(0, this.safe - dt); this.t += dt;
    if (this.mood !== 'down') { this.sun -= dt; if (this.sun <= 0) { this.sun = 0; this.mood = 'lost'; this.tell('dark'); this.tell('lost'); return; } }
    const g = this.gear, stone = this.stone;
    if (this.mood === 'walk') {
      if (stone >= 0 && w.add && this.canAdd()) { this.mood = 'fix'; this.t = 0; this.fixing = 1; }
      else if (stone >= 0 && w.take && this.h > 1) { this.mood = 'fix'; this.t = 0; this.fixing = -1; }
      else if (stone < 0 && w.step) this.startStep(w.x);
      else if (stone < 0 && w.kick) this.startKick();
      else this.walk(w.x, dt, 1);
    } else if (this.mood === 'kick') {
      const k = kickOf(this.h, g); if (!this.struck && this.t >= k.at) { this.struck = true; this.strike(k.reach); } if (this.struck && w.step && stone < 0 && this.t >= k.free) { this.startStep(w.x); return; } this.walk(w.x, dt, 0.25); if (this.t >= k.long) this.go('walk');
    } else if (this.mood === 'step') {
      const s = stepOf(this.h, g), q = this.t - s.wait; if (q >= 0 && q - dt < 0) this.safe = Math.max(this.safe, s.safe); if (q > 0) this.shift(this.stepDir * (s.far / s.long) * dt); if (q >= s.long + 0.06) this.go('walk');
    } else if (this.mood === 'fix') {
      if (this.t >= FIX) { const i = Math.max(0, stone); if (this.fixing > 0) { if (this.pack > 0) this.pack--; else this.pile[i]--; this.h++; this.tell('join', { n: this.h }); } else { this.h--; if (this.pack < this.most) this.pack++; else this.pile[i]++; this.tell('part', { n: this.h }); } this.go('walk'); }
    } else if (this.mood === 'down') {
      if (this.t >= 2.2) { const n = Math.min(2, this.pack); this.h = n; this.pack -= n; this.safe = 2; this.go('walk'); this.tell('rise', { n }); }
    }
    this.foeStep(dt); this.flight(dt);
  }
  private go(m: Wade['mood']): void { this.mood = m; this.t = 0; }
  canAdd(): boolean { return this.h < TALLEST && (this.pack > 0 || this.pile[Math.max(0, this.stone)] > 0); }
  private startKick(): void { this.go('kick'); this.struck = false; this.kicks++; const f = (this.target = this.nearest()); if (f) this.face = f.x >= this.x ? 1 : -1; this.tell('kick'); }
  private startStep(dir: number): void {
    this.steps++; let d = Math.abs(dir) > 0.3 ? Math.sign(dir) : 0;
    if (!d) { const a = this.busy().filter((f) => f.mood !== 'wait').sort((p, q) => Math.abs(p.x - this.x) - Math.abs(q.x - this.x))[0]; d = a ? (a.x > this.x ? -1 : 1) : this.face; const other = this.busy().some((f) => f !== a && Math.sign(f.x - this.x) === d && Math.abs(f.x - this.x) < 2.4); if ((other && a) || (a?.id === 'turtle' && (a.mood === 'go' || a.mood === 'tell'))) d = -d; }
    this.stepDir = d; this.go('step'); this.tell('step', { n: d });
  }
  nearest(): Foe | null { let best: Foe | null = null, v = 1e9; for (const f of this.busy()) { const d = Math.abs(f.x - this.x); if (d < v) { v = d; best = f; } } return best && v < 6 ? best : null; }
  private strike(reach: number): void {
    const f = this.nearest(); if (f && Math.abs(f.x - this.x) <= reach) {
      const d = blow(f.id, this.h, this.gear); f.hp -= d; f.pain = 0.25; if (f.mood === 'wait') { f.mood = 'idle'; f.cool = 0.5; } this.tell(d < 0.6 ? 'weak' : 'hit', { x: f.x, n: d, id: f.id });
      if (f.hp <= 0.001) { f.hp = 0; f.mood = 'sit'; f.t = 0; this.tell('sat', { x: f.x, id: f.id }); } else if (f.mood === 'idle') { f.x += (f.x >= this.x ? 1 : -1) * 0.25; f.cool += 0.12; } return;
    }
    const c = this.canes.find((q) => q.there && Math.abs(q.x - this.x) < 1.9); if (c) { if (this.pack >= this.most && this.h >= TALLEST) { this.tell('full'); return; } if (this.pack >= this.most) { this.tell('full'); return; } c.there = false; this.pack++; this.tell('cane', { x: c.x, n: this.pack }); return; }
    this.tell('miss');
  }
  private walk(x: number, dt: number, k: number): void { if (Math.abs(x) < 0.15) return; if (k === 1) this.face = x > 0 ? 1 : -1; const sunk = this.stone < 0 && this.h < this.min(this.part) ? 0.75 : 1; this.shift(Math.max(-1, Math.min(1, x)) * paceOf(this.h, this.gear) * k * sunk * dt); }
  private shift(d: number): void {
    const was = this.x, i = Math.floor(was / STEP); let x = Math.max(0.6, was + d);
    if (was <= i * STEP + STONE && x > i * STEP + STONE) { // Down from the stone
      const p = this.water.parts[i]; if (p) { if (this.h > p.max) { x = i * STEP + STONE - 0.01; this.once('low', p.max); } else { if (this.h < this.min(i)) { this.shoals.add(i); this.sun = Math.max(0.5, this.sun - SHOAL); this.tell('shoal', { n: p.min }); } if (this.seen < i) { this.seen = i; this.tell('enter', { n: i }); } } }
    }
    const next = (i + 1) * STEP; if (was < next && x >= next - 0.2 && this.busy(i).length) { x = next - 0.21; this.once('wait'); }
    if (was < next && x >= next && this.seen === i) { this.tell('stone', { n: i + 1 }); if (i + 1 >= this.water.parts.length) { this.x = x; this.mood = 'home'; this.t = 0; this.tell('home', { n: this.total }); return; } }
    this.x = x;
  }
  private once(what: News, n?: number): void { if (this.time - this.waited > 1.6) { this.waited = this.time; this.tell(what, { n }); } }
  private hurt(id?: BeastId): void {
    if (this.safe > 0 || this.mood === 'down' || this.mood === 'home') return;
    this.broken[this.part] = (this.broken[this.part] ?? 0) + 1; const n = id === 'heron' && this.h >= HIGH ? 2 : 1; this.h -= n; this.safe = SAFE; this.tell('snap', { n, id });
    if (this.h > 0) { if (this.mood === 'kick') this.go('walk'); return; }
    if (this.pack > 0) { this.go('down'); this.tell('fall'); for (const f of this.busy()) { if (f.mood !== 'wait') { f.mood = 'idle'; f.cool = 3; f.x = Math.max(this.part * STEP + STONE + 1, Math.min((this.part + 1) * STEP - 1, f.x + (f.x >= this.x ? 2.2 : -2.2))); } } } else { this.h = 0; this.mood = 'lost'; this.t = 0; this.tell('fall'); this.tell('lost'); }
  }
  private foeStep(dt: number): void {
    const dry = this.stone >= 0, i = this.part, x0 = i * STEP + STONE + 0.6, x1 = (i + 1) * STEP - 0.6;
    for (const f of this.foes) {
      f.pain = Math.max(0, f.pain - dt); if (f.mood === 'sit') { f.t += dt; continue; } if (f.part !== i && f.part !== i - 1) continue;
      const b = BEASTS[f.id], dx = this.x - f.x, far = Math.abs(dx); f.t += dt;
      if (f.mood === 'wait') { if (!dry && f.part === i && far < 5.6) { f.mood = 'idle'; f.t = 0; f.cool = 0.75 + 0.5 * this.dice(); } continue; }
      if (dry || f.part !== i) { f.hp = Math.min(f.most, f.hp + dt); if (f.mood !== 'idle') { f.mood = 'idle'; f.t = 0; } f.x += Math.sign(f.home - f.x) * Math.min(Math.abs(f.home - f.x), dt); continue; }
      if (f.mood === 'idle') {
        f.dir = dx > 0 ? 1 : -1; if (far > b.far + 0.3) f.x += f.dir * b.pace * dt; else if (far < b.far - 0.7) f.x -= f.dir * b.pace * 0.8 * dt; f.x = Math.max(x0, Math.min(x1, f.x));
        f.cool -= dt * this.water.rush * b.keen[Math.max(0, this.h)]; if (f.cool <= 0 && this.mood !== 'down' && far < b.far + 1.4 && this.time - this.lastTell > 1.15) { f.mood = 'tell'; f.t = 0; f.aimed = false; f.done = false; this.lastTell = this.time; this.tell('tell', { x: f.x, id: f.id }); }
      } else if (f.mood === 'tell') {
        if (!f.aimed) { f.dir = dx > 0 ? 1 : -1; f.to = this.x; } if (f.t > b.tell * 0.45) f.aimed = true;
        if (f.t >= b.tell) { f.mood = 'go'; f.t = 0; f.from = f.x; if (f.id === 'turtle') f.to = Math.max(x0, Math.min(x1, f.x + f.dir * 6)); if (f.id === 'frog' || f.id === 'gnat') f.to = Math.max(x0, Math.min(x1, f.to)); }
      } else if (f.mood === 'go') {
        const k = Math.min(1, f.t / b.go);
        if (f.id === 'turtle') { f.x = f.from + (f.to - f.from) * k; if (!f.done && Math.abs(this.x - f.x) < b.reach && this.safe <= 0) { f.done = true; this.hurt(f.id); } }
        else if (f.id === 'frog' || f.id === 'gnat') { f.x = f.from + (f.to - f.from) * k; if (k >= 1 && !f.done) { f.done = true; if (Math.abs(this.x - f.x) < b.reach) this.hurt(f.id); } }
        else if (k >= 1 && !f.done) { f.done = true; const a = (this.x - f.x) * f.dir; if (a > -0.4 && a < b.reach) this.hurt(f.id); }
        if (k >= 1) { f.mood = 'rest'; f.t = 0; if (f.id === 'gnat') f.dir = -f.dir; }
      } else if (f.mood === 'rest' && f.t >= b.rest) { f.mood = 'idle'; f.t = 0; f.cool = b.every * (0.75 + 0.5 * this.dice()); }
    }
  }
  /** Where nobody sits and nothing grows a heron flies over once; it cries first. */
  private flight(dt: number): void {
    const i = this.part, p = this.water.parts[i]; if (!this.fly && p && !p.beasts.length && !p.canes && this.stone < 0 && !this.flown.has(i) && this.x > i * STEP + STONE + 4) { this.flown.add(i); this.fly = { part: i, t: 0 }; this.tell('cry'); }
    if (this.fly) { const was = this.fly.t; this.fly.t += dt; if (was < 1.25 && this.fly.t >= 1.25) { if (this.h >= 3 && this.stone < 0) { if (this.safe > 0) this.tell('pass'); else this.hurt('heron'); } else this.tell('pass'); } if (this.fly.t > 2.4) this.fly = null; }
  }
}

/** One more stretch for the night after the parade: the further, the fuller. */
export function nightPart(i: number, dice: () => number): Part {
  const ids: BeastId[] = ['frog', 'heron', 'turtle', 'gnat'], n = i < 2 ? 1 : dice() < Math.min(0.75, 0.2 + i * 0.05) ? 2 : 1, beasts: BeastId[] = []; for (let k = 0; k < n; k++) beasts.push(i > 6 && dice() < 0.18 ? 'croc' : ids[Math.floor(dice() * 4)]);
  const min = 1 + Math.floor(dice() * Math.min(5, 1.5 + i * 0.4)), max = dice() < 0.4 ? Math.min(TALLEST, min + Math.floor(dice() * 2.2)) : TALLEST; return { min, max: max < 5 ? max : TALLEST, beasts, canes: dice() < 0.62 ? 1 : 0 };
}
export const NIGHT_SUN = 60, NIGHT_MORE = 13;
