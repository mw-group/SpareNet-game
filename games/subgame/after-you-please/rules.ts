// The game itself: no drawing, no chance. Two houses, each wants its own guests gone, each may only ask the other's.
//
// Side 0 is the player: his guests walk up. Side 1 is the neighbour: his guests walk down. Whoever is to move moves
// a guest of the OTHER side with one of his cards. The side whose guests are all home first wins.

export type Side = 0 | 1;
export interface Yard { w: number; h: number; /** One letter per place, from the neighbour's door to the player's: . free, # pot, ~ mat. */ floor: string; deck: number[] }
export interface State {
  yard: Yard;
  /** Where the guests of each side stand; -1 is home. */
  at: [number[], number[]];
  hand: [number[], number[]];
  /** Whom each side asked the turn before; -1 nobody. */
  last: [number, number];
  turn: Side; skips: number; won: Side | -1;
}
/** `quick`: the biggest card counts as one step. `tea`: nobody walks, the smallest card goes. */
export interface Move { who: number; card: number; dir: -1 | 0 | 1; quick?: boolean; tea?: boolean }
export interface Walk { /** Places on the way, without the start; -1 is home. */ path: number[]; /** Steps of the card that came to nothing. */ lost: number; steps: number; why: '' | 'pot' | 'guest' | 'mat' }

/** Reads a yard written in rows: m the player's guest, g the neighbour's. */
export function read(rows: string, deck: number[], first: Side = 0): State {
  const r = rows.split('/'), w = r[0].length, all = r.join(''), at: [number[], number[]] = [[], []];
  [...all].forEach((c, i) => { if (c === 'm') at[0].push(i); if (c === 'g') at[1].push(i); });
  return { yard: { w: w, h: r.length, floor: all.replace(/[mg]/g, '.'), deck: [...deck].sort() }, at: at, hand: [[...deck].sort(), [...deck].sort()], last: [-1, -1], turn: first, skips: 0, won: -1 };
}
export const copy = (s: State): State => ({ yard: s.yard, at: [[...s.at[0]], [...s.at[1]]], hand: [[...s.hand[0]], [...s.hand[1]]], last: [s.last[0], s.last[1]], turn: s.turn, skips: s.skips, won: s.won });

/** How far a guest of `side` would get. An empty path: he cannot take the first step. */
export function walk(s: State, side: Side, who: number, steps: number, dir: -1 | 0 | 1): Walk {
  const { w, h, floor } = s.yard, up = side === 0 ? -1 : 1, path: number[] = [];
  let p = s.at[side][who], why: Walk['why'] = '';
  for (let i = 0; i < steps && p >= 0; i++) {
    const x = p % w + (i ? 0 : dir), y = Math.floor(p / w) + up;
    // The step out of the door goes straight.
    if (y < 0 || y >= h) { if (!i && dir) break; path.push(-1); p = -1; break; }
    if (x < 0 || x >= w) break;
    const q = y * w + x;
    if (floor[q] === '#') { why = 'pot'; break; }
    if (s.at[0].includes(q) || s.at[1].includes(q)) { why = 'guest'; break; }
    path.push(q); p = q;
    if (floor[q] === '~') { why = i + 1 < steps ? 'mat' : ''; break; }
  }
  return { path: path, lost: p === -1 ? 0 : steps - path.length, steps: steps, why: why };
}
/** Steps this card gives this guest: one more when he was asked the turn before as well. */
export const stepsOf = (s: State, m: Move): number => (m.quick ? 1 : m.card) + (s.last[s.turn] === m.who ? 1 : 0);

export function moves(s: State): Move[] {
  const out: Move[] = [], other = (1 - s.turn) as Side;
  if (s.won >= 0) return out;
  s.at[other].forEach((p, who) => { if (p < 0) return; for (const card of new Set(s.hand[s.turn])) for (const dir of [0, -1, 1] as const) if (walk(s, other, who, 1, dir).path.length) out.push({ who: who, card: card, dir: dir }); });
  return out;
}
/** The two things in the pocket, as moves. */
export function extras(s: State, thing: string): Move[] {
  const hand = s.hand[s.turn], out: Move[] = [];
  if (s.won >= 0 || !hand.length) return out;
  if (thing === 'tea') out.push({ who: -1, card: Math.min(...hand), dir: 0, tea: true });
  if (thing === 'quick') { const big = Math.max(...hand); for (const m of moves(s)) if (m.card === big && big > 1) out.push({ ...m, quick: true }); }
  return out;
}

