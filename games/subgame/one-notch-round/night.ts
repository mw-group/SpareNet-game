// One Notch Round, the rules without pictures: the ring of eight seats, eight roads, six towers, five kinds of thieves.
// Every step of the player is one number: -1 or 1, a notch to the left or to the right.

export type Tower = 'bow' | 'hammer' | 'can' | 'fan' | 'whistle' | 'magnet';
export type Thief = 'runner' | 'shell' | 'swarm' | 'boss' | 'jumper';
export interface TowerData { range: number; every: number; hit: number }
export const TOWERS: Record<Tower, TowerData> = { bow: { range: 7, every: 0.7, hit: 6.4 }, hammer: { range: 2.5, every: 2, hit: 20 }, can: { range: 6, every: 0.5, hit: 4.6 }, fan: { range: 5.5, every: 1.4, hit: 12 }, whistle: { range: 5, every: 0.7, hit: 4.4 }, magnet: { range: 8, every: 1.2, hit: 6.8 } };
export const KINDS = Object.keys(TOWERS) as Tower[];
export const THIEVES: Record<Thief, { life: number; speed: number }> = { runner: { life: 14, speed: 1.4 }, shell: { life: 24, speed: 0.8 }, swarm: { life: 6, speed: 1.3 }, boss: { life: 70, speed: 0.55 }, jumper: { life: 16, speed: 1.1 } };
export const ROAD = 10, CAKES = 10, TURN = 0.3, SEATS = 8;
export interface NightData { come: Thief[]; count: number; gap: number; seats: number }
const N = (come: Thief[], count: number, gap: number, seats: number): NightData => ({ come: come, count: count, gap: gap, seats: seats });
export const NIGHTS: NightData[] = [
  N(['runner'], 27, 1.25, 3), N(['runner', 'swarm'], 35, 1, 3), N(['runner', 'shell'], 22, 1.65, 4), N(['swarm', 'shell'], 30, 1.25, 4), N(['runner', 'swarm', 'shell'], 46, 0.85, 5),
  N(['jumper', 'runner'], 58, 0.7, 5), N(['jumper', 'swarm'], 84, 0.5, 6), N(['jumper', 'shell', 'runner'], 51, 0.85, 6), N(['boss', 'runner'], 34, 1.3, 7), N(['boss', 'swarm'], 54, 0.85, 7),
  N(['boss', 'shell'], 39, 1.2, 8), N(['runner', 'swarm', 'jumper'], 146, 0.33, 8), N(['boss', 'jumper'], 47, 1.05, 8), N(['runner', 'shell', 'swarm', 'jumper'], 102, 0.5, 8), N(['boss', 'shell', 'swarm'], 70, 0.75, 8),
  N(['shell', 'jumper'], 71, 0.75, 8), N(['boss', 'runner', 'jumper'], 61, 0.9, 8), N(['boss', 'jumper', 'shell'], 53, 1.05, 8), N(['swarm', 'jumper', 'boss'], 96, 0.6, 8), N(['runner', 'swarm', 'shell', 'jumper', 'boss'], 90, 0.65, 8),
];
export const power = (level: number): number => 1 + 0.05 * level;
/** How much of a blow goes through. */
export const through = (t: Tower, k: Thief): number => k === 'shell' ? t === 'magnet' ? 1 : t === 'hammer' ? 0.8 : 0.4 : k === 'boss' ? t === 'hammer' || t === 'magnet' ? 1 : 0.7 : 1;

