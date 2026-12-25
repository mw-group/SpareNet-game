// Hedgehog's Basket, the rules and the reasoning, without any drawing.
//
// Under every leaf there is nothing, a good mushroom or a poisonous one. Turning a leaf with nothing
// under it shows two numbers: the good and the poisonous mushrooms on the eight places around it.
// The basket collects a good mushroom; turning a leaf with a mushroom under it, or reaching for a
// mushroom that is not there, costs a heart. The level is done when no good mushroom is left.

export const EMPTY = 0;
export const GOOD = 1;
export const BAD = 2;
export const STONE = 3;
export const HEARTS = 3;

export interface Board {
  w: number;
  h: number;
  /** What lies on every place. */
  kind: number[];
  /** What a turned leaf does not tell: 0 tells both numbers, 1 hides the good one, 2 the poisonous one. */
  hides: number[];
  /** The leaf that is turned from the beginning. */
  start: number;
}

/** A board as it is written down. */
export interface Start { start: number; rows: string[] }
/** Reads a board: . nothing, g good, b poisonous, # stone, 1 nothing (hides the good number), 2 nothing (hides the poisonous number). */
export function read(rows: string[], start: number): Board {
  const all = rows.join('');
  return {
    w: rows[0].length, h: rows.length, start: start,
    kind: [...all].map((c) => (c === 'g' ? GOOD : c === 'b' ? BAD : c === '#' ? STONE : EMPTY)),
    hides: [...all].map((c) => (c === '1' ? 1 : c === '2' ? 2 : 0)),
  };
}

export function around(b: Board, i: number): number[] {
  const x = i % b.w, y = Math.floor(i / b.w), out: number[] = [];
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
    const nx = x + dx, ny = y + dy;
    if ((dx || dy) && nx >= 0 && ny >= 0 && nx < b.w && ny < b.h && b.kind[ny * b.w + nx] !== STONE) out.push(ny * b.w + nx);
  }
  return out;
}
export const count = (b: Board, i: number, kind: number): number => around(b, i).filter((k) => b.kind[k] === kind).length;
export const amount = (b: Board, kind: number): number => b.kind.filter((k) => k === kind).length;

/** A leaf lies closed, or closed with a warning sign; it is turned; its mushroom is in the basket; or a mistake showed what was there. */
export type View = 'closed' | 'sign' | 'open' | 'basket' | 'spoilt';
export interface State { view: View[]; hearts: number; news: { kind: 'open' | 'basket' | 'spoilt' | 'ouch'; cell: number }[] }

export const hidden = (s: State, i: number): boolean => s.view[i] === 'closed' || s.view[i] === 'sign';
export const basket = (s: State): number => s.view.filter((v) => v === 'basket').length;
export const goodLeft = (b: Board, s: State): number => b.kind.filter((k, i) => k === GOOD && hidden(s, i)).length;
export const badLeft = (b: Board, s: State): number => b.kind.filter((k, i) => k === BAD && hidden(s, i)).length;
export const done = (b: Board, s: State): boolean => goodLeft(b, s) === 0;

function uncover(b: Board, s: State, first: number): void {
  const todo = [first];
  while (todo.length) {
    const i = todo.pop() as number;
    if (!hidden(s, i)) continue;
    s.view[i] = 'open';
    s.news.push({ kind: 'open', cell: i });
    // Nothing around at all: the neighbours turn by themselves.
    if (!b.hides[i] && !count(b, i, GOOD) && !count(b, i, BAD)) todo.push(...around(b, i));
  }
}
const spoil = (s: State, i: number): void => { s.view[i] = 'spoilt'; s.hearts--; s.news.push({ kind: 'spoilt', cell: i }); };

