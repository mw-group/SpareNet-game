// Tide Solitaire, the rules, without any drawing.
//
// Take a card one higher or one lower than the open card (king and ace are neighbours).
// A black card lifts the water by one row, a red card lowers it. A card whose row is under water,
// or that lies under another card, cannot be taken. Turning a card from the stock is waiting for the
// ebb: whatever its colour, it lowers the water by one row.
// Five cards taken in a row without the stock give a bucket, which lowers the water by one row.

/** A card is 0 to 51: suit * 13 + rank, suits spades, hearts, clubs, diamonds; the pearl follows and is followed by anything. */
export const PEARL = 52;
export const rankOf = (c: number): number => (c === PEARL ? -1 : c % 13);
export const suitOf = (c: number): number => (c === PEARL ? 4 : Math.floor(c / 13));
export const isRed = (c: number): boolean => suitOf(c) === 1 || suitOf(c) === 3;

/** A place in the layout: column (halves allowed) and row, row 0 at the bottom of the beach. */
export interface Place { x: number; row: number }
export interface Layout {
  places: Place[];
  /** Cards in the stock, and the water at the start. */
  stock: number;
  water: number;
  pearls: number;
}
/** What the platform hands out for a level. */
export interface Level { layout: Layout; seed: number }
export interface Deal { layout: Layout; cards: number[]; stock: number[]; spare: number[]; open: number }

export const CHAIN = 5;
export const MOST_BUCKETS = 2;
export const EXTRA = 5;

/** `taken[i]` tells whether the card on place i is gone; `next` counts the cards turned from the stock. */
export interface State {
  taken: boolean[];
  left: number;
  open: number;
  next: number;
  water: number;
  chain: number;
  buckets: number;
  points: number;
}

/** Numbers that depend on the seed only, the same on every machine. */
export function dice(seed: number): () => number {
  let s = (seed * 2654435761) >>> 0 || 1;
  return () => {
    s ^= s << 13; s >>>= 0;
    s ^= s >>> 17;
    s ^= s << 5; s >>>= 0;
    return s / 4294967296;
  };
}

export function deal(layout: Layout, seed: number): Deal {
  const roll = dice(seed);
  const deck = Array.from({ length: 52 }, (_, i) => i);
  for (let i = deck.length - 1; i > 0; i--) { const k = Math.floor(roll() * (i + 1)); [deck[i], deck[k]] = [deck[k], deck[i]]; }
  const n = layout.places.length;
  const cards = deck.slice(0, n), open = deck[n], stock = deck.slice(n + 1, n + 1 + layout.stock);
  for (let i = 0; i < layout.pearls; i++) stock[Math.floor(((i + 0.3 + roll() * 0.6) / layout.pearls) * stock.length)] = PEARL;
  return { layout: layout, cards: cards, stock: stock, spare: deck.slice(n + 1 + layout.stock, n + 1 + layout.stock + EXTRA), open: open };
}

export const startOf = (d: Deal): State => ({ taken: d.cards.map(() => false), left: d.cards.length, open: d.open, next: 0, water: d.layout.water, chain: 0, buckets: 0, points: 0 });
export const topRow = (l: Layout): number => l.places.reduce((m, p) => Math.max(m, p.row), 0);

/** The places that lie on top of place i: one row higher on the beach and less than a card away. */
export function covers(l: Layout): number[][] {
  return l.places.map((p) => l.places.map((q, k) => (q.row === p.row + 1 && Math.abs(q.x - p.x) < 0.95 ? k : -1)).filter((k) => k >= 0));
}

export const fits = (a: number, b: number): boolean => {
  if (a === PEARL || b === PEARL) return true;
  const d = Math.abs(rankOf(a) - rankOf(b));
  return d === 1 || d === 12;
};
export const free = (s: State, i: number, cover: number[][]): boolean => !s.taken[i] && cover[i].every((k) => s.taken[k]);
export const dry = (d: Deal, s: State, i: number): boolean => d.layout.places[i].row >= s.water;
export const canTake = (d: Deal, s: State, i: number, cover: number[][]): boolean => free(s, i, cover) && dry(d, s, i) && fits(d.cards[i], s.open);

/** The water after card c lands on the open pile. The top row always stays dry. */
const tide = (d: Deal, water: number, c: number): number => (c === PEARL ? water : isRed(c) ? Math.max(0, water - 1) : Math.min(topRow(d.layout), water + 1));

export function take(d: Deal, s: State, i: number): State {
  const taken = s.taken.slice();
  taken[i] = true;
  const chain = s.chain + 1;
  return {
    taken: taken, left: s.left - 1, open: d.cards[i], next: s.next, water: tide(d, s.water, d.cards[i]), chain: chain,
    buckets: Math.min(MOST_BUCKETS, s.buckets + (chain % CHAIN === 0 ? 1 : 0)), points: s.points + 10 * Math.min(chain, 10),
  };
}
export function turn(d: Deal, s: State): State {
  const c = d.stock[s.next];
  return { ...s, open: c, next: s.next + 1, water: Math.max(0, s.water - 1), chain: 0 };
}
export const bail = (s: State): State => ({ ...s, buckets: s.buckets - 1, water: s.water - 1 });

export const stockLeft = (d: Deal, s: State): number => d.stock.length - s.next;
/** Nothing can be done any more. A bucket helps only if lowering the water frees a card that fits. */
export function stuck(d: Deal, s: State, cover: number[][]): boolean {
  if (!s.left || stockLeft(d, s) > 0) return false;
  const low = Math.max(0, s.water - s.buckets);
  return !d.cards.some((c, i) => free(s, i, cover) && d.layout.places[i].row >= low && fits(c, s.open));
}

/** Cards that must be left in the stock for two and for three stars. */
export const TWO = 2;
export const THREE = 5;
export const starsOf = (d: Deal, s: State): number => (stockLeft(d, s) >= THREE ? 3 : stockLeft(d, s) >= TWO ? 2 : 1);
export const pointsOf = (d: Deal, s: State): number => s.points + 50 * stockLeft(d, s) + 200;
