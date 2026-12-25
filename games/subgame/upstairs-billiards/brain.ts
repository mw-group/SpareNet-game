// Upstairs Billiards, the computer at the table. It looks for balls it can pot, tries every idea on a copy of the
// table with its own shaky hand, and takes the one that is worth most: what falls, where the cue ball stops, and what
// it leaves to the other one when it fails.

import { aimOf, GRIP, HEAD, LONG, POCKETS, R, WIDE, type Stroke, type Table } from './physics';
import { answer, begin, fitted, judge, mustCall, other, targets, type Frame, type Seat, type Shot } from './rules';

export interface Skill {
  /** How far its aim strays, in degrees, and its strength, as a share. */
  aim: number; power: number;
  /** Ideas looked at closely, and how many of them with spin. */
  ideas: number; spin: boolean;
  /** How much it thinks of the next ball and of safety, 0 to 1. */
  care: number;
}
/** Three strengths; the guest always plays with the last (`GUEST` in menu.ts). */
export const SKILLS: Skill[] = [
  { aim: 0.95, power: 0.1, ideas: 5, spin: false, care: 0.1 },
  { aim: 0.38, power: 0.06, ideas: 12, spin: true, care: 0.6 },
  { aim: 0.1, power: 0.025, ideas: 22, spin: true, care: 1 },
];

interface Idea { stroke: Stroke; place?: [number, number]; call?: number; guess: number }

/** Whether a ball can go from a to b without touching others than those named. */
function clear(t: Table, ax: number, ay: number, bx: number, by: number, but: number[]): boolean {
  const dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy || 1e-9;
  for (const o of t.balls) {
    if (!o.on || but.includes(o.id)) continue;
    const k = Math.max(0, Math.min(1, ((o.x - ax) * dx + (o.y - ay) * dy) / l2)), px = ax + k * dx - o.x, py = ay + k * dy - o.y;
    if (px * px + py * py < 3.95 * R * R) return false;
  }
  return true;
}

export interface Line { ball: number; pocket: number; /** Where the cue ball is when it touches. */ gx: number; gy: number; /** Share of the full hit, 1 is straight. */ full: number; from: number; to: number; ease: number }

/** Every ball that can be sent straight into a pocket from where the cue ball lies. */
export function lines(t: Table, ids: number[], cx: number, cy: number): Line[] {
  const out: Line[] = [];
  for (const id of ids) {
    const b = t.ball(id);
    POCKETS.forEach((p, i) => {
      const tx = p.mx + p.dx * 0.012, ty = p.my + p.dy * 0.012, dx = tx - b.x, dy = ty - b.y, to = Math.sqrt(dx * dx + dy * dy) || 1e-6, ux = dx / to, uy = dy / to;
      const into = ux * p.dx + uy * p.dy;
      if (into < (p.corner ? 0.72 : 0.62)) return;
      const gx = b.x - ux * 2 * R, gy = b.y - uy * 2 * R, ex = gx - cx, ey = gy - cy, from = Math.sqrt(ex * ex + ey * ey) || 1e-6, full = (ex * ux + ey * uy) / from;
      if (full < 0.2 || Math.abs(gx) > LONG - R * 0.9 || Math.abs(gy) > WIDE - R * 0.9) return;
      if (!clear(t, cx, cy, gx, gy, [0, id]) || !clear(t, b.x, b.y, tx, ty, [0, id])) return;
      // How far the aim may stray, about: the opening seen from the ball, made smaller by the cut and the way.
      const open = (p.corner ? 0.036 : 0.044 * (into - 0.4) / 0.6) / to, room = (open * 2 * R * full) / from;
      out.push({ ball: id, pocket: i, gx: gx, gy: gy, full: full, from: from, to: to, ease: Math.min(1, room / 0.02) });
    });
  }
  return out.sort((a, b) => b.ease - a.ease);
}

/** How well the player at the table stands, 0 to 1. */
function chance(f: Frame, t: Table): number {
  if (f.hand) return f.hand === 'all' ? 0.95 : 0.7;
  const c = t.ball(0), l = lines(t, targets(f, t), c.x, c.y);
  return l.length ? Math.sqrt(l[0].ease) * 0.9 + Math.min(0.1, l.length * 0.02) : 0;
}

/** What a table is worth to `me`, after a stroke has been judged. */
function worth(f: Frame, t: Table, me: Seat, care: number): number {
  if (f.phase === 'over') return f.winner === me ? 400 : -400;
  const mine = f.turn === me, c = chance(f, t);
  if (f.phase === 'choice') return mine ? 20 : -20;
  return mine ? 60 + 60 * c * (0.4 + 0.6 * care) : -(20 + 80 * c * (0.3 + 0.7 * care));
}