export function startOf(b: Board): State {
  const s: State = { view: b.kind.map((): View => 'closed'), hearts: HEARTS, news: [] };
  uncover(b, s, b.start);
  return s;
}
/** Turns a leaf. On a turned leaf whose mushrooms are all found it turns the leaves around. */
export function turn(b: Board, s: State, i: number): void {
  s.news = [];
  if (s.view[i] === 'open') {
    if (b.hides[i]) return;
    const near = around(b, i), found = (kind: number, view: View): number => near.filter((k) => s.view[k] === view || (s.view[k] === 'spoilt' && b.kind[k] === kind)).length;
    if (found(GOOD, 'basket') !== count(b, i, GOOD) || found(BAD, 'sign') !== count(b, i, BAD)) return;
    for (const k of near) if (s.view[k] === 'closed') { if (b.kind[k] === EMPTY) uncover(b, s, k); else spoil(s, k); }
  } else if (hidden(s, i)) { if (b.kind[i] === EMPTY) uncover(b, s, i); else spoil(s, i); }
}
export function pick(b: Board, s: State, i: number): void {
  s.news = [];
  if (!hidden(s, i)) return;
  if (b.kind[i] === GOOD) { s.view[i] = 'basket'; s.news.push({ kind: 'basket', cell: i }); return; }
  if (b.kind[i] === BAD) { spoil(s, i); return; }
  s.hearts--;
  s.news.push({ kind: 'ouch', cell: i });
  uncover(b, s, i);
}
export function sign(s: State, i: number): void {
  s.news = [];
  if (s.view[i] === 'closed') s.view[i] = 'sign';
  else if (s.view[i] === 'sign') s.view[i] = 'closed';
}

// ───────── Reasoning ─────────
// What can still lie under a leaf is a sum of 1 (nothing), 2 (good) and 4 (poisonous).

const FULL = 7;
interface Clue { cells: number[]; good: number; bad: number }

/** What the turned leaves tell about the closed ones; -1 stands for a number that is not shown. */
function clues(b: Board, s: State): Clue[] {
  const out: Clue[] = [];
  s.view.forEach((v, i) => {
    if (v !== 'open') return;
    const near = around(b, i), cells = near.filter((k) => hidden(s, k));
    if (!cells.length) return;
    const left = (kind: number): number => cells.filter((k) => b.kind[k] === kind).length;
    out.push({ cells: cells, good: b.hides[i] === 1 ? -1 : left(GOOD), bad: b.hides[i] === 2 ? -1 : left(BAD) });
  });
  return out;
}

/** Reasoning with one number at a time. */
function simple(can: number[], list: Clue[]): void {
  for (let again = true; again;) {
    again = false;
    const keep = (i: number, mask: number): void => { if ((can[i] & mask) !== can[i]) { can[i] &= mask; again = true; } };
    for (const c of list) {
      const wants: [number, number][] = [];
      if (c.good >= 0) wants.push([2, c.good]);
      if (c.bad >= 0) wants.push([4, c.bad]);
      if (c.good >= 0 && c.bad >= 0) wants.push([1, c.cells.length - c.good - c.bad]);
      for (const [bit, n] of wants) {
        const sure = c.cells.filter((i) => can[i] === bit).length, maybe = c.cells.filter((i) => can[i] & bit).length;
        if (sure === n) { for (const i of c.cells) if (can[i] !== bit) keep(i, FULL - bit); }
        else if (maybe === n) for (const i of c.cells) if (can[i] & bit) keep(i, bit);
      }
    }
  }
}

