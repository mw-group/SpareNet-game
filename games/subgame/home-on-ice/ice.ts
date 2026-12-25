// The rules, without pictures: a floe of six-sided cells that melts all day and is poured bigger every night. Moves go in,
// the state comes out. Everything the player is told beforehand is computed by the same functions that do it.

export type Job = 'fish' | 'wood' | 'water';
export const JOBS: Job[] = ['fish', 'wood', 'water'];
export interface Cell { q: number; r: number; t: number; item: string }
export interface Sea { id: string; thin: number; rim: number; storm: number; drift: number }
export interface Route { seas: Sea[]; people: Record<number, string>; seal: number[]; drift: number; warmAt: number; cold: number }
export const DAYS = 5;
const sea = (id: string, thin: number, rim: number, storm: number, drift = 1): Sea => ({ id, thin, rim, storm, drift });
export const SOUTH: Route = {
  seas: [sea('still', 0.6, 7, 5), sea('cod', 1.2, 10.5, 10), sea('wind', 2.5, 17, 25), sea('fog', 3.4, 20, 10), sea('seal', 4.6, 23, 15), sea('cape', 6, 24, 30, 0.9), sea('green', 7, 22.5, 12, 0.6), sea('shore', 6.4, 19.5, 15, 0.3)],
  people: { 1: 'noi', 3: 'amo', 5: 'bai' }, seal: [4], drift: 1, warmAt: 5, cold: 0.5,
};
/** The long winter: twelve seas, slower melting, half the driftwood. */
export const WINTER: Route = {
  seas: [sea('still', 0.8, 9.5, 5), sea('cod', 1.3, 11, 10), sea('wind', 1.8, 13, 25), sea('fog', 2.2, 13.5, 10), sea('seal', 2.9, 15, 15), sea('cape', 3.5, 17, 30), sea('lights', 3.8, 17.5, 10), sea('dark', 4.2, 18.5, 15), sea('bergs', 4.8, 20, 25), sea('seal', 5.4, 21.5, 15), sea('green', 6.2, 22, 12, 0.8), sea('shore', 6.4, 20, 15, 0.5)],
  people: { 1: 'noi', 3: 'amo', 6: 'bai' }, seal: [4, 9], drift: 0.62, warmAt: 9, cold: 0.6,
};
export const ROUTES = [SOUTH, WINTER];
export type Tool = 'hook' | 'pump' | 'net' | 'rack' | 'apron';
export const TOOLS: Tool[] = ['hook', 'pump', 'net', 'rack', 'apron'];
export const COST: Record<Tool, number> = { hook: 10, pump: 14, net: 12, rack: 10, apron: 18 };
/** One bucket makes a cell this much thicker, once a night; so many buckets make a new cell. */
export const BUCKET = 7.5, NEW = 4, SINK = 8, HOLD = 20, STORM = 9, START = 45;
export type Fire = 0 | 1 | 2;
export interface State {
  route: number; seed: number; sea: number; day: number; evening: boolean; cells: Cell[]; food: number; wood: number; warm: number; tools: Tool[]; folk: string[];
  hours: Record<Job, number>; buckets: number; pour: string[]; fire: Fire; sealAt: string; tries: number; all: number; log: number[][][];
}
export const key = (q: number, r: number): string => `${q},${r}`;
export const SIDES: [number, number][] = [[1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]];
const far = (a: { q: number; r: number }, b: { q: number; r: number }): number => (Math.abs(a.q - b.q) + Math.abs(a.r - b.r) + Math.abs(a.q + a.r - b.q - b.r)) / 2;
export function dice(a: number): () => number { return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** Two rings are seven and twelve more cells; two corners are left out. */
export function fresh(route = 0, seed = 1): State {
  const cells: Cell[] = []; for (let q = -2; q <= 2; q++) for (let r = -2; r <= 2; r++) if (Math.abs(q + r) <= 2 && !(q === 2 && r === -2) && !(q === -2 && r === 2)) cells.push({ q, r, t: START, item: '' });
  const put = (q: number, r: number, item: string): void => { cells.find((c) => c.q === q && c.r === r)!.item = item; }; put(0, 0, 'stove'); put(0, -1, 'hut'); put(-1, 0, 'bed0');
  return { route, seed, sea: 0, day: 0, evening: false, cells, food: 5, wood: 14, warm: 90, tools: [], folk: [], hours: { fish: 0, wood: 0, water: 0 }, buckets: 0, pour: [], fire: 1, sealAt: '', tries: 1, all: 1, log: [] };
}
export class Ice {
  s: State;
  constructor(s: State) { this.s = s; }
  get route(): Route { return ROUTES[this.s.route]; }
  get sea(): Sea { return this.route.seas[this.s.sea]; }
  get n(): number { return 1 + this.s.folk.length; }
  get days(): number { return this.s.sea * DAYS + this.s.day; }
  has(t: Tool): boolean { return this.s.tools.includes(t); }
  at(k: string): Cell | undefined { return this.s.cells.find((c) => key(c.q, c.r) === k); }
  where(item: string): Cell | undefined { return this.s.cells.find((c) => c.item === item); }
  /** Whole hours of work in a day: six, and three or four more for everybody who came. */
  get hours(): number { return [6, 9, 12, 16][this.n - 1]; }
  get least(): number { return 5 + 2 * this.n; }
  get most(): number { return 16 + 3 * this.n; }
  get fishRate(): number { return this.has('net') ? 1.5 : 1.2; }
  get woodRate(): number { return (this.has('hook') ? 2.2 : 1.7) * this.route.drift * this.sea.drift; }
  /** Buckets that freeze from one hour of drawing water: fewer the farther south. */
  get waterRate(): number { const all = this.route.seas.length * DAYS; return Math.round((this.has('pump') ? 8.8 : 6.7) * (1 - (1 - this.route.cold) * (this.days / (all - 1))) * 10) / 10; }
  gain(j: Job, h: number): number { return j === 'fish' ? h * this.fishRate : j === 'wood' ? h * this.woodRate : Math.floor(h * this.waterRate + 0.001); }
  get eat(): number { return 1.7 * this.n + 0.5; }
  /** Beds beside the stove are warm by themselves. */
  get cosy(): number { const f = this.where('stove'); return f ? this.s.cells.filter((c) => c.item.startsWith('bed') && far(c, f) === 1).length : 0; }
  get need(): number { return (1.4 + 0.35 * (this.n - 1)) * (this.s.sea >= this.route.warmAt ? 0.75 : 1) - 0.1 * this.cosy; }
  burn(f: Fire = this.s.fire): number { return Math.min(this.s.wood, this.need * [0.6, 1, 1.5][f]); }
  /** What a day of the middle fire takes. */
  get burnFull(): number { return this.need; }
  get stoveMelt(): number { return this.burn() * (this.has('rack') ? 1.5 : 7); }
  warmth(f: Fire = this.s.fire): number { const fed = Math.min(1, this.s.food / this.eat); return Math.max(0, Math.min(100, this.s.warm + (this.burn(f) - this.need) * 16 - (1 - fed) * 22)); }
  /** The weather of a day never changes, however often this sea is tried. The very first voyage has its own. */
  storm(sea = this.s.sea, day = this.s.day): boolean { const { seed, route } = this.s; if (day >= DAYS) { sea++; day = 0; } const z = this.route.seas[sea]; if (!z) return false; if (seed === 1 && route === 0) return [[], [3], [1, 3], [4], [2], [1, 3], [3], [1]][sea].includes(day); return dice(seed * 977 + sea * 53 + day * 7)() * 100 < z.storm; }
  /** What the sky says in the evening about tomorrow: right four times out of five for calm, always right about a storm. */
  get omen(): boolean { const { seed, sea: z, day } = this.s; return this.storm(z, day + 1) || dice(seed * 31 + z * 71 + day * 13)() < 0.1; }
  open(c: { q: number; r: number }, extra?: Set<string>): number { return SIDES.filter(([a, b]) => { const k = key(c.q + a, c.r + b); return !this.at(k) && !extra?.has(k); }).length; }
  /** How much a cell loses in a day of this sea. */
  loss(rim: boolean, sea = this.sea, storm = false): number { return sea.thin + (rim ? (sea.rim + (storm ? STORM : 0)) * (this.has('apron') ? 0.72 : 1) : 0); }
  get seaNext(): Sea { return this.s.day >= DAYS - 1 ? this.route.seas[this.s.sea + 1] ?? this.sea : this.sea; }
  /** Thickness tomorrow morning, and tomorrow evening if there is no storm, with everything as it stands now. */
  morrow(k: string): { dawn: number; dusk: number } {
    const p = new Set(this.s.pour), c = this.at(k), [q, r] = k.split(',').map(Number); let dawn = (c ? c.t : 0) + (p.has(k) ? (c ? BUCKET : NEW * BUCKET) : 0); if (c?.item === 'stove') dawn -= this.stoveMelt; return { dawn, dusk: dawn - this.loss(this.open({ q, r }, p) > 0, this.seaNext) };
  }
  get spent(): number { return this.s.pour.reduce((n, k) => n + (this.at(k) ? 1 : NEW), 0); }
  get left(): number { return this.s.buckets - this.spent; }
  /** Why no water can go there, or nothing. */
  bar(k: string): '' | 'poor' | 'far' | 'full' | 'seal' {
    const c = this.at(k), { pour, sealAt } = this.s; if (k === sealAt) return 'seal'; if (this.left < (c ? 1 : NEW)) return 'poor'; if (c) return ''; const [q, r] = k.split(',').map(Number);
    if (!SIDES.some(([a, b]) => this.at(key(q + a, r + b)))) return 'far'; return this.s.cells.length + pour.filter((p) => !this.at(p)).length >= this.most ? 'full' : '';
  }
  pour(k: string): boolean { if (!this.s.evening || this.s.pour.includes(k) || this.bar(k)) return false; this.s.pour.push(k); return true; }
  take(k: string): boolean { const i = this.s.pour.indexOf(k); if (i < 0) return false; this.s.pour.splice(i, 1); return true; }
  /** Things change places when the other cell is taken as well. */
  canMove(from: string, to: string): '' | 'thin' | 'seal' | 'far' { const a = this.at(from), b = this.at(to); if (!a?.item || !b) return 'far'; if (to === this.s.sealAt) return 'seal'; return b.t < HOLD || (b.item && a.t < HOLD) ? 'thin' : ''; }
  move(from: string, to: string): boolean { if (from === to || this.canMove(from, to)) return false; const a = this.at(from)!, b = this.at(to)!; [a.item, b.item] = [b.item, a.item]; return true; }
  build(t: Tool): boolean { if (this.has(t) || this.s.wood < COST[t]) return false; this.s.wood -= COST[t]; this.s.tools.push(t); return true; }
  /** Puts a thing on the thickest free cell; false when there is none. */
  place(item: string, near = this.where('stove')): boolean { const c = this.s.cells.filter((q) => !q.item && q.t >= HOLD && key(q.q, q.r) !== this.s.sealAt).sort((a, b) => (near ? far(a, near) - far(b, near) : 0) * 6 + b.t - a.t)[0]; if (!c) return false; c.item = item; return true; }
  /** Works through one day. Tells which cells sank and what slid where. */
  work(hours: Record<Job, number>): { storm: boolean; sunk: Cell[]; slid: [string, string, string][]; got: Record<Job, number> } {
    const { s } = this, storm = this.storm(), got = { fish: this.gain('fish', hours.fish), wood: this.gain('wood', hours.wood), water: this.gain('water', hours.water) }; s.hours = { ...hours }; s.food += got.fish; s.wood += got.wood; s.buckets = got.water; s.pour = []; if (this.route.seal.includes(s.sea) && s.day === 1) { const c = s.cells.filter((c) => !c.item && this.open(c) > 0).sort((a, b) => b.t - a.t)[0]; s.sealAt = c ? key(c.q, c.r) : ''; }
    const rims = s.cells.map((c) => this.open(c) > 0); s.cells.forEach((c, i) => { c.t -= this.loss(rims[i], this.sea, storm); }); const out = this.sinkAll(); if (s.sealAt && (s.day === 3 || !this.at(s.sealAt))) { s.sealAt = ''; s.food += 3; } s.evening = true; return { storm, got, ...out };
  }
  private sinkAll(): { sunk: Cell[]; slid: [string, string, string][] } {
    const { s } = this, sunk = s.cells.filter((c) => c.t < SINK), slid: [string, string, string][] = []; s.cells = s.cells.filter((c) => c.t >= SINK); const rank = (i: string): number => (i === 'stove' ? 0 : i === 'hut' ? 1 : i.startsWith('bed') ? 2 : 3);
    for (const d of sunk.filter((q) => q.item).sort((a, b) => rank(a.item) - rank(b.item))) { const o = s.cells.filter((c) => !c.item && key(c.q, c.r) !== s.sealAt).sort((a, b) => far(a, d) * 20 - a.t - far(b, d) * 20 + b.t)[0] ?? s.cells.filter((c) => rank(c.item) > rank(d.item)).sort((a, b) => far(a, d) - far(b, d))[0]; if (o) { slid.push([d.item, key(d.q, d.r), key(o.q, o.r)]); o.item = d.item; } }
    this.join(); return { sunk, slid };
  }
  /** Pieces without the stove come floating back and lie down at the nearest free place. */
  private join(): void {
    const { s } = this; if (!s.cells.length) return; const home = this.where('stove') ?? s.cells[0], seen = new Set([key(home.q, home.r)]), go = [home]; while (go.length) { const c = go.pop()!; for (const [a, b] of SIDES) { const k = key(c.q + a, c.r + b), o = this.at(k); if (o && !seen.has(k)) { seen.add(k); go.push(o); } } }
    for (const c of s.cells.filter((o) => !seen.has(key(o.q, o.r)))) { let best: [number, number] | null = null, v = 1e9; for (const k of seen) { const [q, r] = k.split(',').map(Number); for (const [a, b] of SIDES) { const p = { q: q + a, r: r + b }; if (!this.at(key(p.q, p.r)) && far(p, c) < v) { v = far(p, c); best = [p.q, p.r]; } } } if (best) { [c.q, c.r] = best; seen.add(key(c.q, c.r)); } }
  }
  /** Supper, fire and frost; then the next morning. */
  night(): { fresh: string[]; thicker: string[]; ended: '' | 'sea' | 'home' | 'small' | 'cold'; sunk: Cell[]; slid: [string, string, string][]; hungry: boolean } {
    const { s } = this, burn = this.burn(), melt = this.stoveMelt, hungry = s.food < this.eat - 0.01, stove = this.where('stove'), fresh: string[] = [], thicker: string[] = []; s.warm = this.warmth(); s.food = Math.max(0, s.food - this.eat); s.wood -= burn;
    for (const k of s.pour) { const c = this.at(k); if (c) { c.t += BUCKET; thicker.push(k); } else { const [q, r] = k.split(',').map(Number); s.cells.push({ q, r, t: NEW * BUCKET, item: '' }); fresh.push(k); } } if (stove) stove.t -= melt; s.pour = []; s.buckets = 0; s.log.push(s.cells.map((c) => [c.q, c.r, Math.round(c.t)]));
    const out = this.sinkAll(); s.evening = false; s.day++; const ended = s.cells.length < this.least ? 'small' : s.warm <= 0 ? 'cold' : s.day < DAYS ? '' : s.sea + 1 >= this.route.seas.length ? 'home' : 'sea'; return { fresh, thicker, ended, hungry, ...out };
  }
  /** Into the next sea; tells who is found there. */
  next(): string { const { s } = this; s.sea++; s.day = 0; s.tries = 1; s.all++; s.log = []; const who = this.route.people[s.sea] ?? ''; if (who && !s.folk.includes(who)) { s.folk.push(who); if (!this.place(`bed${s.folk.length}`)) { const c = s.cells.find((q) => !q.item) ?? s.cells.find((q) => !/^(stove|hut|bed)/.test(q.item)); if (c) c.item = `bed${s.folk.length}`; } s.food += 3; } return who; }
  /** From the first day of this sea again, with a little more ice. `from` is the state this sea began with. */
  static again(from: State, tries: number, all: number): State {
    const s: State = JSON.parse(JSON.stringify(from)), g = new Ice(s); s.day = 0; s.evening = false; s.log = []; s.pour = []; s.tries = tries; s.all = all; for (const c of s.cells) c.t += 10 * (tries - 1); while (s.cells.length < Math.min(g.most, 8 + 2 * g.n + tries - 2)) { const o = s.cells.flatMap((c) => SIDES.map(([a, b]) => ({ q: c.q + a, r: c.r + b }))).filter((p) => !g.at(key(p.q, p.r))).sort((a, b) => g.open(a) - g.open(b))[0]; s.cells.push({ ...o, t: 30, item: '' }); } s.food = Math.max(s.food, 6); s.wood = Math.max(s.wood, 8); s.warm = Math.max(s.warm, 70); return s;
  }
}
