/** Plays every field by program, with the rules the game uses: node --experimental-strip-types check.mjs [from] [to] [times] [g|gw] */
import { CELLS, CODE, costOf, FIELDS, forceWith, free, H, KINDS, landOf, LIVES, MENDS, play, purse, SINCE, trace, W } from './rules.ts';
const [from, to, runs, only] = [+(process.argv[2] ?? 1), +(process.argv[3] ?? 20), +(process.argv[4] ?? 20), process.argv[5]];
let seed = 7; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }, int = (n) => Math.floor(rnd() * n), pick = (a) => a[int(a.length)];
const on = (l, p) => trace(l, p, 10).legs.map((g) => g.to).filter(([x, y]) => x >= 0 && y >= 0 && x < W && y < H).map(([x, y]) => y * W + x).filter((c) => free(l, c));
/** One change to a layout: mostly on or beside the way the shot already goes. */
function change(l, p, money, kinds) {
  const q = p.slice(), way = on(l, q), have = []; for (let c = 0; c < CELLS; c++) if (q[c]) have.push(c);
  for (let i = 0, n = 1 + int(3); i < n; i++) {
    const r = rnd(); if (have.length && r < 0.25) q[pick(have)] = 0; else if (have.length && r < 0.35) { const c = pick(have); if (q[c] === 1 || q[c] === 2) q[c] = 3 - q[c]; }
    else { const c = way.length && rnd() < 0.85 ? pick(way) : int(CELLS); if (!free(l, c)) continue; const k = rnd() < 0.4 ? 'bend' : pick(kinds); q[c] = k === 'bend' ? 1 + int(2) : CODE[k]; }
  }
  while (costOf(q) > money) { const all = []; for (let c = 0; c < CELLS; c++) if (q[c]) all.push(c); q[pick(all)] = 0; } return q;
}
/** Tries so many layouts and keeps the one that lets the fewest through. */
function think(l, f, n, p, money, kinds, tries, force) { let best = p.slice(), r = play(l, best, f, n, force); for (let i = 0; i < tries; i++) { if (r.lost === 0 && r.reach < 0.7) break; const q = change(l, rnd() < 0.85 ? best : p, money, kinds), s = play(l, q, f, n, force); if (s.lost < r.lost || s.lost === r.lost && s.reach <= r.reach) { best = q; r = s; } } return [best, r]; }
export function go(m, tries, { goes = 1, kinds, have, start } = {}) {
  const f = FIELDS[m], l = landOf(f); kinds ??= KINDS.filter((k) => SINCE[k] <= m); have ??= MENDS.filter((d) => d.after <= m).map((d) => d.id); let p = new Uint8Array(CELLS), left = LIVES, bugs = 0; const force = forceWith(have), plans = start ?? [];
  for (let n = 0; n < f.waves.length; n++) { const [b, r] = think(l, f, n, plans[n] ?? p, purse(n, have, goes), kinds, tries, force); p = b; plans[n] = b; left -= r.lost; bugs += r.through; if (left <= 0) return { won: false, wave: n, plans }; } return { won: true, left, bugs, plans };
}
const rate = (m, tries, opt) => { let w = 0; for (let i = 0; i < runs; i++) if (go(m, tries, opt?.()).won) w++; return Math.round(100 * w / runs); };
/** The lazy way: no bend at all, a heavy tower on every square the shot crosses. */
function straight(m) { const f = FIELDS[m], l = landOf(f), have = MENDS.filter((d) => d.after <= m).map((d) => d.id), way = on(l, new Uint8Array(CELLS)); let left = LIVES; for (let n = 0; n < f.waves.length; n++) { const p = new Uint8Array(CELLS); let money = purse(n, have, 1); for (const c of way) if (money >= 30) { p[c] = CODE.heavy; money -= 30; } left -= play(l, p, f, n, forceWith(have)).lost; } return left > 0; }
if (process.argv[1].endsWith('check.mjs')) for (let m = from - 1; m < to; m++) {
  const good = rate(m, 160), usual = rate(m, 45), fresh = rate(m, 14); let sum = 0, most = 0; for (let i = 0; i < runs; i++) { let g = 1, plans; while (g < 25) { const r = go(m, 14, { goes: g, start: plans }); if (r.won) break; plans = r.plans; g++; } sum += g; most = Math.max(most, g); }
  const two = m ? rate(m, 45, () => ({ kinds: ['bend', 'heavy'] })) : '-', bare = rate(m, 45, () => ({ have: [] })), less = []; if (only?.includes('w')) for (const k of KINDS.filter((k) => k !== 'bend' && SINCE[k] <= m)) less.push(k + ' ' + rate(m, 45, () => ({ kinds: KINDS.filter((x) => x !== k && SINCE[x] <= m) })));
  console.log(m + 1, FIELDS[m].name[2], '| first go %: good', good, 'usual', usual, 'new', fresh, '| new, goes', (sum / runs).toFixed(1), 'most', most, '| straight', m && straight(m) ? 'WINS' : 0, '| only bend+heavy', two, '| nothing mended', bare, less.length ? '| without: ' + less.join(', ') : '');
}