export interface Man { id: number; kind: Thief; road: number; at: number; life: number; full: number; slow: number; hop: number; side: number; hurt: number }
export type News = { kind: 'shot'; seat: number; road: number; at: number; tower: Tower; man: number } | { kind: 'gone' | 'hop' | 'steal' | 'come'; man: Man };
export interface Entry { t: number; kind: Thief; road: number }
export function random(seed: number): () => number { let a = seed >>> 0; return () => { a = a + 0x6d2b79f5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

/** Who comes when and where. The first few come one by one, after two thirds they come a fifth closer. */
export function plan(n: NightData, seed: number): Entry[] {
  const r = random(seed), out: Entry[] = []; let t = 1.2, last = -1, i = 0;
  while (out.length < n.count) {
    // Every kind is seen among the first ones.
    const k = i > 0 && i <= n.come.length ? n.come[i - 1] : n.come[Math.floor(r() * n.come.length)]; let road = Math.floor(r() * SEATS); if (road === last) road = (road + 1 + Math.floor(r() * 7)) % SEATS; last = road; i++;
    const many = k === 'swarm' ? Math.min(3, n.count - out.length) : 1; for (let j = 0; j < many; j++) out.push({ t: t + j * 0.28, kind: k, road: road });
    t += n.gap * many * (k === 'boss' ? 1.6 : 1) * (out.length < 4 ? 1.9 : out.length > n.count * 0.67 ? 0.8 : 1);
  }
  return out;
}

export class Night {
  readonly seats: (Tower | null)[]; readonly list: Entry[]; readonly life: number; readonly power: number; private r: () => number;
  t = 0; next = 0; men: Man[] = []; cakes = CAKES; rot = 0; /** -1 or 1 while the ring turns. */ turning = 0; /** Time the turn has taken. */ turned = 0; ready: number[]; hits: number[]; news: News[] = []; turns = 0; private ids = 0; quiet = false;
  constructor(n: NightData, seats: (Tower | null)[], level: number, index: number, seed: number) { this.seats = seats; this.list = plan(n, seed); this.life = 1 + 0.04 * index; this.power = power(level); this.r = random(seed ^ 0x5bd1e995); this.ready = seats.map((_, i) => 0.2 + i * 0.05); this.hits = seats.map(() => 0); }
  get over(): boolean { return this.cakes <= 0 || this.next >= this.list.length && !this.men.length; }
  get won(): boolean { return this.over && this.cakes > 0; }
  /** The road a seat looks at while the ring stands. */
  road(seat: number): number { return (seat + this.rot + SEATS * 8) % SEATS; }
  turn(dir: number): boolean { if (this.turning || this.over) return false; this.turning = dir; this.turned = 0; this.turns++; return true; }
  copy(): Night { const c = Object.create(Night.prototype) as Night; Object.assign(c, this); c.men = this.men.map((m) => ({ ...m })); c.ready = [...this.ready]; c.hits = [...this.hits]; c.news = []; c.quiet = true; return c; }
  step(dt: number): void {
    if (this.over) return; this.t += dt;
    if (!this.quiet) while (this.next < this.list.length && this.list[this.next].t <= this.t) { const e = this.list[this.next++], l = THIEVES[e.kind].life * this.life, m: Man = { id: ++this.ids, kind: e.kind, road: e.road, at: 0, life: l, full: l, slow: 0, hop: 3, side: this.r() < 0.5 ? -1 : 1, hurt: 0 }; this.men.push(m); this.news.push({ kind: 'come', man: m }); }
    for (const m of this.men) {
      m.at += THIEVES[m.kind].speed * (m.slow > 0 ? 0.6 : 1) * dt; m.slow -= dt; m.hurt -= dt;
      if (m.kind === 'jumper') { m.hop -= dt; if (m.hop <= 0) { m.hop = 3; m.road = (m.road + m.side + SEATS) % SEATS; m.side = this.quiet ? m.side : this.r() < 0.5 ? -1 : 1; this.tell({ kind: 'hop', man: m }); } }
      if (m.at >= ROAD && m.life > 0) { m.life = 0; this.cakes--; this.tell({ kind: 'steal', man: m }); }
    }
    if (this.turning) { this.turned += dt; if (this.turned >= TURN - 1e-6) { this.rot = (this.rot + this.turning + SEATS) % SEATS; this.turning = 0; } }
    else for (let i = 0; i < SEATS; i++) { const t = this.seats[i]; if (!t) continue; this.ready[i] -= dt; if (this.ready[i] > 0) continue; const d = TOWERS[t], road = this.road(i); let any = false; for (const off of t === 'whistle' ? [0, -1, 1] : [0]) { const m = this.first((road + off + SEATS) % SEATS, d.range, t); if (m) { any = true; this.hit(m, t, i); } } this.ready[i] = any ? d.every : 0; }
    this.men = this.men.filter((m) => m.life > 0);
  }
  private tell(n: News): void { if (!this.quiet) this.news.push(n); }
  /** Whom a tower takes: the one nearest to the cakes; the magnet takes shells first. */
  private first(road: number, range: number, t: Tower): Man | null { let best: Man | null = null, far = -1; for (const m of this.men) { if (m.road !== road || m.life <= 0 || ROAD - m.at > range) continue; const v = m.at + (t === 'magnet' && m.kind === 'shell' ? 20 : 0); if (v > far) { far = v; best = m; } } return best; }
  private hit(m: Man, t: Tower, seat: number): void { const hit = TOWERS[t].hit * this.power * through(t, m.kind); this.hits[seat] += Math.min(m.life, hit); m.life -= hit; m.hurt = 0.18; this.tell({ kind: 'shot', seat: seat, road: m.road, at: m.at, tower: t, man: m.id }); if (t === 'can') m.slow = 4; if (t === 'fan' && m.kind !== 'boss') m.at = Math.max(0, m.at - 2.5); if (m.life <= 0) this.tell({ kind: 'gone', man: m }); }
}

/** How somebody plays: looks every so often, some seconds ahead, sees thieves only from a certain place on, sometimes turns at random. */
export interface Player { every: number; ahead: number; sees: number; wild: number }
export const PLAYERS: Record<'good' | 'usual' | 'new', Player> = { good: { every: 0.2, ahead: 3.2, sees: 10, wild: 0 }, usual: { every: 0.6, ahead: 1.3, sees: 6, wild: 0.14 }, new: { every: 1, ahead: 0.8, sees: 4, wild: 0.3 } };
export function think(n: Night, p: Player, r: () => number): number {
  if (r() < p.wild) return Math.floor(r() * 3) - 1;
  let best = 0, least = Infinity;
  for (const go of [0, 1, -1, 2, -2, 3, -3, 4]) {
    const c = n.copy(), cakes = c.cakes; c.men = c.men.filter((m) => ROAD - m.at <= p.sees); if (!c.men.length) return 0; let left = Math.abs(go); const dt = 0.1;
    for (let t = 0; t < p.ahead + 0.3 * Math.abs(go) * 0; t += dt) { if (left && !c.turning) { c.turn(Math.sign(go)); left--; } c.step(dt); if (c.over) break; }
    let bad = (cakes - c.cakes) * 60; for (const m of c.men) { const near = m.at / ROAD; bad += (0.35 + 0.65 * m.life / m.full) * (1 + 9 * near * near * near); } bad += Math.abs(go) * 0.05;
    if (bad < least - 1e-9) { least = bad; best = Math.sign(go); }
  }
  return best;
}
/** Plays a night to the end. */
export function play(index: number, seats: (Tower | null)[], level: number, seed: number, who: Player | null): Night {
  const n = new Night(NIGHTS[index], seats, level, index, seed), r = random(seed * 7 + 3); let look = 0;
  while (!n.over) { look -= 0.05; if (who && look <= 0 && !n.turning) { look = who.every; const d = think(n, who, r); if (d) n.turn(d); } n.step(0.05); n.news.length = 0; }
  return n;
}
/** Seats two alike across from each other, the others with room between. */
export function spread(list: Tower[]): (Tower | null)[] { const out: (Tower | null)[] = Array(SEATS).fill(null), twins = KINDS.filter((k) => list.filter((t) => t === k).length > 1), ones = list.filter((t) => !twins.includes(t)), order = [0, 4, 2, 6, 1, 5, 3, 7]; let i = 0; for (const t of twins) { out[order[i]] = t; out[order[i + 1]] = t; i += 2; } for (const t of ones) out[order[i++]] = t; return out; }
