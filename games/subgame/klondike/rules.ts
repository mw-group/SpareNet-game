// Klondike: the rules alone, without pictures. A state is never changed, every move makes a new one.

/** A card is 0 to 51: suit * 13 + rank, rank 0 is the ace. Suits: 0 spades, 1 hearts, 2 clubs, 3 diamonds. */
export type CardId = number;
export const suitOf = (c: CardId): number => Math.floor(c / 13);
export const rankOf = (c: CardId): number => c % 13;
export const redOf = (c: CardId): boolean => suitOf(c) % 2 === 1;

export interface Column { down: CardId[]; up: CardId[] }
export interface State {
  cols: Column[];
  /** The last card is the top one. */
  stock: CardId[];
  waste: CardId[];
  /** How many cards of each suit are home. */
  home: number[];
}

/** Places: 0 to 6 the columns, 7 to 10 the home piles by suit, WASTE. A move of the stock is DRAW alone. */
export const HOME = 7, WASTE = 11, STOCK = 12;
/** From where, to where, how many cards. */
export type Move = [from: number, to: number, n: number];
export const DRAW: Move = [STOCK, WASTE, 0];

/** Small random numbers that are the same on every machine. */
export function dice(seed: number): () => number {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export function shuffled(n: number, seed: number): number[] {
  const roll = dice(seed * 7919 + 13), list = Array.from({ length: n }, (_, i) => i);
  for (let i = n - 1; i > 0; i--) { const j = Math.floor(roll() * (i + 1)); [list[i], list[j]] = [list[j], list[i]]; }
  return list;
}

export function deal(number: number): State {
  const deck = shuffled(52, number), cols: Column[] = [];
  for (let i = 0; i < 7; i++) { const own = deck.splice(0, i + 1); cols.push({ down: own.slice(0, i), up: own.slice(i) }); }
  return { cols, stock: deck, waste: [], home: [0, 0, 0, 0] };
}

/** Whether `card` may lie on `under` in a column; an empty column takes kings. */
export const fits = (card: CardId, under: CardId | undefined): boolean =>
  under === undefined ? rankOf(card) === 12 : rankOf(card) === rankOf(under) - 1 && redOf(card) !== redOf(under);
export const last = <T>(list: readonly T[]): T | undefined => list[list.length - 1];

/** The cards a move takes, lowest first; empty when there are none. */
export function taken(s: State, from: number, n: number): CardId[] {
  if (from === WASTE) return s.waste.slice(-1);
  if (from >= HOME) return s.home[from - HOME] ? [(from - HOME) * 13 + s.home[from - HOME] - 1] : [];
  return n > 0 && n <= s.cols[from].up.length ? s.cols[from].up.slice(-n) : [];
}

export function allowed(s: State, [from, to, n]: Move): boolean {
  if (from === STOCK) return s.stock.length + s.waste.length > 0;
  const cards = taken(s, from, n);
  if (!cards.length || from === to || to === WASTE) return false;
  if (to >= HOME) return cards.length === 1 && (from < HOME || from === WASTE) && suitOf(cards[0]) === to - HOME && rankOf(cards[0]) === s.home[to - HOME];
  const under = last(s.cols[to].up);
  return (under !== undefined || !s.cols[to].down.length) && fits(cards[0], under);
}

/** Makes the move; `step` is how many cards the stock turns at once. */
export function play(s: State, move: Move, step: number): State {
  const [from, to, n] = move;
  if (from === STOCK) {
    if (!s.stock.length) return { ...s, stock: [...s.waste].reverse(), waste: [] };
    const k = Math.min(step, s.stock.length);
    return { ...s, stock: s.stock.slice(0, -k), waste: [...s.waste, ...s.stock.slice(-k).reverse()] };
  }
  const cards = taken(s, from, n), cols = s.cols.slice(), home = s.home.slice();
  let waste = s.waste;
  if (from === WASTE) waste = waste.slice(0, -1);
  else if (from >= HOME) home[from - HOME]--;
  else {
    let { down, up } = cols[from];
    up = up.slice(0, -n);
    if (!up.length && down.length) { up = down.slice(-1); down = down.slice(0, -1); }
    cols[from] = { down, up };
  }
  if (to >= HOME) home[to - HOME]++;
  else cols[to] = { down: cols[to].down, up: [...cols[to].up, ...cards] };
  return { cols, stock: s.stock, waste, home };
}

export const homeCount = (s: State): number => s.home[0] + s.home[1] + s.home[2] + s.home[3];
export const won = (s: State): boolean => homeCount(s) === 52;
export const hidden = (s: State): number => s.cols.reduce((n, c) => n + c.down.length, 0);

/** Where a card may go, best place first. Used by a tap on it. */
export function targets(s: State, from: number, n: number): number[] {
  const cards = taken(s, from, n), list: number[] = [];
  if (!cards.length) return list;
  const own = HOME + suitOf(cards[0]);
  if (allowed(s, [from, own, n])) list.push(own);
  const spots = [0, 1, 2, 3, 4, 5, 6].filter((to) => allowed(s, [from, to, n]));
  // A king that already lies on bare cloth has nothing to gain from another empty column.
  const idle = from < HOME && n === s.cols[from].up.length && !s.cols[from].down.length;
  for (const to of spots) if (s.cols[to].up.length || !idle) list.push(to);
  return list;
}

/** All moves that change something for the better or keep the game going, best first, without looking ahead. */
export function ideas(s: State, step: number): Move[] {
  const found: { m: Move; v: number }[] = [], add = (m: Move, v: number): void => { found.push({ m, v }); };
  for (let i = 0; i < 7; i++) {
    const { down, up } = s.cols[i];
    if (!up.length) continue;
    if (allowed(s, [i, HOME + suitOf(up[up.length - 1]), 1])) add([i, HOME + suitOf(up[up.length - 1]), 1], up.length === 1 && down.length ? 95 : rankOf(up[up.length - 1]) < 2 ? 90 : 60);
    for (let n = up.length; n > 0; n--) for (const to of targets(s, i, n)) {
      if (to >= HOME) continue;
      const whole = n === up.length;
      if (whole && down.length) add([i, to, n], 80 + down.length);
      else if (whole && s.cols[to].up.length) add([i, to, n], 40);
      // A part of a row moves only to free a card that can go home at once.
      else if (!whole && s.cols[to].up.length) { const bare = up[up.length - n - 1]; if (rankOf(bare) === s.home[suitOf(bare)]) add([i, to, n], 50); }
    }
  }
  for (const to of targets(s, WASTE, 1)) add([WASTE, to, 1], to >= HOME ? 70 : 45);
  // The stock helps only while it still hides or offers something that has a place.
  if (stockHelps(s, step)) add(DRAW, 20);
  return found.sort((a, b) => b.v - a.v).map((f) => f.m);
}

/** Whether going once through the stock brings up a card that can be placed. */
export function stockHelps(s: State, step: number): boolean {
  let t = s;
  for (let i = 0; i < 60 && t.stock.length + t.waste.length; i++) {
    t = play(t, DRAW, step);
    if (targets(t, WASTE, 1).length) return true;
  }
  return false;
}
