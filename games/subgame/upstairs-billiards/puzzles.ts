// Upstairs Billiards, the trick shots: what one is, and whether it was done. The thirty themselves are in
// content/puzzles.ts; check-puzzles.mjs proves with the real balls that each one can be done.

import { R, Table, type Note, type Stroke } from './physics';
import type { Line } from './words';

export interface Puzzle {
  name: Line;
  /** What to do, in a few words. */
  tell: Line;
  cue: [number, number];
  balls: [id: number, x: number, y: number][];
  /** These have to fall. */
  pot: number[];
  shots: number;
  /** This ball has to be hit first. */
  first?: number;
  /** The potted ball has to touch a cushion before it falls. */
  bank?: boolean;
  /** So many cushions for the cue ball before it hits anything. */
  kick?: number;
  /** The cue ball has to stop in here. */
  zone?: [x: number, y: number, r: number];
  /** Always the lowest ball first. */
  order?: boolean;
  /** The strokes that do it, for who wants to be shown. */
  way: Stroke[];
}

export function lay(p: Puzzle): Table {
  const t = Table.of([{ id: 0, x: p.cue[0], y: p.cue[1] }, ...p.balls.map(([id, x, y]) => ({ id: id, x: x, y: y }))]);
  t.settle();
  return t;
}

/** What one stroke means for the puzzle: 'on' to go on, 'done', or why it failed. */
export type Verdict = 'on' | 'done' | 'miss' | 'scratch' | 'first' | 'bank' | 'kick' | 'zone' | 'spare' | 'order';
export function check(p: Puzzle, before: Table, after: Table, notes: Note[], used: number): Verdict {
  const left = (t: Table): number[] => p.pot.filter((id) => t.ball(id).on);
  let first = -1, rails = 0;
  const touched = new Set<number>();
  for (const n of notes) {
    if (n.t === 'hit' && first < 0 && (n.a === 0 || n.b === 0)) first = n.a || n.b;
    if (n.t === 'rail' && !n.jaw) { if (n.a === 0) { if (first < 0) rails++; } else touched.add(n.a); }
    if (n.t === 'pot' && n.a && p.bank && !touched.has(n.a)) return 'bank';
  }
  if (!after.ball(0).on) return 'scratch';
  if (p.balls.some(([id]) => !p.pot.includes(id) && !after.ball(id).on)) return 'spare';
  if (p.first && first !== p.first) return 'first';
  if (p.kick && rails < p.kick) return 'kick';
  if (p.order && first !== Math.min(...left(before))) return 'order';
  const rest = left(after).length;
  if (rest) return used >= p.shots || rest === left(before).length ? 'miss' : 'on';
  if (p.zone) { const c = after.ball(0); if ((c.x - p.zone[0]) ** 2 + (c.y - p.zone[1]) ** 2 > (p.zone[2] - R * 0.5) ** 2) return 'zone'; }
  return 'done';
}
