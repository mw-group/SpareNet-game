// Proves the yards: `node --experimental-strip-types check.mjs ends` looks at the endings to the very last move,
// `check.mjs yards [games] [from-to] [first: 0 player, 1 neighbour]` lets three kinds of players play every yard.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(/^\.\/(rules|yards)$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts'), Y = await import('./yards.ts');
const [what = 'ends', games = '40', range = '1-16', first = '0'] = process.argv.slice(2);
const dice = (seed) => { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

if (what === 'ends') {
  let bad = 0;
  for (let n = 0; n < Y.ENDINGS; n++) {
    const s = Y.ending(n), seen = new Map(), all = R.winners(s, seen), m = all[0], long = Math.abs(R.solve(s, seen)) - 1;
    if (all.length !== 1) bad++;
    const p = s.at[1][m?.who];
    console.log(n + 1, all.length === 1 ? 'one way:' : 'FAULT ' + all.length + ' ways', all.map((v) => { const q = s.at[1][v.who]; return 'ABCDE'[q % s.yard.w] + (Math.floor(q / s.yard.w) + 1) + ' card ' + v.card + ' ' + ['left', 'straight', 'right'][v.dir + 1]; }).join(' / '), 'of', R.moves(s).length, 'moves, over after', long, 'states', seen.size);
  }
  console.log(bad ? bad + ' faults' : 'all endings have exactly one way');
} else {
  /** The lazy way: always the move that moves least, with the biggest card. */
  const lazy = (s) => { let best = null, b = 1e9; for (const m of R.moves(s)) { const v = R.walk(s, 1 - s.turn, m.who, R.stepsOf(s, m), m.dir).path.length * 10 - m.card; if (v < b) { b = v; best = m; } } return best; };
  const KINDS = { good: [3, 0], usual: [2, 1 / 8], new: [1, 1 / 3] };
  const game = (n, kind, thing, seed) => {
    const r = dice(seed * 7919 + n * 101 + 5), h = Y.HOUSES[n]; let s = Y.open(n, +first), mine = 0, slow = 0, wasted = 0;
    if (thing === 'mat') { const p = Y.matPlaces(s); let best = -1e9, at = p[0]; for (const q of p) { const t = Y.withMat(s, q), v = Math.max(...R.judge(t, 2).map((c) => c.v)) + r() * 0.5; if (v > best) { best = v; at = q; } } s = Y.withMat(s, at); }
    let pocket = thing === 'tea' || thing === 'quick' ? thing : '';
    while (s.won < 0) {
      const all = R.moves(s); let m = null;
      if (all.length) {
        if (s.turn === 0) {
          mine++;
          if (kind === 'lazy') m = lazy(s);
          else { const [deep, slip] = KINDS[kind]; m = r() < slip ? all[Math.floor(r() * all.length)] : R.think(s, deep, r(), R.extras(s, pocket)); }
          if (m.tea || m.quick) pocket = ''; else wasted += R.walk(s, 1, m.who, R.stepsOf(s, m), m.dir).lost;
        } else { const t = performance.now(); m = r() < h.slips ? all[Math.floor(r() * all.length)] : R.think(s, h.sees, r()); slow = Math.max(slow, performance.now() - t); }
      }
      s = R.play(s, m);
      if (mine > 200) { console.log('FAULT endless', n + 1); return { won: false, mine: mine, slow: slow, wasted: 0 }; }
    }
    return { won: s.won === 0, mine: mine, slow: slow, wasted: wasted, pocket: pocket };
  };
  const [a, b] = range.split('-').map(Number), G = +games;
  for (let n = a - 1; n < b; n++) {
    const rate = (kind, thing = '', g = G) => { let w = 0; for (let i = 0; i < g; i++) w += game(n, kind, thing, i).won ? 1 : 0; return Math.round(w / g * 100); };
    let long = 0, slow = 0, waste = 0; for (let i = 0; i < 30; i++) { const v = game(n, 'usual', '', 500 + i); long += v.mine / 30; slow = Math.max(slow, v.slow); waste += v.wasted / 30; }
    console.log(String(n + 1).padStart(2), 'good', rate('good', '', Math.ceil(G / 3)), 'usual', rate('usual'), ['quick', 'tea', 'mat'].map((t) => rate('usual', t)).join('/'), 'new', rate('new'), ['quick', 'tea', 'mat'].map((t) => rate('new', t)).join('/'), 'lazy', rate('lazy'), 'moves', long.toFixed(1), 'wasted', waste.toFixed(1), 'slowest', slow.toFixed(0) + 'ms');
  }
}
