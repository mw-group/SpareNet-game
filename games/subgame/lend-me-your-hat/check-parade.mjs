// node check-parade.mjs [rounds] : three kinds of players play the twelve nights by the real rules; says how often a night is passed, how long the way is, and whether anything breaks.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), G = Number(process.argv[2] ?? 60);
const KIND = { good: [0.95, 0.9], usual: [0.4, 0.5], slow: [0.15, 0.25] };
let bad = 0, stuck = 0, moves = 0, choice = 0;
function night(i, [see, ahead], seed) {
  const q = R.open(R.NIGHTS[i], 0, seed), r = R.dice(seed + 5), worth = R.orderWorth(i);
  while (q.left > 0) {
    let l = R.lends(q);
    for (let g = 0; !l.length && g < 20; g++) { stuck++; R.frontHome(q); for (let w = 0; R.march(q, w, worth); w++); l = R.lends(q); }
    if (!l.length) { bad++; break; }
    moves++; choice += l.length;
    const s = i < 2 ? Math.max(see, 0.4) : see; let seen = l.filter(() => r() < s); if (!seen.length) seen = r() < 0.6 ? [l[Math.floor(r() * l.length)]] : [];
    q.left--;
    if (!seen.length) { // a borrowing without a team
      for (let g = 0; g < 30; g++) { const a = Math.floor(r() * q.people.length), b = a + (r() < 0.5 ? 1 : q.night.cols), p = Math.floor(r() * 3); if (b < q.people.length && !R.refuses(q, a, b, p)) { R.swap(q, a, b, p); break; } }
    } else { seen.sort((a, b) => b.worth - a.worth); const m = r() < ahead ? seen[0] : seen[Math.floor(r() * seen.length)]; R.swap(q, m.a, m.b, m.part); }
    let w = 0; for (; R.march(q, w, worth); w++) if (w > 40) { bad++; break; }
    if (q.people.length !== q.night.cols * q.night.rows || q.people.some((a) => !a) || new Set(q.people.map((a) => a.id)).size !== q.people.length) bad++;
  }
  return q.score;
}
for (const [name, k] of Object.entries(KIND)) {
  const row = R.NIGHTS.map((n, i) => { const all = Array.from({ length: G }, (_v, s) => night(i, k, s * 977 + i * 31 + 7)).sort((a, b) => a - b), pass = all.filter((x) => x >= n.goal - 15).length / G, full = all.filter((x) => x >= n.full).length / G; return { avg: Math.round(all.reduce((a, b) => a + b) / G), pass, full }; });
  console.log(name.padEnd(6), row.map((x, i) => `${i + 1}:${x.avg} ${Math.round(x.pass * 100)}%/${Math.round(x.full * 100)}%`).join('  '), ' plays', row.reduce((n, x) => n + 1 / Math.max(0.02, x.pass), 0).toFixed(1));
}
console.log('teams on offer per step', (choice / moves).toFixed(1), ' nobody can help', ((stuck / moves) * 100).toFixed(1) + ' %', ' faults', bad);
