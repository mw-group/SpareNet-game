// One of Us Has the Wrong Map, the rules without pictures. A day is plain data: who asks whom about which place and side,
// which of two true sentences is said, who raises a flag, what everybody answers. Nobody ever lies: each reads from the own map.
export const PLACES = ['well', 'pond', 'bath', 'mill', 'windmill', 'clock', 'tree', 'tower', 'inn', 'bakery', 'melons', 'tea', 'sheep', 'ducks', 'stable', 'bees', 'post', 'barber', 'bridge', 'smith', 'school', 'stage', 'orchard', 'boat', 'lion', 'washing', 'light', 'fork'] as const;
export type Place = number;
/** Sides: north east south west, then the slanting ones north-east south-east south-west north-west. */
export const DX = [0, 1, 0, -1, 1, 1, -1, -1], DY = [1, 0, -1, 0, 1, -1, -1, 1];
export const opposite = (d: number): number => d < 4 ? (d + 2) % 4 : 4 + (d - 2) % 4;
export interface Route { to: Place; need: number; errors: number; half?: boolean; /** Chances that nobody, one, two have the wrong map. */ odds: [number, number, number]; asks: number; people: number; size: number; slant?: boolean; seen?: number; lamp?: number; pool: number }
/** `need` out of 100; check.mjs plays every route many times. */
export const ROUTES: Route[] = [
  { to: 8, need: 50, errors: 6, odds: [0, 1, 0], asks: 2, people: 4, size: 4, pool: 16 },
  { to: 2, need: 50, errors: 6, odds: [0, 1, 0], asks: 2, people: 4, size: 4, pool: 16 },
  { to: 11, need: 50, errors: 0, half: true, odds: [0, 1, 0], asks: 2, people: 4, size: 4, pool: 18 },
  { to: 21, need: 50, errors: 5, odds: [0.25, 0.75, 0], asks: 2, people: 4, size: 4, pool: 22 },
  { to: 10, need: 52, errors: 4, odds: [0.2, 0.8, 0], asks: 2, people: 4, size: 4, pool: 22 },
  { to: 3, need: 52, errors: 3, odds: [0.2, 0.8, 0], asks: 2, people: 4, size: 4, pool: 22 },
  { to: 16, need: 52, errors: 4, odds: [0, 0.35, 0.65], asks: 3, people: 5, size: 4, pool: 24 },
  { to: 5, need: 52, errors: 4, odds: [0.1, 0.5, 0.4], asks: 3, people: 5, size: 4, slant: true, pool: 24 },
  { to: 26, need: 52, errors: 4, odds: [0.2, 0.5, 0.3], asks: 2, people: 5, size: 4, slant: true, lamp: 1, pool: 28 },
  { to: 22, need: 54, errors: 4, odds: [0.1, 0.6, 0.3], asks: 3, people: 5, size: 4, slant: true, seen: 12, pool: 28 },
  { to: 23, need: 54, errors: 6, odds: [0, 0.4, 0.6], asks: 3, people: 5, size: 4, seen: 12, pool: 28 },
  { to: 27, need: 58, errors: 6, odds: [0, 1, 0], asks: 3, people: 4, size: 5, pool: 28 },
  { to: 25, need: 60, errors: 7, odds: [0.2, 0.5, 0.3], asks: 3, people: 5, size: 5, slant: true, pool: 28 },
  { to: 8, need: 62, errors: 5, odds: [0.2, 0.5, 0.3], asks: 3, people: 5, size: 5, slant: true, lamp: 1, pool: 28 },
];
/** What the whole party carries: notes (how many sentences back), tea (friends who tell a suspicion), bell (more questions), lamp (places lit). */
export interface Bag { notes: number; tea: number; bell: number; lamp: number }
export const PRICES: Record<keyof Bag, number[]> = { notes: [26, 46, 82], tea: [36, 98], bell: [58, 116], lamp: [70, 138, 162] };
export const OPENS: Record<keyof Bag, number> = { notes: 1, tea: 3, bell: 5, lamp: 7 };
export const reach = (level: number): number => [4, 8, 14, 99][level];
export const pay = (i: number, ok: boolean): number => Math.round((30 + 7 * i) * (ok ? 1 : 0.5));

