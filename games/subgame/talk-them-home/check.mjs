// node --experimental-strip-types check.mjs [rounds] [nights|items|fog] : plays the fourteen nights with four kinds of player, and tries out invented ones.
import { fileURLToPath } from 'node:url';
import * as R from './rules.ts';

export const dice = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const FAR = new Map(), far = (c) => { const k = c.cells.join(''); if (!FAR.has(k)) FAR.set(k, R.ways(c)); return FAR.get(k); };
/** kind: good, sure (asks until it is certain), usual, new. */
export function choose(n, i, kind, r, wild) {
  const s = n.ships[i], b = R.belief(n, i), q = R.heard(s); if (!b.size) return { ship: i, ask: 'n' };
  if (r() < wild) { const all = R.acts(i).filter((a) => { if (a.ask) return R.worth(n.chart, b, a, q, n.lamp, far(n.chart)) < 90; const o = [...b.keys()].map((at) => R.outcomes(n.chart, at, a, q, n.lamp)[0].said.go === 'rock').filter(Boolean).length; return o < b.size * 0.4; }); const pool = b.size > 3 ? all.filter((a) => a.ask) : all; return pool[Math.floor(r() * pool.length)] ?? all[0]; }
  if (kind === 'sure' && b.size > 1) { let top = null, low = 1e9; for (const a of R.acts(i).filter((v) => v.ask)) { const v = R.worth(n.chart, b, a, q, n.lamp, far(n.chart)); if (v < low) { low = v; top = a; } } const now = R.worth(n.chart, b, { ship: i, ask: 'bell' }, q, n.lamp, far(n.chart)); if (now - low > 0.02 || n.lines < 2) return top; }
  let act = R.best(n, i, far(n.chart), q, b); if (n.horns && act.go && act.n === 3) { const a = { ...act, n: 4 }; if (R.worth(n.chart, b, a, q, n.lamp, far(n.chart), s.hull) < R.worth(n.chart, b, act, q, n.lamp, far(n.chart), s.hull)) act = a; } if (act.ask && n.tea) act = { ...act, tea: true }; return act;
}
export function play(k, start, kind, r, own, slip = 0, plan = R.NIGHTS[k], names, quirks) {
  const n = R.begin(k, plan, start, own, Math.floor(r() * 1e9), names, quirks), wild = { good: 0, sure: 0, usual: 0.25, new: 0.55 }[kind]; n.ships.forEach((s) => { s.fix = s.quirks.filter((q) => R.FIXES.includes(q)); if (s.fix.length && r() < slip) s.fix = []; }); let wrong = 0;
  while (!R.over(n)) { const i = n.ships.findIndex((s) => s.state === 'sea'); if (!R.belief(n, i).size) { n.ships[i].fix = n.ships[i].quirks.filter((q) => R.FIXES.includes(q)); wrong++; } R.speak(n, choose(n, i, kind, r, wild)); } return { ok: R.over(n) === 'home', n, wrong };
}
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const rounds = Number(process.argv[2] ?? 60), what = process.argv[3] ?? 'nights', row = (h, a) => console.log(h.padEnd(26), a.map((v) => String(v).padStart(5)).join(''));
  if (what === 'nights') for (const items of [false, true]) {
    const own = (k) => ({ tools: items ? [k > 2 && 'horn', k > 4 && 'lamp', k > 6 && 'tea', k > 9 && 'tide', k > 11 && 'mic'].filter(Boolean) : [], late: 0 });
    console.log(items ? '--- with the things from the shelf' : '--- bare hands'); row('night', R.NIGHTS.map((_, i) => i + 1)); if (!items) R.NIGHTS.forEach((p, i) => { const c = R.chartOf(p.rows, p.swell), f = far(c); p.starts.forEach((s) => s.split('+').forEach((v) => { const at = R.cellOf(c, v); if (!R.isWater(c.cells[at]) || f[at] > 20) console.log('BAD START', i + 1, v, c.cells[at], f[at]); })); });
    for (const kind of ['good', 'sure', 'usual', 'new']) { const r = dice(7), res = R.NIGHTS.map((_, k) => { let ok = 0, lines = 0, coin = 0, nights = 0, worst = 0; for (let g = 0; g < rounds; g++) { const a = play(k, 0, kind, r, own(k), kind === 'new' ? 0.3 : kind === 'usual' ? 0.1 : 0); ok += a.ok; lines += a.n.lines; coin += a.ok && a.n.left >= R.NIGHTS[k].coin; let m = 1, b = a; while (!b.ok && m < 20) { b = play(k, m, kind, r, { ...own(k), late: m }, 0); m++; } nights += m; worst = Math.max(worst, m); } return { ok: Math.round(ok / rounds * 100), lines: (lines / rounds).toFixed(1), coin: Math.round(coin / rounds * 100), nights: (nights / rounds).toFixed(1), worst }; });
      row(kind + ' first night %', res.map((v) => v.ok)); row('  sentences', res.map((v) => v.lines)); row('  coin %', res.map((v) => v.coin)); row('  nights', res.map((v) => v.nights)); row('  most nights', res.map((v) => v.worst)); }
  } else { const r = dice(5); for (let d = 0; d < 28; d++) { const t = Date.now(), v = R.invent(d, r), ms = Date.now() - t, out = []; for (const kind of ['good', 'usual', 'new']) { let ok = 0; for (let g = 0; g < rounds; g++) ok += play(20, g, kind, r, { tools: ['horn', 'lamp', 'tea', 'tide', 'mic'], late: 0 }, 0, v.plan, v.names, v.quirks).ok; out.push(Math.round(ok / rounds * 100)); } console.log(d + 1, v.quirks.map((q) => q.join('+')).join(' | '), 'ticks', v.plan.ticks, 'ok %', out.join(' '), 'ms', ms); } }
}
