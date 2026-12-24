// One Thing Apart: proves the 28 parades and the codes.  node --experimental-strip-types --no-warnings check.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), { PARADES, paradeOf, pay, TOLLS } = await import('./parades.ts');
let bad = 0; const no = (...x) => { bad++; console.log('WRONG', ...x); };
PARADES.forEach((r, i) => {
  const p = paradeOf(i), way = r.way.split(' ').map(Number), all = R.orders(p), n = p.men.length;
  if (new Set(r.men.split(' ').map((m) => m.slice(0, 4))).size !== n) no(i + 1, 'two look the same');
  if (!R.complete(p, way)) no(i + 1, 'its way does not march');
  if (new Set(all.map((c) => R.tuneOf(p, c))).size !== r.tunes) no(i + 1, 'tunes', all.length);
  for (const s of r.sure.split(' ')) { const [a, b] = s.split('-').map(Number); for (const c of all) { const d = Math.abs(c.indexOf(a) - c.indexOf(b)); if (d !== 1 && !(p.ring && d === n - 1)) no(i + 1, 'not sure', s); } }
  // Whoever changes the hat is really needed.
  if (p.men.some((m) => m.then !== undefined) && R.orders({ ...p, men: p.men.map((m) => ({ look: m.look })) }).length) no(i + 1, 'marches without the second hat');
  if (p.men.every((m) => m.then === undefined)) { const q = R.fromCode(R.toCode(p)); if (!q || q.men.length !== n || q.ring !== p.ring) no(i + 1, 'code'); }
});
const full = PARADES.reduce((s, _r, i) => s + pay(i, 0), 0), half = PARADES.reduce((s, _r, i) => s + pay(i, 9), 0), toll = TOLLS.reduce((a, b) => a + b, 0);
if (full < toll) no('not enough coins');
console.log(PARADES.length, 'parades, coins', full, 'at least', half, 'tolls', toll, bad ? bad + ' wrong' : 'all right');
