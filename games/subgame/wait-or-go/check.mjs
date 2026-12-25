// Made-up drivers through the eight weeks and the next year: node check.mjs [runs]
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), N = Number(process.argv[2] ?? 30);
const MINDS = { none: { rule: 'none', limit: 0, memory: 0, slip: 0, hurry: 0 }, all: { rule: 'all', limit: 99, memory: 1, slip: 0, hurry: 0 }, good: { rule: 'count', limit: 3, memory: 1, slip: 0.02, hurry: 1, react: 0.15 }, usual: { rule: 'count', limit: 3.5, memory: 0.6, slip: 0.12, hurry: 0.5, react: 0.25 }, weak: { rule: 'count', limit: 5, memory: 0.2, slip: 0.25, hurry: 1, react: 0.35 } };
const avg = (l) => l.reduce((a, b) => a + b, 0) / l.length, line = (n, l) => console.log(n.padEnd(16), l.map((v) => String(v).padStart(6)).join(''));
function season(m, roll, forced, year = false) {
  const st = { gears: [], know: {}, money: 0, shift: [], best: [], tries: [], money_: [], min: 0 };
  for (let w = 1; w <= (year ? 12 : 8); w++) {
    let tries = 0; for (;;) {
      tries++; let sum = 0, pay = 0; for (let day = 0; day < 5; day++) for (const eve of [false, true]) { const d = { week: w, day, eve, sky: R.skyOf(w, day), gears: forced ? [] : st.gears, shift: st.shift, know: st.know, seed: tries }; const t = R.drive(d, m, roll); sum += t.score; pay += t.money; st.min += t.t; R.learn(t, st.know); const c = R.chatter(t); if (c && roll() < m.memory) st.know[c].heard = true; st.last = t; }
      st.money += tries > 1 ? pay / 2 : pay; for (const g of R.GEARS) if (!st.gears.includes(g.id) && st.money >= g.price) { st.money -= g.price; st.gears.push(g.id); }
      if (forced || sum >= (w > 8 ? R.YEARNEED[w - 9] : R.NEED[w - 1]) || tries > 8) { st.best.push(sum); st.money_.push(pay); st.tries.push(tries); break; } }
    if (w === 8) st.know = year ? {} : st.know; } return st;
}
const pick = (l, f) => l[0][f].map((_, k) => avg(l.map((s) => s[f][k])));
for (const n of ['none', 'all', 'good', 'usual']) { const l = Array.from({ length: Math.ceil(N / 3) }, (_, i) => season(MINDS[n], R.dice(i + 1), true)); line('no gear ' + n, pick(l, 'best').map((v) => v.toFixed(0))); }
line('needed', [...R.NEED, ...R.YEARNEED]);
for (const n of ['good', 'usual', 'weak']) { const l = Array.from({ length: N }, (_, i) => season(MINDS[n], R.dice(i * 7 + 1), false, true)); line(n + ' hearts', pick(l, 'best').map((v) => v.toFixed(0))); line(n + ' tries', pick(l, 'tries').map((v) => v.toFixed(1))); line(n + ' fares', pick(l, 'money_').map((v) => v.toFixed(0))); console.log('   line minutes', avg(l.map((s) => s.min)).toFixed(0), 'gears', avg(l.map((s) => s.gears.length)).toFixed(1)); }
if (R.PUZZLES) for (const [i, z] of R.PUZZLES.entries()) { let ok = 0; const best = { left: 99, late: 99, score: -99 }; for (let k = 0; k < 60; k++) { let left = 0, late = 0, score = 0; for (const eve of [false, true]) { const know = Object.fromEntries(z.who.map((q) => [q, { am: 9, pm: 9, odd: 9, heard: true }])); const t = R.drive({ week: 8, day: z.day, eve, sky: z.sky, gears: z.gears, shift: [], know, who: z.who, seed: 100 + i }, { ...MINDS.good, limit: 1 + (k % 20), hurry: 1, slip: 0.04 }, R.dice(k * 13 + i)); left += t.counts.left + t.counts.unseen; late += t.counts.late; score += t.score; } best.left = Math.min(best.left, left); best.late = Math.min(best.late, late); best.score = Math.max(best.score, score); if (left <= (z.left ?? 99) && late <= (z.late ?? 99) && score >= (z.score ?? -99)) ok++; } console.log('own day', i + 1, 'solved', ok, 'of 60', JSON.stringify(best), JSON.stringify({ left: z.left, late: z.late, score: z.score })); }
