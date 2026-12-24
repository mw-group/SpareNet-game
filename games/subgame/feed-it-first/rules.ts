// Feed It First without any drawing: roads, beasts, rice balls, charms, one walk (Walk) and one clearing (Fight).
// Metres and seconds. x to the right, y toward the player; a clearing is W wide and H deep.

export const W = 10.4, H = 11.4;
export type BeastId = 'lump' | 'goat' | 'hog' | 'bear' | 'thief' | 'king';
export type Move = 'leap' | 'lane' | 'slam';
export interface Beast { id: BeastId; hp: number; hurt: number; rate: number; speed: number; tell: number; r: number; moves: Move[] }
export const BEASTS: Record<BeastId, Beast> = {
  lump: { id: 'lump', hp: 7, hurt: 1, rate: 0.9, speed: 1.5, tell: 0.62, r: 0.62, moves: ['leap'] },
  goat: { id: 'goat', hp: 6, hurt: 1, rate: 1.15, speed: 2.1, tell: 0.56, r: 0.56, moves: ['lane'] },
  hog: { id: 'hog', hp: 9, hurt: 1, rate: 1, speed: 1.7, tell: 0.7, r: 0.58, moves: ['lane'] },
  bear: { id: 'bear', hp: 13, hurt: 2, rate: 0.6, speed: 1.6, tell: 0.86, r: 0.74, moves: ['slam'] },
  thief: { id: 'thief', hp: 6, hurt: 1, rate: 1.3, speed: 3.1, tell: 0.46, r: 0.5, moves: ['lane'] },
  king: { id: 'king', hp: 20, hurt: 2, rate: 0.8, speed: 1.7, tell: 0.78, r: 0.86, moves: ['leap', 'lane', 'slam'] },
};
export const BEAST_IDS: BeastId[] = ['lump', 'goat', 'hog', 'bear', 'thief', 'king'];
/** Horns for a thin one, a round one, a rounder one, a full one. */
export const HORNS = [1, 4, 8, 13];
export const FULL = 3;

export type RiceId = 'plum' | 'salmon' | 'kelp' | 'chili';
export const RICES: RiceId[] = ['plum', 'salmon', 'kelp', 'chili'];
/** The road that has to be walked before a rice ball is on the shelf. */
export const RICE_FROM: Record<RiceId, number> = { plum: 0, salmon: 2, kelp: 3, chili: 4 };
export type CharmId = 'pestle' | 'gulp' | 'coat' | 'stuffed' | 'clogs' | 'tea' | 'lunch' | 'back' | 'abacus' | 'grind';
export const CHARMS: CharmId[] = ['pestle', 'gulp', 'coat', 'stuffed', 'clogs', 'tea', 'lunch', 'back', 'abacus', 'grind'];
export const CHARM_PRICE = 6, CHARM_STEP = 3;

export type Ground = 'grass' | 'cedars' | 'slope' | 'brook' | 'hay' | 'bridge' | 'lamps' | 'mud' | 'bamboo' | 'ring';
export const GROUNDS: Ground[] = ['grass', 'cedars', 'slope', 'brook', 'hay', 'bridge', 'lamps', 'mud', 'bamboo'];
export interface Thing { x: number; y: number; r: number; kind: 'tree' | 'hay' | 'lamp' | 'bamboo'; lit?: boolean }
export const THINGS: Record<Ground, [number, number, number, Thing['kind']][]> = {
  grass: [], slope: [], brook: [], mud: [], ring: [], bridge: [],
  cedars: [[2.6, 4.4, 0.5, 'tree'], [7.9, 6.6, 0.5, 'tree']],
  hay: [[2.5, 6.9, 0.85, 'hay'], [7.9, 5.2, 0.85, 'hay']],
  lamps: [[2.2, 3.4, 0.34, 'lamp'], [8.2, 3.4, 0.34, 'lamp'], [2.2, 8.2, 0.34, 'lamp'], [8.2, 8.2, 0.34, 'lamp']],
  bamboo: [[1.5, 4.6, 0.6, 'bamboo'], [8.9, 7.2, 0.6, 'bamboo'], [5.2, 2.2, 0.6, 'bamboo']],
};
/** Water and mud: a band across the clearing. */
export const BAND: Partial<Record<Ground, [number, number]>> = { brook: [5.0, 7.0], mud: [3.2, 8.2] };
/** The bridge is narrower than every other clearing. */
export const SIDE = 2.3;

