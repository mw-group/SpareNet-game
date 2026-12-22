// A program that runs Toy Train Yard with exactly the taps a player has, and leaves a margin: a
// switch must have been free for a while before it is turned, and a crossing for a while before
// the next train comes.
import { busy, COLS, DX, DY, over, startOf, starsOf, step, UNIT } from './rules.ts';

/** Which stations can be reached from a cell when leaving it by `to`. */
export function reach(p) {
  const memo = new Map();
  const from = (cell, to, seen) => {
    const key = cell * 4 + to;
    if (memo.has(key)) return memo.get(key);
    if (seen.has(key)) return new Set();
    seen.add(key);
    const next = cell + DX[to] + DY[to] * COLS, c = p.cells[next], out = new Set();
    if (c.station >= 0) out.add(c.station);
    else for (const o of c.ways[(to + 2) % 4]) for (const s of from(next, o, seen)) out.add(s);
    memo.set(key, out);
    return out;
  };
  return (cell, to) => from(cell, to, new Set());
}

/**
 * Looks for a run with three stars. `slack` = ticks of margin. Returns the taps as
 * [earliest tick, latest tick, 'turn' or 'red' or 'green', number], or null.
 */
export function solve(p, coming, goal, roll, { slack = 6, tries = 60, steps = 30000 } = {}) {
  const can = reach(p);
  for (let n = 0; n < tries; n++) {
    const s = startOf(p), taps = [];
    const free = p.turns.map(() => 0), held = p.signals.map(() => 0), last = new Map();
    const chosen = new Map();
    let ok = true;
    for (let k = 0; ok && k < steps && !over(coming, s); k++) {
      const want = (t, cell, from) => {
        // The train is about to enter a switch: which way does it take?
        const c = p.cells[cell], key = t.id + ':' + t.path.length;
        if (!chosen.has(key)) {
          const ways = c.ways[from], good = [0, 1].filter((i) => can(cell, ways[i]).has(t.color));
          chosen.set(key, good[Math.floor(roll() * good.length)]);
        }
        return chosen.get(key);
      };
      for (const t of s.trains) {
        const here = t.path[t.path.length - 1];
        if (t.end || t.front + 1 < t.path.length * UNIT) continue;
        const sig = p.cells[here.cell].signal;
        const cell = here.cell + DX[here.to] + DY[here.to] * COLS, c = p.cells[cell], from = (here.to + 2) % 4;
        if (sig >= 0) {
          const id = t.id + ':' + here.cell + ':' + t.path.length;
          if (!chosen.has(id)) {
            chosen.set(id, 1);
            if (roll() < 0.3) { held[sig] = s.tick + slack + Math.floor(roll() * 5 * UNIT); s.red[sig] = true; taps.push([s.tick - slack, s.tick, 'red', sig]); }
          }
        }
        if (sig >= 0 && s.red[sig]) {
          if (s.tick < held[sig]) continue;
          s.red[sig] = false;
          taps.push([s.tick, s.tick + 1, 'green', sig]);
        }
        if (c.turn >= 0 && !busy(s, cell)) {
          const w = want(t, cell, from);
          // It slipped through an earlier switch right behind another train and cannot get home.
          if (w === undefined) { ok = false; break; }
          if (s.turns[c.turn] !== w) {
            if (s.tick - free[c.turn] < slack) { ok = false; break; }
            s.turns[c.turn] = w;
            taps.push([free[c.turn] + 1, s.tick, 'turn', c.turn]);
          }
        }
        // Another rail through the next cell was used a moment ago: too close for a player.
        const l = last.get(cell);
        if (l && l.from !== from && s.tick - l.tick < slack) { ok = false; break; }
      }
      if (!ok) break;
      step(p, coming, s);
      for (const t of s.trains) for (let i = Math.max(0, Math.floor((t.front - t.cars * 6) / UNIT)); i < t.path.length; i++) last.set(t.path[i].cell, { tick: s.tick, from: t.path[i].from });
      p.turns.forEach((c, i) => { if (busy(s, c)) free[i] = s.tick; });
      if (s.hearts < 3) ok = false;
    }
    if (ok && over(coming, s) && starsOf(goal, s) === 3) return { taps, ticks: s.tick, brought: s.brought };
  }
  return null;
}

/** A player who only watches the colours: sets every switch in time, takes any fitting way, never uses a signal. Returns the last state. */
export function colours(p, coming, roll) {
  const can = reach(p), s = startOf(p), chosen = new Map();
  while (!over(coming, s) && s.tick < 30000) {
    for (const t of s.trains) {
      const here = t.path[t.path.length - 1];
      if (t.end || t.front + 1 < t.path.length * UNIT) continue;
      const cell = here.cell + DX[here.to] + DY[here.to] * COLS, c = p.cells[cell];
      if (c.turn < 0 || busy(s, cell)) continue;
      const key = t.id + ':' + t.path.length;
      if (!chosen.has(key)) { const good = [0, 1].filter((i) => can(cell, c.ways[(here.to + 2) % 4][i]).has(t.color)); chosen.set(key, good.length ? good[Math.floor(roll() * good.length)] : 0); }
      s.turns[c.turn] = chosen.get(key);
    }
    step(p, coming, s);
  }
  return s;
}
