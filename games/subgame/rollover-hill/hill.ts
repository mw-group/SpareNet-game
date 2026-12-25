// The rules without a picture: a sleeping giant with four sides, a handful of people on the upper one, five days, and then
// he turns over. Work is counted in days of one person. check.mjs lets stand-ins live through all sixteen turns.

/** The four sides, in the order in which they come up when he rolls to his right: belly, left ribs, back, right ribs. */
export type Side = 0 | 1 | 2 | 3;
export type Kind = '' | 'bush' | 'tree' | 'rock' | 'herb' | 'mark' | 'house' | 'field' | 'rack' | 'wall' | 'trough' | 'shelter' | 'wood' | 'brick';
export type Built = 'house' | 'field' | 'rack' | 'wall' | 'trough' | 'shelter' | 'wood' | 'brick';
export type Up = 'seeds' | 'tools' | 'rope';
export const COLS = 6, ROWS = 3, PLOTS = COLS * ROWS, TURNS = 16, DAYS = 5;
export const CAMP = 100, LEFT = 101, RIGHT = 102, TASK = 103;
/** What grows on each side, plot by plot (three rows of six, the farthest row first). m = a place with a story. */
const WILD = ['b.t..rm.....t..b.m', 'r.r..bmr..t.r..b.m', 't.t.tbm.t..ht.t..m', '.b..trm..t..b..h.m'];
export const FIELD = [1.3, 0.75, 0.95, 1], FUEL = [1, 1, 1.35, 1];
export const COLD = [0.2, 0.2, 0.3, 0.5, 0.7, 0.8, 0.8, 1, 1.2, 1.2, 1.1, 1.4, 1.6, 1.7, 1.7, 2];
/** The new thing of every turn: days of work it wants, and what happens as long as nobody has done it. */
export type Harm = '' | 'water' | 'sneeze' | 'deer' | 'dark' | 'chill' | 'stones' | 'eye';
export const TASKS: { work: number; harm: Harm; from: number }[] = [
  { work: 0, harm: '', from: 0 }, { work: 1, harm: '', from: 0 }, { work: 4, harm: 'water', from: 0 }, { work: 8, harm: 'sneeze', from: 0 }, { work: 6, harm: '', from: 0 }, { work: 5, harm: '', from: 0 }, { work: 13, harm: 'deer', from: 1 }, { work: 15, harm: 'dark', from: 0 },
  { work: 20, harm: 'chill', from: 0 }, { work: 20, harm: '', from: 0 }, { work: 27, harm: '', from: 0 }, { work: 32, harm: '', from: 0 }, { work: 36, harm: 'stones', from: 1 }, { work: 35, harm: '', from: 0 }, { work: 44, harm: 'eye', from: 2 }, { work: 62, harm: '', from: 0 },
];
/** Where he turns before one can choose: to his right is +1. */
const FIXED = [1, -1, -1, 1];
export const PRICE: Record<Up | 'house', [first: number, times: number, most: number]> = { house: [26, 1.32, 8], seeds: [22, 1.3, 7], tools: [34, 1.38, 8], rope: [24, 1.35, 5] };
/** Stuff and days for the smaller things, and from which turn on they can be built. */
export const COST: Record<Built, { stuff: number; fuel?: number; work: number; from: number; hands: number }> = {
  house: { stuff: 0, work: 0.35, from: 0, hands: 2 }, field: { stuff: 0, work: 0.6, from: 0, hands: 2 }, wall: { stuff: 8, work: 0.5, from: 3, hands: 2 }, rack: { stuff: 12, work: 0.5, from: 1, hands: 2 }, trough: { stuff: 10, work: 0.5, from: 2, hands: 2 },
  wood: { stuff: 0, fuel: 12, work: 0.3, from: 5, hands: 1 }, brick: { stuff: 12, work: 0.3, from: 5, hands: 1 }, shelter: { stuff: 18, work: 0.8, from: 12, hands: 2 },
};
const STOCK: Partial<Record<Kind, number>> = { bush: 7, tree: 22, rock: 20, herb: 3, mark: 1 }, HANDS: Partial<Record<Kind, number>> = { bush: 2, tree: 3, rock: 3, herb: 1, mark: 1 };
export const isWild = (k: Kind): boolean => k === 'bush' || k === 'tree' || k === 'rock' || k === 'herb' || k === 'mark';
/** Can be put on the cart; a field cannot. */
export const portable = (k: Kind): boolean => k === 'house' || k === 'rack' || k === 'trough' || k === 'shelter' || k === 'wall';
export const priceOf = (u: Up | 'house', have: number): number => Math.round(PRICE[u][0] * PRICE[u][1] ** have);

