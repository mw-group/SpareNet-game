// node --experimental-transform-types check.mjs : walks the written way of every brood, and tries all orders to see that fewer days cannot do.
import { BROODS, walk, done, fewest, before, after, today, same, GATES } from './rules.ts';
let bad = 0; const no = (t) => { bad++; console.log('WRONG', t); };
for (const b of BROODS) { let d = b.ducks; b.way.forEach((o, i) => { d = walk(b.mom, d, b.kind, o); if (i < b.way.length - 1 && done(d, b.want)) no(b.id + ' too early'); }); if (!done(d, b.want)) no(b.id + ' way fails'); if (b.way.length !== b.days) no(b.id + ' length'); const f = fewest(b.mom, b.ducks, b.kind, b.want); if (f.days !== b.days) no(`${b.id} fewest ${f.days} not ${b.days}`); }
// The table of yesterday holds for every look and everybody ahead.
for (let h = 2; h < 5; h++) for (let w = 0; w < 1 << h; w++) { const T = [...Array(h)].map((_, i) => !!(w & (1 << i))); for (const r of before(T)) for (let q = 0; q < 1 << h; q++) { const F = r.ahead.map((v, i) => v ?? !!(q & (1 << i))); if (!same(after(r.me, F, ''), T)) no('before'); } }
let long = 0; const kinds = {}; for (let i = 0; i < 60; i++) { const t = performance.now(), q = today(20800 + i); long = Math.max(long, performance.now() - t); kinds[q.days] = (kinds[q.days] ?? 0) + 1; if (q.id === 0 && q.days !== fewest(q.mom, q.ducks, q.kind, q.want).days) no('day ' + i); }
if (GATES.some((g, i) => g > (i + 1) * 4)) no('gate'); console.log('days', JSON.stringify(kinds), 'slowest', long.toFixed(0) + ' ms', bad ? bad + ' wrong' : 'all well', 'to the pond', BROODS.reduce((a, b) => a + b.ducks.length - b.want.length, 0));
