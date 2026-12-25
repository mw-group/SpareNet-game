// node --experimental-transform-types check.mjs jobs|asked|career|stamps|rush|duo N : three kinds of people run the sixteen jobs.
import * as R from './street.ts';
const [what = 'jobs', N = '3000'] = process.argv.slice(2), n = +N;
let seed = 7; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; }, wob = () => (rnd() + rnd() + rnd() - 1.5) * 0.16;
/** When the two thumbs have to do different things, one of them starts later. From seeing to moving, how often a thumb goes the wrong way, whether they think of the next thing. */
export const WHO = { weak: [0.5, 0.05, 0], usual: [0.42, 0.035, 0.5], good: [0.34, 0.015, 1] };
/** Runs a street once and gives the number of bumps (it stops at the fourth). */
function run(j, who, off = [], slow = 0, duo = false) {
  const [re, wrong, wise] = WHO[who]; let at = R.first(j), hits = 0, room = R.LEAD;
  for (let i = 0; i < j.list.length; i++) {
    if (off.includes(i)) { room += j.gap + slow; continue; }
    const t = j.list[i], len = R.lenAt(j, i), to = R.near(t, len, at, rnd() < wise ? j.list[i + 1] : undefined, R.lenAt(j, i + 1));
    let need = 0; const both = to[0] !== at[0] && to[1] !== at[1], late = both && to[0] - at[0] !== to[1] - at[1] ? (rnd() < 0.5 ? 0 : 1) : -1; for (const e of [0, 1]) { const way = Math.abs(to[e] - at[e]); let s = way ? re * (1 + wob()) + way * R.STEP + (e === late ? re * 0.4 : 0) : 0; if (way && rnd() < wrong) s += re * 0.8 + R.STEP * 2; need = Math.max(need, s); }
    if (duo && t.k === 'l' && rnd() < 0.1) need += 0.5;
    if (need > room) { hits++; if (hits > R.SPARE) return hits; }
    at = to; room = j.gap + slow;
  }
  return hits;
}
const rate = (j, who, off, limit = R.SPARE, slow = 0, duo = false) => { let w = 0; for (let i = 0; i < n; i++) if (run(j, who, off, slow, duo) <= limit) w++; return Math.round((w / n) * 100); };
/** Whom they ask: the good one always picks the hardest thing, the usual one two times of three, the weak one one of three. */
function ask(i, who, k) { const j = R.JOBS[i], best = R.wise(j, i, k), left = {}; for (let q = 0; q < Math.min(i, 15); q++) left[R.HELPS[q]] = (left[R.HELPS[q]] ?? 0) + 1; const off = [], p = { weak: 1 / 3, usual: 2 / 3, good: 1, blind: 0 }[who]; for (let g = 0; off.length < k && g < 400; g++) { const c = rnd() < p ? best.find((x) => !off.includes(x)) ?? -1 : Math.floor(rnd() * j.list.length); if (c < 0 || off.includes(c)) continue; const s = R.sort(j.list[c].k); if (!(left[s] > 0)) continue; left[s]--; off.push(c); } return off; }
const asked = (i, who, k, as = who) => { let w = 0; for (let q = 0; q < n; q++) if (run(R.JOBS[i], as, ask(i, who, k)) <= R.SPARE) w++; return Math.round((w / n) * 100); };
const W = ['weak', 'usual', 'good'];
if (what === 'jobs') R.JOBS.forEach((j, i) => console.log(i + 1, 'alone', W.map((w) => rate(j, w, [])).join('/'), ' helped', R.seats(i), W.map((w) => asked(i, w, R.seats(i))).join('/')));
if (what === 'asked') for (const i of [12, 15]) { for (const k of [0, 2, 4, 6]) console.log(i + 1, k, W.map((w) => asked(i, w, k)).join('/')); console.log(i + 1, 'blind', W.map((w) => asked(i, 'blind', R.seats(i), w)).join('/')); }
if (what === 'stamps') R.JOBS.forEach((j, i) => console.log(i + 1, W.map((w) => { let c = 0; for (let q = 0; q < n; q++) if (run(j, w, ask(i, w, R.seats(i))) <= 1) c++; return Math.round((c / n) * 100); }).join('/')));
if (what === 'duo') for (const i of [6, 9, 12, 15]) console.log(i + 1, W.map((w) => rate(R.JOBS[i], w, [])).join('/'), W.map((w) => rate(R.JOBS[i], w, [], 3, 0, true)).join('/'), W.map((w) => rate(R.JOBS[i], w, [], 3, R.DUO, true)).join('/'));
if (what === 'rush') { const l = []; for (let k = 0; k < R.RUSHES; k++) l.push([rate(R.rush(k), 'usual', []), k]); l.sort((a, b) => a[0] - b[0]); console.log('usual, hardest first', l.map((x) => x.join(':')).join(' ')); }
if (what === 'career') for (const w of W) { let runs = 0, min = 0, last = 0; const K = Math.min(n, 1000); for (let k = 0; k < K; k++) for (let i = 0; i < 16; i++) for (let lost = 0; ; lost++) { const j = R.JOBS[i], ok = run(j, w, ask(i, w, R.seats(i, lost))) <= R.SPARE; runs++; if (i === 15) last++; min += ((R.LEAD + j.list.length * j.gap) * (ok ? 1 : 0.7) + 22 + i) / 60; if (ok) break; } console.log(w, 'runs', (runs / K).toFixed(1), 'minutes', (min / K).toFixed(0), 'clock tower', (last / K).toFixed(1)); }
if (what === 'gap') [91, 99, 97, 74, 89, 58, 56, 41, 38, 25].forEach((want, q) => { const i = q + 6, j = { ...R.JOBS[i] }; for (j.gap = 1.6; j.gap > 1.05; j.gap -= 0.02) if (rate(j, 'usual', []) <= want) break; console.log(i + 1, j.gap.toFixed(2), W.map((w) => rate(j, w, [])).join('/')); });
