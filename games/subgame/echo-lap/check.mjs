// Drives every track with every sensible order of presses and works out what is enough.
//   node --experimental-strip-types --no-warnings check.mjs [runs]
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { TRACKS } = await import('./tracks.ts'), { greyLap, run } = await import('./driver.ts'), { level } = await import('./rules.ts');
const N = +(process.argv[2] ?? 12), only = process.argv[3];
const dice = (a) => () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** Parts a usual player has when a track opens. */
export const HAVE = [0, 0, 1, 1, 2, 3, 3, 4, 5, 5, 6, 6, 7, 8, 8];
const kit = (n) => { const p = [0, 0, 0, 0]; for (let i = 0; i < n; i++) p[i % 4]++; return { parts: p, gear: [] }; };
const mid = (l) => [...l].sort((a, b) => a - b)[l.length >> 1];
TRACKS.forEach((t, n) => {
  if (only && t.name !== only) return; const guest = t.old ? greyLap(t, [0]) : null, k = kit(HAVE[n]), P = t.plates ?? [], laps = t.laps;
  const times = (plan, shaky, runs, kk = k) => Array.from({ length: runs }, (_, i) => run(t, kk, plan, shaky, dice(77 + i * 13 + n), guest).time);
  // All plans: per lap nothing or one plate of every place.
  const at = [...new Set(P.map((p) => p.at))], choice = at.map((a) => [-1, ...P.map((p, i) => p.at === a ? i : -1).filter((i) => i >= 0)]); let lapPlans = [[]]; for (const c of choice) lapPlans = lapPlans.flatMap((l) => c.map((q) => q < 0 ? l : [...l, q]));
  let plans = [[]]; for (let l = 0; l < Math.min(laps - 1, 3); l++) plans = plans.flatMap((p) => lapPlans.map((q) => [...p, ...q.map((i) => [l, i])]));
  if (plans.length > 300) plans = plans.filter((_, i) => i % Math.ceil(plans.length / 300) === 0);
  const quick = plans.map((p) => [mid(times(p, 0.12, 3)), p]).sort((a, b) => a[0] - b[0]), top = quick.slice(0, 6).map(([, p]) => [mid(times(p, 0.3, N)), p]).sort((a, b) => a[0] - b[0]);
  const none = mid(times([], 0.3, N)), all = plans.length > 1 ? mid(times(plans[plans.length - 1], 0.3, N)) : none, best = top[0], good = mid(times(best[1], 0.1, N)), weak = mid(times(best[1], 0.8, N));
  const need = n > 1 && best[1].length && !t.dark ? none - 0.2 : 999; const one = run(t, k, best[1], 0.1, dice(5), guest), limit = Math.round(Math.min(need, best[0] * (1.04 - 0.02 * n / 14)) * 10) / 10, fine = Math.round(Math.min(limit - 1, good * 1.002) * 10) / 10;
  const rate = (s) => { const l = times(best[1], s, N); return Math.round(100 * l.filter((q) => q <= limit).length / l.length); };
  console.log(`[${limit}, ${fine}, ${JSON.stringify(t.dark ? [] : best[1])}], //`, t.name.padEnd(8), 'none', none.toFixed(1), 'all', all.toFixed(1), 'best', best[0].toFixed(1), 'good', good.toFixed(1), 'weak', weak.toFixed(1), 'second', (top[1]?.[0] ?? 0).toFixed(1), JSON.stringify(top[1]?.[1] ?? []), '| laps', one.laps.map((l) => l.time.toFixed(1)).join(' '), 'bumps', one.bumps, 'pass', one.passes, 'wind', one.rides.toFixed(1), '| ok', rate(0.1), rate(0.3), rate(0.8), 'bare', kit && mid(times(best[1], 0.3, 5, kit(0))).toFixed(1));
});
