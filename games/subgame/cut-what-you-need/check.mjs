// Made-up reed cutters through all ten plots: node check.mjs [runs] [any second word: compare what was bought]
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), runs = Number(process.argv[2] ?? 60), g = (whet, guard, haft, narrow = 0) => ({ whet, guard, haft, narrow });
/** What has been bought by then. */
export const KIT = [g(0, 0, 0), g(0, 0, 0), g(1, 0, 0), g(1, 0, 0), g(1, 1, 0), g(1, 1, 0), g(1, 1, 1), g(2, 1, 1), g(2, 2, 1), g(2, 2, 2)];
const S = 'small', O = 'none', X = 'cross', WAYS = [[O, O], [S, S], [O, S, S], [O, O, S], [S, O, S], [S, O, S], [O, O, S], [O, S, S], [O, S, S], [S, O, O, S]];
const rate = (n, kit, ways, mind, more = 0) => { let won = 0, time = 0, why = {}, cut = 0; for (let i = 0; i < runs; i++) { const d = R.playDay(R.PLOTS[n], kit, more, ways, R.MINDS[mind], 1000 * n + i * 17 + 5); if (d.mode === 'won') won++; why[d.mode] = (why[d.mode] ?? 0) + 1; time += d.time; cut += R.cutSo(d); } return { p: Math.round((100 * won) / runs), time: Math.round(time / runs), why, cut: Math.round(cut / runs) }; };
console.log('plot  good usual weak | weak +3 | usual: all small, all cross, all none | seconds, cut, ends');
for (let n = 0; n < 10; n++) { const k = KIT[n], w = WAYS[n], u = rate(n, k, w, 'usual'), a = (v) => R.PLOTS[n].waves.map(() => v); console.log(String(n + 1).padStart(3), ['good', 'usual', 'weak'].map((m) => String(rate(n, k, w, m).p).padStart(5)).join(''), ' |', String(rate(n, k, w, 'weak', 3).p).padStart(4), ' |', [S, X, O].map((v) => String(rate(n, k, a(v), 'usual').p).padStart(4)).join(''), ' |', u.time, u.cut, JSON.stringify(u.why)); }
if (process.argv[3]) { for (const [name, k] of [['nothing', g(0, 0, 0)], ['whet 3 guard 1', g(3, 1, 0)], ['whet 2 haft 2', g(2, 0, 2)], ['one each', g(1, 1, 1, 1)]]) console.log(name.padEnd(16), [5, 6, 7, 8, 9].map((n) => String(rate(n, k, WAYS[n], 'usual').p).padStart(4)).join('')); }
