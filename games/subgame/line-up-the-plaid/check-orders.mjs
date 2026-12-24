// Proof: node check-orders.mjs [tries]. Checks the twelve known layouts and lets the little layer of rules.ts lay every order, also in other plaids.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), N = +(process.argv[2] ?? 60); let bad = 0;
const rnd = (seed) => () => { seed = (seed + 0x6d2b79f5) >>> 0; let h = Math.imul(seed ^ (seed >>> 15), seed | 1); h ^= h + Math.imul(h ^ (h >>> 7), h | 61); return ((h ^ (h >>> 14)) >>> 0) / 4294967296; };
R.ORDERS.forEach((o, i) => { const at = o.lay, ok = at.every((q, j) => R.free(o, j, q[0], q[1], at)) && R.matched(o, at) === o.seams.length && R.used(o, at) === o.known, r = rnd(i + 1); let best = 999; const t = Date.now(); for (let k = 0; k < N; k++) { const l = R.lay(o, r, 110); if (l) best = Math.min(best, l.used); } if (!ok) bad++;
  const other = [[3, 3], [5, 9], [12, 12], [11, 4]].map(([p, q]) => { let b = 999; for (let k = 0; k < N / 2; k++) { const l = R.lay({ ...o, p, q }, r, 130); if (l) b = Math.min(b, l.used); } if (b === 999) bad++; return b; });
  console.log(i + 1, ok ? 'known layout holds' : 'WRONG', 'known', o.known, 'score', R.score(o, at), 'neat from', 10 * o.seams.length + 2 * (o.ruler - o.neat), '=', o.full, 'pass', o.pass, '| layer', best, 'ms/try', ((Date.now() - t) / N).toFixed(1), '| other plaids', other.join(' ')); });
console.log(bad ? bad + ' FAULTS' : 'all good');
