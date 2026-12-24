// Pull One Nail, the course of the rope on the wall, worked out from its steps. No drawing here.
//
// Around a nail every further turn lies a little higher than the one before, and the strands between two nails
// stand side by side, so that all turns can be told apart. Local coordinates: the nails lie on y = 0.

import type { Pt } from './brush';
import type { Word } from './rules';

export const GAP = 132;
/** Where the two ends are tied to the picture. */
export const TIE_X = 104, TIE_Y = -196;
export const nailX = (i: number, nails: number): number => (i - (nails - 1) / 2) * GAP;
/** The middle of the space left of nail g (g = nails: right of the last). */
export const gapX = (g: number, nails: number): number => g === 0 ? nailX(0, nails) - 84 : g === nails ? nailX(nails - 1, nails) + 84 : nailX(g, nails) - GAP / 2;

export interface Course { pts: Pt[]; /** Which step a point belongs to: 0 to n - 1, n for the last stretch. */ step: number[] }

/** `head`: where the hand holds the rope now, in place of the last stretch down to the picture. */
export function course(word: Word, nails: number, head?: Pt | null): Course {
  const from = (s: number): number => s > 0 ? s - 1 : -s, to = (s: number): number => s > 0 ? s : -s - 1;
  // Upright strands: which space they stand in, in the order of the rope.
  const n = word.length;
  const high: number[] = new Array(nails).fill(0), level = word.map((s) => high[Math.abs(s) - 1]++);
  const strands: number[] = new Array(nails + 1).fill(0);
  const lane = (g: number): number => strands[g]++;
  // For every step: does the rope come up in front of it, does it go down behind it?
  const plan = word.map((s, i) => {
    const near = (a: number, b: number): boolean => word[a] * word[b] > 0 && to(word[a]) === from(word[b]);
    const up = i === 0 || !near(i - 1, i), down = i === n - 1 || !near(i, i + 1);
    return { up: up ? lane(from(s)) : -1, down: down ? lane(to(s)) : -1 };
  });
  const spread = (g: number, k: number): number => {
    const c = strands[g], wide = Math.min(20, (g === 0 || g === nails ? 74 : 86) / Math.max(1, c - 1));
    return gapX(g, nails) + (k - (c - 1) / 2) * wide;
  };
  const pts: Pt[] = [], step: number[] = [];
  const put = (x: number, y: number, s: number): void => { pts.push([x, y]); step.push(s); };
  put(-TIE_X, TIE_Y, 0);
  if (!n) {
    // Nothing holds it: a slack line below the nails.
    if (head) put(head[0], head[1], 0);
    else { put(-TIE_X * 0.5, TIE_Y + 52, 0); put(TIE_X * 0.5, TIE_Y + 52, 0); }
    if (!head) put(TIE_X, TIE_Y, 0);
    return { pts: pts, step: step };
  }
  let under = 0;
  const g0 = from(word[0]), x0 = spread(g0, plan[0].up);
  put((x0 * 2 - TIE_X) / 3, TIE_Y + 96, 0);
  put(x0, -40, 0);
  for (let i = 0; i < n; i++) {
    const s = word[i], nail = Math.abs(s) - 1, x = nailX(nail, nails), d = Math.sign(s), h = 26 + 17 * level[i];
    if (plan[i].up >= 0) put(spread(from(s), plan[i].up), h * 0.35, i);
    put(x - d * (15 + level[i] * 2), h * 0.86, i);
    put(x, h, i);
    put(x + d * (15 + level[i] * 2), h * 0.86, i);
    if (plan[i].down >= 0) {
      const xd = spread(to(s), plan[i].down);
      put(xd, h * 0.35, i);
      if (i < n - 1) {
        const y = -40 - 13 * (under++ % 5), xu = spread(from(word[i + 1]), plan[i + 1].up), k = Math.sign(xu - xd) || 1;
        put(xd, y + 16, i); put(xd + k * 14, y, i); put(xu - k * 14, y, i + 1); put(xu, y + 16, i + 1);
      } else if (head) put(head[0], head[1], n);
      else {
        put(xd, -44, n);
        put((xd * 2 + TIE_X) / 3, TIE_Y + 96, n);
        put(TIE_X, TIE_Y, n);
      }
    }
  }
  return { pts: pts, step: step };
}

/** Rounds the corners off. */
export function smooth(c: Course, turns = 3): Course {
  let { pts, step } = c;
  for (let t = 0; t < turns; t++) {
    const p: Pt[] = [pts[0]], s: number[] = [step[0]];
    for (let i = 0; i + 1 < pts.length; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1];
      if (i > 0) { p.push([ax * 0.75 + bx * 0.25, ay * 0.75 + by * 0.25]); s.push(step[i]); }
      if (i + 2 < pts.length) { p.push([ax * 0.25 + bx * 0.75, ay * 0.25 + by * 0.75]); s.push(step[i + 1]); }
    }
    p.push(pts[pts.length - 1]); s.push(step[step.length - 1]);
    pts = p; step = s;
  }
  return { pts: pts, step: step };
}

/** Points at even distances, at most `count` of them. */
export function even(c: Course, gap: number, count = 9999): Course {
  const { pts, step } = c;
  let all = 0;
  for (let i = 1; i < pts.length; i++) all += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  const n = Math.max(2, Math.min(count, Math.round(all / gap) + 1)), d = all / (n - 1), p: Pt[] = [pts[0]], s: number[] = [step[0]];
  let walked = 0, want = d;
  for (let i = 1; i < pts.length && p.length < n - 1; i++) {
    const [ax, ay] = pts[i - 1], [bx, by] = pts[i], l = Math.hypot(bx - ax, by - ay);
    while (l > 0 && walked + l >= want && p.length < n - 1) { const k = (want - walked) / l; p.push([ax + (bx - ax) * k, ay + (by - ay) * k]); s.push(step[i]); want += d; }
    walked += l;
  }
  p.push(pts[pts.length - 1]); s.push(step[step.length - 1]);
  return { pts: p, step: s };
}
