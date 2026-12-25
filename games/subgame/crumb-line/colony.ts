// The law of the picnic, without any picture: a blanket of 26 by 15 places, smell on every place, ants that trust it.
// Everything a picnic is made of lies in plain fields, so that a picnic can be kept and taken up again.

export const W = 26, H = 15, N = W * H;
/** What a place is: blanket, stone (keeps no smell), root or water (no way), bridge, plank (nobody sees below), juice. */
export const CLOTH = 0, STONE = 1, WALL = 2, WATER = 3, BRIDGE = 4, PLANK = 5, JUICE = 6;
export type Kind = 'plain' | 'scout' | 'fast' | 'big' | 'mind' | 'wing' | 'queen';
export const KINDS: Kind[] = ['plain', 'scout', 'fast', 'big', 'mind', 'wing', 'queen'];
const SPEED: Record<Kind, number> = { plain: 4, scout: 4, fast: 6, big: 2.8, mind: 4, wing: 4, queen: 2 };
type XY = [number, number];
/** How ants decide; check.mjs measures what these numbers do. */
export const LAW = { base: 0.12, pow: 2.4, out: 1.5, home: 1.9, near: 3, damp: 5, sweet: 0.05 };
export interface Ground { cells: number[]; nests: XY[]; cakes: [number, number, number][]; bowls: XY[]; bridges: number[][]; ants: number[]; time: number; wind?: boolean; rain?: boolean; dusk?: boolean; move?: XY; juice?: number; leaf?: number }
export interface Kit { cloth: number; cup: number; syrup: number; mint: number; bowl: number }
export const BARE: Kit = { cloth: 0, cup: 0, syrup: 0, mint: 0, bowl: 0 };
export const wide = (k: Kit): number => 1 + 0.5 * k.cloth, cupOf = (k: Kit): number => 34 + 10 * k.cup, dropsOf = (k: Kit): number => 40 + 12 * k.syrup, dripOf = (k: Kit): number => 0.6 * 1.1 ** k.syrup, mintOf = (k: Kit): number => 1 + k.mint, bowlOf = (k: Kit): number => 12 + 5 * k.bowl;
export interface Ant { k: Kind; home: number; at: number; to: number; u: number; d: number; load: 0 | 1 | 2; n: number; in: number; lost: number; way: number[]; step: number; mem: number; air: number; ax: number; ay: number; bx: number; by: number; mine: number; from: number; stop: number }
export type Event = { what: 'crumb' | 'home' | 'fed' | 'full' | 'bowl' | 'road' | 'cut' | 'wind' | 'rain' | 'move' | 'queen' | 'land' | 'rush' | 'last' | 'back'; at: number; k?: Kind; n?: number; mine?: boolean };
const DX = [1, 1, 0, -1, -1, -1, 0, 1], DY = [0, 1, 1, 1, 0, -1, -1, -1];
export const cell = (x: number, y: number): number => y * W + x, cx = (i: number): number => (i % W) + 0.5, cy = (i: number): number => Math.floor(i / W) + 0.5;
export interface State { t: number; seed: number; smell: number[]; mine: number[]; damp: number[]; heat: number[]; heatMine: number[]; ants: Ant[]; cakes: number[]; bowls: { n: number; wait: number }[]; water: number; drops: number; mints: { at: number; left: number }[]; mintWait: number[]; gate: number; wind: number; nests: XY[]; rainAt: number; slow: number; wiped: number; drawn: number; taken: number; fed: number; lamps: XY[] }

