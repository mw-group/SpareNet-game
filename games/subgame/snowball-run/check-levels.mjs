// Rolls down every slope with simple players and prints how they do. Run: node check-levels.mjs [--tune]
// "big" always takes the powder, "small" always the warm stones, "keep" avoids both; "choose" decides at
// every place anew (the best row of choices found by trying), "clumsy" makes the same choices but steers badly.
import { BIGGEST, NEED, Roll, WORTH } from './rules.ts';
import { build as make, starsFor } from './levels.ts';
import PLANS, { index, limits } from './content/slopes.ts';

const build = (level) => make(level, PLANS[level]);

const RUNS = 12, DT = 1 / 60;

/** `wish(i)` is 'big', 'small' or 'keep' for the i-th place with powder or warm stones. */
export function play(level, wish, sloppy, seed, aim) {
  const s = build(level), g = new Roll(s), places = [...new Set(s.patches.map((p) => p.z0))];
  let q = seed + 1, want = 0, hold = 0, t = 0;
  const rnd = () => (q = (q * 16807) % 2147483647) / 2147483647;
  while (g.state === 'roll' && t < 300) {
    t += DT; hold -= DT;
    if (hold <= 0) {
      hold = 0.1 + sloppy * 0.1;
      const i = places.findIndex((z) => z + 25 > g.z);
      let w = i < 0 ? 'keep' : wish(i);
      if (aim && i === places.length - 1 && w !== 'keep') w = g.r < s.body[0] + 0.08 ? 'big' : g.r > s.body[1] - 0.08 ? 'small' : 'keep';
      let best = -1e9, to = g.x;
      for (let x = -s.half + g.r; x <= s.half - g.r + 0.01; x += 0.3) {
        let v = -Math.abs(x - g.x) * 0.4 - Math.abs(x) * 0.05;
        for (const p of s.patches) if (p.z1 > g.z + 0.5 && p.z0 < g.z + 12 && Math.abs(x - p.x) < p.hw - 0.2) v += w !== 'keep' && p.warm === (w === 'small') ? 20 : -20;
        for (const b of s.blocks) {
          if (b.gone || b.z + b.hl < g.z - g.r || b.z - b.hl > g.z + 22 || Math.abs(x - b.x) > b.hw + g.r * 0.85 + 0.05) continue;
          v += g.r >= (NEED[b.kind] ?? Infinity) ? WORTH[b.kind] * 0.5 : -60 * (1 - (b.z - g.z) / 40);
        }
        for (const b of s.bells) if (!b.got && b.z > g.z && b.z < g.z + 9 && Math.abs(b.x - x) < g.r + 0.2) v += (b.gold ? WORTH.goldBell : WORTH.bell) * (1 - (b.z - g.z) / 12);
        if (v > best) { best = v; to = x; }
      }
      want = to + (rnd() - 0.5) * sloppy;
    }
    g.step(DT, want);
  }
  if (g.r > BIGGEST || t >= 300) throw new Error(`level ${level + 1}: r ${g.r}, ${t} s`);
  return { points: g.state === 'done' ? g.points : 0, got: g.points, lost: g.state !== 'done', dents: g.dents, fits: g.fits, time: t, places: places.length };
}

const mean = (list, f) => list.reduce((a, x) => a + Number(f(x)), 0) / list.length;
const SIZES = ['big', 'small', 'keep'];
const best = [];
PLANS.forEach((_, level) => {
  // What the platform believes at most must be what the slope really holds, and no run may be faster than it allows.
  const slope = build(level), most = slope.bells.reduce((a, b) => a + (b.gold ? WORTH.goldBell : WORTH.bell), 0) + slope.blocks.reduce((a, b) => a + (WORTH[b.kind] ?? 0), WORTH.body);
  if (limits[level].score !== most || limits[level].seconds !== Math.floor(slope.length / slope.speed / 2)) throw new Error(`slope ${level + 1}: limits ${JSON.stringify(limits[level])}, but it holds ${most} points in ${(slope.length / slope.speed).toFixed(1)} s`);
  const many = (wish, sloppy = 0.6, aim = false) => Array.from({ length: RUNS }, (_, i) => play(level, wish, sloppy, i * 37, aim));
  const n = build(level).patches.reduce((a, p) => a.add(p.z0), new Set()).size;
  const value = (p) => mean([0, 1, 2].map((i) => play(level, (k) => SIZES[p[k]], 0.6, i * 37, true)), (r) => r.points);
  const starts = [0, 1].map((j) => Array(n).fill(j)), worth = starts.map(value);
  let top = Math.max(...worth), plan = starts[worth.indexOf(top)];
  for (let pass = 0; pass < 2; pass++) for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) {
    const p = [...plan]; p[i] = j;
    const v = j === plan[i] ? 0 : value(p);
    if (v > top) { top = v; plan = p; }
  }
  const chosen = many((i) => SIZES[plan[i]], 0.6, true);
  best.push(Math.round(mean(chosen, (r) => r.points) / 10) * 10);
  const show = (name, list) => `${name} ${mean(list, (r) => r.got).toFixed(0).padStart(4)} ★${mean(list, (r) => (r.lost ? 0 : starsFor(index[level].marks, r.points))).toFixed(1)} lost ${(mean(list, (r) => r.lost) * 100).toFixed(0).padStart(2)}%`;
  console.log(`${String(level + 1).padStart(2)} ${mean(chosen, (r) => r.time).toFixed(0)}s marks ${index[level].marks.join('/')} | ` + [show('big', many(() => 'big')), show('small', many(() => 'small')), show('keep', many(() => 'keep')), show('choose', chosen), show('clumsy', many((i) => SIZES[plan[i]], 2.2, true))].join(' | '), plan.map((i) => 'BSk'[i]).join(''));
});
if (process.argv.includes('--tune')) console.log('best:', best.join(' '));
