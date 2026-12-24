// node --experimental-transform-types check-garden.mjs : every corner can be done, the wishes are those of the design, the days have wishes, the great sound comes.
import * as R from './rules.ts';
const want = ['4/4', '6/3 6/3', '2/1 2/1', '5/3 5/2', '4/2 16/8', '4/2 8/2 8/2', '9/9', '10/5 10/3 10/2', '5/3 20/8', '3/1 12/8', '6/3 18/9', '6/2 6/2 6/1 6/1', '10/10', '3/2 12/2 12/2', '8/4 24/12', '5/2 20/6 40/12', '2/1 8/2 16/4', '6/3 6/2 36/3 36/3', '3/1 3/1 9/3', '4/2 8/1 8/1 8/1 8/1', '10/5 10/3 20/2 20/2', '24/12 48/12 48/6 48/6', '6/3 12/3 12/1 96/8 96/8', '10/5 20/5 20/2 120/9 120/9'];
let bad = 0; const say = (ok, t) => { if (!ok) { bad++; console.log('BAD', t); } };
R.WISHES.forEach((w, i) => { const s = w.map((b) => `${b.every}/${b.m}`).join(' '); say(s === want[i], `corner ${i + 1}: ${s} instead of ${want[i]}`); say(R.parts(R.WAYS[i]) <= R.MOST, `corner ${i + 1} needs too many parts`); const m = R.matched(R.settled(R.WAYS[i]), w); say(Object.values(m).every((v) => v >= 0), `corner ${i + 1} does not match itself`); });
const all = R.together(R.WAYS); say(all?.t === 720 && all.n === 38, 'together ' + JSON.stringify(all));
for (let d = 20000; d < 20400; d++) { const q = R.daily(d); say(q.wish.length > 1 && q.wish.length < 6 && R.parts(q.tree) < 4, 'day ' + d); }
let done = R.WAYS.map(() => false); say(R.open(done).filter(Boolean).length === 3, 'open'); done[1] = true; say(R.open(done).filter(Boolean).length === 4, 'open 2');
console.log(bad ? bad + ' faults' : 'all well: 24 corners, 400 days, all together at 12 minutes with 38 bowls');
process.exit(bad ? 1 : 0);
