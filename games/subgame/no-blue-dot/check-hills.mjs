// Builds the ten hills and walks both ways of every leg: do the seconds agree with the prompt's table, can every flag be
// reached, do the other two sets of flags hold the rules? `node --experimental-transform-types check-hills.mjs`
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => next(/^\.\.?\//.test(s) && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { COURSES } = await import('./courses.ts'), { world, walkTime, long, dist, walk } = await import('./world.ts');
const pars = [];
const TABLE = { goose: 262, orchard: 391, birch: 536, quarry: 633, streams: 765, mist: 744, stones: 763, marsh: 958, ridge: 1094, night: 1041 };
for (const c of COURSES) {
  const t0 = performance.now(), w = world(c), ms = performance.now() - t0; let net = 0; const row = [], bad = [];
  w.ways.forEach((q, i) => { const s = walkTime(w, q.short), f = walkTime(w, q.safe); net += s; row.push(`${s | 0}/${f | 0}`); if (q.safe.some((p) => p[0] < w.x0 + 4 || p[1] < w.y0 + 4 || p[0] > w.x0 + w.w - 4 || p[1] > w.y0 + w.h - 4)) bad.push(`leg ${i + 1} safe way leaves the hill`);
    for (const [n, pts] of [['short', q.short], ['safe', q.safe]]) { const m = { x: pts[0][0], y: pts[0][1], a: 0, steps: 0, next: 1e9 }; let k = 1, t = 0; while (k < pts.length && t < 900) { m.a = Math.atan2(pts[k][1] - m.y, pts[k][0] - m.x); walk(w, m, 1, 0, 0.1, 0, () => 0.5); t += 0.1; if (dist([m.x, m.y], pts[k]) < 1.5) k++; } if (k < pts.length) bad.push(`leg ${i + 1} ${n} stuck at ${m.x | 0},${m.y | 0}`); } });
  w.sets.forEach((s, n) => { if (s.length !== c.legs.length) bad.push(`set ${n + 1} has ${s.length}`); });
  pars.push(Math.round(w.ways.reduce((a, q) => a + walkTime(w, [q.short[0], q.short[q.short.length - 1]]), 0) / c.ease / 5) * 5);
  let lo = 1e9, hi = -1e9; for (const v of w.height) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
  console.log(c.id, `${w.w}x${w.h}`, `${ms | 0} ms`, `things ${w.things.length} edges ${w.edges.length}`, `height ${lo.toFixed(0)}..${hi.toFixed(0)}`, `net ${net | 0} (${TABLE[c.id]})`, row.join(' '), 'sets', w.sets.map((s) => Math.round(long([[0, 0], ...s]))).join('/'), bad.join('; ') || 'ok');
}
console.log('PAR', JSON.stringify(pars));