export interface Plot { k: Kind; /** What is still to be got, or the work still to be done before it stands. */ left: number; built: boolean; /** Stays here, tied to stakes, when he turns. */ leave: boolean; /** Packing or staking, 0 to 1. */ tied: number; /** Times this ground has lain under him with a field on it. */ black: number; /** Lay under him. */ aged: boolean; food: number }
export interface Person { id: number; job: number; x: number; y: number; /** Reached the place. */ there: boolean }
export interface State {
  turn: number; side: Side; day: number; days: number; food: number; fuel: number; stuff: number; tired: number; people: Person[]; land: Plot[][]; levels: Record<Up, number>; /** Houses that belong to the village, wherever they stand. */ owned: number; cart: Kind[];
  /** Work done on the new thing of this turn; whether it was done in each turn. */ task: number; done: boolean[]; push: [number, number]; hummed: number; marks: boolean[]; ear: number; seen: boolean[]; last: number; lights: boolean; over: boolean; free: boolean; sea: boolean; lost: number; coal: number; deer: number;
}
export type News = { k: 'eat'; ok: boolean; warm: boolean } | { k: 'built'; p: number } | { k: 'gone'; p: number } | { k: 'got'; what: 'food' | 'fuel' | 'stuff'; n: number; p: number } | { k: 'task' } | { k: 'mark'; i: number } | { k: 'tied'; p: number } | { k: 'people'; n: number } | { k: 'sneeze' } | { k: 'stone'; p: number } | { k: 'deer'; p: number } | { k: 'dusk' } | { k: 'ear' } | { k: 'dawn' };
export interface Turned { dir: 1 | -1; from: Side; to: Side; slid: Kind[]; kept: number; pressed: { p: number; k: Kind }[]; back: number; found: number }

const empty = (): Plot => ({ k: '', left: 0, built: false, leave: false, tied: 0, black: 0, aged: false, food: 0 });
const wild = (side: number, p: number, first = false): Plot => { const c = WILD[side][p], k: Kind = c === 'b' ? 'bush' : c === 't' ? 'tree' : c === 'r' ? 'rock' : c === 'h' ? 'herb' : c === 'm' && first ? 'mark' : ''; return { ...empty(), k, left: STOCK[k] ?? 0, built: !!k }; };
export const fresh = (): State => ({
  turn: 0, side: 0, day: 0, days: DAYS, food: 6, fuel: 3, stuff: 8, tired: 0, people: Array.from({ length: 4 }, (_, i) => ({ id: i, job: -1, x: 2 + i * 0.5, y: 1.4, there: true })), land: [0, 1, 2, 3].map((s) => Array.from({ length: PLOTS }, (_, p) => wild(s, p, true))), levels: { seeds: 0, tools: 0, rope: 0 }, owned: 0, cart: [],
  task: 0, done: [], push: [0, 0], hummed: -9, marks: Array.from({ length: 8 }, () => false), ear: 0, seen: [true, false, false, false], last: 0, lights: true, over: false, free: false, sea: false, lost: 0, coal: 0, deer: 0,
});
export const colOf = (p: number): number => p % COLS, rowOf = (p: number): number => Math.floor(p / COLS);
/** Where people stand to do a job; the camp lies in the middle in front. */
export function place(job: number, n = 0): { x: number; y: number } { if (job >= 0 && job < 100) return { x: colOf(job) + ((n % 3) - 1) * 0.27, y: rowOf(job) + 0.24 }; if (job === LEFT) return { x: -0.85, y: 1 + n * 0.3 }; if (job === RIGHT) return { x: 5.85, y: 1 + n * 0.3 }; if (job === TASK) return { x: 3.6 + (n % 4) * 0.3, y: 2.62 + (n > 3 ? 0.25 : 0) }; return { x: 1.5 + (n % 6) * 0.34 + (n > 5 ? 0.17 : 0), y: 2.62 + Math.floor(n / 6) * 0.2 }; }

