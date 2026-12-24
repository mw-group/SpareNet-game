// node games/subgame/thin-walls/check.mjs: every month can be lived within its limit without buying anything, every
// puzzle can be made silent, and somebody who tries only a few plans gets through too.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => next(/^\.\/[a-z]+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts');
let bad = 0;
const best = (h, people, who, feast = 'none', goal = 0) => { let b = 99; for (let i = 1; i <= 30 && b > goal; i++) b = Math.min(b, R.solve(h, people, who, 40000, R.dice(i * 31), R.NOFIT, feast, goal).grudge); return b; };
const line = (name, months, folk) => months.forEach((m, i) => {
  const people = folk(i + 1).map((p) => R.feasted(p, m.feast)), b = best(m.house, people, m.people, m.feast, m.limit), rnd = R.dice(i + 5);
  // Somebody who tries 70 or 300 plans, and somebody who puts them anywhere.
  const few = (n) => { let s = 0; for (let k = 0; k < 20; k++) s += R.solve(m.house, people, m.people, n, rnd, R.NOFIT, m.feast).grudge; return s / 20; };
  if (b > m.limit) bad++;
  console.log(`${name} ${i + 1}: ${m.people.length} in ${R.rooms(m.house).length}, limit ${m.limit}, found ${b}${b > m.limit ? '  NOT POSSIBLE' : ''}; anywhere ${few(0).toFixed(1)}, 70 swaps ${few(70).toFixed(1)}, 300 swaps ${few(300).toFixed(1)} ${m.feast}`);
});
line('month', R.MONTHS, R.peopleIn);
line('court', R.MONTHS2, () => R.peopleIn(13));
for (const p of R.PUZZLES) { const b = best(p.house, R.TENANTS, p.who); if (b) bad++; console.log('puzzle', p.id, b); }
// Three people from the first month to the last: how many plans they try, and then the porter's advice.
const S = await import('./state.ts');
for (const [who, tries] of [['patient', 900], ['ordinary', 300], ['hasty', 70]]) for (const kind of ['a', 'b']) {
  const rnd = R.dice(tries + 3); let s = S.load({ save: { get: (_, d) => d } }), lived = 0, most = 0, bought = 0, moons = 0; const log = [];
  for (;;) {
    const c = S.open(s, { kind }), h = c.home; let n = 0;
    const p = R.solve(c.month.house, c.people, c.month.people, tries, rnd, c.fit, c.month.feast).plan; if (S.waiting(c).length || S.books(c, p).grudge < S.books(c).grudge) c.plan = h.plan = p;
    for (let k = 0; k < 30; k++) { const t = S.tip(c); if (h.tries === 0 && k > 3) break; if (t.kind === 'to') c.plan = S.putIn(c.plan, t.a, t.room); else if (t.kind === 'swap') c.plan = S.putIn(c.plan, t.a, +Object.keys(c.plan).find((r) => c.plan[r] === t.b)); else if (t.kind !== 'none' && S.books(c).grudge > c.month.limit) { (t.kind === 'rug' ? c.fit.rugs : c.fit.shelves).push(t.room); h.coins -= R.PRICE; bought++; } else break; h.plan = c.plan; }
    const o = S.month(c); lived++; n = h.tries; most = Math.max(most, n); if (o.moon) moons++; if (n > 25) { console.log('STUCK', who, kind, h.month); bad++; break; }
    if (h.passed && h.month >= c.last) { log.push(n); break; } if (h.passed && h.coins >= c.month.build) { log.push(n); S.nextMonth(c); }
  }
  console.log(`${who} ${kind}: lived ${lived} months for ${log.length} (${log.join(' ')}), bought ${bought}, moons ${moons}, coins ${kind === 'a' ? s.a.coins : s.b.coins}`);
}
let t = Date.now(), worst = 0; for (let n = 1; n <= 60; n++) { const s = Date.now(), p = R.numbered(n); worst = Math.max(worst, Date.now() - s); if (R.solve(p.house, R.TENANTS, p.who, 60000, R.dice(3)).grudge) console.log('number', n, 'hard'); }
console.log('numbered 1 to 60 made in', Date.now() - t, 'ms, worst', worst);
console.log(bad ? `${bad} FAULTS` : 'everybody can sleep'); process.exit(bad ? 1 : 0);
