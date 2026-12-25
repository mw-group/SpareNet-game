// Cooks every table many times: node --experimental-strip-types check.mjs [pots] — how often a pot breaks, what the player gets, who passes.
import { Pot, TABLES, pay, PRICES, OPENS, NOGEAR } from './pot.ts';
const N = +(process.argv[2] ?? 1500), pct = (a) => String(Math.round(a * 100)).padStart(4);
const PLAYERS = [['new', 0.9, 0.9], ['usual', 0.35, 0.5], ['sharp', 0.05, 0.2]];
const gearAt = (k) => { const g = { ...NOGEAR }; let c = 0; for (let i = 0; i < k; i++) c += pay(i, true) * 0.9; for (;;) { const o = Object.keys(PRICES).filter((q) => OPENS[q] <= k && PRICES[q][g[q]] <= c).sort((a, b) => PRICES[a][g[a]] - PRICES[b][g[b]])[0]; if (!o) return g; c -= PRICES[o][g[o]++]; } };
export function cook(rules, seed, slip, blind, gear, who = null) {
  const p = new Pot(rules, seed, gear); let left = 3;
  while (!p.done) {
    const picks = p.people.map((q, i) => i ? p.think(i) : who === 'greedy' ? greedy(p) : who === 'timid' ? timid(p) : p.r() < slip * 0.4 ? { slot: Math.floor(p.r() * p.people[0].hand.length), side: 0 } : p.best(0, 1, slip)); p.play(picks);
    if (left && !(rules.dark ?? []).includes(p.round - 1)) { const g = p.guess(0, blind); if (g && (g.sure > 1.25 / (p.n - 1) || p.rounds - p.round < left)) { left--; p.accuse(0, g.drop, g.whom); } }
  }
  return p;
}
const greedy = (p) => { const q = p.people[0]; let at = 0; q.hand.forEach((_, s) => { if (v(q, s) > v(q, at)) at = s; }); return { slot: at, side: 0 }; }, v = (q, s) => q.wish.reduce((a, t) => a + (t < 4 ? FO(q.hand[s])[t] : 0), 0);
import { FOODS, weight } from './pot.ts';
const FO = (i) => FOODS[i].e, timid = (p) => { const q = p.people[0]; let at = 0; q.hand.forEach((_, s) => { if (weight(q.hand[s]) < weight(q.hand[at])) at = s; }); return { slot: at, side: 0 }; };
if (process.argv[1]?.endsWith('check.mjs')) {
  console.log('table need | broken new usual sharp | pass new usual sharp greedy(broken) timid(broken) | points usual (food, guesses) guests');
  TABLES.forEach((t, k) => {
    const gear = gearAt(k), out = PLAYERS.map(([, slip, blind]) => { let br = 0, ok = 0, pts = 0, gs = 0, oth = 0; for (let i = 0; i < N; i++) { const p = cook(t, i * 77 + k, slip, blind, gear), s = p.score(0); if (p.lost) br++; if (s >= t.need) ok++; pts += s; gs += p.people[0].points; oth += p.people.slice(1).reduce((a, _, j) => a + p.score(j + 1), 0) / (p.n - 1); } return [br / N, ok / N, pts / N, gs / N, oth / N]; });
    const alt = ['greedy', 'timid'].flatMap((w) => { let ok = 0, br = 0; for (let i = 0; i < N; i++) { const p = cook(t, i * 77 + k, 0.3, 0.5, gear, w); if (p.lost) br++; if (p.score(0) >= t.need) ok++; } return [ok / N, br / N]; });
    console.log(String(k + 1).padStart(3), String(t.need).padStart(4), '|', out.map((o) => pct(o[0])).join(''), '|', out.map((o) => pct(o[1])).join(''), alt.map(pct).join(''), '|', out[1].slice(2).map((q) => q.toFixed(0)).join(' '), JSON.stringify(gear).replace(/"/g, ''));
  });
}
