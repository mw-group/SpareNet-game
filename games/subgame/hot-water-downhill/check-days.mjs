// Counts every way of serving everybody, for all thirty days: node games/subgame/hot-water-downhill/check-days.mjs
import * as R from './rules.ts';
const WAYS = [2, 1, 1, 1, 1, 4, 1, 1, 2, 3, 2, 25, 4, 28, 5, 2, 2, 3, 1, 4, 4, 5, 6, 5, 2, 7, 4, 4, 2, 1];
const key = (t, l) => t.slice().sort((a, b) => a - b).join() + '|' + l.slice().sort((a, b) => a - b).join('');
let all = 0, sum = 0, faults = 0; const share = [];
R.DAYS.forEach((d, n) => {
  const start = Array(d.buckets).fill(R.FRESH), known = new Map();
  const count = (t, l) => { if (!l.length) return 1; const k = key(t, l); if (known.has(k)) return known.get(k); let c = 0; for (const m of R.moves(t, l, d.loss)) c += count(R.pour(t, m, d.loss), R.without(l, m.slip)); known.set(k, c); return c; };
  // From hot to cool, always with the coolest buckets that will do.
  const plain = () => { let t = start, l = d.slips.slice().sort((a, b) => R.USES[b].lo - R.USES[a].lo), pay = 0; for (const s of l) { const ps = R.picks(t, R.USES[s].need).filter((p) => R.pour(t, { slip: s, pick: p }, d.loss)).sort((a, b) => a.reduce((q, i) => q + t[i], 0) - b.reduce((q, i) => q + t[i], 0)); if (!ps.length) continue; t = R.pour(t, { slip: s, pick: ps[0] }, d.loss); pay += R.USES[s].pay; } return pay; };
  const pay = d.slips.reduce((a, s) => a + R.USES[s].pay, 0), ways = count(start, d.slips), best = R.seer(d.loss)(start, d.slips), p = plain(); all += pay; sum += p; share.push(p / pay);
  const ok = ways === WAYS[n] && best.most === d.slips.length && d.slips.every((s) => R.USES[s].from <= n + 1); if (!ok) faults++;
  console.log(String(n + 1).padStart(2), d.slips.map((s) => R.USES[s].id).join(' ').padEnd(44), 'coins', pay, 'ways', ways, ways === WAYS[n] ? '' : `(table: ${WAYS[n]})`, 'from hot to cool', Math.round((100 * p) / pay) + '%');
});
console.log('coins of all days', all, 'from hot to cool', Math.round((100 * sum) / all) + '%', faults ? faults + ' faults' : 'all right');
