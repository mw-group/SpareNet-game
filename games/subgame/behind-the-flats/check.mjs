// node check.mjs [runs]    made-up stage hands play all sixteen plays, both nights, buying as they go; then the towns and the long show
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), runs = Number(process.argv[2] ?? 30), WHO = { good: { think: 1.1, head: 0.95 }, usual: { think: 1.7, head: 0.75 }, weak: { think: 2.4, head: 0.45 } };
const play = (set, hand, roll) => { const s = new R.Show(set), b = new R.Bot(hand, roll); for (let k = 0; k < 40000 && !s.over_; k++) { b.step(s, 0.05); s.step(0.05); } return s; };
for (const [name, h] of Object.entries(WHO)) {
  const shows = Array(16).fill(0), ratio = Array(16).fill(0), shut = Array(16).fill(0), full = Array(16).fill(0), ends = [], towns = []; let minutes = 0, stuck = 0, flats = 0, painted = 0;
  for (let g = 0; g < runs; g++) {
    const roll = R.dice(g * 7919 + 5), own = Object.fromEntries(R.BASIC.map((q) => [q, 2])), paint = {}, gears = []; let money = 0;
    const setup = (i, n) => { const t = R.tonight(i, n); return { ...t, sec: R.PLAYS[i].sec, deck: R.suggest(own, t, R.deckSize(i), paint, h.head > 0.6 ? 1 : 0.4), gears, paint }; };
    for (let i = 0; i < 16; i++) for (const n of [0, 1]) {
      let t = 0, won = false; while (!won && t < 25) {
        t++; const s = play(setup(i, n), { think: h.think * 0.93 ** (t - 1), head: h.head }, roll), goal = R.need(i, n === 1); won = s.won && s.claps >= goal; const f = won && s.claps >= goal * R.FULL; minutes += s.time / 60 + 0.6; shows[i]++; money += R.pay(s.claps, won, f); if (t === 1) { ratio[i] += s.claps / goal / 2; shut[i] += s.won ? 0 : 0.5; full[i] += f ? 0.5 : 0; }
        const want = R.GEARS.find((q) => !gears.includes(q.id) && i + 1 >= q.after); if (want) { if (money >= want.price) { money -= want.price; gears.push(want.id); } } else {
          const next = R.PLAYS[Math.min(15, i + (n ? 1 : 0))], c = R.FLATS.filter((q) => q.price && !own[q.id] && q.price <= money).sort((a, b) => { const v = (q) => q.against.reduce((x, k) => x + next.troubles.filter((y) => y === k).length, 0) * 2 + next.wants.filter((w) => w === q.scenery).length * 4 + q.claps; return v(b) - v(a); })[0]; if (c) { money -= c.price; own[c.id] = 1; } else if (i >= R.PAINTFROM && !R.FLATS.some((q) => q.price && !own[q.id])) { const k = R.FLATS.find((q) => (paint[q.id] ?? 0) < 2); if (k && money >= R.PAINT) { money -= R.PAINT; paint[k.id] = (paint[k.id] ?? 0) + 1; painted++; } }
        }
      } if (!won) stuck++;
    }
    flats += Object.values(own).reduce((a, b) => a + b, 0);
    for (let k = 2; k < 10; k += 3) { const s = play(setup(9, k), h, roll); towns.push(s.claps / R.need(9, true)); }
    const deck = R.suggest(own, { troubles: R.TROUBLES, wants: ['sky', 'town'] }, 12, paint), s = play({ troubles: [], wants: [], sec: 5.6, deck, gears, paint, endless: R.dice(g + 77) }, h, roll); ends.push(s.passed);
  }
  const avg = (l) => (l.reduce((a, b) => a + b, 0) / l.length).toFixed(1);
  console.log(name, '\n   shows per play', shows.map((t) => (t / runs).toFixed(1)).join(' '), '\n   claps/need first go', ratio.map((t) => (t / runs).toFixed(2)).join(' '), '\n   curtain down early %', shut.map((t) => Math.round((t / runs) * 100)).join(' '), '\n   full house %', full.map((t) => Math.round((t / runs) * 100)).join(' '), '\n   minutes', Math.round(minutes / runs), 'stuck', stuck, 'flats', (flats / runs).toFixed(0), 'painted', (painted / runs).toFixed(0), 'towns', avg(towns), 'long show', avg(ends), 'most', Math.max(...ends));
}
