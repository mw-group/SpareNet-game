// Upstairs Billiards, the rules of eight-ball and nine-ball, after the world rules, without any drawing.
//
// A Frame is one game on the table: whose turn, what may be hit, what a stroke led to. It is plain data, so it can be
// saved and rebuilt from the strokes. Differences to tournament play: only the eight has to be called.

import { FOOT, HEAD, LONG, R, Table, WIDE, type Note, type Stroke } from './physics';

export type Game = 'eight' | 'nine' | 'free';
export type Seat = 0 | 1;
export type Group = 'solid' | 'stripe';
export type Foul = 'scratch' | 'nohit' | 'wrong' | 'norail' | 'line' | 'soft' | 'time';
export type End = 'eight' | 'nine' | 'early' | 'pocket' | 'foul8' | 'three' | 'left';

export interface Frame {
  game: Game;
  seed: number;
  turn: Seat;
  /** choice: `turn` has to say how to go on, see `offer`. */
  phase: 'break' | 'play' | 'choice' | 'over';
  offer: '' | 'soft' | 'push';
  /** Whether the cue ball may be placed: behind the head line, or anywhere. */
  hand: '' | 'head' | 'all';
  /** Eight-ball: whose balls are whose, null while the table is open. */
  groups: [Group, Group] | null;
  /** Fouls one after another, by seat. */
  fouls: [number, number];
  /** Nine-ball: the stroke after the break may be a push. */
  push: boolean;
  strokes: number;
  winner: Seat | null;
  why: End | '';
}

/** One turn at the table, as it is sent and stored. */
export interface Shot { stroke: Stroke; /** Cue ball put here first, in millionths of a metre. */ place?: [number, number]; /** Pocket named for the eight. */ call?: number; push?: boolean }

export interface Report {
  foul: Foul | '';
  /** Balls that fell, the cue ball left out. */
  down: number[];
  /** Balls put back on the foot spot. */
  back: number[];
  /** The groups were decided by this stroke. */
  grouped: boolean;
  /** The player stays at the table. */
  stays: boolean;
  /** Illegal break: too few balls reached a cushion. */
  soft: boolean;
}

export const groupOf = (id: number): Group | null => (id > 0 && id < 8 ? 'solid' : id > 8 ? 'stripe' : null);
export const other = (s: Seat): Seat => (s ? 0 : 1);
const swap = (g: Group): Group => (g === 'solid' ? 'stripe' : 'solid');

/** A small dice of its own, alike on every machine. */
export function dice(seed: number): () => number {
  let n = (Math.floor(Math.abs(seed)) % 2147483646) + 1;
  return () => (n = (n * 48271) % 2147483647) / 2147483647;
}

export function newFrame(game: Game, breaker: Seat, seed: number): Frame {
  return { game: game, seed: seed, turn: breaker, phase: game === 'free' ? 'play' : 'break', offer: '', hand: 'head', groups: null, fouls: [0, 0], push: false, strokes: 0, winner: null, why: '' };
}

/** The balls in their triangle or diamond on the foot spot. No two racks are quite alike. */
export function rack(game: Game, seed: number): Table {
  const rnd = dice(seed), spots: [number, number][] = [], gap = 0.00016, dx = R * 1.7320508 + gap;
  for (let i = 0; i < 7; i++) rnd();
  const rows = game === 'nine' ? [1, 2, 3, 2, 1] : [1, 2, 3, 4, 5];
  rows.forEach((n, i) => { for (let j = 0; j < n; j++) spots.push([FOOT + i * dx, (j - (n - 1) / 2) * (2 * R + gap)]); });
  const mix = (list: number[]): number[] => { for (let i = list.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [list[i], list[j]] = [list[j], list[i]]; } return list; };
  const order: number[] = new Array(spots.length).fill(0);
  if (game === 'nine') { order[0] = 1; order[4] = 9; const rest = mix([2, 3, 4, 5, 6, 7, 8]); for (let i = 0; i < 9; i++) if (!order[i]) order[i] = rest.pop()!; }
  else {
    // The eight in the middle, one of each kind in the far corners.
    const low = mix([1, 2, 3, 4, 5, 6, 7]), high = mix([9, 10, 11, 12, 13, 14, 15]), flip = rnd() < 0.5;
    order[4] = 8; order[10] = (flip ? low : high).pop()!; order[14] = (flip ? high : low).pop()!;
    const rest = mix([...low, ...high]);
    for (let i = 0; i < 15; i++) if (!order[i]) order[i] = rest.pop()!;
  }
  const balls = [{ id: 0, x: HEAD - 0.05, y: 0 }, ...spots.map(([x, y], i) => ({ id: order[i], x: x + (rnd() - 0.5) * 0.0001, y: y + (rnd() - 0.5) * 0.0001 }))];
  const t = Table.of(balls);
  t.settle();
  return t;
}