export interface Road { n: number; gate: number; kings: number[]; beasts: BeastId[]; rice: number; toll?: { after: number; n: number } }
export const ROADS: Road[] = [
  { n: 8, gate: 16, kings: [8], beasts: ['lump', 'goat'], rice: 6 },
  { n: 10, gate: 24, kings: [10], beasts: ['lump', 'goat', 'hog'], rice: 6 },
  { n: 12, gate: 26, kings: [8, 12], beasts: ['lump', 'goat', 'hog', 'bear'], rice: 7 },
  { n: 14, gate: 38, kings: [8, 14], beasts: ['lump', 'goat', 'hog', 'bear', 'thief'], rice: 7, toll: { after: 7, n: 12 } },
  { n: 16, gate: 46, kings: [8, 16], beasts: ['goat', 'hog', 'bear', 'thief'], rice: 8, toll: { after: 8, n: 18 } },
  { n: 20, gate: 54, kings: [8, 14, 20], beasts: ['goat', 'hog', 'bear', 'thief'], rice: 8, toll: { after: 10, n: 21 } },
];
/** After every fourth clearing there is a tea house, but none just before the end. */
export const teaAfter = (r: Road, at: number): boolean => at % 4 === 0 && at <= r.n - 2;
export const EXTRA_MOST = 4;