/** Tries every way to put the mushrooms under the leaves that touch a number, with the totals in mind. */
function thorough(b: Board, s: State, can: number[], list: Clue[]): boolean {
  const closed = can.map((_, i) => i).filter((i) => hidden(s, i) && b.kind[i] !== STONE), touched = new Set(list.flatMap((c) => c.cells));
  const seen = new Set<number>(), groups: { cells: number[]; list: Clue[] }[] = [];
  for (const first of touched) {
    if (seen.has(first)) continue;
    const cells: number[] = [], todo = [first], mine = new Set<Clue>();
    seen.add(first);
    while (todo.length) {
      const i = todo.pop() as number;
      cells.push(i);
      for (const c of list) if (!mine.has(c) && c.cells.includes(i)) { mine.add(c); for (const k of c.cells) if (!seen.has(k)) { seen.add(k); todo.push(k); } }
    }
    groups.push({ cells: cells, list: [...mine] });
  }
  // For every group: which totals of good and poisonous mushrooms are possible, and what lies where then.
  let work = 0;
  const found = groups.map((g) => {
    const by = new Map<string, { good: number; bad: number; mask: number[] }>(), set = new Map<number, number>();
    const fits = (c: Clue): boolean => {
      let good = 0, bad = 0, open = 0;
      for (const i of c.cells) { const v = set.get(i); if (v === undefined) open++; else if (v === 2) good++; else if (v === 4) bad++; }
      return (c.good < 0 || (good <= c.good && good + open >= c.good)) && (c.bad < 0 || (bad <= c.bad && bad + open >= c.bad)) && (c.good < 0 || c.bad < 0 || good + bad + open >= c.good + c.bad);
    };
    const go = (n: number, good: number, bad: number): void => {
      if (++work > 400000) return;
      if (n === g.cells.length) {
        const key = good + ',' + bad, e = by.get(key) ?? { good: good, bad: bad, mask: g.cells.map(() => 0) };
        g.cells.forEach((i, k) => { e.mask[k] |= set.get(i) as number; });
        by.set(key, e);
        return;
      }
      const i = g.cells[n];
      for (const v of [1, 2, 4]) if (can[i] & v) {
        set.set(i, v);
        if (g.list.every((c) => !c.cells.includes(i) || fits(c))) go(n + 1, good + (v === 2 ? 1 : 0), bad + (v === 4 ? 1 : 0));
        set.delete(i);
      }
    };
    go(0, 0, 0);
    return [...by.values()];
  });
  if (work > 400000) return false;
  const goods = goodLeft(b, s), bads = badLeft(b, s), rest = closed.filter((i) => !touched.has(i));
  /** Totals of all groups but one. */
  const sums = (skip: number): Set<string> => {
    let all = new Set(['0,0']);
    found.forEach((g, n) => {
      if (n === skip) return;
      const next = new Set<string>();
      for (const a of all) { const [x, y] = a.split(',').map(Number); for (const e of g) if (x + e.good <= goods && y + e.bad <= bads) next.add(`${x + e.good},${y + e.bad}`); }
      all = next;
    });
    return all;
  };
  const ok = (good: number, bad: number): boolean => goods >= good && bads >= bad && goods - good + bads - bad <= rest.length;
  groups.forEach((g, n) => {
    const others = [...sums(n)].map((a) => a.split(',').map(Number)), mask = g.cells.map(() => 0);
    for (const e of found[n]) if (others.some(([x, y]) => ok(x + e.good, y + e.bad))) e.mask.forEach((m, k) => { mask[k] |= m; });
    g.cells.forEach((i, k) => { can[i] &= mask[k]; });
  });
  let free = 0;
  for (const a of sums(-1)) { const [x, y] = a.split(',').map(Number); if (ok(x, y)) free |= (goods - x > 0 ? 2 : 0) | (bads - y > 0 ? 4 : 0) | (goods - x + bads - y < rest.length ? 1 : 0); }
  for (const i of rest) can[i] &= free;
  return true;
}

export interface Known { cell: number; what: number }
/** Leaves whose content is certain now. `hard` tells that one number at a time was not enough. */
export function certain(b: Board, s: State): { known: Known[]; hard: boolean } {
  const can: number[] = b.kind.map((k, i): number => (k === STONE || !hidden(s, i) ? 0 : FULL)), list = clues(b, s);
  const useful = (): Known[] => can.map((m, i) => ({ cell: i, what: m === 1 ? EMPTY : m === 2 ? GOOD : m === 4 ? BAD : -1 })).filter((k) => k.what >= 0);
  simple(can, list);
  let known = useful();
  // Knowing where a poisonous one stands does not lead on by itself.
  if (known.some((k) => k.what !== BAD)) return { known: known, hard: false };
  thorough(b, s, can, list);
  known = useful();
  return { known: known, hard: true };
}

/** Plays a board by reasoning alone. Null when a guess would be needed. */
export function solve(b: Board): { moves: [kind: 'turn' | 'pick', cell: number][]; hard: number; rounds: number } | null {
  const s = startOf(b), moves: ['turn' | 'pick', number][] = [];
  let hard = 0, rounds = 0;
  while (!done(b, s)) {
    const c = certain(b, s), next = c.known.filter((k) => k.what !== BAD);
    if (!next.length) return null;
    rounds++;
    if (c.hard) hard++;
    for (const k of next) {
      if (!hidden(s, k.cell)) continue;
      moves.push([k.what === GOOD ? 'pick' : 'turn', k.cell]);
      if (k.what === GOOD) pick(b, s, k.cell); else turn(b, s, k.cell);
    }
    if (s.hearts < HEARTS) throw new Error('the reasoning made a mistake');
  }
  return { moves: moves, hard: hard, rounds: rounds };
}
export const pointsOf = (b: Board, s: State): number => basket(s) * 50 + s.hearts * 200 + b.w * b.h * 5;
