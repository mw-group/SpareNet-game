// node check.mjs [runs]: made-up drivers go up twelve times, collect thanks, dig bays, and try again.
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, n) { try { return n(s, c); } catch (e) { return n(s + '.ts', c); } } });
const { Lane, NATURE, OLD, LEN, IN } = await import('./lane.ts'), { TRIPS, traffic, seedOf, timeOf, DIG, OLD_TRIP, OLD_TIME } = await import('./trips.ts');
const DT = 0.1;
/** Seconds until the next bay is reached when leaving after `wait` seconds. */
export function price(lane, wait) { const o = lane.copy(), goal = o.ahead(), x0 = o.x; let t = 0; while (t < wait) { o.step(DT, 0); t += DT; } o.to = goal; while (!o.done && o.x < goal - 0.3 && t < 150) { o.step(DT, 0); t += DT; if (o.forced < 0 && o.to < 0 && o.x < goal - 0.3) { if (o.cars.some((c) => !c.past && c.x > o.x && c.x - o.x < 40 && c.state !== 'wait' && c.kind !== 'bike')) continue; o.to = goal; } } void x0; return t; }
/** wise: how often the lights are read rightly; otherwise it is a guess between going and waiting. */
export const SORTS = { good: { wise: 0.92, learn: 0.02 }, plain: { wise: 0.6, learn: 0.05 }, fresh: { wise: 0.35, learn: 0.06 }, greedy: { wise: 0, go: 1, learn: 0 }, timid: { wise: 0, go: 0, learn: 0 } };
export function drive(lane, sort, tries = 0, most = 900) {
  const wise = Math.min(0.97, sort.wise + sort.learn * tries); let hold = 0, choice = null;
  while (!lane.done && lane.t < most) {
    if (lane.forced >= 0) { lane.step(DT, 0); choice = null; continue; }
    if (lane.inBay && Math.abs(lane.v) < 0.2) {
      if (!choice) { hold = 0; if (Math.random() < wise) { let best = 0, cost = 1e9; for (const w of [0, 2, 4, 7, 10, 14, 18, 23, 28, 34, 42]) { const c = price(lane, w); if (c < cost - 0.8) { cost = c; best = w; } } choice = { at: lane.t + Math.min(best, 4), again: best > 4 }; } else { const go = sort.go ?? (Math.random() < 0.6 ? 1 : 0); choice = go ? { at: lane.t } : { quiet: true }; } }
      if (choice.quiet) { const next = lane.ahead(), far = lane.ahead(next + 1); if (!lane.cars.some((c) => c.kind !== 'bike' && c.state !== 'wait' && c.x > lane.x - 4 && c.x < Math.max(far, next + 100))) choice = { at: lane.t }; else { lane.step(DT, 0); continue; } }
      if (lane.t < choice.at) { lane.step(DT, 0); continue; } if (choice.again) { choice = null; continue; } lane.to = lane.ahead(); choice = null; lane.step(DT, 0); continue;
    }
    if (lane.to < 0) { const c = lane.cars.find((q) => !q.past && q.x > lane.x && q.x - lane.x < 40 && q.state !== 'wait' && q.kind !== 'bike'); if (!c) lane.to = lane.ahead(); } lane.step(DT, 0);
  }
  return lane;
}
export function dig(bays, len) { const all = [0, ...bays, len].filter((b) => b <= len).sort((a, b) => a - b); let at = 0, gap = 0; for (let i = 1; i < all.length; i++) if (all[i] - all[i - 1] > gap) { gap = all[i] - all[i - 1]; at = (all[i] + all[i - 1]) / 2; } return gap >= 60 ? Math.round(at) : null; }
export function career(sort, digs = true, cap = 40) {
  const bays = [...NATURE], log = []; let thanks = 0, all = 0, sec = 0;
  for (let i = 0; i < TRIPS.length; i++) for (let k = 1; ; k++) { while (digs && thanks >= DIG) { thanks -= DIG; const d = dig(bays, TRIPS[Math.min(11, i + 1)].len); if (d === null) break; bays.push(d); } all++; const l = drive(new Lane(TRIPS[i].len, bays, traffic(TRIPS[i], seedOf(i, k))), sort, k - 1), ok = l.done && l.t <= timeOf(i); sec += l.t; thanks += ok ? l.thanks : Math.floor(l.thanks / 2); if (k === 1) log[i] = { t: l.t, thanks: l.thanks, bays: bays.length }; if (ok || k >= cap) { log[i].tries = k; if (!ok) return { all, sec, log, stuck: i + 1 }; break; } }
  return { all, sec, log, stuck: 0, bays: bays.length };
}
if (process.argv[1].endsWith('check.mjs')) {
  const N = +(process.argv[2] ?? 30), mean = (a) => a.reduce((s, v) => s + v, 0) / Math.max(1, a.length), mid = (a) => [...a].sort((p, q) => p - q)[a.length >> 1];
  for (const [n, s] of Object.entries(SORTS)) { const c = Array.from({ length: s.wise ? N : 2 }, () => career(s)); console.log(n, 'trips', mean(c.map((q) => q.all)).toFixed(1), 'minutes', (mean(c.map((q) => q.sec)) / 60).toFixed(0), 'stuck', c.filter((q) => q.stuck).map((q) => q.stuck).join(), 'bays', mean(c.map((q) => q.bays ?? 0)).toFixed(1)); if (process.argv[3]) console.log(TRIPS.map((r, i) => { const a = c.map((q) => q.log[i]).filter(Boolean); if (!a.length) return ''; return `  ${i + 1}: ${mid(a.map((q) => q.t)).toFixed(0)}/${timeOf(i)} thanks ${mean(a.map((q) => q.thanks)).toFixed(1)} tries ${mean(a.map((q) => q.tries ?? 40)).toFixed(1)} most ${Math.max(...a.map((q) => q.tries))}`; }).join('\n')); }
  { const c = Array.from({ length: N }, () => career(SORTS.plain, false)); console.log('plain, never digs', mean(c.map((q) => q.all)).toFixed(1), 'stuck', c.filter((q) => q.stuck).map((q) => q.stuck).join()); }
  for (const more of [0, 5]) { const b = [...OLD]; for (let k = 0; k < more; k++) b.push(dig(b, 1000)); console.log('old road,', more, 'more bays, in time', Object.entries(SORTS).slice(0, 3).map(([n, s]) => `${n} ${Array.from({ length: 40 }, (_, q) => drive(new Lane(1000, b, traffic(OLD_TRIP, 9000 + q), 1160), s)).filter((l) => l.t <= OLD_TIME).length * 2.5}%`).join(' ')); }
  // On one trip with twelve bays, many different evenings: the median time of every sort.
  for (const i of [2, 5, 9, 11]) console.log('trip', i + 1, Object.entries(SORTS).map(([n, s]) => `${n} ${mid(Array.from({ length: 25 }, (_, q) => drive(new Lane(TRIPS[i].len, NATURE, traffic(TRIPS[i], 5000 + q)), s).t)).toFixed(0)}`).join('  '), 'limit', timeOf(i));
}