export const left = (s: State, side: Side): number => { let n = 0; for (const p of s.at[side]) if (p >= 0) { const y = Math.floor(p / s.yard.w); n += side ? s.yard.h - y : y + 1; } return n; };

/** Plays a move (null: this side cannot move and passes) and gives the new state. */
export function play(s: State, m: Move | null): State {
  const t = copy(s), me = s.turn, other = (1 - me) as Side;
  t.turn = other;
  if (!m) { t.last[me] = -1; t.skips++; if (t.skips >= 4) { const a = left(t, 0), b = left(t, 1); t.won = a < b ? 0 : b < a ? 1 : me; } return t; }
  t.skips = 0;
  t.hand[me].splice(t.hand[me].indexOf(m.card), 1);
  if (!t.hand[me].length) t.hand[me] = [...t.yard.deck];
  if (m.tea) { t.last[me] = -1; return t; }
  const path = walk(s, other, m.who, stepsOf(s, m), m.dir).path;
  t.at[other][m.who] = path[path.length - 1]; t.last[me] = m.who;
  if (t.at[other].every((p) => p < 0)) t.won = other;
  return t;
}

// ───────── thinking ─────────

/** What the cards still in the hand will cost, more than cards usually do: big ones must be spent some day. */
const debt = (s: State, side: Side): number => { const d = s.yard.deck, mean = d.reduce((a, b) => a + b, 0) / d.length; let n = 0; for (const c of s.hand[side]) n += c - mean; return n; };
export const TUNE = { debt: 0.5 };
/** Good for `side`: the other house still has more steps to walk, and holds the bigger cards. */
const worth = (s: State, side: Side): number => { if (s.won >= 0) return s.won === side ? 1000 : -1000; const o = (1 - side) as Side; return left(s, o) - left(s, side) + TUNE.debt * (debt(s, o) - debt(s, side)); };
function search(s: State, deep: number, a: number, b: number): number {
  if (s.won >= 0) return worth(s, s.turn) - deep * Math.sign(-worth(s, s.turn)) * 1;
  if (!deep) return worth(s, s.turn);
  const all = moves(s);
  if (!all.length) return -search(play(s, null), deep - 1, -b, -a);
  let best = -1e9;
  for (const m of all) { const v = -search(play(s, m), deep - 1, -b, -a); if (v > best) best = v; if (v > a) a = v; if (a >= b) break; }
  return best;
}
/** Every move with what it is worth when `deep` moves are looked at. */
export function judge(s: State, deep: number, more: Move[] = []): { m: Move; v: number }[] { return [...moves(s), ...more].map((m) => ({ m: m, v: -search(play(s, m), deep - 1, -1e9, 1e9) })); }
/** The best move; equal ones are told apart by `dice` (0 to 1). `more` are the things in the pocket: worth it only when clearly better. */
export function think(s: State, deep: number, dice: number, more: Move[] = []): Move | null {
  const all = judge(s, deep, more).map((c) => ({ ...c, v: c.m.tea || c.m.quick ? c.v - 1.5 : c.v }));
  if (!all.length) return null;
  const top = Math.max(...all.map((c) => c.v)), best = all.filter((c) => c.v === top);
  return best[Math.floor(dice * best.length) % best.length].m;
}

// ───────── endings, looked at to the very end ─────────

const key = (s: State): string => `${s.at[0]}|${s.at[1]}|${s.hand[0]}|${s.hand[1]}|${s.last}|${s.turn}${s.skips}`;
/** Whether the side to move wins, and in how many moves at best (or how long it can hold out). */
export function solve(s: State, seen: Map<string, number> = new Map()): number {
  if (s.won >= 0) return s.won === s.turn ? 1 : -1;
  const k = key(s), old = seen.get(k);
  if (old !== undefined) return old;
  const all: (Move | null)[] = moves(s); if (!all.length) all.push(null);
  let win = 1e9, lose = 0;
  for (const m of all) { const v = -solve(play(s, m), seen); if (v > 0) win = Math.min(win, v); else lose = Math.min(lose, v); }
  const r = win < 1e9 ? win + 1 : lose - 1;
  seen.set(k, r);
  return r;
}
export function winners(s: State, seen: Map<string, number> = new Map()): Move[] { return moves(s).filter((m) => solve(play(s, m), seen) < 0); }
