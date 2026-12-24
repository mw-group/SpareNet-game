// The market under the wood: places that hold phosphorus, trees that pay sugar for it, a net of limited length between them. Time is counted in hours of the wood. No pictures here.
export interface Tree { cells: number; buys: number; pays: number; sapling: number }
export interface Place { cells: number; full: number; gives: number; refill: number }

/** Birch, hazel, maple, oak, lime, beech, fir, the old oak. */
export const TREES: Tree[] = [
  { cells: 1, buys: 12, pays: 1.0, sapling: 550 }, { cells: 1, buys: 9, pays: 1.3, sapling: 700 }, { cells: 2, buys: 20, pays: 1.3, sapling: 880 }, { cells: 3, buys: 32, pays: 1.4, sapling: 1100 },
  { cells: 3, buys: 27, pays: 1.7, sapling: 1360 }, { cells: 4, buys: 42, pays: 1.7, sapling: 1670 }, { cells: 5, buys: 50, pays: 1.9, sapling: 2020 }, { cells: 6, buys: 62, pays: 2.2, sapling: 2420 },
];
/** Soil, root hole, snail shells, rotten wood, antler, river sand, near crack, leaf bed, deep crack, old mine. */
export const PLACES: Place[] = [
  { cells: 1, full: 110, gives: 12, refill: 1.5 }, { cells: 1, full: 80, gives: 10, refill: 3 }, { cells: 1, full: 70, gives: 20, refill: 0.5 }, { cells: 2, full: 280, gives: 26, refill: 4 }, { cells: 2, full: 260, gives: 42, refill: 0 },
  { cells: 3, full: 340, gives: 34, refill: 9 }, { cells: 3, full: 700, gives: 42, refill: 2 }, { cells: 4, full: 480, gives: 52, refill: 12 }, { cells: 4, full: 1200, gives: 62, refill: 3 }, { cells: 5, full: 1500, gives: 88, refill: 4 },
];
/** The net must be this long before a tree or a place comes into sight. */
export const TREE_AT = [5, 5, 6, 7, 8, 10, 12, 14], PLACE_AT = [5, 5, 6, 7, 7, 8, 9, 10, 11, 12];
export const STOCK = 120, START = 5, FIRST = 14, DAY = 24;

/** A thread: grown from 0 to 1. Trees are 0 to 7, places 10 to 19. */
export interface Thread { to: number; grown: number }
export interface Sick { tree: number; fed: number; until: number }
export interface Wood {
  hour: number; cells: number; sugar: number; stock: number; left: number[]; hunger: number[]; market: number[]; threads: Thread[];
  saplings: boolean[]; factor: number[]; sick: Sick[]; nextSick: number; seen: number; dice: number; saved: number; lost: number; earned: number;
}
export const begin = (dice = 7): Wood => ({ hour: 0, cells: START, sugar: 0, stock: 0, left: PLACES.map((p) => p.full), hunger: TREES.map(() => 1), market: TREES.map(() => 1), threads: [], saplings: TREES.map(() => false), factor: TREES.map(() => 1), sick: [], nextSick: FIRST, seen: 0, dice: dice, saved: 0, lost: 0, earned: 0 });
export const copy = (w: Wood): Wood => JSON.parse(JSON.stringify(w)) as Wood;

export const cellsOf = (to: number): number => (to < 10 ? TREES[to].cells : PLACES[to - 10].cells);
export const used = (w: Wood): number => w.threads.reduce((s, t) => s + cellsOf(t.to), 0);
export const free = (w: Wood): number => w.cells - used(w);
export const inSight = (w: Wood, to: number): boolean => w.cells >= (to < 10 ? TREE_AT[to] : PLACE_AT[to - 10]);
export const threadTo = (w: Wood, to: number): Thread | undefined => w.threads.find((t) => t.to === to);
/** What a tree pays for one portion right now. */
export const price = (w: Wood, tree: number): number => TREES[tree].pays * w.market[tree] * (0.4 + 0.6 * w.hunger[tree]);
/** What a place gives in an hour right now. */
export const flow = (w: Wood, place: number): number => (PLACES[place].gives * w.left[place]) / PLACES[place].full;
export const cellPrice = (w: Wood): number => Math.round(24 * 1.13 ** (w.cells - START));
export const saplingPrice = (w: Wood, tree: number): number => Math.round(TREES[tree].sapling * (1 + 0.12 * Math.min(5, w.hour / DAY)) * w.factor[tree]);
const roll = (w: Wood): number => { w.dice = (w.dice * 48271) % 2147483647; return w.dice / 2147483647; };

export type Event = { kind: 'yellow'; trees: number[] } | { kind: 'saved' | 'lost'; tree: number } | { kind: 'empty'; place: number };
export interface Flows { taken: number[]; sold: number[]; sugar: number }