/** The balls that may be hit first now. */
export function targets(f: Frame, t: Table): number[] {
  const up = t.balls.filter((b) => b.on && b.id).map((b) => b.id);
  if (f.game === 'nine') return up.length ? [Math.min(...up)] : [];
  if (f.game === 'free' || f.phase === 'break') return up;
  if (!f.groups) return up.filter((id) => id !== 8);
  const mine = up.filter((id) => groupOf(id) === f.groups![f.turn]);
  return mine.length ? mine : [8];
}
/** Whether the player at the table plays for the eight and has to name a pocket. */
export const mustCall = (f: Frame, t: Table): boolean => f.game === 'eight' && f.phase === 'play' && !!f.groups && targets(f, t)[0] === 8;

/** Whether the cue ball may lie there. */
export function fits(f: Frame, t: Table, x: number, y: number): boolean {
  if (Math.abs(x) > LONG - R || Math.abs(y) > WIDE - R || (f.hand === 'head' && x > HEAD)) return false;
  return t.balls.every((b) => !b.on || !b.id || (b.x - x) * (b.x - x) + (b.y - y) * (b.y - y) >= 4 * R * R + 1e-7);
}
/** The nearest free place to x, y. */
export function fitted(f: Frame, t: Table, x: number, y: number): [number, number] {
  const most = f.hand === 'head' ? HEAD : LONG - R;
  const cut = (px: number, py: number): [number, number] => [Math.round(Math.max(R - LONG, Math.min(most, px)) * 1e6) / 1e6, Math.round(Math.max(R - WIDE, Math.min(WIDE - R, py)) * 1e6) / 1e6];
  const at = cut(x, y);
  if (fits(f, t, at[0], at[1])) return at;
  for (let r = 0.004; r < 2.6; r += 0.004) for (let a = 0; a < 24; a++) { const q = cut(at[0] + r * Math.cos((a * Math.PI) / 12), at[1] + r * Math.sin((a * Math.PI) / 12)); if (fits(f, t, q[0], q[1])) return q; }
  return at;
}
/** Put a ball back on the foot spot, or as near behind it as there is room. */
export function spot(t: Table, id: number): void {
  const b = t.ball(id), free = (x: number): boolean => t.balls.every((o) => o === b || !o.on || (o.x - x) * (o.x - x) + o.y * o.y > 4 * R * R + 1e-9);
  let x = FOOT;
  while (x < LONG - R && !free(x)) x += 0.0005;
  if (x >= LONG - R) { x = FOOT; while (x > R - LONG && !free(x)) x -= 0.0005; }
  b.x = Math.round(x * 1e6) / 1e6; b.y = 0; b.on = true;
}

/** Put the cue ball down if the shot says so, and strike. Step the table until nothing moves, then call `judge`. */
export function begin(t: Table, s: Shot): void {
  const cue = t.ball(0);
  if (s.place) { cue.x = s.place[0] / 1e6; cue.y = s.place[1] / 1e6; cue.on = true; }
  t.strike(s.stroke);
}

