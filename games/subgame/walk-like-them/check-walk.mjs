// Proof of the rules: node games/subgame/walk-like-them/check-walk.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'); let bad = 0; const no = (...a) => { bad++; console.log('BAD', ...a); };
const COUNT = [30, 18, 24, 25, 26, 26, 26, 27, 27, 26, 26, 28], WRONG = [0, 0, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3];
/** One player: miss = chance to forget, slow = spread of the hand in seconds. */
function play(plan, gear, miss, slow, d) {
  const w = new R.Walk(plan, gear), dt = 1 / 60, g = () => (d.next() + d.next() + d.next() - 1.5) / 1.5, how = plan.cues.map((c) => ({ off: g() * slow, end: g() * slow, skip: d.next() < miss }));
  while (!w.over && !w.done) { let walk = true, act = 'none'; plan.cues.forEach((c, i) => { const h = how[i]; if (h.skip || c.sign === 'ask' || c.sign === 'roll') return; if (w.t >= c.t0 + h.off && w.t < c.t1 + h.end) { act = c.act; walk = !c.stop; } }); w.step(dt, walk, act); }
  return w;
}
let full = 0;
R.STREETS.forEach((def, s) => {
  for (let seed = 1; seed < 60; seed++) {
    const p = R.makePlan(s, def, seed); if (p.cues.length !== COUNT[s]) { no('count', s + 1, p.cues.length, 'not', COUNT[s]); break; } if (def.wrong !== WRONG[s]) no('wrong-doers', s);
    p.cues.forEach((c, i) => { if (i && c.t0 < p.cues[i - 1].t1 + 0.7) no('too close', s + 1, i); if (c.fresh && c.wrong.some(Boolean)) no('new sign done wrong', s + 1, i); });
    const w = play(p, R.gearOf({ lamp: 0, clogs: 0, mask: 0, warm: 0 }), 0, 0, R.dice(seed)); if (w.wrong) no('perfect walk has errors', s + 1, seed, JSON.stringify(w.marks), w.wrong); else full++;
    const still = new R.Walk(p, R.gearOf({ lamp: 3, clogs: 2, mask: 2, warm: 2 })); while (!still.over && !still.done) still.step(1 / 60, true, 'none'); if (!still.over) no('doing nothing gets through', s + 1, seed);
  }
});
console.log('perfect walks', full, 'of', 12 * 59);
// Three people over the whole game. The better one knows the rules sooner; wares are bought as money comes.
for (const [name, miss, slow, place] of [['good', 0.035, 0.26, 4], ['usual', 0.07, 0.36, 6], ['new', 0.13, 0.46, 9]]) {
  const N = 60, tries = Array(12).fill(0), secs = []; let paid = 0;
  for (let k = 0; k < N; k++) { const d = R.dice(k * 77 + 5), own = { notes: 0, lamp: 0, clogs: 0, mask: 0, warm: 0 }; let money = 0, sec = 0; for (let s = 0; s < 12; s++) for (let n = 0; n < 60; n++) { tries[s]++; const p = R.makePlan(s, R.STREETS[s], k * 100 + s * 7 + n + 1), w = play(p, R.gearOf(own), miss * (1 + s * 0.06) * Math.max(0.4, 1 - n * 0.12) * (1 - own.notes * 0.12), slow, d); sec += w.t + 20; money += R.rice(s, place, w.done ? 1 : w.t / p.end, p.cues.length); for (;;) { const can = R.WARES.filter((q) => s >= q.from && own[q.id] < q.price.length && q.price[own[q.id]] <= money).sort((a, b) => a.price[own[a.id]] - b.price[own[b.id]])[0]; if (!can) break; money -= can.price[own[can.id]]; paid += can.price[own[can.id]]; own[can.id]++; } if (w.done) break; } secs.push(sec); }
  console.log(name.padEnd(6), 'tries per street', tries.map((v) => (v / N).toFixed(1)).join(' '), '| walks', (tries.reduce((a, b) => a + b) / N).toFixed(1), '| minutes', (secs.reduce((a, b) => a + b) / N / 60).toFixed(0), '| rice spent', Math.round(paid / N));
}
// Nights: every invitation, eight streets, can be walked without an error.
for (let id = 0; id < 30; id++) { const v = R.invitation(id); if (new Set(v.rules).size !== 6) no('rules', id); for (let n = 0; n < 8; n++) { const p = R.makePlan(20 + n, R.nightStreet(v, n), v.seed + n, R.nightQuick(v, n)), w = play(p, R.gearOf({ lamp: 0, clogs: 0, mask: 0, warm: 0 }), 0, 0, R.dice(1)); if (w.wrong) no('night', id, n, w.wrong); } }
console.log(bad ? bad + ' faults' : 'all good');
