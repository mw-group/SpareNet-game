// Spider: the rules alone, without pictures. A state is never changed, every move makes a new one.

/** A card is 0 to 103. What it shows depends on how many suits are played: see `faceOf`. */
export type CardId = number;
/** The suit in a game with 1, 2 or 4 suits: 0 spades, 1 hearts, 2 clubs, 3 diamonds. */
export const suitIn = (c: CardId, suits: number): number => Math.floor(c / 13) % suits;
export const rankOf = (c: CardId): number => c % 13;
export const faceOf = (c: CardId, suits: number): number => suitIn(c, suits) * 13 + rankOf(c);

export interface Column { down: CardId[]; up: CardId[] }
export interface State {
  suits: number;
  cols: Column[];
  /** The last ten are dealt next, the very last to the first column. */
  stock: CardId[];
  /** Whole suits that are finished, each from king to ace. */
  done: CardId[][];
}

/** Places: 0 to 9 the columns, STOCK. Dealing is DEAL alone. */
export const COLS = 10, STOCK = 11;
/** From where, to where, how many cards. */
export type Move = [from: number, to: number, n: number];
export const DEAL: Move = [STOCK, 0, 0];

/** Small random numbers that are the same on every machine. */
export function dice(seed: number): () => number {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

export function deal(number: number, suits: number): State {
  const roll = dice(number * 7919 + 31 * suits), deck = Array.from({ length: 104 }, (_, i) => i), cols: Column[] = [];
  for (let i = 103; i > 0; i--) { const j = Math.floor(roll() * (i + 1)); [deck[i], deck[j]] = [deck[j], deck[i]]; }
  for (let i = 0; i < COLS; i++) { const own = deck.splice(0, i < 4 ? 6 : 5); cols.push({ down: own.slice(0, -1), up: own.slice(-1) }); }
  return { suits, cols, stock: deck, done: [] };
}

export const last = <T>(list: readonly T[]): T | undefined => list[list.length - 1];

/** How many cards at the front of a column lie in order and in one suit: so many can move together. */
export function loose(up: readonly CardId[], suits: number): number {
  let n = up.length ? 1 : 0;
  while (n < up.length && rankOf(up[up.length - n - 1]) === rankOf(up[up.length - n]) + 1 && suitIn(up[up.length - n - 1], suits) === suitIn(up[up.length - n], suits)) n++;
  return n;
}

export function taken(s: State, from: number, n: number): CardId[] { return from < COLS && n > 0 && n <= loose(s.cols[from].up, s.suits) ? s.cols[from].up.slice(-n) : []; }

/** Cards are dealt only when no column is empty. */
export const mayDeal = (s: State): boolean => s.stock.length > 0 && s.cols.every((c) => c.up.length > 0);

export function allowed(s: State, [from, to, n]: Move): boolean {
  if (from === STOCK) return mayDeal(s);
  const cards = taken(s, from, n);
  if (!cards.length || from === to || to < 0 || to >= COLS) return false;
  const under = last(s.cols[to].up);
  return under === undefined || rankOf(under) === rankOf(cards[0]) + 1;
}

/** Turns up what lies bare and takes finished suits away. */
function tidy(s: State, at: number[]): State {
  for (const i of at) {
    let { down, up } = s.cols[i];
    if (up.length >= 13 && rankOf(up[up.length - 1]) === 0 && loose(up, s.suits) >= 13) { s.done = [...s.done, up.slice(-13)]; up = up.slice(0, -13); }
    if (!up.length && down.length) { up = down.slice(-1); down = down.slice(0, -1); }
    s.cols[i] = { down, up };
  }
  return s;
}

export function play(s: State, m: Move): State { return tidy(raw(s, m), m[0] === STOCK ? [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] : [m[0], m[1]]); }

/** The cards as they lie right after the move, before a finished suit leaves and a hidden card turns up. */
export function raw(s: State, [from, to, n]: Move): State {
  const cols = s.cols.slice();
  if (from === STOCK) {
    const row = s.stock.slice(-COLS).reverse();
    for (let i = 0; i < COLS; i++) cols[i] = { down: cols[i].down, up: [...cols[i].up, row[i]] };
    return { ...s, cols, stock: s.stock.slice(0, -COLS) };
  }
  const cards = cols[from].up.slice(-n);
  cols[from] = { down: cols[from].down, up: cols[from].up.slice(0, -n) };
  cols[to] = { down: cols[to].down, up: [...cols[to].up, ...cards] };
  return { ...s, cols };
}

export const won = (s: State): boolean => s.done.length === 8;
export const hidden = (s: State): number => s.cols.reduce((n, c) => n + c.down.length, 0);

/** Where cards may go, best place first: onto their own suit, onto another, onto bare cloth. */
export function targets(s: State, from: number, n: number): number[] {
  const cards = taken(s, from, n), list: { to: number; v: number }[] = [];
  if (!cards.length) return [];
  const whole = n === s.cols[from].up.length && !s.cols[from].down.length;
  for (let to = 0; to < COLS; to++) {
    if (!allowed(s, [from, to, n])) continue;
    const under = last(s.cols[to].up);
    if (under === undefined) { if (!whole) list.push({ to, v: 0 }); }
    else list.push({ to, v: suitIn(under, s.suits) === suitIn(cards[0], s.suits) ? 100 + loose(s.cols[to].up, s.suits) : 50 - s.cols[to].down.length });
  }
  return list.sort((a, b) => b.v - a.v).map((l) => l.to);
}

/** Moves that make sense at first sight, best first. */
export function ideas(s: State): Move[] {
  const found: { m: Move; v: number }[] = [];
  for (let i = 0; i < COLS; i++) {
    const { up, down } = s.cols[i], n = loose(up, s.suits);
    if (!n) continue;
    const above = up[up.length - n - 1], sits = above !== undefined && rankOf(above) === rankOf(up[up.length - n]) + 1;
    for (const to of targets(s, i, n)) {
      const under = last(s.cols[to].up), same = under !== undefined && suitIn(under, s.suits) === suitIn(up[up.length - n], s.suits);
      if (under === undefined) found.push({ m: [i, to, n], v: 10 });
      else if (same) found.push({ m: [i, to, n], v: 80 + n });
      else if (!sits) found.push({ m: [i, to, n], v: n === up.length ? 60 - down.length : 40 });
    }
  }
  if (mayDeal(s)) found.push({ m: DEAL, v: 5 });
  return found.sort((a, b) => b.v - a.v).map((f) => f.m);
}
