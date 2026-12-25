#!/usr/bin/env node
// Play every level many times without drawing it, to show that each one can be won.
//
//   node games/subgame/midnight-yatai/check-levels.mjs [games per level]
//
// Two players: "careful" looks at every move and takes the one that helps the order most;
// "casual" only notices three random moves. Neither knows what will fall next.

import { registerHooks } from 'node:module';

registerHooks({
  resolve: (name, context, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, context),
});
const { ICE, KINDS, Night } = await import('./main.ts');
const { default: LEVELS, limits } = await import('./content/levels.ts');

const games = Number(process.argv[2] ?? 200);

function seeded(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), s | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function worth(night, move, rnd) {
  const step = night.kitchen.peek(move[0], move[1]);
  let value = step.born.reduce((sum, b) => sum + (b.sp === 4 ? 9 : 5), 0) + step.cleared.length * 0.1;
  night.order.need.forEach(([item], n) => {
    const got = item < KINDS ? step.cleared.filter((c) => c.kind === item).length : (item === ICE ? step.ice : step.crate).length * 1.5;
    value += Math.min(got, night.left[n]) * 2;
  });
  return value + rnd() * 0.5;
}

function play(level, seed, look) {
  const night = new Night(level, seeded(seed));
  const guess = seeded(seed + 77777);
  let shuffles = 0;
  while (night.moves > 0 && !night.won) {
    let moves = night.kitchen.moves();
    if (!moves.length) { night.kitchen.shuffle(); shuffles++; continue; }
    if (look) moves = Array.from({ length: look }, () => moves[Math.floor(guess() * moves.length)]);
    let best = moves[0], top = -1;
    for (const m of moves) { const v = worth(night, m, guess); if (v > top) { top = v; best = m; } }
    const steps = night.kitchen.play(best[0], best[1]);
    night.moves--;
    for (const s of steps) night.take(s);
    if (night.kitchen.matches().length) throw new Error('board did not settle');
    night.kitchen.pieces.forEach((p, i) => { if (!p !== (night.kitchen.hole[i] || night.kitchen.crate[i] > 0)) throw new Error('empty cell'); });
    while (night.ready) night.serve();
  }
  // Closing time as in the game: up to twelve skewers, and fifty points for every move left.
  if (night.won) { for (const s of night.kitchen.bonus(Math.min(night.moves, 12))) night.take(s); night.score += night.moves * 50; }
  return { score: night.score, won: night.won, left: night.moves, stars: night.won ? night.stars : 0, shuffles };
}

let bad = 0;
console.log('level moves | careful: win  left  3-star | casual: win  left  3-star | shuffles per game');
LEVELS.forEach((level, n) => {
  const row = [0, 3].map((look) => {
    const all = Array.from({ length: games }, (_, i) => play(level, n * 100000 + i, look));
    const wins = all.filter((r) => r.won);
    return {
      win: wins.length / games,
      top: Math.max(0, ...wins.map((r) => r.score)),
      left: wins.reduce((s, r) => s + r.left, 0) / Math.max(1, wins.length),
      three: wins.filter((r) => r.stars === 3).length / games,
      shuffles: all.reduce((s, r) => s + r.shuffles, 0) / games,
    };
  });
  const pct = (v) => (v * 100).toFixed(0).padStart(4) + '%';
  const show = (r) => `${pct(r.win)} ${r.left.toFixed(1).padStart(5)}  ${pct(r.three)}`;
  console.log(`${String(n + 1).padStart(5)} ${String(level.moves).padStart(5)} |    ${show(row[0])}     |   ${show(row[1])}     | ${row[1].shuffles.toFixed(2)}`);
  const top = Math.max(row[0].top, row[1].top);
  if (top * 2 > limits[n].score) { bad++; console.log(`      ^ the best score ${top} comes too close to the limit ${limits[n].score}`); }
  if (!row[0].win) { bad++; console.log('      ^ never won'); }
});
if (bad) { console.error(`${bad} level(s) were never won or have a limit that is too low`); process.exit(1); }