/** What a stroke led to. `before` is the table as the balls lay, `after` the settled one; both frame and table are brought up to date. */
export function judge(f: Frame, before: Table, after: Table, notes: Note[], shot: Shot): Report {
  const r: Report = { foul: '', down: [], back: [], grouped: false, stays: false, soft: false };
  const me = f.turn, you = other(me), broke = f.phase === 'break', may = targets(f, before);
  const falls = new Map<number, number>();
  let first = -1, railAfter = false, railBefore = false;
  const railed = new Set<number>();
  for (const n of notes) {
    if (n.t === 'hit') { if (first < 0 && (n.a === 0 || n.b === 0)) first = n.a || n.b; }
    else if (n.t === 'rail') { if (first >= 0) railAfter = true; else if (n.a === 0) railBefore = true; if (n.a) railed.add(n.a); }
    else { falls.set(n.a, n.pocket); if (n.a) { r.down.push(n.a); railed.add(n.a); } if (first >= 0) railAfter = true; }
  }
  f.strokes++;
  const scratch = falls.has(0), left = after.balls.filter((b) => b.on && b.id).length;

  if (f.game === 'free') {
    r.foul = scratch ? 'scratch' : '';
    r.stays = true;
    f.hand = scratch ? 'all' : '';
    if (!left) f.phase = 'over';
    return r;
  }

  const push = !!shot.push && f.push;
  if (scratch) r.foul = 'scratch';
  else if (!push) {
    if (first < 0) r.foul = 'nohit';
    else if (!may.includes(first)) r.foul = 'wrong';
    else if (f.hand === 'head' && !broke && !railBefore && before.ball(first).x < HEAD) r.foul = 'line';
    else if (!railAfter) r.foul = 'norail';
  }
  if (broke && !r.down.length && railed.size < 4) r.soft = true;

  const over = (winner: Seat, why: End): Report => { f.phase = 'over'; f.winner = winner; f.why = why; f.hand = ''; return r; };
  const back = (id: number): void => { spot(after, id); r.back.push(id); };
  f.fouls[me] = r.foul ? f.fouls[me] + 1 : 0;

  if (f.game === 'eight') {
    if (falls.has(8)) {
      if (broke) back(8);
      else if (!f.groups || before.balls.some((b) => b.on && groupOf(b.id) === f.groups![me])) return over(you, 'early');
      else if (r.foul) return over(you, 'foul8');
      else if (shot.call !== undefined && shot.call !== falls.get(8)) return over(you, 'pocket');
      else return over(me, 'eight');
    }
    const mine = r.down.filter((id) => id !== 8);
    if (!broke && !f.groups && !r.foul && mine.length) {
      const g = groupOf(mine[0])!;
      f.groups = me === 0 ? [g, swap(g)] : [swap(g), g];
      r.grouped = true;
    }
    r.stays = !r.foul && mine.some((id) => broke || groupOf(id) === f.groups?.[me]);
  } else {
    if (falls.has(9)) { if (r.foul || push) back(9); else return over(me, 'nine'); }
    if (f.fouls[me] >= 3) return over(you, 'three');
    r.stays = !r.foul && !push && r.down.length > 0;
  }

  const pushNext = f.game === 'nine' && broke;
  f.phase = 'play'; f.offer = ''; f.push = false; f.hand = '';
  if (!r.stays) f.turn = you;
  if (r.foul) { f.hand = f.game === 'eight' && broke ? 'head' : 'all'; if (r.soft) r.soft = false; }
  else if (r.soft) { f.phase = 'choice'; f.offer = 'soft'; }
  else if (push) { f.phase = 'choice'; f.offer = 'push'; }
  else f.push = pushNext;
  return r;
}

/** Answer to an offer. 'take' plays on as the balls lie; 'back' has the other one play (push) or racks again to break oneself (soft break). Returns a new table when racked again. */
export function answer(f: Frame, pick: 'take' | 'back'): Table | null {
  const offer = f.offer;
  f.offer = ''; f.phase = 'play';
  if (offer === 'push') { if (pick === 'back') f.turn = other(f.turn); return null; }
  if (pick === 'take') { f.push = f.game === 'nine'; return null; }
  f.phase = 'break'; f.hand = 'head'; f.seed = (f.seed * 31 + 7) % 2147483646;
  return rack(f.game, f.seed);
}

/** Time ran out, or a player gave up the stroke. */
export function pass(f: Frame): void { f.fouls[f.turn]++; if (f.game === 'nine' && f.fouls[f.turn] >= 3) { f.phase = 'over'; f.winner = other(f.turn); f.why = 'three'; return; } f.turn = other(f.turn); f.hand = f.phase === 'break' ? 'head' : 'all'; f.push = false; }
