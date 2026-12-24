// node --experimental-transform-types check.mjs [games] : the rules by hand-worked cases, then three players on every lane.
import { LANES, GOODS, PRICES, RING, begin, best, firstDay, pairsOf, pay, pull, sees, turned } from './yard.ts';
const games = Number(process.argv[2] ?? 120), ok = (v, t) => { if (!v) { console.log('WRONG', t); process.exitCode = 1; } };
const r = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9];
ok(turned(r, 1).join() === '9,0,1,2,3,4,5,6,7,8', 'right by one: the last of the back comes in from the left');
ok(turned(r, -2).join() === '2,3,4,5,6,7,8,9,0,1', 'left by two');
ok(turned(r, RING).join() === r.join(), 'once around');
{ const d = firstDay([]); ok(pairsOf(d.rings).length === 0, 'first lane begins without a pair'); const s = []; for (let i = 0; i < 3; i++) { const b = best(d, 1, Math.random, false); s.push(`${b.line}:${b.k}=${sees(d, b.line, b.k)}`); pull(d, b.line, b.k); } console.log('first lane, best pulls:', s.join('  ')); }
let seed = 1; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return ((seed ^ (seed >>> 15)) >>> 0) / 4294967296; };
const WAYS = {
  good: (d) => best(d, 1, rnd, true),
  usual: (d) => best(d, 0.4, rnd, false),
  weak: (d) => { const line = Math.floor(rnd() * d.rings.length); let t = -1, out = { line, k: 1 }; for (const l of [line, (line + 1) % d.rings.length]) for (const k of [-2, -1, 1, 2]) { const v = sees(d, l, k); if (v > t && rnd() < 0.8) { t = v; out = { line: l, k }; } } return out; },
};
function play(n, way, own) { const l = LANES[n], d = begin(l, Math.floor(rnd() * 4294967296), own); while (d.left > 0) { const b = WAYS[way](d); pull(d, b.line, b.k); } return d; }
for (const way of Object.keys(WAYS)) {
  const t0 = Date.now(), N = way === 'good' ? Math.ceil(games / 3) : games, row = [];
  for (let n = 0; n < LANES.length; n += 1) { let p = 0, w = 0, f = 0, q = []; const own = n < 6 ? [] : n < 12 ? ['hanky'] : ['hanky', 'soap']; for (let i = 0; i < N; i++) { const d = play(n, way, own); p += d.pairs; w += d.pairs >= LANES[n].goal; f += d.pairs >= LANES[n].goal && d.score / d.pulled >= LANES[n].fine; q.push(d.score / d.pulled); } q.sort((a, b) => b - a); row.push(`${n + 1}: ${(p / N).toFixed(0)}/${LANES[n].goal} ${Math.round((w / N) * 100)}% flower ${Math.round((f / N) * 100)}% third ${q[Math.floor(N / 3)].toFixed(0)}`); }
  console.log(way, `${Date.now() - t0} ms\n  ` + row.join('\n  '));
  // The whole way through, buying what can be bought.
  let rounds = 0, last = 0, runs = way === 'good' ? 10 : 60;
  for (let g = 0; g < runs; g++) { let n = 0, coins = 0, own = [], m = 0; while (n < 20 && m < 400) { m++; const d = play(n, way, own), won = d.pairs >= LANES[n].goal; coins += pay(n, won); if (n === 19) last++; if (won) n++; for (const x of GOODS) if (!own.includes(x) && coins >= PRICES[x]) { coins -= PRICES[x]; own.push(x); break; } } rounds += m; }
  console.log(`  ${way}: ${(rounds / runs).toFixed(1)} rounds, about ${((rounds / runs) * 2.6 / 60).toFixed(1)} h, last lane ${(last / runs).toFixed(1)} tries`);
}
