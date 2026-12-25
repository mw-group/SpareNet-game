#!/usr/bin/env node
// Play every stage many times without drawing it, to show that each one can be won.
//
//   node games/subgame/magpie-bridge/check-levels.mjs [games per stage]
//
// The player looks at the piece in hand only and may place it anywhere it can be moved to; a "tired"
// player puts one piece in four down at random. Falling speed is not part of this check.

import ENDLESS, { limits as wide } from './content/endless.ts';
import LEVELS, { limits } from './content/levels.ts';
import { COLS, River, ROWS, cellsOf, endless as river } from './rules.ts';

const endless = (bridges) => river(ENDLESS[0], bridges);

const games = Number(process.argv[2] ?? 100);

function seeded(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), s | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const copy = (r) => Object.assign(Object.create(River.prototype), r, { cells: [...r.cells], piece: r.piece && { ...r.piece } });

/** How far each colour already reaches across, minus how high the pile is. */
function worth(r, chain) {
  let v = chain * 60;
  for (let k = 0; k < 4; k++) {
    for (const g of r.groups(k)) {
      let lo = COLS, hi = -1;
      for (const i of g) { lo = Math.min(lo, i % COLS); hi = Math.max(hi, i % COLS); }
      v += (hi - lo + 1) ** 2;
    }
  }
  let top = 0;
  for (let c = 0; c < COLS; c++) { let h = 0; while (h < ROWS && r.at(c, h)) h++; v -= h * h * 0.35; top = Math.max(top, h); }
  return v - (top > ROWS - 4 ? 200 * (top - ROWS + 4) : 0) - r.cloudsLeft * 15 - (r.over ? 1e6 : 0);
}

function settle(r) { let chain = 0; while (r.beat(chain + 1)) chain++; return chain; }

function play(level, seed, slip, limit = 400) {
  const r = new River(level, seeded(seed));
  const guess = seeded(seed + 9999);
  while (!r.done && r.pieces < limit && r.enter()) {
    if (r.ready) r.call();
    const spots = [];
    for (let turn = 0; turn < 4; turn++) for (let col = -2; col < COLS; col++) {
      const p = { ...r.piece, turn, col };
      p.row = ROWS - 1 - Math.max(...cellsOf(p.shape, turn).map((c) => c[1]));
      if (r.fits(p)) spots.push(p);
    }
    let best = spots[Math.floor(guess() * spots.length)] ?? r.piece;
    if (guess() >= slip) {
      let top = -Infinity;
      for (const p of spots) {
        const t = copy(r);
        t.piece = p;
        t.drop();
        const v = worth(t, settle(t)) + guess() * 0.5;
        if (v > top) { top = v; best = p; }
      }
    }
    r.piece = best;
    r.drop();
    settle(r);
    for (let c = 0; c < COLS; c++) for (let row = 1; row < ROWS; row++) if (r.at(c, row) && !r.at(c, row - 1)) throw new Error('a stone hangs in the air');
    if (r.over) break;
    if (!Number.isFinite(level.bridges)) r.level = endless(r.bridges);
  }
  return { won: r.done, pieces: r.pieces, bridges: r.bridges, chain: r.longest, score: r.score, stars: r.stars };
}

let bad = 0;
const mean = (list, f) => (list.reduce((s, x) => s + f(x), 0) / Math.max(1, list.length)).toFixed(1).padStart(5);
const pct = (list, f) => ((list.filter(f).length / list.length) * 100).toFixed(0).padStart(4) + '%';
console.log('stage | careful: win pieces 3-star chain | tired: win pieces 3-star');
LEVELS.forEach((level, n) => {
  const [a, b] = [0, 0.25].map((slip) => Array.from({ length: games }, (_, i) => play(level, n * 100000 + i, slip)));
  const won = (l) => l.filter((x) => x.won);
  console.log(`${String(n + 1).padStart(5)} | ${pct(a, (x) => x.won)} ${mean(won(a), (x) => x.pieces)} ${pct(a, (x) => x.won && x.stars === 3)} ${mean(a, (x) => x.chain)} | ${pct(b, (x) => x.won)} ${mean(won(b), (x) => x.pieces)} ${pct(b, (x) => x.won && x.stars === 3)}`);
  if (!won(a).length) bad++;
  const top = Math.max(...won([...a, ...b]).map((x) => x.score));
  if (top * 2 > limits[n].score) { bad++; console.log(`      the best score ${top} comes too close to the limit ${limits[n].score}`); }
});
for (const slip of [0, 0.25]) {
  const all = Array.from({ length: Math.min(games, 30) }, (_, i) => play(endless(0), 5000000 + i, slip));
  console.log(`endless, slip ${slip}: pieces ${mean(all, (x) => x.pieces)} bridges ${mean(all, (x) => x.bridges)} score ${mean(all, (x) => x.score)} longest chain ${mean(all, (x) => x.chain)}`);
  if (Math.max(...all.map((x) => x.score)) * 2 > wide.score) { bad++; console.log('endless: a score comes too close to the limit'); }
}
if (bad) { console.error(`${bad} stage(s) were never won or have a limit that is too low`); process.exit(1); }
