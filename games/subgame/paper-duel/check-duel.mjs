#!/usr/bin/env node
// Play many matches of two against each other without drawing them: does the first or the second player win more often,
// how long does a match take, does the better player win?
//
//   node games/subgame/paper-duel/check-duel.mjs [matches per pairing]
//
// "good" tries whole turns and knows which cards are strong, "usual" plays what looks best one card at a time,
// "new" does the same but often takes any card. None of them sees the friend's hand or the next cards.

import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, context, next) => next(/^\.\/\w+$/.test(name) ? name + '.ts' : name, context) });
const { Duel, seeded, other } = await import('./duel.ts');
const { cardOf, lay } = await import('./rules.ts');
const { default: table } = await import('./content/table.ts');
lay(table);
const DUEL = table.duel;

const matches = Number(process.argv[2] ?? 400);
for (const a of process.argv.slice(3)) { const [k, v] = a.split('='); DUEL[k] = v === 'true' ? true : v === 'false' ? false : Number(v); }

const LIKE = { swan: 8, dragon: 9, whale: 8, owl: 7, peacock: 7, turtle: 5, penguin: 5, rabbit: 6, snail: 7, wasp: 5, fish: 5, butterfly: 5, confetti: 6, parade: 6, press: 5, hedgehog: 5, carbon: 6, letter: 4, unfold: 5, tape: 4, spare: 4, gold: 4, weight: 5, glue: 4, dog: 5, fox: 4 };

const desk = (d, seat) => {
  let v = 0;
  const s = d.side[seat];
  s.desk.forEach((x, i) => { if (x) v += Math.min(x.str, 14) * 0.9 + d.might(seat, i) * (x.card.id === 'hedgehog' ? 0.8 : 1.7) + x.creases + (x.card.id === 'owl' ? 4 : 0) + (x.card.id === 'peacock' ? 2 : 0); });
  return v + s.heart * 1.6 + Math.min(12, s.guard) * 1.2 - s.stuck * 1.5 - (s.held ? 9 : 0);
};
/** How the table looks once the turn has been ended. */
function worth(d, me) {
  const e = d.copy();
  if (e.phase === 'play') e.apply({ n: e.count, kind: 'end' });
  if (e.phase === 'over') return e.winner === me ? 1e4 : -1e4;
  return desk(e, me) - desk(e, other(me));
}
function plays(d) {
  const out = [], seen = new Set();
  d.side[d.now].hand.forEach((c, i) => {
    if (seen.has(c.id + c.up)) return;
    seen.add(c.id + c.up);
    for (let p = cardOf(c.id).need === 'none' ? -1 : 0; p < 3; p++) { if (d.canPlay(i, p)) out.push({ kind: 'play', card: i, place: p }); if (p < 0) break; }
  });
  return out;
}
function turn(d, skill, rnd) {
  const me = d.now, width = skill === 2 ? 4 : 1, depth = skill === 2 ? 6 : 1;
  if (skill < 2) {
    for (;;) {
      if (d.phase !== 'play' || d.now !== me) return;
      const all = plays(d);
      if (!all.length) break;
      let best = null, v = skill ? worth(d, me) : -1e9;
      if (skill === 0 && rnd() < 0.5) best = all[Math.floor(rnd() * all.length)];
      else for (const m of all) { const t = d.copy(); t.apply({ ...m, n: t.count }); const w = worth(t, me); if (w > v) { v = w; best = m; } }
      if (!best) break;
      d.apply({ ...best, n: d.count });
    }
  } else {
    let beam = [{ d: d.copy(), path: [], v: worth(d, me) }], best = beam[0];
    for (let k = 0; k < depth; k++) {
      const next = [];
      for (const node of beam) if (node.d.phase === 'play') for (const m of plays(node.d)) { const t = node.d.copy(); t.apply({ ...m, n: t.count }); next.push({ d: t, path: [...node.path, m], v: worth(t, me) + rnd() * 0.1 }); }
      if (!next.length) break;
      next.sort((x, y) => y.v - x.v);
      beam = next.slice(0, width);
      if (beam[0].v > best.v) best = beam[0];
    }
    for (const m of best.path) d.apply({ ...m, n: d.count });
  }
  if (d.phase === 'play') d.apply({ n: d.count, kind: 'end' });
}

/** Skills by seat; seat 0 always begins here, the names are only seats. */
function match(seed, skills) {
  const rnd = seeded(seed * 31 + 5), d = new Duel(seed, 0);
  d.record = false;
  for (const seat of [0, 1]) for (let at = 0; at < DUEL.picks; at++) {
    const three = d.offers[at];
    const card = skills[seat] === 2 ? three.reduce((b, c, i) => (LIKE[c.id] > LIKE[three[b].id] ? i : b), 0) : Math.floor(rnd() * 3);
    d.apply({ n: 0, kind: 'pick', seat, at, card });
  }
  let turns = 0, cards = 0;
  while (d.phase === 'play' && turns < 80) { const c = d.count; turn(d, skills[d.now], rnd); cards += d.count - c - 1; turns++; }
  return { winner: d.winner, turns, cards, left: d.winner === null ? 0 : d.side[d.winner].heart };
}

const NAME = ['new', 'usual', 'good'];
let bad = 0;
const run = (a, b) => {
  const all = Array.from({ length: matches }, (_, i) => match(1000 + i * 17, [a, b]));
  const first = all.filter((x) => x.winner === 0).length / matches, t = all.map((x) => x.turns).sort((x, y) => x - y), mean = (f) => all.reduce((s, x) => s + f(x), 0) / matches;
  console.log(`${NAME[a].padEnd(5)} begins against ${NAME[b].padEnd(5)}  first wins ${(first * 100).toFixed(1).padStart(5)}%   turns of both: middle ${t[matches >> 1]}, nine of ten under ${t[Math.floor(matches * 0.9)]}, longest ${t[matches - 1]}   cards a turn ${(mean((x) => x.cards) / mean((x) => x.turns)).toFixed(1)}   heart left ${mean((x) => x.left).toFixed(0)}`);
  if (all.some((x) => x.winner === null)) { console.error('a match did not end'); bad++; }
  return first;
};
for (const s of [0, 1, 2]) { const f = run(s, s); if (Math.abs(f - 0.5) > 0.05 + 1 / Math.sqrt(matches)) { console.error(`  one seat wins clearly more often`); bad++; } }
for (const [a, b] of [[2, 1], [1, 2], [1, 0], [0, 1]]) run(a, b);
if (bad) process.exit(1);