export function dice(seed: number): () => number { let a = seed >>> 0 || 1; return () => { a = a + 0x6d2b79f5 >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const shuffle = <T,>(a: T[], r: () => number): T[] => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
/** Something somebody said: on my map, `side` of place a is b (-1: the village ends there, -2: I cannot see that). */
export interface Said { who: number; to: number; a: Place; side: number; b: Place; back?: boolean; flags: number[] }
export interface Question { who: number; to: number; a: Place; side: number }
/** An answer: the people named (also oneself), or an empty list for 'we are all fine'. */
export type Answer = number[];
export interface Extra { village?: Place[]; moved?: number[]; people?: number; wrong?: number; skill?: number; seed?: number }

export class Day {
  readonly n: number; readonly size: number; readonly truth: Place[]; readonly bad: Place[]; readonly moved: number[]; readonly wrong: number[]; readonly seen: boolean[][]; readonly said: Said[] = []; readonly backs: number[]; readonly flags: number[]; round = 0; readonly order: number[]; at = 0; readonly r: () => number; readonly asked: number[];
  readonly route: Route; readonly me: number;
  constructor(route: Route, seed: number, me = 0, extra: Extra = {}) {
    this.route = route; this.me = me;
    const r = this.r = dice(extra.seed ?? seed), n = this.n = extra.people ?? route.people, s = this.size = extra.village ? Math.round(Math.sqrt(extra.village.length)) : route.size, cells = s * s; for (let i = 0; i < 4; i++) r();
    if (extra.village) this.truth = extra.village.slice(); else { const pool = shuffle(Array.from({ length: route.pool }, (_, i) => i).filter((i) => i !== route.to), r).slice(0, cells - 1); this.truth = shuffle([route.to, ...pool], r); }
    this.bad = this.truth.slice(); if (route.half && !extra.moved) { const from = Math.floor(s / 2) * s, top = this.truth.slice(from).reverse(); for (let i = 0; i < top.length; i++) this.bad[from + i] = top[i]; } else { const at = extra.moved?.length ? extra.moved.slice() : shuffle(Array.from({ length: cells }, (_, i) => i), r).slice(0, route.errors); shuffle(at, r); at.forEach((c, i) => { this.bad[c] = this.truth[at[(i + 1) % at.length]]; }); }
    this.moved = this.bad.map((_, i) => i).filter((i) => this.bad[i] !== this.truth[i]);
    const u = r(), k = extra.wrong ?? (u < route.odds[0] ? 0 : u < route.odds[0] + route.odds[1] ? 1 : 2); this.wrong = shuffle(Array.from({ length: n }, (_, i) => i), r).slice(0, k).sort((a, b) => a - b);
    const keep = extra.village ? cells : route.seen ?? cells; this.seen = Array.from({ length: n }, () => { const on = Array.from({ length: cells }, () => false); shuffle(Array.from({ length: cells }, (_, i) => i), r).slice(0, keep).forEach((c) => { on[c] = true; }); return on; });
    this.backs = Array.from({ length: n }, () => 1); this.flags = Array.from({ length: n }, () => 1); this.asked = Array.from({ length: n }, () => 0); const first = Math.floor(r() * n); this.order = Array.from({ length: n }, (_, i) => (first + i) % n);
  }
  map(who: number): Place[] { return this.wrong.includes(who) ? this.bad : this.truth; }
  get over(): boolean { return this.round >= this.route.asks; }
  get asker(): number { return this.order[this.at]; }
  /** The next one asks; after everybody a new round with a fresh flag and a fresh question back. */
  next(): void { this.at++; if (this.at >= this.n) { this.at = 0; this.round++; this.backs.fill(1); this.flags.fill(1); } }
  step(cell: number, side: number): number { const x = cell % this.size + DX[side], y = Math.floor(cell / this.size) + DY[side]; return x < 0 || y < 0 || x >= this.size || y >= this.size ? -1 : y * this.size + x; }
  /** What stands on somebody's map on one side of a place: a place, -1 the end of the village, -2 cannot be seen. */
  read(who: number, a: Place, side: number): Place { const m = this.map(who), c = m.indexOf(a); if (c < 0 || !this.seen[who][c]) return -2; const q = this.step(c, side); return q < 0 ? -1 : this.seen[who][q] ? m[q] : -2; }
  sides(): number[] { return this.route.slant ? [0, 1, 2, 3, 4, 5, 6, 7] : [0, 1, 2, 3]; }
  /** Has this pair of neighbours been spoken of by this person already? */
  told(who: number, a: Place, side: number): boolean { const b = this.read(who, a, side); return this.said.some((s) => s.who === who && (s.a === a && s.side === side || s.a === b && s.b === a && s.side === opposite(side))); }
  /** The two true sentences somebody can choose from. */
  choices(q: Question): Said[] { const all = [q.side, opposite(q.side)].map((side) => ({ who: q.to, to: q.who, a: q.a, side: side, b: this.read(q.to, q.a, side), flags: [] as number[] })), good = all.filter((s) => s.b !== -2); return good.length ? good : [all[0]]; }
  say(s: Said): void { this.said.push(s); this.asked[s.who]++; }
  /** The one who answered asks the same back. */
  back(s: Said): Said { this.backs[s.who]--; const q: Said = { who: s.to, to: s.who, a: s.a, side: s.side, b: this.read(s.to, s.a, s.side), back: true, flags: [] }; this.said.push(q); return q; }
  same(who: number, s: Said): boolean { return s.b !== -2 && this.read(who, s.a, s.side) === s.b; }
  flag(who: number, s: Said): void { this.flags[who]--; s.flags.push(who); }

  // ── The friends played by the computer ──
  /** Asks around, a little more often those who were heard less, about something nobody has said yet. */
  ask(who: number): Question { const m = this.map(who), others = Array.from({ length: this.n }, (_, i) => i).filter((i) => i !== who), least = Math.min(...others.map((i) => this.asked[i])), to = this.pick(this.r() < 0.65 ? others.filter((i) => this.asked[i] === least) : others); for (let t = 0; t < 60; t++) { const c = Math.floor(this.r() * m.length), side = this.pick(this.sides()); if (!this.seen[who][c] || this.step(c, side) < 0) continue; const a = m[c]; if (t < 50 && (this.told(to, a, side) || this.said.some((s) => s.a === a && s.side === side) || this.read(to, a, side) === -2)) continue; return { who: who, to: to, a: a, side: side }; } return { who: who, to: to, a: m[this.seen[who].indexOf(true)], side: 1 }; }
  answer(q: Question): Said { const all = this.choices(q), fresh = all.filter((s) => !this.told(q.to, q.a, s.side) && s.b >= 0); return this.pick(fresh.length ? fresh : all); }
  /** Would a friend raise the flag, or ask back? A flag only when it is true, a question back mostly when it does not fit. */
  wantsFlag(who: number, s: Said): boolean { return this.flags[who] > 0 && s.who !== who && this.same(who, s) && this.r() < 0.22; }
  wantsBack(s: Said): boolean { return this.backs[s.who] > 0 && s.b !== -2 && this.r() < 0.2; }
  /** How likely each group of people has the wrong map, seen from one person who overlooks things now and then. */
  think(who: number, eye: number, wide = false, last = 99, lit: number[] = []): { h: Answer; p: number }[] {
    const w = this.route.odds, all: { h: Answer; p: number }[] = [], n = this.n, pairs = n * (n - 1) / 2; if (w[0]) all.push({ h: [], p: w[0] }); for (let i = 0; i < n; i++) { if (w[1]) all.push({ h: [i], p: w[1] / n }); if (w[2]) for (let j = i + 1; j < n; j++) all.push({ h: [i, j], p: w[2] / pairs }); } const e = this.route.half ? this.size * this.size / 2 : this.route.errors, cells = this.size * this.size, q = Math.max(0.1, (this.route.half ? 0.42 : 1 - (1 - e / cells) ** 2 * 1.0)), miss = 0.02;
    const weigh = (i: number, j: number, same: boolean): void => { for (const x of all) { const differ = x.h.includes(i) !== x.h.includes(j); x.p *= differ ? same ? 1 - q : q : same ? 1 - miss : miss; } };
    const from = Math.max(0, this.said.length - last); this.said.forEach((s, k) => { const fits = this.read(who, s.a, s.side); if (s.who !== who && s.b !== -2 && fits !== -2) { if (fits === s.b) weigh(who, s.who, true); else if (this.eyes(who, k) < eye) weigh(who, s.who, false); } for (const f of s.flags) if (f !== who && s.who !== who) weigh(f, s.who, true); if (wide && k >= from) for (let m = from; m < k; m++) { const t = this.said[m]; if (t.a === s.a && t.side === s.side && t.who !== s.who && t.who !== who && s.who !== who && t.b !== -2 && s.b !== -2) weigh(t.who, s.who, t.b === s.b); } });
    for (const c of lit) { const same = this.map(who)[c] === this.truth[c]; for (const x of all) x.p *= x.h.includes(who) ? same ? 1 - e / cells : e / cells : same ? 1 : 0.0001; } const sum = all.reduce((a, x) => a + x.p, 0) || 1; for (const x of all) x.p /= sum; return all.sort((a, b) => b.p - a.p);
  }
  /** Whether somebody noticed sentence k is decided once, not anew each time it is thought about. */
  private eyes(who: number, k: number): number { const t = Math.sin((who + 1) * 127.1 + k * 311.7 + this.truth[0] * 74.7) * 43758.5; return t - Math.floor(t); }
  guess(who: number, eye: number): Answer { return this.think(who, eye)[0].h; }
  private pick<T>(a: T[]): T { return a[Math.floor(this.r() * a.length)]; }
}
/** Points out of 100: around one phone 60 for right answers and 40 for those who find themselves out; alone 55 for your own answer, 10 for the friends, 35 for finding out. */
export interface Tally { points: number; right: number[]; self: number[]; share: number[]; bonus: number }
export function tally(wrong: number[], answers: Answer[], me = -1): Tally {
  const n = answers.length, most = me < 0 ? 40 : 35, right = answers.map((a) => wrong.length === 0 ? a.length ? 0 : 1 : Math.max(0, (a.filter((x) => wrong.includes(x)).length - a.filter((x) => !wrong.includes(x)).length) / wrong.length)), share = right.map((r, i) => r * (me < 0 ? 60 / n : i === me ? 55 : 10 / (n - 1))), self = wrong.filter((w) => answers[w].includes(w)), bonus = wrong.length ? most * self.length / wrong.length : right.every((r) => r === 1) ? most : 0;
  return { points: Math.round(share.reduce((a, b) => a + b, 0) + bonus), right: right, self: self, share: share, bonus: bonus };
}
