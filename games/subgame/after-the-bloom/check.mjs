// Computer travellers through the six years: node check.mjs [runs]
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), N = Number(process.argv[2] ?? 10);
const MINDS = { good: { ahead: 36, blur: 0.4, keep: 11.3, grow: 6, full: 0.6 }, usual: { ahead: 5, blur: 1.2, keep: 12.5, grow: 3, full: 0.75 }, weak: { ahead: 2, blur: 2, keep: 14, grow: 0, full: 0.95 } };
const avg = (l) => l.reduce((a, b) => a + b, 0) / l.length, line = (n, l) => console.log(n.padEnd(16), l.map((v) => String(v).padStart(7)).join(''));
const SEASON = (y, act) => { while (y.t <= R.TURNS) { act(y); R.pass(y); } return R.winter(y); };
function life(m, first) {
  let year = first, boxes = 10, money = 60; const gears = [], out = { earned: [], boxes: [], tries: [], jars: [], orders: [], spare: [] };
  for (let stage = 1; stage <= 6; stage++) { for (let tries = 1; ; tries++) {
    const y = R.newYear({ year, stage }, boxes, money, gears), w = SEASON(y, (q) => R.act(q, m)); year++; boxes = w.after; money = y.money; const paid = money >= R.LOANS[stage - 1]; if (paid) money -= R.LOANS[stage - 1]; out.last = y;
    for (const g of R.GEARS) if (!gears.includes(g.id) && money - g.price > 100) { money -= g.price; gears.push(g.id); }
    if (paid || tries > 5) { out.earned.push(y.earned); out.boxes.push(w.before); out.tries.push(tries); out.orders.push(y.orders.filter((o) => o.done).length); out.spare.push(money); break; } } }
  out.gears = gears.length; return out;
}
// Year one by dull rules, then by thinking.
const one = (act) => avg(Array.from({ length: 6 }, (_, i) => { const y = R.newYear({ year: i ? i * 7 + 1 : 1, stage: 1 }, 10, 60, []); const w = SEASON(y, act); return y.earned - y.fuel; })).toFixed(0);
const reap = (y) => { if (R.held(y.vans[0]) > 12 || y.t === 36) R.take(y, 0, R.held(y.vans[0]) - (y.t > 26 ? 12 : 3)); };
console.log('stay on the meadow', one((y) => { if (y.t === 9) R.go(y, 0, 'meadow'); if (y.vans[0].left) return; reap(y); }), '| nearest open', one((y) => { const v = y.vans[0]; if (v.left) return; reap(y); const l = R.placesOf(y.w), h = l.find((q) => q.id === v.at); if (R.bloom(h, y.t, y.w) <= 0) { const o = l.filter((q) => R.bloom(q, y.t, y.w) > 0).sort((a, b) => Math.abs(a.km - h.km) - Math.abs(b.km - h.km))[0]; if (o) R.go(y, 0, o.id); } }), '| dearest open', one((y) => { const v = y.vans[0]; if (v.left) return; reap(y); const l = R.placesOf(y.w), o = l.filter((q) => R.bloom(q, y.t, y.w) > 0).sort((a, b) => b.price * b.yield - a.price * a.yield)[0]; if (o && o.id !== v.at) R.go(y, 0, o.id); }));
for (const n of ['good', 'usual', 'weak']) { const l = Array.from({ length: N }, (_, i) => life(MINDS[n], i ? i * 13 + 1 : 1)), f = (k, d = 0) => l[0][k].map((_, i) => avg(l.map((q) => q[k][i])).toFixed(d)); line(n + ' earned', f('earned')); line('  boxes', f('boxes')); line('  tries', f('tries', 1)); line('  spare', f('spare')); line('  orders', f('orders', 1)); console.log('  gears', avg(l.map((q) => q.gears)).toFixed(1)); }
line('loans', R.LOANS);