export class Hill {
  news: News[] = []; s: State; private r: () => number;
  constructor(state: State = fresh(), r: () => number = Math.random) { this.s = state; this.r = r; }
  get land(): Plot[] { return this.s.land[this.s.side]; }
  get under(): Side { return ((this.s.side + 2) % 4) as Side; }
  get n(): number { return this.s.people.length; }
  count(k: Kind): number { return this.land.filter((p) => p.k === k && p.built).length; }
  get beds(): number { return this.count('house') * 2; }
  get harm(): Harm { const t = this.s.free ? undefined : TASKS[this.s.turn]; return t && !this.s.done[this.s.turn] && this.s.day >= t.from ? t.harm : ''; }
  get cold(): number { return this.s.free ? 0.9 : COLD[Math.min(TURNS - 1, this.s.turn)]; }
  /** Carrying water costs a little, unless there is a spring or a trough. */
  get dry(): boolean { return this.s.turn >= 2 && this.s.side !== 3 && !this.count('trough'); }
  /** How much one day of one person is worth today. */
  get pace(): number { const s = this.s, rough = Math.max(0, this.n - Math.max(4, this.beds)) / this.n; return (1 + 0.13 * s.levels.tools) * (1 - 0.08 * s.tired) * (this.dry ? 0.95 : 1) * (1 - 0.12 * rough) * (this.harm === 'chill' ? 0.92 : this.harm === 'eye' ? 0.95 : 1) * (this.s.done[13] ? 1.06 : 1); }
  get eats(): number { return this.n; }
  get burns(): number { return 0.72 * this.cold * this.n * FUEL[this.s.side] * (this.harm === 'dark' ? 1.25 : 1); }
  get keeps(): number { return this.n * (4 + 5 * this.count('rack')); }
  yield(p: Plot, side: number = this.s.side): number { return 2 * (1 + 0.09 * this.s.levels.seeds) * FIELD[side] * (1 + 0.1 * Math.min(3, p.black)); }
  /** Which way he will turn, and how strongly each side calls: [left, right]. */
  get pull(): [number, number] { const c = [this.s.push[0], this.s.push[1]] as [number, number]; this.land.forEach((p, i) => { if (p.k === 'house' && p.built) c[colOf(i) < 3 ? 0 : 1] += 1; }); return c; }
  get heading(): 1 | -1 { const s = this.s; if (!s.free && s.turn < 4) return FIXED[s.turn] as 1 | -1; const [l, r] = this.pull; return l > r ? -1 : r > l ? 1 : s.last < 0 ? -1 : 1; }
  workers(job: number): Person[] { return this.s.people.filter((p) => p.job === job); }
  hands(job: number): number {
    const s = this.s; if (job === CAMP) return 99; if (job === LEFT || job === RIGHT) return s.turn >= 4 || s.free ? 3 : 0; if (job === TASK) return !s.free && TASKS[s.turn].work > 0 && !s.done[s.turn] ? 8 : 0; const p = this.land[job]; if (!p || !p.k) return 0;
    if (!p.built) return COST[p.k as Built].hands; if (isWild(p.k)) return HANDS[p.k] ?? 0; return p.k === 'field' ? 2 : 0;
  }
  /** Sends one more to a place; the idle go first, then those of the camp. */
  send(job: number, id?: number): boolean { if (this.workers(job).length >= this.hands(job)) return false; const q = id !== undefined ? this.s.people.find((p) => p.id === id) : this.workers(-1)[0] ?? this.workers(CAMP)[0]; if (!q || q.job === job) return false; q.job = job; q.there = false; return true; }
  call(job: number): boolean { const q = this.workers(job).pop(); if (!q) return false; q.job = -1; q.there = false; return true; }
  open(k: Built): boolean { return this.s.free || this.s.turn >= COST[k].from; }
  /** The price of a thing here and now. */
  price(k: Built): number { return k === 'house' ? (this.s.cart.includes('house') ? 0 : priceOf('house', this.s.owned)) : portable(k) && this.s.cart.includes(k) ? 0 : COST[k].stuff; }
  can(k: Built): boolean { const s = this.s; if (!this.open(k)) return false; if (k === 'house' && !s.cart.includes('house') && s.owned >= PRICE.house[2]) return false; return this.price(k) <= s.stuff && (COST[k].fuel ?? 0) <= s.fuel; }
  build(k: Built, p: number): boolean {
    const s = this.s, q = this.land[p]; if (q.k || !this.can(k)) return false; const i = s.cart.indexOf(k); if (i >= 0) s.cart.splice(i, 1); else { s.stuff -= this.price(k); if (k === 'house') s.owned++; } s.fuel -= COST[k].fuel ?? 0;
    q.k = k; q.built = false; q.left = COST[k].work * (k === 'house' ? 1 / (1 + 0.2 * s.levels.rope) : 1); q.leave = k === 'field' || k === 'wood' || k === 'brick'; q.tied = k === 'wood' || k === 'brick' ? 1 : 0; q.aged = false; q.food = 0; return true;
  }
  /** Takes away what is not yet finished or no longer wanted. */
  clear(p: number): void { const q = this.land[p]; if (!q.k || isWild(q.k)) return; if (portable(q.k) && !q.built) this.s.cart.push(q.k); for (const w of this.workers(p)) { w.job = -1; w.there = false; } Object.assign(q, { ...empty(), black: q.black }); }
  buy(u: Up): boolean { const s = this.s, c = priceOf(u, s.levels[u]); if (s.levels[u] >= PRICE[u][2] || c > s.stuff) return false; s.stuff -= c; s.levels[u]++; return true; }
  get mayHum(): boolean { return this.s.turn >= 1 && this.s.hummed < this.s.turn - 1 && this.s.days === DAYS && this.s.day < DAYS; }
  hum(): void { if (!this.mayHum) return; this.s.hummed = this.s.turn; this.s.days += 2; }
  /** Things that the camp still has to pack or stake, those that take one minute first. */
  get loose(): number[] { return this.land.flatMap((p, i) => (p.built && !isWild(p.k) && p.k && p.tied < 1 ? [i] : [])); }
  tieWork(p: Plot): number { return (p.k === 'field' ? 0.3 : 0.42) / (1 + 0.2 * this.s.levels.rope) * (this.s.done[1] ? 0.9 : 1) * (this.s.done[9] ? 0.6 : 1); }

