// Plays whole families. `node --experimental-strip-types check.mjs [families] [who] [no] [temper]`; who: good usual new none never; no: 0 the first family, 1 a later one
import { able, act, begin, can, dice, family, hand, hands, hardOf, retry, settle, STONES, strength, use, walk } from './rules.ts';

const threat = (f, b) => { let v = (10 - b.houses) * 60; for (const s of b.stones) { const q = STONES[s.k], far = 4 - s.pos; v += q.houses * (0.35 + 0.65 * s.hp / hardOf(f, s.k)) * 26 / (far + (q.steps < 1 ? far : q.steps > 1 ? -far * 0.4 : 0) + Math.min(3, s.held) + 0.4); } for (let i = 0; i < 12; i++) { const p = f.plots[i]; if (p && !b.open[i] && p.hp > 0) v -= p.hp * 0.12; } return v; };
const copy = (o) => JSON.parse(JSON.stringify(o));
/** The best two uses, looked at one walk ahead. */
export function best(f, b) {
  const list = []; for (let c = 0; c < 5; c++) for (let r = 0; r < 3; r++) if (able(f, b, c, r)) list.push([c, r]); const all = [[], ...list.map((a) => [a])];
  if (hands(f, b) - b.used.length > 1) for (const a of list) { const d = copy(b); use(f, d, ...a); for (let c = 0; c < 5; c++) for (let r = 0; r < 3; r++) if (able(f, d, c, r)) all.push([a, [c, r]]); }
  let top = 1e9, pick = []; for (const p of all) { const g = { ...f, plots: f.plots.map((v) => v && { ...v }) }, d = copy(b); for (const [c, r] of p) use(g, d, c, r); const tired = d.tired.filter((v) => v).length; walk(g, d); const v = threat(g, d) + tired * 1.2; if (v < top) { top = v; pick = p; } } return pick;
}
function fight(f, slip, roll) { const b = begin(f); while (!b.over) { if (roll() < slip) { for (let k = 0; k < 2; k++) { const l = []; for (let c = 0; c < 5; c++) for (let r = 0; r < 3; r++) if (able(f, b, c, r)) l.push([c, r]); if (l.length) use(f, b, ...l[Math.floor(roll() * l.length)]); } } else for (const [c, r] of best(f, b)) use(f, b, c, r); walk(f, b); if (b.turn > 80) throw new Error('no end'); } return b.houses; }
/** One month. */
function month(f, who, roll) {
  const free = f.plots.map((p, i) => p ? -1 : i).filter((i) => i >= 0), pick = (a) => a[Math.floor(roll() * a.length)], teach = [0, 1, 2, 3, 4].filter((c) => can(f, { t: 'teach', c }));
  if (who === 'new') { for (let k = 0; k < 20; k++) { const a = roll() < 0.4 && teach.length ? { t: 'teach', c: pick(teach) } : { t: 'put', k: pick(['tree', 'wall', 'hive', 'ditch']), at: Math.floor(roll() * 12) }; if (can(f, a)) return a; } return teach.length ? { t: 'teach', c: teach[0] } : { t: 'clear', at: f.plots.findIndex((p) => p) }; }
  const turn = f.month % 4, early = f.gen < 2, wantTeach = f.gen < 4 && (turn < 2 || who === 'none' && early && turn < 3 || who === 'never' && turn < 3), lvl = who === 'usual' ? [0, 3, 1, 4, 2] : [3, 0, 4, 2, 1];
  if (wantTeach && teach.length) { // first keep everything alive, then lift one after the other
    if (who === 'usual' && roll() < 0.35) return { t: 'teach', c: pick(teach) }; const keep = lvl.filter((c) => can(f, { t: 'teach', c }) && !f.taught[c]); if (keep.length && f.season !== 1) return { t: 'teach', c: keep[0] }; const up = lvl.filter((c) => can(f, { t: 'teach', c }) && f.taught[c]); return { t: 'teach', c: (up.length ? up : teach)[0] }; }
  if (who === 'none' && early || who === 'never') { const at = free.length ? pick(free) : f.plots.findIndex((p, i) => p?.k === 'wall' && can(f, { t: 'put', k: 'wall', at: i })); if (at >= 0) return { t: 'put', k: 'wall', at }; }
  const roads = [0, 1, 2].map((r) => f.plots.slice(r * 4, r * 4 + 4).filter((p) => p).length + (who === 'usual' ? roll() * 2 : 0)), order = [0, 1, 2].sort((a, b) => roads[a] - roads[b]);
  for (const r of order) for (const s of [1, 2, 3, 0]) { const at = r * 4 + s; if (f.plots[at]) continue; const u = roll(), k = f.gen > 2 ? 'wall' : who === 'good' ? (s < 2 ? 'hive' : 'tree') : u < 0.3 ? 'tree' : u < 0.55 ? 'wall' : u < 0.85 ? 'hive' : 'ditch'; return { t: 'put', k, at }; }
  const mend = f.plots.findIndex((p, i) => p && can(f, { t: 'put', k: 'wall', at: i })); if (mend >= 0) return { t: 'put', k: 'wall', at: mend }; if (teach.length) return { t: 'teach', c: teach[0] }; return null;
}
export function live(who, no, seed, temper) {
  const roll = dice(seed), f = family(no), slip = who === 'good' ? 0 : who === 'new' ? 0.6 : 0.25, power = []; let again = 0;
  for (let was = null, first = -1;;) {
    if (f.gen === 4 && f.season === 2 && !was) was = copy(f); while (f.month < f.months) { const a = month(f, who, roll); if (!a || !act(f, a)) f.month++; } if (!again) power.push(strength(f)); const h = fight(f, slip, roll);
    if (was) { if (first < 0) first = h; if (!h && again < 12) { again++; Object.assign(f, copy(was)); retry(f, again); continue; } return { left: [...f.left.slice(0, 14), first], power, again, lv: f.lv, plots: f.plots, tablets: f.tablets }; }
    if (settle(f)) { hand(f, temper === undefined ? Math.floor(roll() * 2) : 0); if (temper !== undefined) f.temper = temper; }
  }
}
if (process.argv[1].endsWith('check.mjs')) {
  const [n = 20, who = 'usual', no = 0, temper] = process.argv.slice(2), sum = Array(15).fill(0), pow = Array(15).fill(0), lv = [0, 0, 0, 0, 0]; let total = 0, lost = 0, again = 0, tab = 0;
  for (let i = 0; i < +n; i++) { const r = live(who, +no, i * 101 + 7, temper); r.left.forEach((v, k) => { sum[k] += v; total += v; }); r.power.forEach((v, k) => { pow[k] += v; }); if (!r.left[14]) lost++; again += r.again; r.lv.forEach((v, k) => { lv[k] += v; }); tab += r.tablets; }
  const a = (v) => (v / n).toFixed(1); console.log(who, no, temper ?? '', 'total', a(total), 'last lost', (100 * lost / n).toFixed(0) + '%', 'again', a(again), '| left', sum.map(a).join(' '), '| power', pow.map((v) => Math.round(v / n)).join(' '), '| lv', lv.map(a).join(' '), 'tablets', a(tab));
}
