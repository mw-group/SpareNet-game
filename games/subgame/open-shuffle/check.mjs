// `node check.mjs riddles` proves the twelve riddles. `node check.mjs streets [nights] [from-to]` walks the streets (NEED=9,10,… tries other stars) with four kinds of
// players and with dead strategies. good: every shuffle, and what the next turn can still give; now: every shuffle, only this turn;
// usual: 14 at random, the best of them; new: 5 at random.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts'); const [what = 'streets', N = '60', span = '1-10'] = process.argv.slice(2);
const rng = (s) => () => { s = s + 0x6d2b79f5 >>> 0; let t = s; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
if (what === 'riddles') { R.RIDDLES.forEach((q, i) => { const all = R.solve(q); console.log(i + 1, 'ways', all.length, all[0]?.map((m) => m.k + (m.first ? 'b' : 'a')).join(' ')); }); process.exit(); }
const NAMES = ['cut', 'pair', 'tuck'], known = (street) => NAMES.filter((w) => R.TEACH[w].after < street);
const best = (row, ask, ways) => { let b = 0; for (const m of R.moves(12, ways)) b = Math.max(b, R.score(ask, R.shuffled(row, m).slice(0, 3)).sum); return b; };
/** One evening in a street; gives the lamps that are left. */
function night(i, who, r, losses, marks = ['glow', 'any', 'end']) {
  let row = R.helped(losses), lamps = R.LAMPS, turns = 0; const S = R.STREETS[i], add = +(process.env.ADD ?? 0);
  for (let g = 0; g < S.guests.length; g++) {
    let have = 0, left = known(i), ask = R.asks(S.guests[g], r), next = R.asks(S.guests[g], r, ask);
    for (let t = 0; t < R.TURNS; t++) {
      const ways = ['riffle', ...left]; let all = R.moves(12, ways), top = null, val = -1; if (who === 'usual') all = Array.from({ length: losses > 1 ? 40 : 14 }, () => all[Math.floor(r() * all.length)]); if (who === 'new') all = Array.from({ length: losses > 1 ? 14 : 5 }, () => all[Math.floor(r() * all.length)]); if (who === 'same') all = [{ way: 'riffle', k: 6, first: t % 2 }];
      const cand = []; for (const m of all) { const s = R.shuffled(row, m), v = R.score(ask, s.slice(0, 3)).sum; cand.push({ m, s, v: v - (m.way === 'riffle' ? 0 : who === 'new' ? 0 : 0.35 * (R.TURNS - 1 - t) / 3) }); }
      if (who === 'good' && t < R.TURNS - 1) { cand.sort((a, b) => b.v - a.v); const cap = cand[0].v - 1.6; for (const c of cand) { if (c.v < cap) break; const rest = c.m.way === 'riffle' ? left : left.filter((w) => w !== c.m.way), v = c.v + 0.8 * best(R.after(c.s), next, ['riffle', ...rest]); if (v > val) { val = v; top = c; } } } else for (const c of cand) if (c.v + r() * 0.01 > val) { val = c.v; top = c; }
      have += R.score(ask, top.s.slice(0, 3)).sum; row = R.after(top.s); if (top.m.way !== 'riffle') left = left.filter((w) => w !== top.m.way); ask = next; next = R.asks(S.guests[g], r, ask); turns++;
    }
    if (have < S.need[g] + add && --lamps === 0) return { lamps, turns, g };
    if (g < S.guests.length - 1) { const free = row.filter((c) => !c.mark), c = free[Math.floor(r() * free.length)]; c.mark = marks[Math.floor(r() * marks.length)]; }
  }
  return { lamps, turns, g: S.guests.length };
}
const [a, b] = span.split('-').map(Number); if (process.env.NEED) R.STREETS[a - 1].need = process.env.NEED.split(',').map(Number); // to try other numbers
for (let i = a - 1; i < (b || a); i++) {
  const line = [String(i + 1).padStart(2)]; for (const who of (process.env.WHO ?? 'good,now,usual,new,same').split(',')) { const n = who === 'good' ? Math.min(+N, 160) : +N; let won = 0, gold = 0; for (let k = 0; k < n; k++) { const q = night(i, who, rng(k * 7717 + i * 101 + 5), 0); if (q.lamps) won++; if (q.lamps === 3) gold++; } line.push(who, Math.round(won / n * 100) + '/' + Math.round(gold / n * 100)); }
  let sum = 0, most = 0; for (let k = 0; k < +N; k++) { const r = rng(k * 31 + i + 77); let t = 0; while (t < 12) { if (night(i, 'new', r, Math.min(3, t)).lamps) break; t++; } sum += t + 1; most = Math.max(most, t + 1); } line.push('new tries', (sum / +N).toFixed(1) + '/' + most); console.log(line.join(' '));
}
