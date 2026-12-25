// node check.mjs [runs] : made-up runners go through all ten races, train in between, and run again when they were not among the first three
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), runs = Number(process.argv[2] ?? 8), WHO = { good: 0.95, usual: 0.65, weak: 0.3 };
const med = (l) => l.sort((a, b) => a - b)[Math.floor(l.length / 2)] ?? 0, f2 = (n) => n.toFixed(2);
for (const [name, skill] of Object.entries(WHO)) {
  const tries = Array(10).fill(0), first = Array.from({ length: 10 }, () => []), pow = Array(10).fill(0); let real = 0, shade = 0, all = 0, used = 0, legs = 0, blown = 0, clean = 0;
  for (let g = 0; g < runs; g++) {
    const roll = R.dice(g * 7 + 1), team = R.START.slice(0, 5).map((w) => ({ ...w })); let sk = skill;
    for (let i = 0; i < 10; i++) {
      const mine = team.filter((w) => R.teamAt(i).includes(w.id)); let ok = false, n = 0; pow[i] += mine.reduce((a, w) => a + R.power(w), 0) / mine.length;
      while (!ok && n < 12) {
        n++; const order = i < 3 ? R.GIVEN[i] : R.bestOrder(mine, R.legsOf(i)), q = R.relay(i, mine, order, { skill: sk }, roll); sk += (1 - sk) / 20; if (n === 1) first[i].push(q.time); ok = q.place <= 3; real += q.time / 12 / 60 + 1.5; for (const x of q.runs) { shade += x.shadow; all += x.t; used += 1 - x.gas / x.full; legs++; blown += x.blown; clean += R.wasted(x) ? 1 : 0; }
        const next = R.teamAt(ok ? Math.min(9, i + 1) : i), t2 = team.filter((w) => next.includes(w.id)); for (const p of R.planOf(t2, R.slots(q.place, q.time, R.thirdOf(i)), R.legsOf(ok ? Math.min(9, i + 1) : i))) R.train(team.find((w) => w.id === p.id), p.work); R.week(team);
      }
      tries[i] += n;
    }
  }
  console.log(name, '\n  races needed', tries.map((t) => (t / runs).toFixed(1)).join(' '), '\n  first time / third', first.map((l, i) => f2(med(l) / R.thirdOf(i))).join(' '), '\n  ability', pow.map((p) => Math.round(p / runs)).join(' '), `\n  behind somebody ${Math.round((100 * shade) / all)}% breath used ${Math.round((100 * used) / legs)}% out of breath per leg ${f2(blown / legs)} nothing wasted ${Math.round((100 * clean) / legs)}% minutes ${Math.round(real / runs)}`);
}
