// One road, a row of empty places, and a polite army that has to be over the pass before the snow. No drawing here.
export type Shop = 'tea' | 'loo' | 'dango' | 'stage' | 'bath' | 'inn';
export type Who = 'man' | 'runner' | 'fat' | 'old';
export type Aid = 'teller' | 'lamps' | 'stools' | 'manners' | 'umbrella' | 'pawn';
export const SHOPS: Shop[] = ['tea', 'loo', 'dango', 'stage', 'bath', 'inn'];
/** price, seats, seconds, what one longs for afterwards, coins each pays */
export const KIND: Record<Shop, { price: number; seats: number; long: number; then: Shop | 'idle'; pay: number }> = {
  tea: { price: 30, seats: 3, long: 6, then: 'loo', pay: 1 }, loo: { price: 20, seats: 2, long: 4, then: 'stage', pay: 0 }, stage: { price: 80, seats: 12, long: 12, then: 'dango', pay: 1 },
  dango: { price: 45, seats: 4, long: 7, then: 'tea', pay: 1 }, bath: { price: 70, seats: 5, long: 12, then: 'inn', pay: 2 }, inn: { price: 90, seats: 6, long: 16, then: 'dango', pay: 2 },
};
export const SEATS = 25, BOW = 8, BOW_WAIT = 45, BOW_FIRST = 20, ASK_WAIT = 12, WALK = 5, DT = 0.1;
export const AIDS: { id: Aid; rent: number }[] = [{ id: 'teller', rent: 40 }, { id: 'lamps', rent: 60 }, { id: 'stools', rent: 80 }, { id: 'manners', rent: 90 }, { id: 'umbrella', rent: 110 }, { id: 'pawn', rent: 120 }];
/** from second, how many, one every so many seconds, who, from the other side */
export type Troop = [number, number, number, Who?, boolean?];
export interface Road { spots: number; snow: number; coins: number; shops: number; mud: number[]; troops: Troop[]; most: number; least: number }
const r = (spots: number, snow: number, coins: number, shops: number, mud: number[], troops: Troop[], most: number, least: number): Road => ({ spots, snow, coins, shops, mud, troops, most, least });
export const ROADS: Road[] = [
  r(4, 75, 65, 1, [], [[0, 36, 1.5]], 27, 24), r(4, 95, 70, 2, [], [[0, 45, 1.5]], 33, 25), r(5, 140, 90, 3, [], [[0, 40, 1.5], [70, 25, 1]], 46, 28), r(6, 165, 95, 3, [], [[0, 50, 1.5], [90, 30, 1, 'runner']], 77, 64),
  r(6, 185, 105, 4, [], [[0, 60, 1.2], [95, 30, 1]], 70, 47), r(7, 195, 105, 4, [], [[0, 50, 1.2], [80, 30, 1, 'fat'], [120, 20, 1]], 72, 50), r(7, 205, 115, 5, [2], [[0, 60, 1.2], [90, 40, 1]], 68, 39),
  r(7, 215, 115, 5, [3], [[0, 40, 1.5, 'old'], [70, 60, 1], [140, 20, 0.7, 'runner']], 96, 75), r(8, 230, 125, 6, [2], [[0, 70, 1.2], [100, 60, 1]], 78, 44), r(8, 240, 125, 6, [1, 6], [[0, 50, 1.2, 'fat'], [70, 50, 1], [135, 40, 0.8]], 92, 50),
  r(9, 250, 135, 6, [4], [[0, 80, 1], [100, 40, 1, 'runner'], [150, 40, 0.8]], 108, 79), r(9, 260, 135, 6, [2, 6], [[0, 60, 1, 'old'], [70, 80, 1], [165, 40, 0.7]], 118, 68),
  r(10, 280, 145, 6, [3, 7], [[0, 90, 1], [110, 50, 0.8, 'fat'], [170, 60, 0.7]], 96, 58), r(10, 300, 150, 6, [2, 7], [[0, 80, 1], [90, 50, 1, 'old'], [150, 50, 0.8, 'fat'], [190, 50, 0.6], [225, 70, 0.5, 'runner']], 142, 85),
];
/** After the end: a second army comes from over the pass. */
export const BOTH: Road[] = [
  r(6, 165, 120, 4, [], [[0, 35, 1.5], [10, 35, 1.5, 'man', true], [85, 25, 1], [100, 25, 1, 'man', true]], 104, 85), r(7, 195, 130, 5, [3], [[0, 45, 1.3], [15, 30, 1.3, 'fat', true], [100, 40, 1, 'man', true], [130, 25, 1]], 118, 97),
  r(8, 225, 140, 6, [2, 6], [[0, 50, 1.2], [0, 40, 1.5, 'old', true], [110, 40, 1, 'runner'], [130, 50, 0.9, 'man', true]], 172, 145), r(10, 270, 160, 6, [3, 7], [[0, 60, 1.2], [0, 60, 1.2, 'man', true], [120, 50, 0.8, 'fat'], [130, 50, 0.8, 'old', true], [200, 50, 0.6, 'runner', true]], 200, 160),
];
/** Soldiers whose names are known: road, who; he is the nth of all. */
export const GUESTS = [7, 12, 30, 60, 22, 58, 40, 11, 85, 20, 100, 33, 105, 150];