const strengthFor = (from: number, to: number, full: number): number => {
  // Enough for the ball to arrive with a little left. Longer ways and thinner cuts need more.
  const v = Math.sqrt(0.35 + 2.1 * to + 0.9 * from * full) / Math.max(0.35, full);
  return Math.max(60, Math.min(780, Math.round(1000 * (Math.sqrt(2.6 * 2.6 + 4 * 7.3 * Math.max(0, v - 0.12)) - 2.6) / (2 * 7.3))));
};

function ideas(f: Frame, t: Table, k: Skill, rnd: () => number): Idea[] {
  const ids = targets(f, t), call = mustCall(f, t), cue = t.ball(0), out: Idea[] = [];
  if (f.phase === 'break') {
    const y = (rnd() < 0.5 ? -1 : 1) * (f.game === 'nine' ? 0.3 : 0.08) * (0.7 + 0.6 * rnd()), at = fitted(f, t, HEAD - 0.03, y), head = t.ball(f.game === 'nine' ? 1 : t.balls.filter((b) => b.id).sort((a, b) => a.x - b.x)[0].id);
    return [{ stroke: { aim: aimOf(head.x - at[0], head.y - at[1]), power: Math.round(840 + 120 * rnd()), side: 0, high: 12 }, place: [Math.round(at[0] * 1e6), Math.round(at[1] * 1e6)], guess: 1 }];
  }
  const add = (l: Line, cx: number, cy: number, place?: [number, number]): void => {
    const p = strengthFor(l.from, l.to, l.full), aim = aimOf(l.gx - cx, l.gy - cy);
    const tips: [number, number, number][] = k.spin ? [[0, 0, 1], [0, 55, 1.05], [0, -60, 1.2], [40, 20, 1.15], [-40, 20, 1.15], [0, 20, 1.7]] : [[0, 0, 1.15], [0, 15, 1.4]];
    for (const [side, high, more] of tips) out.push({ stroke: { aim: aim, power: Math.min(860, Math.round(p * more)), side: side, high: high }, place: place, call: call ? l.pocket : undefined, guess: l.ease * (side || high ? 0.96 : 1) });
  };
  if (f.hand) {
    // Ball in hand: a short way straight behind the easiest balls.
    for (const id of ids) for (const l of POCKETS.map((p, i) => ({ p: p, i: i }))) {
      const b = t.ball(id), tx = l.p.mx + l.p.dx * 0.012, ty = l.p.my + l.p.dy * 0.012, d = Math.sqrt((tx - b.x) * (tx - b.x) + (ty - b.y) * (ty - b.y)) || 1e-6, ux = (tx - b.x) / d, uy = (ty - b.y) / d;
      for (const [far, bend] of [[0.28, 0.12], [0.28, -0.12], [0.45, 0.3], [0.45, -0.3]]) {
        const x = b.x - ux * (2 * R + far) + uy * far * bend, y = b.y - uy * (2 * R + far) - ux * far * bend, at = fitted(f, t, x, y);
        for (const q of lines(t, [id], at[0], at[1])) if (q.pocket === l.i) add(q, at[0], at[1], [Math.round(at[0] * 1e6), Math.round(at[1] * 1e6)]);
      }
    }
  } else for (const l of lines(t, ids, cue.x, cue.y)) add(l, cue.x, cue.y);
  return out.sort((a, b) => b.guess - a.guess);
}

/**
 * Think about the next shot. A generator: every `next()` tries one thing on a copy of the table, a few milliseconds,
 * so the picture never stands still. `done` carries the shot.
 */