  /** dt in days. */
  step(dt: number): void {
    this.news = []; const s = this.s; if (s.over) return; const was = s.day, pace = this.pace;
    const spots = new Map<number, number>(); for (const q of s.people) { const n = spots.get(q.job) ?? 0; spots.set(q.job, n + 1); const to = place(q.job, n), dx = to.x - q.x, dy = to.y - q.y, d = Math.hypot(dx, dy), go = dt * 34; if (d > go) { q.x += (dx / d) * go; q.y += (dy / d) * go; q.there = q.there && d < 0.8; } else { q.x = to.x; q.y = to.y; q.there = true; } }
    for (const q of [...s.people]) {
      if (!q.there || q.job < 0) continue; const w = dt * pace; let j = q.job;
      if (j === CAMP) { const i = this.loose[0]; if (i === undefined) continue; const p = this.land[i]; p.tied += w / this.tieWork(p); if (p.tied >= 1) { p.tied = 1; this.news.push({ k: 'tied', p: i }); } continue; }
      if (j === LEFT || j === RIGHT) { s.push[j === LEFT ? 1 : 0] += dt * (s.done[4] ? 3 : 2); continue; }
      if (j === TASK) { if (s.done[s.turn]) { q.job = -1; q.there = false; continue; } s.task += w; if (s.task >= TASKS[s.turn].work) { s.done[s.turn] = true; s.stuff += s.turn + 4; this.news.push({ k: 'task' }); for (const o of this.workers(TASK)) { o.job = -1; o.there = false; } } continue; }
      const p = this.land[j]; if (!p.k) { q.job = -1; q.there = false; continue; }
      if (!p.built) { p.left -= w; if (p.left <= 0) { p.built = true; p.left = 0; this.news.push({ k: 'built', p: j }); if (p.k === 'house') this.settle(); if (p.k !== 'field') for (const o of this.workers(j)) { o.job = -1; o.there = false; } } continue; }
      if (p.k === 'field') { this.get('food', w * this.yield(p), j); continue; }
      const u = p.k === 'bush' ? 2 : p.k === 'tree' ? 4 * (s.side === 2 ? 1.6 : 1) : p.k === 'rock' ? 3 : 1, n = Math.min(p.left, p.k === 'mark' || p.k === 'herb' ? dt : w * u); p.left -= n;
      if (p.k === 'bush') this.get('food', n, j); else if (p.k === 'tree') this.get('fuel', n, j); else if (p.k === 'rock') this.get('stuff', n * (s.side === 1 ? 1.15 : 1), j); else if (p.k === 'herb') s.push[colOf(j) < 3 ? 0 : 1] += n * 4;
      if (p.left <= 0.001) { if (p.k === 'mark') { const i = s.side * 2 + (rowOf(j) === 1 ? 0 : 1); s.marks[i] = true; this.news.push({ k: 'mark', i }); s.stuff += 10 + s.turn; } this.news.push({ k: 'gone', p: j }); for (const o of this.workers(j)) { o.job = -1; o.there = false; } Object.assign(p, { ...empty(), black: p.black }); }
    }
    s.day += dt; const f = (d: number): number => Math.floor(d), noon = (d: number): boolean => was % 1 < d && s.day % 1 >= d;
    if (noon(0.45) && f(s.day) >= 1) { if (this.harm === 'sneeze' && f(s.day) === 3) this.sneeze(1); if (this.harm === 'stones') this.stone(); if (this.harm === 'deer') { const i = this.land.findIndex((p) => p.k === 'field' && p.built); if (i >= 0) { s.deer++; const eat = Math.min(s.food, 3 + this.n * 0.25); s.food -= eat; this.news.push({ k: 'deer', p: i }); } } if (this.harm === 'chill' && f(s.day) % 2 === 0) this.sneeze(0.35); }
    if (noon(0.78)) this.news.push({ k: 'dusk' });
    if (f(s.day) > f(was)) this.night();
  }
  private get(what: 'food' | 'fuel' | 'stuff', n: number, p: number): void { this.s[what] += n; const was = this.pots[what]; this.pots[what] += n; if (Math.floor(this.pots[what] / 2) > Math.floor(was / 2)) this.news.push({ k: 'got', what, n: 2, p }); }
  private pots = { food: 0, fuel: 0, stuff: 0 };
  /** A house brings two more people, until there are twenty. */
  private settle(): void { const s = this.s, want = Math.min(20, 4 + s.owned * 2); let n = 0; while (s.people.length < want && s.people.length < 4 + this.beds) { s.people.push({ id: s.people.length, job: -1, x: -1.4, y: 1.5, there: false }); n++; } if (n) this.news.push({ k: 'people', n }); }
  private sneeze(share: number): void { this.news.push({ k: 'sneeze' }); this.land.forEach((p, i) => { if (p.k !== 'field' || !p.built) return; const c = colOf(i), safe = this.land.some((q, j) => q.k === 'wall' && q.built && rowOf(j) === rowOf(i) && Math.abs(colOf(j) - c) <= 2); if (!safe && this.r() < share) { this.news.push({ k: 'gone', p: i }); this.clear(i); } }); }
  private stone(): void { const full = this.land.flatMap((p, i) => (p.k === 'house' || !p.k ? [i] : [])); if (!full.length) return; const i = full[Math.floor(this.r() * full.length)], p = this.land[i]; if (p.k === 'house') { if (this.count('shelter')) { this.s.stuff += 4; } else { this.s.owned--; this.s.stuff += Math.round(priceOf('house', this.s.owned) * 0.4); this.s.lost++; Object.assign(p, { ...empty(), black: p.black }); } } if (!p.k) Object.assign(p, { ...empty(), black: p.black, k: 'rock', left: 12, built: true }); this.news.push({ k: 'stone', p: i }); }
  private night(): void {
    const s = this.s; s.food = Math.min(s.food, this.keeps + this.n); const ok = s.food >= this.eats - 0.01, warm = s.fuel >= this.burns - 0.01; s.food = Math.max(0, s.food - this.eats); s.fuel = Math.max(0, s.fuel - this.burns); s.tired = ok && warm ? Math.max(0, s.tired - 1) : s.tired + 1; this.news.push({ k: 'eat', ok, warm }, { k: 'dawn' }); const swing = this.swing; s.food += swing; s.fuel += swing; s.stuff += swing; if (s.tired >= 4) { this.news.push({ k: 'ear' }); }
  }
  /** What the swing brings every morning from the two sides that hang beside this one, once it is built. */
  get swing(): number { const s = this.s; return s.done[11] ? 1 + [1, 3].reduce((n, d) => n + s.land[(s.side + d) % 4].filter((p) => p.k === 'field').length, 0) : 0; }
  /** The five days are over. */
  get due(): boolean { return this.s.day >= this.s.days - 0.0001; }
  get worn(): boolean { return this.s.tired >= 4; }
  /** He turns. Everything on the carts comes along, what is staked stays, the rest slides off. */
  roll(ear = false): Turned {
    const s = this.s, dir = this.heading, from = s.side, to = ((from + dir + 4) % 4) as Side, t: Turned = { dir, from, to, slid: [], kept: 0, pressed: [], back: 0, found: 0 }, here = this.land;
    here.forEach((p, i) => {
      if (!p.k || isWild(p.k)) return; if (!p.built) { if (portable(p.k)) s.cart.push(p.k); Object.assign(p, { ...empty(), black: p.black }); return; }
      const tied = p.tied >= 1 || ear; if (tied && !p.leave) { s.cart.push(p.k); Object.assign(p, { ...empty(), black: p.black }); } else if (tied) { t.kept++; if (p.k === 'field') p.food = 5 + s.levels.seeds; } else { t.slid.push(p.k); if (p.k === 'house') { s.owned--; s.lost++; } t.back += p.k === 'house' ? Math.round(priceOf('house', s.owned) * 0.4) : Math.round(COST[p.k as Built].stuff * 0.4); Object.assign(p, { ...empty(), black: p.black }); } void i;
    });
    // The side that goes under him.
    const low = s.land[(to + 2) % 4]; low.forEach((p, i) => { if (!p.k || isWild(p.k)) return; t.pressed.push({ p: i, k: p.k }); if (p.k === 'wood' || p.k === 'brick') { p.aged = true; return; } if (p.k === 'field') { Object.assign(p, { ...empty(), black: Math.min(3, p.black + 1) }); return; } if (p.k === 'house') { s.owned--; s.lost++; t.back += Math.round(priceOf('house', s.owned) * 0.4); } Object.assign(p, { ...empty(), black: p.black }); });
    s.stuff += t.back; s.side = to; s.last = dir; const first = !s.seen[to]; s.seen[to] = true;
    // What waits up here: piles come back as what they have become, fields give what was left on them, new things have grown.
    s.land[to].forEach((p, i) => { if (p.k === 'wood') { s.fuel += p.aged ? 36 : 12; if (p.aged) s.coal++; Object.assign(p, { ...empty(), black: p.black }); } else if (p.k === 'brick') { s.stuff += p.aged ? 30 : 12; Object.assign(p, { ...empty(), black: p.black }); } else if (p.k) { if (p.k === 'field') { s.food += p.food; p.food = 0; p.tied = 0; } else if (!isWild(p.k)) p.tied = 0; if (isWild(p.k) && p.k !== 'mark') p.left = STOCK[p.k]!; } else { const w = wild(to, i); if (w.k) Object.assign(p, { ...w, black: p.black }); } });
    if (!ear && !s.free) s.turn++; const n = s.turn; t.found = 10 + 4 * n + (first ? 6 : 0) + (to === 1 ? 8 : to === 2 ? 14 : 0); s.stuff += t.found; if (ear) { s.tired = 0; s.food = Math.max(s.food, this.n * 2); s.fuel = Math.max(s.fuel, this.burns * 2); s.ear++; }
    s.day = 0; s.days = DAYS; s.task = 0; s.push = [0, 0]; for (const q of s.people) { q.job = -1; q.there = true; const w = place(-1, q.id); q.x = w.x; q.y = w.y; } if (n >= TURNS && !s.free) s.over = true; this.pots = { food: 0, fuel: 0, stuff: 0 }; return t;
  }
  /** The last turn does not end before everybody is in the hand. */
  get stays(): boolean { return !this.s.free && this.s.turn === TURNS - 1 && !this.s.done[TURNS - 1]; }
  more(): void { this.s.days += 1; }
}