// ───────── Chance that can be repeated ─────────
export class Dice {
  s: number;
  constructor(seed: number) { this.s = seed >>> 0 || 1; }
  next(): number { this.s = (this.s + 0x6d2b79f5) >>> 0; let t = this.s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  pick<T>(l: T[]): T { return l[Math.floor(this.next() * l.length)]; }
  mix<T>(l: T[]): T[] { const a = [...l]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(this.next() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
}

// ───────── One walk ─────────
export interface Walk {
  road: number; at: number; hearts: number; most: number; rice: number; kind: RiceId; horns: number; paid: number; charms: CharmId[];
  order: BeastId[]; grounds: Ground[]; teas: number; seed: number; ate: number; extra: number; got: number;
}
export function begin(road: number, kind: RiceId, charm: CharmId | null, extra: number, seed: number): Walk {
  const r = ROADS[road], d = new Dice(seed), plain = r.n - r.kings.length, pool: BeastId[] = [];
  // As many of each kind as of any other, give or take one; only the order is chance, and nobody comes three times running.
  const kinds = d.mix(r.beasts); for (let i = 0; i < plain; i++) pool.push(kinds[i % kinds.length]);
  let bag = d.mix(pool); for (let q = 0; q < 30 && bag.some((b, i) => i > 1 && b === bag[i - 1] && b === bag[i - 2]); q++) bag = d.mix(pool);
  if (road === 0) { const i = bag.indexOf('lump'); [bag[0], bag[i]] = [bag[i], bag[0]]; const j = bag.lastIndexOf('lump'); if (j > 1) [bag[1], bag[j]] = [bag[j], bag[1]]; }
  let g = d.mix(GROUNDS); const order: BeastId[] = [], grounds: Ground[] = [];
  for (let i = 1; i <= r.n; i++) {
    if (r.kings.includes(i)) { order.push('king'); grounds.push('ring'); continue; }
    order.push(bag.shift()!); if (!g.length) g = d.mix(GROUNDS); grounds.push(road === 0 && i < 3 ? 'grass' : g.shift()!);
  }
  const w: Walk = { road, at: 0, hearts: 6 + road, most: 6 + road, rice: r.rice + extra, kind, horns: 0, paid: 0, charms: [], order, grounds, teas: 0, seed, ate: 0, extra, got: 0 };
  if (charm) take(w, charm);
  return w;
}
export const has = (w: Walk, c: CharmId): number => w.charms.filter((x) => x === c).length;
export function take(w: Walk, c: CharmId): void { w.charms.push(c); if (c === 'coat') { w.most += 2; w.hearts += 2; } if (c === 'lunch') w.rice += 2; }
export const heals = (w: Walk): number => (w.kind === 'salmon' ? 4 : 2) + (has(w, 'tea') ? 1 : 0);
/** What still has to be handed over from here on, the small gate counted in. */
export const owed = (w: Walk): number => Math.max(0, ROADS[w.road].gate - w.paid);
export const priceNow = (w: Walk): number => CHARM_PRICE + CHARM_STEP * w.teas;
/** Three charms on the tea house's shelf; a pestle may come three times. */
export const shelf = (w: Walk): CharmId[] => { const d = new Dice(w.seed + 977 * (w.teas + 1)); return d.mix(CHARMS.filter((c) => (c === 'pestle' ? has(w, c) < 3 : !has(w, c)))).slice(0, 3); };
export function rest(w: Walk): { hearts: number; rice: number } { const h = Math.min(w.most - w.hearts, has(w, 'tea') ? 3 : 1), n = 3 + (has(w, 'lunch') ? 1 : 0); w.hearts += h; w.rice += n; return { hearts: h, rice: n }; }
export const hornsFor = (w: Walk, id: BeastId, fat: number): number => (HORNS[fat] + (w.kind === 'chili' ? fat : 0) + (fat >= 2 && has(w, 'abacus') ? 2 : 0)) * (id === 'king' ? 2 : 1);
export const lifeOf = (w: Walk, id: BeastId, fat: number, at = w.at): number => BEASTS[id].hp * (1 + 0.45 * fat) * (1 + 0.045 * at) * (1 + 0.05 * w.road);
export const blow = (w: Walk, fat: number): number => 2 + 0.6 * has(w, 'pestle') + (fat >= 2 && has(w, 'grind') ? 1.1 : 0);
export const hitsFor = (w: Walk, id: BeastId, fat: number): number => Math.ceil(lifeOf(w, id, fat) / blow(w, fat) - 1e-6);
export const painOf = (id: BeastId, fat: number): number => BEASTS[id].hurt + (fat === FULL && id !== 'bear' ? 1 : 0);

// ───────── One clearing ─────────
export const HERO = { speed: 3.7, r: 0.34, reach: 1.0, swing: 0.7, land: 0.27, roll: 0.45, chew: 1 };
export type Mood = 'yawn' | 'eat' | 'walk' | 'tell' | 'go' | 'rest' | 'sit' | 'done';
export interface Plan { move: Move; x: number; y: number; dx: number; dy: number; len: number; r: number; locked: boolean }
export type News = { kind: 'fed' | 'start' | 'hit' | 'miss' | 'hurt' | 'land' | 'dash' | 'slam' | 'bump' | 'ate' | 'roll' | 'tell' | 'lamp' | 'won' | 'lost' | 'swing' | 'nope'; n?: number; x?: number; y?: number };

const hypot = Math.hypot, clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Fight {
  readonly w: Walk; readonly id: BeastId; readonly b: Beast; readonly ground: Ground; readonly things: Thing[]; readonly dice: Dice;
  // The one with the mallet
  x = W / 2; y = H - 2.1; face = -Math.PI / 2; doing: 'free' | 'swing' | 'roll' | 'chew' = 'free'; busy = 0; safe = 0; struck = false; dx = 0; dy = 0; walking = false; pushX = 0; pushY = 0;
  // The beast
  bx = W / 2; by = 3.6; look = Math.PI / 2; fat = 0; life = 0; full = 0; mood: Mood = 'yawn'; t = 0; plan: Plan | null = null; gap = 1; twice = 0; turn = 0; side = 1; hops = 0;
  on = false; over: 'won' | 'lost' | null = null; time = 0; lost = 0; news: News[] = [];

  constructor(w: Walk) {
    this.w = w; this.id = w.order[w.at]; this.b = BEASTS[this.id]; this.ground = w.grounds[w.at]; this.dice = new Dice(w.seed + 31 * (w.at + 1));
    this.things = THINGS[this.ground].map(([x, y, r, kind]) => ({ x, y, r, kind })); this.weigh(); this.turn = Math.floor(this.dice.next() * 3);
  }
  get r(): number { return this.b.r * (1 + 0.2 * this.fat); }
  get hits(): number { return hitsFor(this.w, this.id, this.fat); }
  get horns(): number { return hornsFor(this.w, this.id, this.fat); }
  private weigh(): void { this.full = this.life = lifeOf(this.w, this.id, this.fat); }
  /** Rice balls the next bite costs: with the right charm the third one is free. */
  get bite(): number { return this.fat === 2 && has(this.w, 'gulp') ? 0 : 1; }
  feed(): boolean {
    if (this.on || this.over || this.fat >= FULL || this.w.rice < this.bite || this.mood === 'eat') { this.news.push({ kind: 'nope' }); return false; }
    this.w.rice -= this.bite; this.fat++; this.weigh(); this.mood = 'eat'; this.t = 0; this.news.push({ kind: 'fed', n: this.fat }); return true;
  }
  /** Swings the mallet at the beast; the first blow opens the fight. */
  hit(): void {
    if (this.over || this.busy > 0.12 || this.doing === 'chew') return;
    this.doing = 'swing'; this.busy = HERO.swing; this.struck = false; this.aim(); this.news.push({ kind: 'swing' });
  }
  private aim(): void { this.face = Math.atan2(this.by - this.y, this.bx - this.x); }
  roll(ix: number, iy: number): void {
    if (this.over || this.doing === 'roll' || (this.doing === 'swing' && !this.struck)) return;
    const l = hypot(ix, iy); if (l < 0.2) { this.aim(); ix = -Math.cos(this.face); iy = -Math.sin(this.face); } else { ix /= l; iy /= l; }
    this.doing = 'roll'; this.busy = HERO.roll; this.dx = ix; this.dy = iy; this.safe = Math.max(this.safe, 0.32 + (has(this.w, 'clogs') ? 0.14 : 0)); this.news.push({ kind: 'roll' });
  }
  eat(): boolean {
    if (this.over || this.doing === 'chew' || this.doing === 'roll' || this.w.rice < 1 || this.w.hearts >= this.w.most) { this.news.push({ kind: 'nope' }); return false; }
    this.doing = 'chew'; this.busy = HERO.chew; return true;
  }
  /** Where nobody can walk: the edge, trees, hay, lamps. */
  private inside(x: number, y: number, r: number, beast: boolean): [number, number, boolean] {
    const s = this.ground === 'bridge' ? SIDE : 0, a = clamp(x, s + r, W - s - r), b = clamp(y, r + 0.5, H - r); let hit = a !== x || b !== y; x = a; y = b;
    for (const q of this.things) { const R = q.r + r + (beast && q.kind === 'lamp' && q.lit ? 1.5 : 0), d = hypot(x - q.x, y - q.y); if (d < R) { const u = d || 1; x = q.x + ((x - q.x) / u) * R; y = q.y + ((y - q.y) / u) * R; hit = true; } }
    return [x, y, hit];
  }
  /** How quickly somebody gets on here. */
  private pace(y: number, dy: number): number { const b = BAND[this.ground]; if (this.ground === 'brook' && b && y > b[0] && y < b[1]) return 0.7; if (this.ground === 'slope') return dy > 0.3 ? 1.2 : 1; return 1; }

  step(dt: number, ix: number, iy: number): void {
    if (this.over) { this.t += dt; return; }
    this.time += this.on ? dt : 0; this.safe = Math.max(0, this.safe - dt);
    this.hero(dt, ix, iy); if (this.over) return; this.beast(dt);
  }
  private hero(dt: number, ix: number, iy: number): void {
    const l = hypot(ix, iy); this.walking = false; let vx = 0, vy = 0;
    if (this.busy > 0) this.busy -= dt;
    if (this.doing === 'swing') {
      const d = hypot(this.bx - this.x, this.by - this.y), reach = HERO.reach + this.r;
      if (!this.struck && d > reach - 0.25 && d < reach + 1.1) { vx = Math.cos(this.face) * 4.6; vy = Math.sin(this.face) * 4.6; }
      if (!this.struck && this.busy <= HERO.swing - HERO.land) {
        this.struck = true;
        for (const q of this.things) if (q.kind === 'lamp' && !q.lit && hypot(q.x - this.x, q.y - this.y) < 1.3 && d > reach) { q.lit = true; this.news.push({ kind: 'lamp', x: q.x, y: q.y }); }
        if (d <= reach + 0.08 && this.mood !== 'eat') this.wound(); else this.news.push({ kind: 'miss' });
      }
      if (this.over) return; if (this.busy <= 0) this.doing = 'free';
    } else if (this.doing === 'roll') { const v = 5.9; vx = this.dx * v; vy = this.dy * v; if (this.busy <= 0) this.doing = 'free'; }
    else if (this.doing === 'chew') { if (this.busy <= 0) { this.doing = 'free'; const h = Math.min(heals(this.w), this.w.most - this.w.hearts); this.w.rice--; this.w.ate++; this.w.hearts += h; this.news.push({ kind: 'ate', n: h }); } }
    else if (l > 0.15) { const k = Math.min(1, l) / l; vx = ix * k * HERO.speed; vy = iy * k * HERO.speed; this.face = Math.atan2(iy, ix); this.walking = true; }
    const p = this.pace(this.y, vy); this.x += vx * p * dt + this.pushX * dt; this.y += vy * p * dt + this.pushY * dt; this.pushX *= Math.exp(-dt * 7); this.pushY *= Math.exp(-dt * 7);
    // Around the beast, not through it, unless it flies overhead.
    const d = hypot(this.x - this.bx, this.y - this.by), R = this.r * 0.8 + HERO.r; if (d < R && this.doing !== 'roll' && !(this.mood === 'go' && this.plan)) { const u = d || 1; this.x = this.bx + ((this.x - this.bx) / u) * R; this.y = this.by + ((this.y - this.by) / u) * R; }
    [this.x, this.y] = this.inside(this.x, this.y, HERO.r, false);
  }
  private wound(): void {
    if (!this.on) { this.on = true; this.gap = 0.55; if (this.mood === 'yawn') this.mood = 'walk'; this.news.push({ kind: 'start' }); }
    this.life -= blow(this.w, this.fat); this.news.push({ kind: 'hit', n: Math.max(0, Math.ceil(this.life / blow(this.w, this.fat) - 1e-6)) });
    if (this.life <= 1e-6) { this.mood = 'done'; this.t = 0; this.plan = null; this.over = 'won'; if (this.fat === FULL && has(this.w, 'back')) this.w.rice++; this.news.push({ kind: 'won', n: this.horns }); }
  }
  private hurt(px: number, py: number): void {
    if (this.safe > 0 || this.over) return; const n = Math.min(this.w.hearts, painOf(this.id, this.fat)), d = hypot(this.x - px, this.y - py) || 1;
    this.w.hearts -= n; this.lost += n; this.safe = 1.1; this.doing = 'free'; this.busy = 0; this.pushX = ((this.x - px) / d) * 9; this.pushY = ((this.y - py) / d) * 9; this.news.push({ kind: 'hurt', n });
    if (this.w.hearts <= 0) { this.over = 'lost'; this.news.push({ kind: 'lost' }); }
  }
  private get slow(): number { return this.w.kind === 'kelp' && this.fat > 0 ? 0.8 : 1; }
  private beast(dt: number): void {
    this.t += dt; const dx = this.x - this.bx, dy = this.y - this.by, d = hypot(dx, dy) || 1, b = this.b, w = this.w;
    if (this.mood === 'eat') { if (this.t > 0.7) { this.mood = 'yawn'; this.t = 0; } return; }
    if (this.mood === 'yawn' || this.mood === 'done') return;
    if (this.mood === 'sit') { if (this.t > 2) { this.mood = 'walk'; this.t = 0; this.gap = 0.3; } return; }
    if (this.mood === 'rest') { if (this.t > this.pause()) { this.mood = 'walk'; this.t = 0; } return; }
    if (this.mood === 'walk') {
      const v = b.speed * this.slow * (1 - 0.06 * this.fat) * this.pace(this.by, dy) * (this.fat === FULL && this.pace(this.by, 0) < 1 ? 0.8 : 1); let vx = 0, vy = 0;
      const next = this.nextMove(), near = next === 'slam' ? 1.7 + this.r * 0.4 : next === 'leap' ? 3 : 3.2;
      if (this.id === 'thief') { // round and round, until it is behind
        const a = Math.atan2(-dy, -dx) + this.side * 0.9, tx = this.x + Math.cos(a) * 2.9, ty = this.y + Math.sin(a) * 2.9, e = hypot(tx - this.bx, ty - this.by) || 1; vx = ((tx - this.bx) / e) * v; vy = ((ty - this.by) / e) * v;
      } else if (d > near) { vx = (dx / d) * v; vy = (dy / d) * v; } else if (d < near - 1.2) { vx = (-dx / d) * v * 0.5; vy = (-dy / d) * v * 0.5; }
      const [nx, ny, stop] = this.inside(this.bx + vx * dt, this.by + vy * dt, this.r, true); if (stop && this.id === 'thief') this.side = -this.side; this.bx = nx; this.by = ny; this.look = Math.atan2(dy, dx);
      this.gap -= dt; if (this.gap <= 0 && d < (next === 'slam' ? 2.5 + this.r * 0.4 : 6.5)) this.tell(next); return;
    }
    const p = this.plan!;
    if (this.mood === 'tell') {
      const long = this.tellTime();
      if (!p.locked) { this.aimAt(p); if (this.t > long * 0.58) p.locked = true; }
      if (this.t >= long) { this.mood = 'go'; this.t = 0; this.hops = 0; this.news.push({ kind: p.move === 'lane' ? 'dash' : p.move === 'slam' ? 'slam' : 'dash' }); } return;
    }
    // On its way
    if (p.move === 'leap') { const T = 0.36, k = Math.min(1, this.t / T), sx = p.x - p.dx, sy = p.y - p.dy; [this.bx, this.by] = this.inside(sx + p.dx * k, sy + p.dy * k, this.r * 0.7, false); if (k >= 1) { this.news.push({ kind: 'land', x: this.bx, y: this.by }); if (hypot(this.x - p.x, this.y - p.y) < p.r + 0.1) this.hurt(this.bx, this.by); this.done(); } return; }
    if (p.move === 'slam') { if (this.t > 0.16) { this.news.push({ kind: 'land', x: p.x, y: p.y }); if (hypot(this.x - p.x, this.y - p.y) < p.r + 0.1) this.hurt(this.bx, this.by); this.done(); } return; }
    const v = 10.5 * (this.slow < 1 ? 0.88 : 1), step = v * dt, ox = this.bx, oy = this.by; const [nx, ny, stop] = this.inside(ox + p.dx * step, oy + p.dy * step, this.r * 0.75, true); this.bx = nx; this.by = ny; this.hops += step;
    if (hypot(this.x - nx, this.y - ny) < p.r + 0.12) this.hurt(nx - p.dx, ny - p.dy); if (this.over) return;
    if (stop) { const q = this.things.find((a) => hypot(a.x - nx, a.y - ny) < a.r + this.r + 0.15); this.news.push({ kind: 'bump', x: nx, y: ny });
      if (q?.kind === 'tree') { this.mood = 'sit'; this.t = 0; this.twice = 0; this.plan = null; return; }
      if (q?.kind === 'bamboo') { const c = ((nx - q.x) * p.dx + (ny - q.y) * p.dy) / (hypot(nx - q.x, ny - q.y) || 1); if (c < 0) { const ux = (nx - q.x) / hypot(nx - q.x, ny - q.y), uy = (ny - q.y) / hypot(nx - q.x, ny - q.y); p.dx -= 2 * c * ux; p.dy -= 2 * c * uy; p.len = Math.min(p.len, this.hops + 3); if (this.hops < p.len) return; } }
      this.done(); return; }
    if (this.hops >= p.len) this.done();
    void w;
  }
  private nextMove(): Move { return this.b.moves[this.turn % this.b.moves.length]; }
  /** How long it stands there afterwards, open to the mallet. */
  private pause(): number { return (this.twice > 0 ? 0.12 : 0.84 + 0.2 * this.fat) / (this.slow < 1 ? 0.9 : 1); }
  tellTime(): number { return ((this.b.tell + 0.1 * this.fat) * (this.id === 'hog' && this.twice === 0 && this.hops > 0 ? 1.08 : 1)) / this.slow; }
  private tell(move: Move): void { const p: Plan = { move, x: 0, y: 0, dx: 1, dy: 0, len: 0, r: 0, locked: false }; this.plan = p; this.aimAt(p); this.mood = 'tell'; this.t = 0; if (this.id === 'hog') this.twice = 1; this.news.push({ kind: 'tell' }); }
  private aimAt(p: Plan): void {
    const dx = this.x - this.bx, dy = this.y - this.by, d = hypot(dx, dy) || 1, f = this.fat, big = this.id === 'king' ? 1.12 : 1; this.look = Math.atan2(dy, dx);
    if (p.move === 'leap') { const l = Math.min(d, 5.2); p.r = (0.95 + 0.17 * f) * big; p.dx = (dx / d) * l; p.dy = (dy / d) * l; p.x = this.bx + p.dx; p.y = this.by + p.dy; }
    else if (p.move === 'slam') { p.r = (1.35 + 0.13 * f) * big; p.dx = dx / d; p.dy = dy / d; const l = Math.min(d, 1.5 + this.r * 0.4); p.x = this.bx + p.dx * l; p.y = this.by + p.dy * l; }
    else { p.r = this.r * 0.8; p.dx = dx / d; p.dy = dy / d; p.x = this.bx; p.y = this.by; p.len = Math.min(d + 1.6, 7) + 0.35 * f + (this.id === 'goat' ? 0.4 * f : 0) + (this.ground === 'mud' ? 2 : 0); if (this.id === 'thief') p.len = Math.min(p.len, 5); }
  }
  private done(): void {
    this.plan = null; this.t = 0; const rate = this.b.rate * (1 + 0.06 * this.fat) * (this.w.kind === 'chili' && this.fat ? 1.2 : 1) * (this.fat >= 1 && has(this.w, 'stuffed') ? 0.72 : 1);
    if (this.id === 'hog' && this.twice > 0) { this.twice = 0; this.hops = 1; const p: Plan = { move: 'lane', x: 0, y: 0, dx: 1, dy: 0, len: 0, r: 0, locked: false }; this.plan = p; this.aimAt(p); this.mood = 'tell'; this.news.push({ kind: 'tell' }); return; }
    this.mood = 'rest'; this.twice = 0; this.hops = 0; this.turn++; this.gap = (0.95 / rate) * (0.8 + 0.4 * this.dice.next()); if (this.dice.next() < 0.4) this.side = -this.side;
  }
}