export function* think(f: Frame, t: Table, k: Skill, rnd: () => number): Generator<void, Shot, void> {
  const me = f.turn, all = ideas(f, t, k, rnd), bell = (): number => rnd() + rnd() + rnd() + rnd() - 2;
  const shaky = (s: Stroke, n = 1): Stroke => ({ aim: Math.round((s.aim + bell() * 1.7 * k.aim * 10000 * n + 3600000) % 3600000), power: Math.max(20, Math.min(1000, Math.round(s.power * (1 + bell() * 1.7 * k.power * n)))), side: Math.round(Math.max(-100, Math.min(100, s.side + bell() * 9 * k.aim * n))), high: Math.round(Math.max(-100, Math.min(100, s.high + bell() * 9 * k.aim * n))) });
  const play = (i: Idea, stroke: Stroke): number => {
    const g: Frame = { ...f, fouls: [...f.fouls], groups: f.groups && [...f.groups] }, q = t.copy(), shot: Shot = { stroke: stroke, place: i.place, call: i.call };
    begin(q, shot);
    q.finish(25);
    judge(g, t, q, q.notes, shot);
    return worth(g, q, me, k.care);
  };
  if (f.phase === 'break') return { ...all[0], stroke: shaky(all[0].stroke, 0.4) };

  let best: Idea | null = null, top = -Infinity;
  const weigh = function* (list: Idea[]): Generator<void, void, void> {
    for (const i of list) {
      // Thrown balls leave the line of the centres a little: look for the middle of the aims that work.
      let sum = 0, n = 0, low = NaN, high = NaN;
      const reach = Math.max(0.12, Math.min(0.9, 0.5 * Math.sqrt(i.guess) + 0.12));
      for (let q = -3; q <= 3; q++) {
        const aim = Math.round((i.stroke.aim + (q / 3) * reach * 10000 + 3600000) % 3600000), v = play(i, { ...i.stroke, aim: aim });
        if (v > 55) { if (Number.isNaN(low)) low = q; high = q; }
        yield;
      }
      const mid = Number.isNaN(low) ? 0 : (low + high) / 2, s = { ...i.stroke, aim: Math.round((i.stroke.aim + (mid / 3) * reach * 10000 + 3600000) % 3600000) };
      for (; n < 5; n++) { sum += play(i, shaky(s)); yield; if (n === 2 && sum / 3 < top - 60) { n++; break; } }
      if (sum / n > top) { top = sum / n; best = { ...i, stroke: s }; }
    }
  };
  // The most promising ones first, but not only one ball: at most a few ideas for each way into a pocket.
  yield* weigh(all.slice(0, k.ideas));

  if (top < 25) {
    // Nothing falls easily. Play so that the other one has nothing either, or at least hit the right ball, over a cushion if need be.
    const cue = t.ball(0), safe: Idea[] = [], ids = targets(f, t), at: [number, number] | undefined = f.hand ? fitted(f, t, -0.3, 0).map((v) => Math.round(v * 1e6)) as [number, number] : undefined;
    const cx = at ? at[0] / 1e6 : cue.x, cy = at ? at[1] / 1e6 : cue.y, tries: Idea[] = [];
    for (const id of ids) { const b = t.ball(id), d = Math.sqrt((b.x - cx) * (b.x - cx) + (b.y - cy) * (b.y - cy)); if (clear(t, cx, cy, b.x, b.y, [0, id])) for (let q = -3; q <= 3; q++) for (const p of [170, 260, 380]) { const off = (q / 3.4) * 2 * R; tries.push({ stroke: { aim: aimOf(b.x - cx - ((b.y - cy) / d) * off, b.y - cy + ((b.x - cx) / d) * off), power: p, side: 0, high: 0 }, place: at, guess: 0.2 }); } }
    if (!tries.length) for (let a = 0; a < 180; a++) for (const p of [330]) tries.push({ stroke: { aim: Math.round((a * 2 + rnd()) * 10000) % 3600000, power: p, side: 0, high: 0 }, place: at, guess: 0.1 });
    const most = k.care > 0.5 ? 60 : 14;
    while (tries.length > (safe.length ? most : 200)) tries.splice(Math.floor(rnd() * tries.length), 1);
    let good = -Infinity, pick: Idea | null = null;
    for (const i of tries) { if (mustCall(f, t)) i.call = 0; const v = play(i, i.stroke); if (v > good) { good = v; pick = i; } yield; }
    if (pick) { let sum = 0; for (let n = 0; n < 4; n++) { sum += play(pick, shaky(pick.stroke)); yield; } if (sum / 4 > top) { top = sum / 4; best = pick; } }
  }
  const b = (best ?? { stroke: { aim: aimOf(1, 0), power: 300, side: 0, high: 0 }, guess: 0 }) as Idea;
  return { stroke: shaky(b.stroke), place: b.place, call: b.call };
}

/** Take the table as it lies after a push or a soft break? */
export function pick(f: Frame, t: Table): 'take' | 'back' { return f.offer === 'soft' ? (chance({ ...f, phase: 'play' }, t) > 0.35 ? 'take' : 'back') : chance({ ...f, phase: 'play' }, t) > 0.5 ? 'take' : 'back'; }
export { answer, GRIP, other };
