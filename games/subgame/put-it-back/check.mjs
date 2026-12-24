// node --experimental-transform-types check.mjs : walks through every house and every row of five with the real rules.
import { HOUSES, NIGHTS, Visit, Guide, house, twoOf, nightLimit, starsOf } from './rules.ts';
export function run(h, bag, order, skills = [], limit = h.limit, take = false, careful = true) { const v = new Visit(h, [...bag], skills, limit, take), g = new Guide(order, careful); let n = 0; while (!v.end && n++ < 60 * 200) v.step(1 / 60, g.next(v)); return v; }
const keys = (h, o) => o.map((k) => h.items[k].key), only = process.argv.slice(2).map(Number); let bad = 0;
for (const h of HOUSES) {
  if (only.length && !only.includes(h.id)) continue;
  const all = [...h.items.keys()], heavy = [...all].sort((a, b) => h.items[b].kg - h.items[a].kg), near = [...all].sort((a, b) => h.items[a].f - h.items[b].f || h.items[a].x - h.items[b].x);
  const list = { best: run(h, h.items, keys(h, h.best)), heavy: run(h, h.items, keys(h, heavy)), near: run(h, h.items, keys(h, near)), take: run(h, [], keys(h, [...h.best].reverse()), [], h.limit * 1.4, true) };
  let ok = 0; for (let k = 0; k < 40; k++) { const o = [...all].sort(() => Math.random() - 0.5); ok += run(h, h.items, keys(h, o)).end === 'home'; }
  if (list.best.end !== 'home' || list.take.end !== 'home') bad++;
  console.log(String(h.id).padStart(2), String(h.limit).padStart(3), Object.entries(list).map(([k, v]) => `${k} ${v.end ?? 'STUCK'} ${v.t.toFixed(0)} t${v.turns}`.padEnd(20)).join(' '), 'any order', (ok / 40).toFixed(2), starsOf(list.best).map(Number).join(''));
}
if (!only.length) NIGHTS.forEach((n, i) => { let bag = n.flatMap(twoOf).reverse(), t = 0, end = 'home'; const kg = bag.reduce((a, b) => a + b.kg, 0); for (const id of n) { const h = house(id), v = run(h, bag, twoOf(id).map((x) => x.key), ['soles', 'rope', 'cotton', 'strap', 'knees', 'gloves', 'memory'], 999); if (v.end !== 'home') { end = `${v.end} in ${id}`; break; } t += v.t; bag = v.bag; } if (end !== 'home' || t > nightLimit(i)) bad++; console.log('night', i + 1, nightLimit(i), end, t.toFixed(0), kg.toFixed(1) + ' kg'); });
console.log(bad ? bad + ' things wrong' : 'all well');