/** Lets some hours pass, in steps of at most a quarter. The same whether one looks on, looks ahead or is away. */
export function pass(w: Wood, hours: number, events: Event[] = [], quiet = false): Flows {
  const all: Flows = { taken: PLACES.map(() => 0), sold: TREES.map(() => 0), sugar: 0 };
  for (let left = hours; left > 1e-9;) {
    const dt = Math.min(0.25, left); left -= dt; w.hour += dt;
    // New threads grow by themselves, one cell an hour.
    for (const t of w.threads) if (t.grown < 1) t.grown = Math.min(1, t.grown + dt / cellsOf(t.to));
    for (let i = 0; i < PLACES.length; i++) {
      const p = PLACES[i], t = threadTo(w, 10 + i);
      if (t && t.grown >= 1) { const before = w.left[i], a = Math.min(STOCK * 1.5 - w.stock, before * (1 - Math.exp((-p.gives / p.full) * dt))); if (a > 0) { w.left[i] -= a; w.stock += a; all.taken[i] += a; } if (before > p.full * 0.2 && w.left[i] <= p.full * 0.2) events.push({ kind: 'empty', place: i }); }
      w.left[i] = Math.min(p.full, w.left[i] + p.refill * dt);
    }
    const open = w.threads.filter((t) => t.to < 10 && t.grown >= 1).map((t) => t.to), ill = (k: number): Sick | undefined => w.sick.find((s) => s.tree === k);
    open.sort((a, b) => (ill(b) ? 1 : 0) - (ill(a) ? 1 : 0) || price(w, b) - price(w, a));
    const fed = TREES.map(() => 0);
    for (const k of open) {
      const n = Math.min(w.stock, TREES[k].buys * dt); if (n <= 0) continue;
      const pay = n * price(w, k); w.stock -= n; w.sugar += pay; w.earned += pay; all.sold[k] += n; all.sugar += pay; fed[k] = n / (TREES[k].buys * dt); const s = ill(k); if (s) s.fed += n;
    }
    w.stock = Math.min(STOCK, w.stock);
    for (let k = 0; k < TREES.length; k++) w.hunger[k] = Math.max(0, Math.min(1, w.hunger[k] - 0.12 * fed[k] * dt + 0.06 * dt));
    for (const s of w.sick.slice()) {
      const saved = s.fed >= TREES[s.tree].buys * 10; if (!saved && w.hour < s.until) continue;
      w.sick.splice(w.sick.indexOf(s), 1);
      if (saved) { w.market[s.tree] = Math.min(2, w.market[s.tree] + 0.2); w.factor[s.tree] = 0.6; w.saved++; events.push({ kind: 'saved', tree: s.tree }); } else { w.market[s.tree] = Math.max(0.55, w.market[s.tree] - 0.2); w.factor[s.tree] = 1.5; w.lost++; events.push({ kind: 'lost', tree: s.tree }); }
    }
    // Two trees turn yellow at the same time once a day, but only while somebody looks in now and then.
    if (w.hour >= w.nextSick) {
      w.nextSick += DAY;
      if (!quiet && w.hour - w.seen < DAY && w.saplings.some((x) => !x)) {
        const pool = TREES.map((_t, i) => i).filter((i) => inSight(w, i) && !w.sick.some((s) => s.tree === i)), two: number[] = [];
        while (two.length < 2 && pool.length) two.push(pool.splice(Math.floor(roll(w) * pool.length), 1)[0]);
        for (const k of two) w.sick.push({ tree: k, fed: 0, until: w.hour + DAY }); events.push({ kind: 'yellow', trees: two });
      }
    }
  }
  return all;
}
/** What the net would bring in these hours if nobody touched it. */
export function ahead(w: Wood, hours: number): { sugar: number; wood: Wood } { const c = copy(w); for (const t of c.threads) t.grown = 1; const f = pass(c, hours, [], true); return { sugar: f.sugar, wood: c }; }
export function connect(w: Wood, to: number, grown = 0): boolean { if (threadTo(w, to) || cellsOf(to) > free(w)) return false; w.threads.push({ to: to, grown: grown }); return true; }
export function letGo(w: Wood, to: number): void { w.threads = w.threads.filter((t) => t.to !== to); }
export function longer(w: Wood): boolean { const c = cellPrice(w); if (w.sugar < c) return false; w.sugar -= c; w.cells++; return true; }
export function raise(w: Wood, tree: number): boolean { const c = saplingPrice(w, tree); if (w.saplings[tree] || w.sugar < c) return false; w.sugar -= c; w.saplings[tree] = true; return true; }
export const cheapest = (w: Wood): number => { let k = -1; w.saplings.forEach((x, i) => { if (!x && inSight(w, i) && (k < 0 || saplingPrice(w, i) < saplingPrice(w, k))) k = i; }); return k; };