export interface Man { id: number; who: Who; back: boolean; u: number; mood: 'walk' | 'queue' | 'sit' | 'over'; t: number; long: number; spot: number; seat: number; want: Shop | null; been: number; fed: number; asked: boolean; held: number; stopped: number; guest: boolean; glad: boolean }
export interface Place { kind: Shop | null; seats: number; sat: (Man | null)[]; queue: Man[]; closing: boolean; past: number; served: number }
export type News = { what: 'sit' | 'queue' | 'pass' | 'full' | 'pay' | 'open' | 'seat' | 'close' | 'over' | 'bow' | 'asked' | 'come' | 'mud' | 'snow' | 'want' | 'gone'; m?: Man; i?: number; n?: number };
const bit = (k: Shop): number => 1 << SHOPS.indexOf(k);

export class Day {
  time = 0; coins: number; men: Man[] = []; places: Place[]; over = 0; total = 0; news: News[] = []; ended = false;
  bowReady: number; bowAt = -9; bowLeft = 0; askReady = 0; private made: number[]; private id = 0; private left = 0; opened = 0;
  readonly bowLong: number; readonly line: number;
  readonly road: Road; readonly aid: Aid | null; readonly guest: number;
  constructor(road: Road, aid: Aid | null = null, guest = -1) {
    this.road = road; this.aid = aid; this.guest = guest;
    this.coins = road.coins + (aid === 'pawn' ? 25 : 0); this.places = Array.from({ length: road.spots }, () => ({ kind: null, seats: 0, sat: [], queue: [], closing: false, past: 0, served: 0 }));
    this.bowReady = BOW_FIRST; this.bowLong = aid === 'manners' ? 16 : BOW; this.line = aid === 'umbrella' ? 2 : 0; this.made = road.troops.map(() => 0); this.total = road.troops.reduce((a, t) => a + t[1], 0);
  }
  get allowed(): Shop[] { return SHOPS.slice(0, this.road.shops); }
  get end(): number { return this.road.spots + 1; }
  most(p: Place): number { return p.seats * 2 + this.line; }
  private tell(what: News['what'], o: Omit<News, 'what'> = {}): void { this.news.push({ what, ...o }); }

  // ── What the landlady may do
  open(i: number, k: Shop): boolean { const p = this.places[i]; if (!p || p.kind || this.coins < KIND[k].price || !this.allowed.includes(k)) return false; this.coins -= KIND[k].price; p.kind = k; p.seats = KIND[k].seats + (k === 'tea' && this.aid === 'stools' ? 2 : 0); p.sat = Array.from({ length: p.seats }, () => null); p.queue = []; p.closing = false; this.opened++; this.tell('open', { i }); return true; }
  seat(i: number): boolean { const p = this.places[i]; if (!p?.kind || p.closing || this.coins < SEATS) return false; this.coins -= SEATS; p.seats += 2; p.sat.push(null, null); this.tell('seat', { i }); this.fill(i); return true; }
  close(i: number): boolean { const p = this.places[i]; if (!p?.kind || p.closing) return false; p.closing = true; this.coins += Math.floor(KIND[p.kind].price / 2); for (const m of p.queue) this.leave(m, i); p.queue = []; this.tell('close', { i }); this.empty(p, i); return true; }
  bow(u: number): boolean { if (this.time < this.bowReady || this.ended) return false; this.bowAt = Math.max(0.2, Math.min(this.end - 0.08, u)); this.bowLeft = this.bowLong; this.bowReady = this.time + BOW_WAIT; this.tell('bow'); return true; }
  /** Sends the last of a queue on to the next open shop on his way. */
  canAsk(i: number): boolean { const p = this.places[i], m = p?.queue[p.queue.length - 1]; if (!m || this.time < this.askReady) return false; return this.places.some((q, j) => q.kind && !q.closing && (m.back ? j < i : j > i)); }
  ask(i: number): boolean { if (!this.canAsk(i)) return false; const m = this.places[i].queue.pop()!; m.asked = true; this.leave(m, i); this.askReady = this.time + ASK_WAIT; this.tell('asked', { m, i }); return true; }

