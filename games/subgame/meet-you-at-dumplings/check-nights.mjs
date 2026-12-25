// node check-nights.mjs [people]: simulated players go through all eleven nights and some nights after the end.
import { FOLK, FROM, HABITS, Market, NIGHTS, need, pay, PRICE, rng, STALLS, strange, TOOLS } from './rules.ts';
const N = +(process.argv[2] ?? 30);
const KINDS = { good: { know: 0.8, grow: 0.015, words: 5, noise: 0.4 }, usual: { know: 0.4, grow: 0.03, words: 2, noise: 1.2 }, fresh: { know: 0.05, grow: 0.025, words: 1, noise: 2 } };

/** One round of a player who knows some of the habits and trusts the others as far as they kept their word. */
function choose(m, kind, known, r) {
  const T = m.T, trust = m.habits.map((_h, i) => (T.kept[i] + 1.5) / (T.t + 2)), K = 14;
  const guessSay = (i) => (known[i] ? HABITS[m.habits[i]].say(T, i, r) : T.t ? T.said[Math.floor(r() * T.t)][i] : STALLS[Math.floor(r() * 5)]);
  const guessGo = (i, says) => (known[i] ? HABITS[m.habits[i]].go(T, i, says, r) : r() < trust[i] ? says[i] : STALLS[Math.floor(r() * 5)]);
  const worth = (says, s, fixed) => { let v = 0; for (let k = 0; k < K; k++) { const q = fixed ? says : says.map((w, i) => (i ? guessSay(i) : w)), go = m.habits.map((_h, i) => (i ? guessGo(i, q) : s)), n = go.filter((g) => g === s).length; v += m.value(s, n, go) + (s === q[0] ? 2 : 0); } return v / K; };
  const best = (says, fixed) => { let b = 0, top = -1; for (const s of STALLS) { const v = worth(says, s, fixed) + (r() - 0.5) * 2 * kind.noise; if (v > top) { top = v; b = s; } } return [b, top]; };
  const words = STALLS.slice().sort(() => r() - 0.5).slice(0, kind.words); let say = words[0], top = -1; for (const w of words) { const [, v] = best([w, ...m.habits.slice(1).map(() => null)], false); if (v > top) { top = v; say = w; } }
  const says = m.speak({ 0: say }), [go] = best(says, true); return { says, go };
}
import { share } from './rules.ts';
Market.prototype.value = function (s, n) { const T = this.T; return share(s, T.food[s], n, T.t > 0 && T.went[T.t - 1][0] === s, this.kits[0]); };
function night(habits, kit, seed, kind, seen, r, stats) {
  const m = new Market([null, ...habits], seed, kit), known = m.habits.map((_h, i) => i > 0 && r() < Math.min(0.95, kind.know + kind.grow * (seen[habits[i - 1]] ?? 0)));
  while (!m.over) { const { says, go } = choose(m, kind, known, r), went = m.walk(says, { 0: go }); if (stats) { stats.pot += went.filter((s) => s === 3).length >= 3 ? 1 : 0; for (const i of m.moved(says, went)) stats.moved[habits[i - 1]] = (stats.moved[habits[i - 1]] ?? 0) + 1; went.forEach((s, i) => { if (i) { const h = habits[i - 1]; (stats.lie[h] ??= [0, 0])[s === says[i] ? 0 : 1]++; } }); stats.rounds++; } m.eat(says, went); }
  for (const h of habits) seen[h] = (seen[h] ?? 0) + 1; return m;
}
const MIN = 4.0;
for (const [name, kind] of Object.entries(KINDS)) {
  const tries = NIGHTS.map(() => 0), power = NIGHTS.map(() => []), worst = [], all = []; const stats = { pot: 0, rounds: 0, moved: {}, lie: {} }; let earned = 0, left = 0;
  for (let p = 0; p < N; p++) {
    const r = rng(p + 1), kit = { book: 0, bowl: 0, stool: 0 }, seen = {}; let money = 0, goes = 0, bad = 0;
    NIGHTS.forEach((q, n) => { for (let f = 0; f < 60; f++) {
      goes++; tries[n]++; const k2 = { ...kind, know: kind.know + kit.book * 0.08 }, m = night(q.folk.map((w) => FOLK.indexOf(w)), kit, p * 1000 + n * 50 + f, k2, seen, r, stats), sum = m.T.sum[0], ok = sum >= need(n, f); power[n].push(sum); const got = pay(sum, n, ok); money += got; earned += got;
      for (const t of TOOLS) while (kit[t] < 2 && n + 1 >= FROM[t] && money >= PRICE[t][kit[t]]) money -= PRICE[t][kit[t]++]; bad = Math.max(bad, f + 1); if (ok) break; } });
    worst.push(bad); all.push(goes); left += money;
  }
  console.log(name, 'goes', (all.reduce((a, b) => a + b) / N).toFixed(1), 'minutes', ((all.reduce((a, b) => a + b) / N) * MIN).toFixed(0), 'worst', Math.max(...worst), 'earned', (earned / N) | 0, 'left', (left / N) | 0);
  console.log('  tries', tries.map((t) => (t / N).toFixed(1)).join(' ')); console.log('  eaten', power.map((a) => (a.reduce((x, y) => x + y) / a.length).toFixed(0)).join(' '), ' pass', NIGHTS.map((q) => q.pass).join(' '));
  console.log('  pot open', ((stats.pot / stats.rounds) * 8).toFixed(1), 'a night; moved by my words', FOLK.map((w, i) => w + ' ' + ((stats.moved[i] ?? 0) / N).toFixed(1)).join(', '));
  if (name === 'usual') console.log('  words not kept in 8 rounds', FOLK.map((w, i) => w + ' ' + ((8 * stats.lie[i][1]) / (stats.lie[i][0] + stats.lie[i][1])).toFixed(1)).join(', '));
}
// Lazy ways: a fixed round of one to three stalls, always the truth.
const lazy = []; for (const a of STALLS) for (const b of [null, ...STALLS]) for (const c of b === null ? [null] : [null, ...STALLS]) { const w = [a, b, c].filter((x) => x !== null); let sum = 0; const ok = NIGHTS.map((q, n) => { let good = 0; for (let k = 0; k < 20; k++) { const m = new Market([null, ...q.folk.map((x) => FOLK.indexOf(x))], n * 77 + k); while (!m.over) { const s = w[m.T.t % w.length], says = m.speak({ 0: s }); m.eat(says, m.walk(says, { 0: s })); } sum += m.T.sum[0]; good += m.T.sum[0] >= q.pass ? 1 : 0; } return good / 20; }); lazy.push([sum / 220, w.join(''), ok]); }
lazy.sort((x, y) => y[0] - x[0]); for (const [v, w, ok] of lazy.slice(0, 3)) console.log('lazy', w, v.toFixed(0), ok.map((o) => Math.round(o * 100)).join(' '));
// Nights after the end.
for (const [name, kind] of Object.entries(KINDS)) { let ok = [0, 0, 0, 0]; for (let k = 0; k < 80; k++) for (const [j, nr] of [0, 4, 8, 12].entries()) { const q = strange(nr, k * 31 + nr + 5), r = rng(k + 9), m = night(q.habits, { book: 2, bowl: 2, stool: 2 }, k, { ...kind, know: kind.know * 0.55 }, {}, r); ok[j] += m.T.sum[0] >= q.pass ? 1 : 0; } console.log('after the end', name, 'full in % at night 1 5 9 13:', ok.map((o) => Math.round(o / 0.8)).join(' ')); }