export class Colony {
  readonly g: Ground; readonly kit: Kit; s: State; events: Event[] = []; private dist: Int16Array[] = []; private away: Int16Array = new Int16Array(N); private blocked = new Uint8Array(N); private tick = 0; private hot = 0; private hotAt = -1; private hush = 0; roads = 0;
  constructor(g: Ground, kit: Kit, seed: number, old: State | null = null) {
    this.g = g; this.kit = kit; const total = g.ants.reduce((a, b) => a + b, 0); this.s = old ?? { t: 0, seed, smell: Array(N).fill(0) as number[], mine: Array(N).fill(0) as number[], damp: Array(N).fill(0) as number[], heat: Array(N).fill(0) as number[], heatMine: Array(N).fill(0) as number[], ants: [], cakes: g.cakes.map((c) => c[2]), bowls: g.bowls.map(() => ({ n: 0, wait: 0 })), water: cupOf(kit), drops: dropsOf(kit), mints: [], mintWait: [], gate: 0, wind: 0, nests: g.nests.map((n) => [...n] as XY), rainAt: 0, slow: 20, wiped: 0, drawn: 0, taken: 0, fed: 0, lamps: [[7, 7], [18, 7]] };
    if (!old) { const list: Kind[] = []; g.ants.forEach((n, i) => { for (let j = 0; j < n; j++) list.push(KINDS[i]); }); for (let i = list.length - 1; i > 0; i--) { const j = Math.floor(this.rnd() * (i + 1)); [list[i], list[j]] = [list[j], list[i]]; } if (total && list[0] !== 'plain') { const j = list.indexOf('plain'); if (j > 0) [list[0], list[j]] = [list[j], list[0]]; } const n = list.length; list.forEach((k, i) => { const part = i / n, at = k === 'queen' ? 60 : part < 0.4 ? 0.6 + (part / 0.4) * 14 : part < 0.8 ? 24 + ((part - 0.4) / 0.4) * 34 : Math.max(60, g.time - 60) + ((part - 0.8) / 0.2) * 10; this.add(k, at, i % g.nests.length); }); }
    this.ways();
  }
  add(k: Kind, wait: number, home = 0): void { this.s.ants.push({ k, home, at: this.nest(home), to: this.nest(home), u: 0, d: 0, load: 0, n: 0, in: wait, lost: 0, way: [], step: -1, mem: 0, air: 0, ax: 0, ay: 0, bx: 0, by: 0, mine: 0, from: 0, stop: 0 }); }
  private rnd(): number { this.s.seed = (this.s.seed + 0x6d2b79f5) >>> 0; const q = this.s.seed; let t = Math.imul(q ^ (q >>> 15), 1 | q); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  nest(i: number): number { const n = this.s.nests[i % this.s.nests.length]; return cell(n[0], n[1]); }
  get left(): number { return this.s.cakes.reduce((a, b) => a + b, 0); }
  get over(): boolean { return this.s.t >= this.g.time || this.left <= 0; }
  minted(i: number): boolean { return this.s.mints.some((m) => Math.abs((m.at % W) - (i % W)) <= 1 && Math.abs(Math.floor(m.at / W) - Math.floor(i / W)) <= 1); }
  private shut(i: number): boolean { const c = this.g.cells[i]; if (c === WALL || c === WATER) return true; if (c === BRIDGE) return !this.g.bridges[this.s.gate]?.includes(i); return false; }
  /** Steps to each nest and to the nearest cake for every place, new whenever a way opens or closes. */
  ways(): void {
    for (let i = 0; i < N; i++) this.blocked[i] = this.shut(i) || this.minted(i) ? 1 : 0; const run = (from: number[]): Int16Array => { const d = new Int16Array(N).fill(999), q = from.slice(); for (const i of q) d[i] = 0; for (let h = 0; h < q.length; h++) { const i = q[h], x = i % W, y = Math.floor(i / W); for (let k = 0; k < 8; k += 2) { const X = x + DX[k], Y = y + DY[k], j = cell(X, Y); if (X < 0 || Y < 0 || X >= W || Y >= H || this.blocked[j] || d[j] < 999) continue; d[j] = d[i] + 1; q.push(j); } } return d; };
    this.dist = this.s.nests.map((_, i) => run([this.nest(i)])); this.away = run(this.g.cakes.filter((_, i) => this.s.cakes[i] > 0).map((c) => cell(c[0], c[1])));
  }
  // ── what the hand does ──
  /** Wipes around a point; gives back how many places were cleaned. */
  wipe(x: number, y: number): number { const { s } = this, r = wide(this.kit) / 2; let n = 0; for (let j = Math.max(0, Math.floor(y - r)); j <= Math.min(H - 1, Math.floor(y + r)); j++) for (let i = Math.max(0, Math.floor(x - r)); i <= Math.min(W - 1, Math.floor(x + r)); i++) { const k = cell(i, j); if (s.water < 1 || (r > 0.6 && Math.hypot(i + 0.5 - x, j + 0.5 - y) > r + 0.15)) continue; if (r <= 0.6 && (i !== Math.floor(x) || j !== Math.floor(y))) continue; if (s.smell[k] < 0.12) continue; s.damp[k] = LAW.damp; if (s.smell[k] > 0.8 && !s.mine[k]) this.events.push({ what: 'cut', at: k }); s.smell[k] = 0; s.mine[k] = 0; s.water -= 1; s.wiped++; n++; } if (n) for (const a of s.ants) if (a.in <= 0 && a.air <= 0 && !a.load && Math.hypot(cx(a.at) - x, cy(a.at) - y) < r + 1.2) { a.d = (a.d + 2 + Math.floor(this.rnd() * 5)) % 8; a.stop = 0.7; } return n; }
  /** Draws a line of syrup on one place. */
  draw(i: number): boolean { const { s } = this, c = this.g.cells[i]; if (s.drops < 1 || c === STONE || c === WALL || c === WATER) return false; if (s.mine[i] && s.smell[i] > 2.6) return false; s.smell[i] = Math.max(3, s.smell[i]); s.mine[i] = 1; s.damp[i] = 0; s.drops -= 1; s.drawn++; return true; }
  get leaves(): number { return mintOf(this.kit) - this.s.mints.length - this.s.mintWait.length; }
  lay(i: number): boolean { if (this.leaves <= 0 || this.s.nests.some((n) => Math.abs(n[0] - (i % W)) < 3 && Math.abs(n[1] - Math.floor(i / W)) < 3)) return false; this.s.mints.push({ at: i, left: 20 }); this.ways(); return true; }
  turn(b: number): void { if (this.s.gate !== b) { this.s.gate = b; this.ways(); } }
  // ── the run of time ──
  step(dt: number): void {
    const { s, g } = this, t0 = s.t; s.t += dt; s.drops = Math.min(dropsOf(this.kit), s.drops + dripOf(this.kit) * dt); let news = false; for (const m of s.mints) if ((m.left -= dt) <= 0) { news = true; s.mintWait.push(20); } if (news) { s.mints = s.mints.filter((m) => m.left > 0); this.ways(); } s.mintWait = s.mintWait.map((v) => v - dt).filter((v) => v > 0); for (const b of s.bowls) if (b.wait > 0 && (b.wait -= dt) <= 0) { b.wait = 0; b.n = 0; this.events.push({ what: 'bowl', at: 0 }); }
    const past = (v: number): boolean => t0 < v && s.t >= v; if (past(g.time - 60)) this.events.push({ what: 'rush', at: 0 }); if (past(g.time - 20)) this.events.push({ what: 'last', at: 0 }); if (g.wind && Math.floor(t0 / 30) !== Math.floor(s.t / 30)) { s.wind = (s.wind + 1 + Math.floor(this.rnd() * 3)) % 4; this.events.push({ what: 'wind', at: s.wind }); } if (g.rain && Math.floor(t0 / 40) !== Math.floor(s.t / 40)) { s.rainAt = s.t; this.events.push({ what: 'rain', at: Math.floor(s.t / 40) % 2 }); } if (g.rain && s.rainAt && s.t - s.rainAt < 2) { const right = Math.floor(s.t / 40) % 2, x = Math.floor(((s.t - s.rainAt) / 2) * 13) + (right ? 13 : 0); for (let j = 0; j < H; j++) { s.smell[cell(Math.min(W - 1, x), j)] = 0; s.mine[cell(Math.min(W - 1, x), j)] = 0; } } if (g.move && past(120)) { s.nests[0] = [...g.move]; this.ways(); this.events.push({ what: 'move', at: this.nest(0) }); }
    this.tick += dt; if (this.tick > 0.25) { this.air(this.tick); this.tick = 0; } for (const a of s.ants) this.walk(a, dt);
  }
  private air(dt: number): void {
    const { s, g } = this, k = Math.exp(-0.14 * dt), km = Math.exp(-LAW.sweet * dt); this.hot = 0; this.hotAt = -1; let thick = 0; for (let i = 0; i < N; i++) { let v = s.smell[i] * (s.mine[i] ? km : k); if (s.damp[i] > 0) s.damp[i] = Math.max(0, s.damp[i] - dt); if (g.cells[i] === STONE) v = 0; if (g.cells[i] === JUICE) v = Math.max(v, 1.4); if (v < 0.02) { v = 0; s.mine[i] = 0; } s.smell[i] = v; if (s.mine[i]) s.heatMine[i] += v * dt; else { s.heat[i] += v * dt; if (v > 2.2) thick++; } const near = this.dist.some((d) => d[i] < 3) || this.away[i] < 3; if (!near && v > this.hot) { this.hot = v; this.hotAt = i; } }
    if (thick >= 8 && this.hush <= 0) { this.roads++; this.hush = 8; this.events.push({ what: 'road', at: 0 }); } this.hush -= dt; if (g.wind) { const x = [1, 0, -1, 0][s.wind], y = [0, 1, 0, -1][s.wind], old = s.smell.slice(), om = s.mine.slice(), p = 0.24 * dt; for (let i = 0; i < N; i++) { const X = (i % W) - x, Y = Math.floor(i / W) - y, j = X < 0 || Y < 0 || X >= W || Y >= H ? -1 : cell(X, Y), from = j < 0 ? 0 : old[j]; s.smell[i] = old[i] * (1 - p) + from * p; if (j >= 0 && om[j] && from * p > 0.05 && old[i] < 0.3) s.mine[i] = 1; } }
  }
  private walk(a: Ant, dt: number): void {
    const { s } = this; if (a.in > 0) { a.in -= dt; if (a.in > 0) return; a.at = a.to = this.nest(a.home); a.u = 0; a.d = this.best(a.at); a.lost = 0; a.step = a.way.length ? 0 : -1; a.mem = 6; a.air = 0; a.mine = 0; a.from = s.t; if (a.k === 'queen') this.events.push({ what: 'queen', at: a.at }); }
    if (a.air > 0) { a.air -= dt; if (a.air <= 0) { a.at = a.to = cell(Math.floor(a.bx), Math.floor(a.by)); a.u = 0; a.lost = 0; this.events.push({ what: 'land', at: a.at, k: a.k, mine: !!s.mine[a.at] }); } return; }
    if (a.stop > 0) { a.stop -= dt; return; } a.lost += dt; if (a.k === 'wing' && !a.load && a.lost > 9 && this.hotAt >= 0) { a.ax = cx(a.at); a.ay = cy(a.at); a.bx = cx(this.hotAt); a.by = cy(this.hotAt); a.air = 1.8; return; }
    a.u += (dt * SPEED[a.k]) / (a.d & 1 ? 1.414 : 1); let guard = 0; while (a.u >= 1 && guard++ < 3) { a.u -= 1; a.at = a.to; this.arrive(a); if (a.in > 0) return; this.choose(a); }
  }
  private arrive(a: Ant): void {
    const { s, g } = this, i = a.at, c = g.cells[i]; if (a.load === 0 && a.k !== 'queen') {
      for (let q = 0; q < g.cakes.length; q++) if (s.cakes[q] > 0 && Math.abs(g.cakes[q][0] - (i % W)) <= 1 && Math.abs(g.cakes[q][1] - Math.floor(i / W)) <= 1) { a.n = Math.min(s.cakes[q], a.k === 'big' ? 3 : 1); s.cakes[q] -= a.n; s.taken += a.n; a.load = 1; a.d = (a.d + 4) % 8; a.lost = 0; this.events.push({ what: 'crumb', at: i, k: a.k, n: a.n }); if (s.cakes[q] <= 0) this.ways(); break; }
    }
    if (a.load === 0) for (let q = 0; q < g.bowls.length; q++) { const b = s.bowls[q]; if (b.wait > 0 || Math.abs(g.bowls[q][0] - (i % W)) > 1 || Math.abs(g.bowls[q][1] - Math.floor(i / W)) > 1) continue; b.n++; s.fed++; a.load = 2; a.lost = 0; a.way = []; this.events.push({ what: 'fed', at: i, k: a.k, n: q, mine: a.mine > 4 }); if (b.n >= bowlOf(this.kit)) { b.wait = 20; this.events.push({ what: 'full', at: i, n: q }); } break; }
    if (a.load && this.dist[a.home % s.nests.length][i] <= 1) { if (a.load === 1) this.events.push({ what: 'home', at: i, k: a.k, n: a.n }); a.in = a.load === 2 ? (a.k === 'queen' ? 70 : 40) : 1.2; a.load = 0; return; }
    if (s.mine[i]) a.mine++; if (c === STONE) return; const v = a.k === 'queen' && a.load === 0 ? 6 : a.load === 1 ? a.n : a.load === 2 ? 0 : 0.05; if (v && s.damp[i] <= 0) { if (v >= 1 && s.smell[i] < 0.3) s.mine[i] = 0; s.smell[i] = Math.min(6, s.smell[i] + v); if (a.load === 1 && a.k === 'mind') a.way.push(i); }
  }
  /** The strongest way out of a hole. */
  private best(i: number): number { let v = 0.4, d = Math.floor(this.rnd() * 8); for (let k = 0; k < 8; k++) { const X = (i % W) + DX[k], Y = Math.floor(i / W) + DY[k]; if (X >= 0 && Y >= 0 && X < W && Y < H && this.s.smell[cell(X, Y)] * (0.7 + this.rnd() * 0.6) > v) { v = this.s.smell[cell(X, Y)]; d = k; } } return d; }
  /** One of the places before it: the stronger it smells the likelier, with a liking for going straight on. */
  private choose(a: Ant): void {
    const { s } = this, x = a.at % W, y = Math.floor(a.at / W), home = this.dist[a.home % s.nests.length]; if (a.k === 'mind' && !a.load && a.step >= 0 && a.way.length > 3) { const next = a.way[a.way.length - 1 - a.step]; if (next !== undefined && a.mem > 0 && !this.blocked[next] && Math.max(Math.abs((next % W) - x), Math.abs(Math.floor(next / W) - y)) <= 2) { if (s.smell[next] < 0.3) a.mem -= 0.25; a.step++; const dx = Math.sign((next % W) - x), dy = Math.sign(Math.floor(next / W) - y), d = DX.findIndex((v, k) => v === dx && DY[k] === dy); if (d >= 0) { a.d = d; a.to = next; return; } } else { a.step = -1; if (a.mem <= 0) a.way = []; } } if (a.load === 1 && a.k === 'mind' && a.lost < 0.3) a.way = [];
    let all = 0; const w = [0, 0, 0, 0, 0]; for (let q = 0; q < 5; q++) {
      const d = (a.d + q + 6) % 8, X = x + DX[d], Y = y + DY[d]; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; const j = cell(X, Y); if (this.blocked[j]) continue; if (d & 1 && (this.blocked[cell(X, y)] || this.blocked[cell(x, Y)])) continue; let sm = s.smell[j]; const bias = [0.3, 0.8, 1.5, 0.8, 0.3][q]; let v: number;
      if (a.load) v = (0.25 + sm) * bias * Math.exp((home[a.at] - home[j]) * LAW.home); else if (a.k === 'scout') v = bias; else if (a.k === 'queen') v = (0.2 + (s.mine[j] ? 6 : 0)) * bias * Math.exp((this.away[a.at] - this.away[j]) * 0.6); else { if (a.k === 'fast' && sm < this.hot * 0.45) sm = 0; if (a.k === 'wing' && a.lost < 1.5) sm = 0; v = (LAW.base + sm) ** LAW.pow * (sm > 0.25 ? bias : [0.45, 0.9, 1.3, 0.9, 0.45][q]) * (home[j] > home[a.at] ? LAW.out : 1); }
      if (!a.load && a.k !== 'queen' && this.away[j] < LAW.near && this.away[j] < this.away[a.at]) v = v * 3 + 0.4; w[q] = v; all += v;
    }
    if (all <= 0) { a.d = (a.d + 3 + Math.floor(this.rnd() * 3)) % 8; a.to = a.at; const d = a.d, X = x + DX[d], Y = y + DY[d]; if (X >= 0 && Y >= 0 && X < W && Y < H && !this.blocked[cell(X, Y)] && !(d & 1)) a.to = cell(X, Y); else if (this.blocked[a.at]) a.to = a.at; return; }
    let r = this.rnd() * all; for (let q = 0; q < 5; q++) { r -= w[q]; if (r <= 0 && w[q] > 0) { a.d = (a.d + q + 6) % 8; a.to = cell(x + DX[a.d], y + DY[a.d]); return; } }
  }
  /** Where an ant is just now, and which way it looks. */
  where(a: Ant): [number, number] { if (a.air > 0) { const k = 1 - a.air / 1.8; return [a.ax + (a.bx - a.ax) * k, a.ay + (a.by - a.ay) * k - Math.sin(k * Math.PI) * 1.6]; } return [cx(a.at) + (cx(a.to) - cx(a.at)) * a.u, cy(a.at) + (cy(a.to) - cy(a.at)) * a.u]; }
  /** Three places where one short line would have led a road to a bowl: for the picture afterwards and the leaf next time. */
  hint(): number { let best = -1, v = 0; for (let i = 0; i < N; i++) { const home = this.dist[0][i], cake = this.away[i]; if (home < 4 || cake < 4) continue; let near = 99; for (const b of this.g.bowls) near = Math.min(near, Math.hypot(b[0] - (i % W), b[1] - Math.floor(i / W))); const q = this.s.heat[i] / (3 + (near > 90 ? 0 : near)); if (q > v) { v = q; best = i; } } return best; }
}
