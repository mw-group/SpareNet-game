// Three kinds of players against everybody: `node check.mjs [sittings] [from-to] [dead]`, passers-by: from 101.
// A player "sees through" a turn with some chance; then he knows what the habit will do. Otherwise he takes one of the three best places
// as it comes; only the good one then plays the calm way, the usual one half of the time.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(/^\.\/(rules|people)$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts'), P = await import('./people.ts'), [G = '40', range = '1-15', dead = ''] = process.argv.slice(2);
const dice = (seed) => { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const KIND = { good: [0.85, 0, 1], usual: [0.45, 1 / 20, 0.5], new: [0.2, 1 / 7, 0] }, HINT = [0, 0.15, 0.35, 0.6];
const DEAD = { best: (b) => R.ranked(b, 1)[0], second: (b) => R.ranked(b, 1)[1] ?? R.ranked(b, 1)[0], third: (b) => R.ranked(b, 1)[2] ?? R.ranked(b, 1)[0], four: (b, r) => { const a = R.ranked(b, 1).slice(0, 4); return a[Math.floor(r() * a.length)]; }, turns: (b, r, m) => { const a = R.ranked(b, 1); return a[Math.min(a.length - 1, m.plays % 2)]; } };
function sitting(who, kind, tool, seed, hints) {
  const r = dice(seed), m = R.mind(), won = [0, 0, 0]; let first = 1, stones = 0, games = 0, hits = 0, chances = 0;
  while (won[1] < 2 && won[2] < 2 && games < 9) {
    let b = R.empty(who.table, first), pocket = tool; games++;
    while (!b.won && !R.full(b)) {
      stones++;
      if (b.turn === 1) {
        const slips = R.writes(b, who, m, r); let at; const two = hints > 2 ? R.pair(b, slips, r) : [];
        if (dead) at = DEAD[kind](b, r, m);
        else { const [see, slip, cool] = KIND[kind], all = R.ranked(b, 1), clear = r() < see + HINT[hints] * (1 - see); if (r() < slip) at = all[Math.floor(r() * all.length)]; else if (clear) { const g = who.guess === 'calm' ? [] : R.habitWrite(b, who, m); at = all.find((p) => !g.includes(p)) ?? all[0]; if (who.guess === 'calm') { const c = R.calm(b, 1), k = m.mine.length, no = k > 1 && m.mine[k - 1] === m.mine[k - 2] ? all[m.mine[k - 1] - 1] : -1; at = R.some(c.at, c.set.map((v, i) => c.at[i] === no ? 0 : v), 1, r)[0]; } } else if (r() < cool) { const c = R.calm(b, 1); at = R.some(c.at, c.set, 1, r)[0]; } else at = all[Math.floor(r() * Math.min(3, all.length))];
          if (two.includes(at) && r() > slip) at = all.find((p) => !two.includes(p) && !(m.mine.at(-1) === m.mine.at(-2) && all.indexOf(p) + 1 === m.mine.at(-1))) ?? at; if (pocket === 'ask' && R.values(b, 1)[at] > 15) { pocket = ''; if (slips.includes(at)) at = all.find((p) => p !== at) ?? at; } }
        let n = R.put(b, at, slips); if (n.log.at(-1).hit && pocket === 'rubber' && (n.won || R.values(b, 2)[at] > 12)) { pocket = ''; const c = [...b.c]; c[at] = 3; n = { ...n, c: c, won: 0, line: [] }; } R.learn(m, n.log.at(-1)); b = n;
      } else {
        const a = R.sets(b, who, m, r); let g; const all = R.ranked(b, 2), k = who.table.slips + (pocket === 'more' && R.values(b, 2)[all[0]] > 15 ? (pocket = '', 2) : 0);
        if (dead) g = all.slice(0, k); else { const [see, , cool] = KIND[kind], clear = r() < see + HINT[hints] * (1 - see); if (clear && who.play !== 'calm') { const p = R.dodge(b, who, m, R.habitSet(b, who, m)); g = [p, ...all.filter((q) => q !== p)].slice(0, k); } else if (r() < cool) { const c = R.calm(b, 2); g = R.some(c.at, c.write, k, r); } else g = R.some(all.slice(0, k + 2), [3, 2, 1, 1, 1, 1, 1].slice(0, Math.min(all.length, k + 2)), k, r); }
        chances++; b = R.put(b, a.at, g); if (b.log.at(-1).hit) hits++; R.learn(m, b.log.at(-1));
      }
    }
    if (b.won) won[b.won]++; first = 3 - first;
  }
  return { win: won[1] === 2, clean: won[1] === 2 && !won[2], stones: stones, hits: hits / Math.max(1, chances), games: games };
}
const [a, z] = range.split('-').map(Number), N = +G;
for (let i = a; i <= z; i++) {
  const who = i > 100 ? P.passer(i - 101) : P.PEOPLE[i - 1], rate = (kind, tool = '', g = N) => { let w = 0; for (let j = 0; j < g; j++) w += sitting(who, kind, tool, j * 977 + i * 31 + 7, 0).win; return Math.round(w / g * 100); };
  if (dead) { console.log(String(i).padStart(2), Object.keys(DEAD).map((k) => k + ' ' + rate(k)).join('  ')); continue; }
  if (i > 100) { console.log(i - 100, who.play, who.guess, 'good', rate('good', '', 10), 'usual', rate('usual')); continue; }
  let tries = 0, most = 0, stones = 0, clean = 0, hits = 0; for (let j = 0; j < N; j++) { let t = 0; while (t < 12 && !sitting(who, 'new', '', j * 131 + t * 7 + 3, Math.min(3, t)).win) t++; tries += (t + 1) / N; most = Math.max(most, t + 1); const v = sitting(who, 'usual', '', j * 17 + 1, 0); stones += v.stones / N; hits += v.hits / N; clean += sitting(who, 'good', '', j * 19 + 5, 0).clean ? 1 / N : 0; }
  console.log(String(i).padStart(2), 'good', rate('good'), 'clean', Math.round(clean * 100), 'usual', rate('usual'), ['more', 'rubber', 'ask'].map((t) => rate('usual', t)).join('/'), 'new', rate('new'), 'tries', tries.toFixed(1) + '/' + most, 'stones', stones.toFixed(0), 'guessed', Math.round(hits * 100) + '%');
}