  private leave(m: Man, i: number): void { m.mood = 'walk'; m.t = 0; m.u = i + 1 + (m.back ? -1e-4 : 1e-4); m.spot = -1; m.seat = -1; }
  private empty(p: Place, i: number): void { if (p.closing && !p.sat.some(Boolean)) { p.kind = null; p.seats = 0; p.sat = []; p.closing = false; this.tell('gone', { i }); } }
  private sit(m: Man, i: number, s: number): void {
    const p = this.places[i], k = p.kind!; const glad = m.want === k || m.asked; m.mood = 'sit'; m.t = 0; m.spot = i; m.seat = s; m.glad = glad; m.asked = false; p.sat[s] = m; p.served++;
    m.long = (KIND[k].long + (k === 'stage' && this.aid === 'teller' ? 10 : 0)) * (glad ? 2 : 1) * (m.who === 'old' ? 2 : 1); this.tell('sit', { m, i, n: glad ? 1 : 0 });
  }
  private fill(i: number): void { const p = this.places[i]; if (p.closing) return; for (let s = 0; s < p.seats && p.queue.length; s++) if (!p.sat[s]) this.sit(p.queue.shift()!, i, s); }
  private arrive(m: Man, i: number): boolean {
    const p = this.places[i]; if (!p.kind || p.closing) { p.past++; return false; }
    if (!(m.want === p.kind || m.asked || !(m.been & bit(p.kind)))) { p.past++; this.tell('pass', { m, i }); return false; }
    const free = p.sat.indexOf(null); if (free >= 0 && !p.queue.length) { this.sit(m, i, free); return true; }
    if (m.who === 'runner' || p.queue.length >= this.most(p) + (m.asked ? 1 : 0)) { p.past++; this.tell('full', { m, i }); return false; }
    m.mood = 'queue'; m.t = 0; m.spot = i; p.queue.push(m); this.tell('queue', { m, i }); return true;
  }

  step(): void {
    if (this.ended) return; const was = this.time, now = (this.time = Math.round((this.time + DT) * 10) / 10);
    this.road.troops.forEach(([from, n, every, who = 'man', back = false], j) => { while (this.made[j] < n && from + this.made[j] * every <= was + 1e-6) { this.made[j]++; const id = this.id++, m: Man = { id, who, back, u: back ? this.end : 0, mood: 'walk', t: 0, long: 0, spot: -1, seat: -1, want: null, been: 0, fed: 0, asked: false, held: 0, stopped: 0, guest: id === this.guest, glad: false }; this.men.push(m); if (this.made[j] === 1) this.tell('come', { m, n: j }); } });
    if (this.bowLeft > 0) this.bowLeft = Math.max(0, this.bowLeft - DT);
    this.places.forEach((p, i) => { if (!p.kind) return; for (let s = 0; s < p.sat.length; s++) { const m = p.sat[s]; if (!m) continue; m.t += DT; m.stopped += DT; if (m.t < m.long - 1e-6) continue; const k = p.kind!; p.sat[s] = null; this.coins += KIND[k].pay; this.tell('pay', { m, i, n: KIND[k].pay }); m.been |= bit(k); const then = KIND[k].then as Shop; m.want = k === 'dango' && m.who === 'fat' && !m.fed++ ? 'dango' : then; this.leave(m, i); this.tell('want', { m, i }); } this.empty(p, i); this.fill(i); });
    const v = DT / (this.aid === 'lamps' ? 6 : WALK); for (const m of this.men) {
      if (m.mood === 'queue') { m.t += DT; m.stopped += DT; continue; } if (m.mood !== 'walk') continue; m.t += DT; const d = m.back ? -1 : 1, a = m.u, b = a + d * v;
      if (this.bowLeft > 0 && (m.back ? a >= this.bowAt && b < this.bowAt + 0.02 : a <= this.bowAt && b > this.bowAt - 0.02)) { m.held = 0.4; m.stopped += DT; continue; } if (m.held > 0) m.held -= DT;
      m.u = b; const cross = (x: number): boolean => (m.back ? a > x && b <= x : a < x && b >= x); for (const q of this.road.mud) if (cross(q - 0.5) && !m.want) { m.want = 'bath'; this.tell('mud', { m }); }
      const i = m.back ? Math.ceil(a - 1e-9) - 1 : Math.floor(a + 1e-9) + 1; if (i >= 1 && i <= this.road.spots && cross(i)) { m.u = i; if (this.arrive(m, i - 1)) continue; m.u = i + d * 1e-4; }
      if (m.back ? b <= 0 : b >= this.end) { m.mood = 'over'; this.over++; this.tell('over', { m }); }
    }
    if (this.men.length > 400 || ++this.left % 50 === 0) this.men = this.men.filter((m) => m.mood !== 'over');
    if (now >= this.road.snow - 1e-6) { this.ended = true; this.tell('snow'); }
  }
  get kept(): number { return this.total - this.over; }
  /** The place where most people walked past, 0-based. */
  get leak(): number { let best = -1, v = 0; this.places.forEach((p, i) => { if (p.past > v) { v = p.past; best = i; } }); return best; }
  /** What people walking up to an empty place would like most just now. */
  wish(i: number): Shop { const n: Record<string, number> = {}; for (const m of this.men) if (m.mood !== 'over' && (m.back ? m.u > i + 1 : m.u < i + 1)) { const k = m.want && this.allowed.includes(m.want) ? m.want : this.allowed.find((q) => !(m.been & bit(q))); if (k) n[k] = (n[k] ?? 0) + 1; } return (Object.entries(n).sort((a, b) => b[1] - a[1])[0]?.[0] as Shop) ?? 'tea'; }
}
export const roomFor = (best: number[]): number => best.reduce((a, b) => a + (b || 0), 0);
