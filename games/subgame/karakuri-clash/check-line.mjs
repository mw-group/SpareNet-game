#!/usr/bin/env node
// Two machines, one fight, a bad line between them: do both see the same hits and the same winner?
//
//   node games/subgame/karakuri-clash/check-line.mjs [fights per line]
//
// The line behaves like the engine's: at most 20 packets a second, each a little late by chance, some lost, some
// overtaking others. Times are the whole way from one player to the other. The players are the computer opponents,
// each looking at its own machine's picture of the fight, guesses included.

import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, context, next) => next(/^\.\/\w+$/.test(name) ? name + '.ts' : name, context) });
const { Duel, digest } = await import('./duel.ts');
const { Brain } = await import('./ai.ts');
const { ORDER, learn } = await import('./fighters.ts');
const { default: ladder } = await import('./content/ladder.ts');
learn((await import('./content/fighters.ts')).default);
const { Pace } = await import('./pace.ts');

const fights = Number(process.argv[2] ?? 24), STEP = 1000 / 60;
const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

function play(line, seed, { reload = false, skew = 0, clock = 0 } = {}) {
  const random = rng(seed * 977 + 13), a = ORDER[seed % 4], b = ORDER[(seed >> 2) % 4];
  const make = (side) => ({ side, duel: new Duel(a, b, side, side + 1), pace: new Pace(), brain: new Brain(ladder[3 * ((seed + side) % 2)].skill, seed * 31 + side * 7 + 1), acc: 0, posted: -99, marks: [], hits: [], flashes: 0, late: [], start: side ? skew : 0, inbox: [], over: 0 });
  const sides = [make(0), make(1)];
  const watch = (m) => { m.duel.onSure = (q, events) => { m.marks[q.frame] = digest(q); for (const e of events) if (['hit', 'guard', 'slam', 'throw', 'ko', 'time', 'over'].includes(e.kind)) m.hits.push(`${q.frame} ${e.kind} ${e.side} ${e.combo ?? ''}`); }; };
  sides.forEach(watch);
  let now = 0, reloaded = false;
  for (; now < 600000 && sides.some((m) => m.duel.winner === null); now += STEP) for (const m of sides) {
    const o = sides[m.side ? 0 : 1];
    if (now < m.start) continue;
    if (reload && !reloaded && m.side === 1 && m.duel.frame > 900) {
      // The page of the second player is loaded again: two seconds away, then on from what the first one sends.
      reloaded = true; m.start = now + 2000; m.inbox = [];
      m.fresh = true; continue;
    }
    if (m.fresh) { m.fresh = false; const w = JSON.parse(JSON.stringify(o.duel.whole(77))); m.duel = Duel.from(w, 1, 77); watch(m); m.inbox = []; }
    m.inbox = m.inbox.filter((q) => { if (q.due > now) return true; if (m.duel.hear(q.p)) m.pace.heard(q.p.t, q.w, now - q.at + (m.side ? clock : -clock), m.duel.frame); return false; });
    if (m.duel.calm) m.duel.delay = m.pace.delay;
    // Screens do not draw evenly.
    m.acc += STEP * (0.7 + random() * 0.6) * m.pace.rate();
    while (m.acc >= STEP) {
      m.acc -= STEP;
      if (!m.duel.step(m.brain.keys(m.duel.fight, m.side))) m.acc = 0;
      for (const e of m.duel.fight.events) if (e.kind === 'hit') m.flashes++;
    }
    if (now - m.posted >= 50) { m.posted = now; if (random() >= line.loss) o.inbox.push({ due: now + line.way + random() * line.jitter, at: now, w: m.pace.mine, p: JSON.parse(JSON.stringify(m.duel.tell())) }); }
  }
  const [p, q] = sides, bad = [];
  // Clocks that disagree must not give one side the longer guesses.
  const deep = sides.map((m) => m.duel.seen.steps / Math.max(1, m.duel.seen.back));
  if (p.duel.winner === null || p.duel.winner !== q.duel.winner) bad.push(`winner ${p.duel.winner}/${q.duel.winner}`);
  if (p.duel.split || q.duel.split) bad.push('split seen');
  const n = Math.min(p.marks.length, q.marks.length);
  let same = 0;
  for (let i = 1; i < n; i++) if (p.marks[i] !== undefined && q.marks[i] !== undefined) { if (p.marks[i] !== q.marks[i]) { bad.push(`step ${i} differs`); break; } same++; }
  const until = Math.min(p.duel.sure, q.duel.sure), cut = (m) => m.hits.filter((h) => Number(h.split(' ')[0]) <= until);
  const hp = cut(p), hq = cut(q);
  if (!reload && hp.join() !== hq.join()) bad.push('hits differ');
  return { deep, bad, same, hits: hp.length, real: hp.filter((h) => h.includes(' hit ')).length, sides, now, winner: p.duel.winner };
}

const LINES = [['good', { way: 25, jitter: 10, loss: 0 }], ['100 ms', { way: 100, jitter: 20, loss: 0.02 }], ['150 ms', { way: 150, jitter: 30, loss: 0.05 }], ['bad', { way: 150, jitter: 100, loss: 0.2 }], ['awful', { way: 260, jitter: 120, loss: 0.2 }]];
let broken = 0;
for (const [name, line] of LINES) {
  const t = { same: 0, hits: 0, real: 0, flash: 0, back: 0, steps: 0, most: 0, waits: 0, frames: 0, time: 0, delay: 0, wins: [0, 0, 0], tilt: 0 };
  for (let s = 0; s < fights; s++) {
    const r = play(line, s + 1, { reload: s % 6 === 5, skew: (s % 3) * 180, clock: (s % 2) * 45 });
    if (r.bad.length) { broken++; console.log(`  ${name}, fight ${s + 1}: ${r.bad.join(', ')}`); }
    t.tilt += (r.deep[0] - r.deep[1]) * (s % 2) * (2 / fights);
    t.same += r.same; t.hits += r.hits; t.real += r.real; t.wins[r.winner ?? 2]++; t.time += r.now;
    for (const m of r.sides) { t.flash += m.flashes / 2; t.back += m.duel.seen.back; t.steps += m.duel.seen.steps; t.most = Math.max(t.most, m.duel.seen.most); t.waits += m.duel.seen.waits; t.frames += m.duel.frame; t.delay += m.duel.delay / 2 / fights; }
  }
  const minutes = t.frames / 3600;
  console.log(`${name.padEnd(7)} way ${line.way}+${line.jitter} ms, lost ${line.loss * 100}%: ${t.same} steps and ${t.hits} hits, blocks and throws alike; hands ${(t.delay * STEP).toFixed(0)} ms late, went back ${(t.back / minutes).toFixed(0)} times a minute by ${(t.steps / Math.max(1, t.back)).toFixed(1)} steps (most ${t.most}; one side ${t.tilt.toFixed(1)} deeper when the clocks are 90 ms apart), stood still ${((t.waits / t.frames) * 100).toFixed(1)}% of the steps, speed ${((t.frames / 2 / 60 / (t.time / 1000)) * 100).toFixed(0)}%, hits shown ${t.flash.toFixed(0)} for ${t.real} true ones, wins ${t.wins.join(':')}`);
}
console.log(broken ? `${broken} fights went wrong` : 'both sides always the same');
process.exit(broken ? 1 : 0);
