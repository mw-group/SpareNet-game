// Last One Lays the Road, the rules: a ring of twelve blocks, four cars, and whoever comes last changes the road. No pictures.
// A place on the road is `u` in blocks from the finish line and `x` in pixels from the middle, right (inside) positive.

export const KINDS = ['plain', 'plank', 'mud', 'door', 'ice', 'ramp', 'spring', 'log', 'pool', 'hurdle', 'tunnel', 'belt'] as const;
export type Kind = typeof KINDS[number];
export type Card = Kind | 'swap' | 'seal';
/** 0 fast (rabbit), 1 grip (bear), 2 bounce (frog), 3 plain (goose). */
export type Make = 0 | 1 | 2 | 3;
export const RING = 12, EDGE = 50, CORNERS = [2, 4, 8, 10];
/** Seconds for a block, by car. */
export const TIME: Record<Kind, [number, number, number, number]> = { plain: [1.2, 1.2, 1.2, 1.2], plank: [0.9, 1.12, 1.12, 1.05], mud: [1.66, 1.36, 1.72, 1.6], door: [1.29, 1.6, 1.6, 1.5], ice: [1.45, 1.13, 1.42, 1.35], ramp: [1.44, 1.41, 1.24, 1.35], spring: [1.28, 1.25, 1.1, 1.2], log: [1.02, 0.92, 1.04, 1], pool: [1.5, 1.25, 1.55, 1.45], hurdle: [1.58, 1.55, 1.4, 1.5], tunnel: [1.2, 1.2, 1.2, 1.2], belt: [1, 1, 1, 1] };
/** Small corrections, found by check.mjs, so that every car wins about as often. */
export const SPEED = [1.012, 1, 0.989, 1.003];
export const BACK = [1.75, 1.85, 1.85, 1.75];
export function dice(seed: number): () => number { let s = (seed * 2654435761) >>> 0 || 7; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

/** One block of the road. `by` is who laid it, `line` where it is best to drive, `back` a belt that runs against you. */
export interface Block { kind: Kind; by: number; line: number; back: boolean; seal: number; left: number; lap: number }
export const block = (kind: Kind = 'plain', by = -1, line = 0, lap = 0): Block => ({ kind: kind, by: by, line: line, back: false, seal: 0, left: kind === 'tunnel' ? 1 : 0, lap: lap });
export interface Parts { motor: number; wheel: number; leg: number; lamp: number }
export const NONE: Parts = { motor: 0, wheel: 0, leg: 0, lamp: 0 };
export interface Entry { who: number; make: Make; human: number; rating: number; parts: Parts; own?: Card[]; paint?: number }
export interface Car extends Entry { u: number; lap: number; x: number; vx: number; v: number; air: number; airT: number; flying: boolean; wait: number; hold: number; passed: number; under: number; toU: number; go: number; crossed: number; done: number; laps: number[]; laid: number; flags: { at: number; used: boolean }[]; free: number; worst: number; place: number; bad: number; ice: number; jumpCool: number; ai: { x: number; t: number; jump: number; miss: boolean } }
export interface Input { steer: number; jump: boolean }
export type News = { kind: 'hop' | 'land' | 'bump' | 'door' | 'stuck' | 'bar' | 'splash' | 'spring' | 'tunnel' | 'out' | 'cross' | 'lay' | 'go' | 'over' | 'flag' | 'wobble' | 'mud'; car: number; n?: number };
export interface Pick { card: Card; at: number; to?: number }

export class Race {
  road: Block[]; cars: Car[]; lap = 0; readonly laps: number; t = 0; phase: 'run' | 'lay' | 'over' = 'run'; news: News[] = []; layer = -1; second = -1; cards: Card[] = []; order: number[] = []; history: Kind[][] = []; who: number[][] = []; cost: Map<number, number> = new Map(); private r: () => number; private lastLayer = -1; readonly deck: Card[]; slope = false; private from = 0;
  constructor(cars: Entry[], laps: number, deck: Card[], seed: number, road?: Block[], slope = false) {
    this.r = dice(seed); this.laps = laps; this.deck = deck; this.slope = slope; this.road = road ?? Array.from({ length: RING }, () => block()); this.cars = cars.map((c, i) => this.car(c, i)); this.order = this.cars.map((_, i) => i); this.keep(); this.line(this.cars.map((_, i) => i * 0.18));
  }
  random(): number { return this.r(); }
  private car(e: Entry, i: number): Car { return { ...e, u: 0, lap: 0, x: 0, vx: 0, v: 0, air: 0, airT: 0, flying: false, wait: 0, hold: 0, passed: -1, under: 0, toU: 0, go: 0, crossed: 0, done: 0, laps: [], laid: 0, flags: [], free: -1, worst: i, place: i, bad: 0, ice: 0, jumpCool: 0, ai: { x: 0, t: 0, jump: 0, miss: false } }; }
  private keep(): void { this.history.push(this.road.map((b) => b.kind)); this.who.push(this.road.map((b) => b.by)); }
  static corner(i: number): boolean { return CORNERS.includes(i); }
  /** Puts the cars at the line, one behind the other; each leaves after its own gap. */
  private line(gaps: number[]): void { this.from = this.t; this.order.forEach((c, i) => { const q = this.cars[c]; q.u = 0.62 - i * 0.2; q.x = i % 2 ? 30 : -30; q.v = 0; q.vx = 0; q.air = 0; q.under = 0; q.wait = 0; q.hold = 0; q.passed = -1; q.go = Math.max(0, gaps[i] - i * 0.2 * 1.2); }); }
  /** How fast a car would like to be here, blocks a second. */
  private want(c: Car, i: number, frac: number): number {
    const b = this.road[i], m = c.make, free = c.free === i, k: Kind = free ? 'plain' : b.kind; let s = TIME[k][m]; const dull = 1 - 0.09 * c.parts.wheel;
    if (k === 'mud' || k === 'ice' || k === 'pool') s = 1.2 + (s - 1.2) * (s > 1.2 ? dull : 1); if (k === 'mud' && Math.abs(c.x - b.line) < 17) s *= 0.84; if (k === 'plank' && Math.abs(c.x) > 26) s *= 1.1; if (k === 'log') s = Math.abs(c.x) < 21 ? s : 1.65; if (k === 'belt' && b.back) s = BACK[m]; if (k === 'hurdle' || k === 'door') s = frac < 0.5 ? 1.15 : c.bad > 0 ? Math.max(0.5, (TIME[k][m] - 0.55) * 2) : 1.1; if (k === 'ramp') s = frac < 0.45 ? 1.2 : TIME.ramp[m];
    const inside = Race.corner(i) ? 1 + 0.13 * c.x / EDGE : 1; const tow = this.tow(c) ? 1.06 : 1; return inside * tow * SPEED[m] * (1 + (c.rating - 100) * 0.0008) * (1 + 0.013 * c.parts.motor) * (this.slope && i > 5 && i < 11 ? 1.1 : 1) / s;
  }
  /** Close behind another car it goes easier: that is how one gets past. */
  tow(c: Car): boolean { return this.cars.some((o) => o !== c && !o.crossed && o.under <= 0 && o.u - c.u > 0.22 && o.u - c.u < 1); }
  step(dt: number, inputs: (Input | undefined)[]): void {
    if (this.phase !== 'run') return; this.t += dt; const t = this.t - this.from;
    this.cars.forEach((c, n) => {
      if (c.crossed) { c.u = Math.min(1.1 - c.place * 0.2, c.u + dt * 0.25); return; } if (t < c.go) return; const q = c.human >= 0 ? inputs[c.human] ?? { steer: 0, jump: false } : this.drive(c, n, dt), i = Math.floor(c.u) % RING, b = this.road[i], frac = c.u - Math.floor(c.u); c.jumpCool -= dt;
      if (c.under > 0) { c.under -= dt; if (c.under <= 0) { c.u = c.toU; c.x = 26; c.passed = -1; this.news.push({ kind: 'tunnel', car: n, n: 1 }); } return; }
      if (c.wait > 0) { c.wait -= dt; c.v *= 1 - Math.min(1, dt * 14); return; }
      // Steering
      const icy = b.kind === 'ice' && c.free !== i, air = c.air > 0, power = 190 * (1 + 0.05 * c.parts.wheel); if (!air) { const aim = clamp(q.steer, -1, 1) * power - (Race.corner(i) ? (icy ? 66 : 34) * c.v : 0); c.vx += (aim - c.vx) * Math.min(1, dt * (icy ? c.make === 1 ? 4.5 : 1.8 : 12)); if (!q.steer) c.x -= c.x * dt * 0.35; } c.x += c.vx * dt * (air ? 0.4 : 1); if (Math.abs(c.x) > EDGE) { if (Math.abs(c.vx) > 70 && !air) { this.news.push({ kind: 'out', car: n }); c.v *= icy ? 0.5 : 0.82; } c.x = clamp(c.x, -EDGE, EDGE); c.vx *= -0.25; }
      // Speed
      const want = this.want(c, i, frac); if (air) { c.air -= dt; if (c.air <= 0) { c.air = 0; c.flying = false; this.news.push({ kind: 'land', car: n }); } } else c.v += (want - c.v) * Math.min(1, dt * (want > c.v ? 3.6 : 8));
      if (q.jump && !air && c.jumpCool <= 0) { const ramp = b.kind === 'ramp' && frac > 0.2 && frac < 0.62, leg = 1 + 0.07 * c.parts.leg + (c.make === 2 ? 0.16 : 0); c.air = c.airT = (ramp ? 0.92 : 0.36) * leg; c.flying = ramp; if (ramp) c.v = Math.max(c.v, 0.98 * (c.make === 2 ? 1.08 : 1)); else c.v *= 0.95; c.jumpCool = c.air + 0.18; this.news.push({ kind: 'hop', car: n, n: ramp ? 1 : 0 }); }
      const u0 = c.u; c.u += c.v * dt; const mid = Math.floor(u0) + 0.5; if (Math.floor(u0) !== Math.floor(c.u)) { c.bad = 0; if (c.free === i) c.free = -1; const j = Math.floor(c.u) % RING, f = c.flags.find((g) => !g.used && g.at === j); if (f) { f.used = true; c.free = j; this.news.push({ kind: 'flag', car: n }); } if (!c.air && this.road[j].kind === 'mud' && c.free !== j) this.news.push({ kind: 'mud', car: n }); }
      if (u0 < mid && c.u >= mid && c.free !== i) this.middle(c, n, b, i); this.spend(c, i, want, dt);
      if (c.u >= RING) this.cross(c, n);
    });
    this.touch(dt); if (this.cars.every((c) => c.crossed)) this.end();
  }
  /** Time lost on a block, booked on whoever laid it. */
  private spend(c: Car, i: number, want: number, dt: number): void { const b = this.road[i]; if (b.by < 0 || b.by === this.cars.indexOf(c)) return; const key = b.lap * 100 + b.by, lost = dt * (1 - clamp(c.v / (1 / 1.2), 0, 1.5)); this.cost.set(key, (this.cost.get(key) ?? 0) + lost); void want; }
  private middle(c: Car, n: number, b: Block, i: number): void {
    if (b.kind === 'hurdle') { if (c.air > 0) return; c.bad = 1; c.v *= 0.4; this.news.push({ kind: 'bar', car: n }); }
    else if (b.kind === 'door') { if (c.v > (c.make === 0 ? 0.66 : 0.79)) { c.v *= c.make === 0 ? 0.95 : 0.82; this.news.push({ kind: 'door', car: n }); } else { c.bad = 1; c.v *= 0.3; this.news.push({ kind: 'stuck', car: n }); } }
    else if (b.kind === 'spring' && !c.air) { c.air = c.airT = 0.62; c.flying = true; c.v = Math.max(c.v, (c.make === 2 ? 1.16 : 1.0)); this.news.push({ kind: 'spring', car: n }); }
    else if (b.kind === 'pool' && !c.air) this.news.push({ kind: 'splash', car: n }); else if (b.kind === 'log' && !c.air && Math.abs(c.x) >= 21) { c.v *= 0.7; this.news.push({ kind: 'wobble', car: n }); }
    else if (b.kind === 'tunnel' && !c.air && c.x > 6 && i < 8) { c.under = [1.65, 1.65, 1.5, 1.6][c.make]; c.toU = Math.floor(c.u) + 3.5; this.news.push({ kind: 'tunnel', car: n, n: 0 }); }
  }
  private touch(dt: number): void {
    const l = this.cars; for (let i = 0; i < l.length; i++) for (let j = 0; j < l.length; j++) { const a = l[i], b = l[j]; if (i === j || a.crossed || b.crossed || a.under > 0 || b.under > 0) continue; const d = b.u - a.u; if (d < 0 || d > 0.95) continue; const k = this.road[Math.floor(b.u) % RING].kind;
      // On the log one car after the other; behind a splash it is wet.
      if (k === 'log' && d < 0.42 && !a.air && !b.air) a.v = Math.min(a.v, b.v * 0.96); if (k === 'pool' && d < 0.9 && !a.air) a.v *= 1 - 0.1 * dt * 5; if (d < 0.4 && Math.abs(a.x - b.x) < 40 && !a.air && !b.air && k !== 'log' && k !== 'plank') { const s = a.x === b.x ? (i < j ? -1 : 1) : Math.sign(a.x - b.x); a.vx += s * 420 * dt; b.vx -= s * 420 * dt; const w = 40 - Math.abs(a.x - b.x); a.x = clamp(a.x + s * w * 3 * dt, -EDGE, EDGE); b.x = clamp(b.x - s * w * 3 * dt, -EDGE, EDGE); if (d > 0.1 && w > 10) a.v = Math.min(a.v, b.v * 0.97); if (a.hold < this.t) { a.hold = b.hold = this.t + 0.5; this.news.push({ kind: 'bump', car: i, n: j }); } } }
  }
  private cross(c: Car, n: number): void {
    c.crossed = this.t; c.place = this.cars.filter((q) => q.crossed).length - 1; c.laps.push(this.t - this.from); c.u -= RING; c.worst = Math.max(c.worst, c.place); this.news.push({ kind: 'cross', car: n, n: c.place }); if (this.lap === this.laps - 1) c.done = this.t;
  }
  get gaps(): number[] { const first = Math.min(...this.cars.map((c) => c.crossed)); return this.order.map((i) => Math.min(4, this.cars[i].crossed - first)); }
  private end(): void {
    this.order = this.cars.map((_, i) => i).sort((a, b) => this.cars[a].crossed - this.cars[b].crossed); for (const b of this.road) { if (b.seal) b.seal--; if (b.left && --b.left === 0) { b.kind = 'plain'; b.by = -1; } } if (this.lap === this.laps - 1) { this.phase = 'over'; this.news.push({ kind: 'over', car: this.order[0] }); return; }
    const n = this.cars.length, last = this.order[n - 1]; this.layer = n > 2 && last === this.lastLayer ? this.order[n - 2] : last; this.second = n > 2 ? this.order.filter((q) => q !== this.layer)[n - 2] : -1; this.phase = 'lay'; this.cards = this.draw(this.cars[this.layer]); this.news.push({ kind: 'lay', car: this.layer });
  }
  /** Three different cards, four for the plain car. */
  draw(c: Car): Card[] { const all = [...(c.own ?? this.deck)], out: Card[] = [], n = Math.min(all.length, c.make === 3 ? 4 : 3); while (out.length < n) out.push(all.splice(Math.floor(this.r() * all.length), 1)[0]); return out; }
  redraw(): void { this.cards = this.draw(this.cars[this.layer]); }
  /** Where a card may go: never on the two blocks at the line, never on a sealed one. A pair is named by its first block. */
  allowed(card: Card, at: number): boolean { const open = (i: number): boolean => i > 0 && i < RING - 1 && !this.road[i].seal; if (card === 'seal') return at > 0 && at < RING - 1 && !this.road[at].seal; if (card === 'swap') return open(at); if (card === 'tunnel') return at > 0 && at < 8 && open(at); return open(at) && open(at + 1); }
  lay(p: Pick | null): void {
    if (this.phase !== 'lay') return; const c = this.cars[this.layer], lap = this.lap + 1; if (p && this.allowed(p.card, p.at)) {
      if (p.card === 'seal') this.road[p.at].seal = 3; else if (p.card === 'swap') { const to = p.to ?? p.at, a = this.road[p.at]; if (this.allowed('swap', to)) { this.road[p.at] = this.road[to]; this.road[to] = a; } } else { const n = p.card === 'tunnel' ? 1 : 2; for (let i = 0; i < n; i++) this.road[p.at + i] = block(p.card, this.layer, this.r() < 0.5 ? -26 : 26, lap); }
      c.laid++; this.lastLayer = this.layer; this.cars.forEach((q) => { for (const f of q.flags) if (!f.used) { const hit = p.card !== 'seal' && p.card !== 'swap' && (f.at === p.at || f.at === p.at + 1); if (!hit) f.used = true; } });
    }
    this.keep(); this.lap = lap; const gaps = this.gaps; this.order.forEach((i, k) => { if (i === this.layer && this.cars.length > 2) gaps[k] = Math.max(0, gaps[k] - 0.8); }); for (const q of this.cars) q.crossed = 0; this.phase = 'run'; this.line(gaps); this.news.push({ kind: 'go', car: this.layer });
  }
  /** The second last may turn a belt round. */
  turn(i: number): boolean { const b = this.road[i]; if (b.kind !== 'belt' || b.seal) return false; b.back = !b.back; return true; }
  /** Rank on the road at this moment, first to last. */
  standing(): number[] { const far = (c: Car): number => c.crossed ? 1000 - c.place : c.under > 0 ? c.toU - c.under / 1.65 * 3 : c.u - Math.max(0, c.go - (this.t - this.from)) / 1.2; return this.cars.map((_, i) => i).sort((a, b) => far(this.cars[b]) - far(this.cars[a])); }

  // ── The others ──
  /** 0 to 1: how well somebody drives. */
  static skill(rating: number): number { return clamp((rating - 70) / 110, 0, 1); }
  drive(c: Car, n: number, dt: number): Input {
    const i = Math.floor(c.u) % RING, f = c.u - Math.floor(c.u), next = this.road[(i + 1) % RING], b = this.road[i], s = Race.skill(c.rating), a = c.ai; a.t -= dt; if (a.t <= 0) { a.t = 0.16 + (1 - s) * 0.3; a.miss = this.r() > 0.42 + 0.5 * s; const on = f > 0.55 ? next : b, at = f > 0.55 ? (i + 1) % RING : i; a.x = Race.corner(at) ? 34 : 0; if (on.kind === 'mud') a.x = on.line; if (on.kind === 'log' || on.kind === 'plank') a.x = 0; if (on.kind === 'tunnel') a.x = 26; if (a.miss) a.x += (this.r() - 0.5) * 70; for (const o of this.cars) if (o !== c && !o.crossed && o.u - c.u > 0.1 && o.u - c.u < 0.5 && Math.abs(o.x - a.x) < 28 && on.kind !== 'log') a.x += o.x > 0 ? -36 : 36; }
    const push = Race.corner(i) ? 34 * c.v / 190 : 0, steer = clamp((a.x - c.x) / 24 + push - (b.kind === 'ice' ? c.vx / 90 : 0), -1, 1); let jump = false; if (b.kind === 'hurdle' && f > 0.3 && f < 0.5 && a.jump !== i + 100 * this.lap) { a.jump = i + 100 * this.lap; jump = this.r() < 0.35 + 0.6 * s; } if (b.kind === 'ramp' && f > 0.4 && f < 0.6 && a.jump !== i + 100 * this.lap) { a.jump = i + 100 * this.lap; jump = this.r() < 0.4 + 0.58 * s; } void n; return { steer: steer, jump: jump };
  }
  /** What a block of that kind costs the car, more or less, before it is driven. */
  guess(make: Make, k: Kind, back = false): number { return k === 'belt' && back ? BACK[make] : k === 'ramp' ? TIME.ramp[make] - 0.2 : k === 'hurdle' ? TIME.hurdle[make] - 0.15 : k === 'tunnel' ? 1.2 : TIME[k][make]; }
  /** What the one who lays the road would do. `way` is a temper: see TEMPERS. */
  plan(way: string, smart: number): Pick {
    const me = this.cars[this.layer], rest = this.cars.filter((c) => c !== me), first = this.cars[this.order[0]], other = way === 'squirrel' ? rest.find((c) => c.who === (me.who === 8 ? 9 : 8)) ?? first : first, value = (card: Card, at: number): number => { if (card === 'seal' || card === 'swap') return -0.25 + this.r() * 0.1; const n = card === 'tunnel' ? 1 : 2; let v = 0; for (let i = 0; i < n; i++) { const old = this.road[at + i], d = (c: Car): number => this.guess(c.make, card, false) - this.guess(c.make, old.kind, old.back), all = rest.reduce((q, c) => q + d(c), 0) / rest.length; v += (way === 'hedgehog' || smart > 1 ? 0.6 * d(first) + 0.4 * all : way === 'squirrel' ? d(other) : smart > 0 ? all : 0) - d(me); } return v; };
    let best: Pick | null = null, top = -99; for (const card of this.cards) for (let at = 1; at < RING - 1; at++) { if (!this.allowed(card, at)) continue; let v = value(card, at) + this.r() * (smart > 1 ? 0.12 : smart ? 0.4 : 1.2); if (way === 'turtle') v += at === 9 ? 5 : 0; if (way === 'ox') v += card === 'plank' ? 5 : 0; if (way === 'peacock') v += this.cards.indexOf(card) === 0 && at % 2 === 1 ? 3 : 0; if (v > top) { top = v; best = { card: card, at: at }; } }
    if (best && best.card === 'swap') { let to = -1; for (let i = 1; i < RING - 1; i++) if (this.allowed('swap', i) && this.road[i].kind !== this.road[best.at].kind) to = i; best.to = to < 0 ? best.at : to; } return best ?? { card: this.cards[0], at: 1 };
  }
}

// ── Puzzles: four cars drive by themselves, by the table alone ──
export interface Puzzle { start: [Make, number][]; hand: Kind[]; holes: number; laps: number; goal: Make[]; key: Kind[] }
export const HOLES: Record<number, number[]> = { 2: [4, 9], 3: [3, 6, 10], 4: [2, 5, 8, 11] };
/** Seconds at which each car reaches the end of each block. */
export function roll(p: Puzzle, put: Kind[]): Map<Make, number[]> {
  const t = new Map<Make, number>(p.start), out = new Map<Make, number[]>(p.start.map(([m]) => [m, []])), holes = HOLES[p.holes]; for (let l = 0; l < p.laps; l++) for (let i = 1; i <= RING; i++) { const h = holes.indexOf(i), k: Kind = h < 0 ? 'plain' : put[h], row = [...t.entries()].sort((a, b) => Math.abs(a[1] - b[1]) < 1e-6 ? 0 : a[1] - b[1]); row.forEach(([m, at], n) => { let s = TIME[k][m]; if (k === 'log' && n > 1) s += 0.35; if (k === 'pool' && n > 0 && at - row[n - 1][1] < 1) s *= 1.05; t.set(m, at + s); out.get(m)?.push(at + s); }); } return out;
}
export const finish = (p: Puzzle, put: Kind[]): Make[] => { const r = roll(p, put); return [...r.keys()].sort((a, b) => (r.get(a) ?? [])[p.laps * RING - 1] - (r.get(b) ?? [])[p.laps * RING - 1]); };
const NAME: Record<string, Kind> = { L: 'plank', M: 'mud', D: 'door', I: 'ice', R: 'ramp', S: 'spring', G: 'log', P: 'pool', H: 'hurdle' }, CAR: Record<string, Make> = { r: 0, b: 1, f: 2, g: 3 };
/** 'b0 r1 f2 g6 | HSD | 2x1 | fbrg | HS': starts in tenths, the hand, holes x laps, the order wanted, one solution. */
const puzzle = (s: string): Puzzle => { const [a, b, c, d, e] = s.split(' | '), ks = (q: string): Kind[] => [...q].map((x) => NAME[x]); return { start: a.split(' ').map((q) => [CAR[q[0]], +q.slice(1) / 10]), hand: ks(b), holes: +c[0], laps: +c[2], goal: [...d].map((x) => CAR[x]), key: ks(e) }; };
export const PUZZLES: Puzzle[] = ['b0 r1 f2 g6 | HSD | 2x1 | fbrg | HS', 'f0 b1 r3 g4 | LSMD | 2x1 | rfbg | LD', 'r0 f3 g4 b5 | SLIM | 2x1 | brgf | IM', 'f0 g1 r3 b8 | IDRML | 2x1 | gfbr | IM', 'b0 r1 f2 g6 | DPRMH | 2x1 | fbrg | RH', 'g0 f1 r2 b4 | LSMDP | 2x1 | rgfb | LD', 'f0 g1 r2 b3 | IDMGRL | 2x1 | bfgr | IG', 'f0 g2 r3 b4 | SLPGMH | 2x2 | gfbr | GM', 'r0 g1 f2 b4 | GMSR | 3x1 | frgb | RGS', 'g0 f3 r5 b7 | LMGD | 3x2 | rgbf | LMD', 'f0 g1 r2 b5 | GRIDM | 3x1 | bgfr | IMG', 'f0 g1 b2 r5 | IDMLG | 3x1 | gfrb | DGL', 'r0 g2 f3 b4 | GHMLI | 3x2 | grbf | GHM', 'f0 r1 g2 b4 | SHIDMG | 3x1 | rgbf | DMG', 'f0 r1 g2 b8 | RLMIDG | 3x2 | bgfr | MIG', 'f0 g1 b3 r4 | GDISLP | 3x1 | gfrb | GDL', 'r0 g1 f2 b3 | SLGIPD | 3x2 | brgf | LIP', 'f0 b1 g3 r4 | MDLHSGR | 3x2 | rbfg | LGD', 'f0 g1 r2 b4 | GMPLSR | 4x1 | brgf | LPMG', 'f0 g3 b4 r6 | PDGLRM | 4x2 | grbf | DLMG', 'r0 g2 b3 f4 | MDHSGRP | 4x1 | frgb | HRGS', 'f0 g4 r6 b8 | PILMRGD | 4x2 | rfbg | DGPI', 'f0 g2 r3 b6 | GIMHLSD | 4x2 | brgf | IDGM', 'f0 b1 g2 r5 | GLPIDSR | 4x2 | rfgb | LDGS'].map(puzzle);

// ── The tour ──
/** The six blocks each kind of car would bring along. */
export const SIX: Card[][] = [['plank', 'door', 'log', 'spring', 'hurdle', 'mud'], ['ice', 'mud', 'log', 'pool', 'plank', 'door'], ['spring', 'ramp', 'hurdle', 'log', 'plank', 'mud'], ['plank', 'log', 'spring', 'belt', 'ice', 'swap']];
/** Everybody who drives: 0–3 the player's four, 4 turtle, 5 hedgehog, 6 peacock, 7 ox, 8 and 9 squirrels. */
export const TEMPERS = ['', '', '', '', 'turtle', 'hedgehog', 'peacock', 'ox', 'squirrel', 'squirrel'];
export const RIDES: Make[] = [0, 1, 2, 3, 1, 0, 3, 1, 2, 0];
export interface Stage { rating: number; rivals: [number, number, number]; cards: Card[]; laps: number; heats: number; opening?: [number, Kind][]; slope?: boolean; smart: number; fresh?: Card }
const S = (rating: number, rivals: [number, number, number], cards: Card[], smart: number, more: Partial<Stage> = {}): Stage => ({ rating: rating, rivals: rivals, cards: cards, laps: 6, heats: 1, smart: smart, ...more });
const A: Card[] = ['plank', 'mud', 'plain'], B: Card[] = [...A, 'door', 'ice'], C: Card[] = [...B, 'ramp'], D: Card[] = [...C, 'spring'], E1: Card[] = [...D, 'log'], F1: Card[] = [...E1, 'pool'], G1: Card[] = [...F1, 'hurdle'], H1: Card[] = [...G1, 'swap'], I1: Card[] = [...H1, 'tunnel'], J1: Card[] = [...I1, 'seal'], K1: Card[] = [...J1, 'belt'];
export const STAGES: Stage[] = [S(80, [4, 7, 6], A, 0, { fresh: 'mud' }), S(87, [7, 4, 5], A, 0, { fresh: 'plank' }), S(94, [6, 7, 4], B, 0, { heats: 3, fresh: 'ice' }), S(101, [8, 9, 7], C, 1, { fresh: 'ramp' }), S(107, [5, 4, 6], D, 1, { fresh: 'spring', opening: [[3, 'ice'], [4, 'ice']] }), S(114, [8, 9, 5], E1, 1, { heats: 3, fresh: 'log' }), S(121, [7, 6, 4], F1, 1, { fresh: 'pool' }), S(128, [5, 8, 9], G1, 1, { fresh: 'hurdle' }), S(124, [4, 5, 7], H1, 1, { heats: 3, fresh: 'swap' }), S(140, [6, 8, 9], I1, 2, { fresh: 'tunnel' }), S(148, [7, 5, 6], I1, 2, { slope: true }), S(143, [4, 8, 9], J1, 2, { heats: 3, fresh: 'seal' }), S(162, [5, 6, 7], K1, 2, { fresh: 'belt' }), S(168, [5, 8, 9], K1, 2, { laps: 8 })];
export const PRICE: Record<keyof Parts, number[]> = { motor: [50, 90, 150, 230], wheel: [60, 100, 170, 250], leg: [70, 140, 240], lamp: [80, 160, 270] };
export const pay = (stage: number, place: number, cup: boolean): number => Math.round((60 + 14 * stage + (cup ? 60 : 0)) * (place < 2 ? 1 : 0.6) * (place === 0 ? 1.15 : 1));
