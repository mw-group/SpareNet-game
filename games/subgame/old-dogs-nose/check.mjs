// `node check.mjs [rounds]`: checks that every morning has one answer, then plays them with three kinds of noses, with and without knacks.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts');
export const dice = (n) => () => { n = n + 0x6d2b79f5 | 0; let t = Math.imul(n ^ n >>> 15, 1 | n); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/** The next question: [row, place]. */
export function ask(c, n, r, slip = 0) {
  const all = []; n.know.forEach((k, row) => k.forEach((v, p) => { if (!R.closed(v) && R.open(c, n, p) && !(row && n.asked.includes(row))) all.push([row, p]); })); if (!all.length) return null; if (r() < slip) return all[Math.floor(r() * all.length)];
  const hyp = R.left(c, n), sus = new Set(hyp.flat()), at = R.found(c, n), weight = (q) => hyp.filter((h) => h.includes(q)).length / hyp.length;
  let best = null, top = -1e9; for (const [row, p] of all) { const t = n.know[0][p], v = n.know[row][p]; let s = 0;
    if (!row) { const known = [...sus].filter((q) => R.closed(n.know[q][p])).length, dark = sus.size - known; s = t === R.SOME ? 1.0 + known * 0.8 : 0.45 + known * 0.35 + (at < 0 ? 0.35 : 0); if (hyp.length === 1 && at >= 0) s = -1; s += dark * 0.05; }
    else { if (!sus.has(row) || t === 0) continue; const hurt = weight(row); s = t === R.NONE ? 0.1 : t === 8 || t === R.SOME ? v === R.SOME ? -1 : 0.5 * hurt + 0.4 : (v === R.SOME ? 0.25 : 0.35) + t * 0.09 + 0.4 * hurt; }
    if (p === n.at) s += 0.12; else if (!n.been[p]) s += 0.05; s += r() * 0.03; if (s > top) { top = s; best = [row, p]; } }
  return best ?? all[Math.floor(r() * all.length)];
}
/** Free help first, where it tells most. */
export function help(c, n) {
  const sus = [...new Set(R.left(c, n).flat())], gap = (p) => sus.filter((q) => n.know[q][p] === R.NONE).length, many = Math.min(3, sus.length - 1);
  if (n.uses.deep > 0 && n.been[n.at] && n.know[0][n.at] !== 0 && gap(n.at) >= many) { R.deep(c, n); return true; }
  if (n.uses.slow > 0 && n.know[0][n.at] > 0 && gap(n.at) >= many) { R.slow(c, n); return true; }
  const track = n.know[0].map((v) => v > 0); if (n.uses.wait > 0 && track.filter(Boolean).length >= 3 && sus.length > 1) { const holes = (q) => n.know[q].filter((v, p) => v === R.NONE && track[p]).length; R.wait(c, n, sus.sort((a, b) => holes(b) - holes(a))[0]); return true; }
  if (n.uses.both > 0 && n.know[0][n.at] >= 4 && n.know[0][n.at] < 8) { const q = sus.find((v) => !R.closed(n.know[v][n.at])); if (q) { R.both(c, n, q); return true; } }
  return false;
}
export function solve(c, r, slip = 0, knacks = []) { const n = R.begin(c, knacks); for (let i = 0; i < 300; i++) { if (R.left(c, n).length === 1 && R.found(c, n) >= 0) break; if (help(c, n)) continue; const q = ask(c, n, r, slip); if (!q) break; R.arrive(c, n, q[1]); if (!R.closed(n.know[q[0]][q[1]])) R.sniff(c, n, q[0]); } return n; }
if (process.argv[1].endsWith('check.mjs')) {
  const N = +(process.argv[2] ?? 100), mean = (l) => l.reduce((a, b) => a + b, 0) / l.length, runs = (c, slip, k = []) => Array.from({ length: N }, (_, i) => solve(c, dice(i + 1), slip, k)), awake = (c, slip, k) => Math.round(100 * mean(runs(c, slip, k).map((n) => +(n.naps <= c.rest))));
  R.CASES.forEach((c, i) => { if (!R.sound(c)) console.log('NOT ONE ANSWER', i + 1); for (const f of [...c.folk, c]) f.path.forEach((p, h) => { if (h && p !== f.path[h - 1] && !R.near(c, p).includes(f.path[h - 1])) console.log('no road', i + 1, f.who ?? 'thing', h); }); });
  for (const [name, slip] of [['good', 0], ['usual', 0.25], ['new', 1]]) console.log(name.padEnd(6), R.CASES.map((c) => { const a = runs(c, slip); return mean(a.map((n) => n.sniffs)).toFixed(0) + '/' + mean(a.map((n) => n.naps)).toFixed(1); }).join('  '));
  const K = R.KNACKS, pairs = K.flatMap((a, i) => K.slice(i + 1).map((b) => [a, b])); console.log('awake %', R.CASES.map((c) => awake(c, 0)).join(' '));
  R.CASES.forEach((c, i) => { if (i < 3) return; const t = pairs.map((k) => [awake(c, 0, k), awake(c, 0.25, k), k.join('+')]).sort((a, b) => b[0] + b[1] / 100 - a[0] - a[1] / 100); console.log(String(i + 1).padEnd(3), t.slice(0, 3).map((x) => x.join(' ')).join(' | '), ' ... ', t[t.length - 1].join(' ')); });
  const made = Array.from({ length: 200 }, (_, i) => R.invent(dice(900 + i))), s = made.map((c) => mean([1, 2, 3].map((q) => solve(c, dice(q), 0.25).sniffs))).sort((a, b) => a - b); console.log('ordinary mornings: sniffs', s[0].toFixed(0), s[50].toFixed(0), s[100].toFixed(0), s[150].toFixed(0), s[199].toFixed(0), 'two hands', made.filter((c) => c.took.length > 1).length / 2, '%');
}
