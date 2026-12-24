// `node check.mjs`: every isle has exactly one answer, every place can be reached in a day, and three kinds of people draw them:
// one who thinks it through, one who picks somebody to distrust and goes to see, one who lays patches anywhere they fit.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts'), { ISLES } = await import('./isles.ts'), { PAGES2 } = await import('./pages.ts');
let bad = 0; const fault = (t) => { bad++; console.log('FAULT ' + t); }, r = R.dice(5), pick = (a) => a[Math.floor(r() * a.length)];
/** Lays patches after a guess, walks to the nearest of them as long as the day lasts. */
export function draw(o, items, who) {
  const t = R.begin(o, items);
  while (!t.done && t.day < 40) {
    // What is known: marks found, places seen empty.
    const free = R.marks(o).filter((m) => !t.found.includes(m)), known = Object.fromEntries(t.found.map((m) => [m, o.spots[m]])), empty = (c) => t.seen[c] === 1 || t.seen[c] === 3; let at = null;
    if (who === 'common') for (let k = 0; k < 12 && !at; k++) { const { proven } = R.clash(o, t), off = [...proven]; while (off.length < R.wrong(o)) { const i = Math.floor(r() * o.folk.length); if (!off.includes(i)) off.push(i); } const some = { ...o, folk: o.folk.filter((_, i) => !off.includes(i) && r() < 0.7) }; const all = R.solve(some, 0, 40, known).filter((s) => free.every((m) => !empty(s[m]))); if (all.length) at = pick(all); }
    if (!at) { at = {}; const used = new Set(); for (const m of free) { const c = pick(Array.from({ length: R.size(o) }, (_, i) => i).filter((v) => R.fits(o, m, v) && !empty(v) && !used.has(v))); if (c !== undefined) { at[m] = c; used.add(c); } } }
    for (const m of R.marks(o)) if (!t.found.includes(m)) { delete t.laid[m]; if (at[m] !== undefined) t.laid[m] = at[m]; }
    let from = o.spots.pier; if (items.includes('boat')) { const water = Array.from({ length: R.size(o) }, (_, c) => c).filter((c) => 'rs'.includes(R.ground(o, c))), goal = Object.values(t.laid); from = water.map((c) => [c, Math.min(...goal.map((g) => R.ways(o, t, c).cost[g]))]).sort((a, b) => a[1] - b[1])[0][0]; }
    R.setOut(o, t, from);
    for (;;) { const { cost } = R.ways(o, t), goals = [...Object.entries(t.laid).filter(([m]) => !t.found.includes(m)).map(([, c]) => c)].filter((c) => c !== t.at && cost[c] <= t.steps).sort((a, b) => cost[a] - cost[b]); if (!goals.length || t.done) break; for (const c of R.path(o, t, goals[0])) { R.step(o, t, c); if (t.done) break; } }
    if (!t.done) R.home(o, t);
  }
  return t.day;
}
const all = [...ISLES.map((o, i) => ['isle ' + (i + 1), o]), ...PAGES2.map((o, i) => ['page ' + (i + 1), o])], N = 60;
for (const [name, o] of all) {
  const s = R.solve(o, R.wrong(o), 3); if (s.length !== 1 || !R.marks(o).every((m) => s[0][m] === o.spots[m])) fault(name + ' has ' + s.length + ' answers');
  const far = R.ways(o, R.begin(o, [])).cost; for (const m of R.marks(o)) { if (!R.fits(o, m, o.spots[m])) fault(name + ' ' + m + ' on wrong ground'); if (far[o.spots[m]] > R.DAY) fault(name + ' ' + m + ' too far'); }
  for (const [i, f] of o.folk.entries()) if (R.surest(o, i) < 0) fault(name + ' ' + f.who + ' is sure of nothing');
  const mean = (items, who) => { let n = 0; for (let i = 0; i < N; i++) n += draw(o, items, who); return (n / N).toFixed(1); };
  console.log(name.padEnd(8), 'thinks', R.tour(o, []), '| common', mean([], 'common'), 'shoes', mean(['shoes'], 'common'), 'boat', mean(['boat'], 'common'), 'glass', mean(['glass'], 'common'), '| anywhere', mean([], 'low'), '| stamp', o.days);
}
{ let t0 = Date.now(); for (let i = 0; i < 10; i++) { const o = await R.endless(i, async () => {}); if (R.solve(o, R.wrong(o), 2).length !== 1) fault('endless ' + i); } console.log('ten endless pages in', Date.now() - t0, 'ms'); }
const paid = 12 * (R.PAY + R.EXTRA), price = Object.values(R.THINGS).reduce((a, b) => a + b, 0); console.log('ink', paid, 'things', price); if (12 * R.PAY < price) fault('not everything can be bought');
console.log(bad + ' faults');
