// Proves that every route can be flown to the landing place, and how pilots of different care fare on it.
// Run: node check-routes.mjs
import { Autopilot, CEILING, EDGE, Flight, hangFish, SINK, SPEED, START, airAt, ridgeAt } from './rules.ts';
import { ROUTES, build as lay, enough, starsFor } from './routes.ts';

const build = (level) => hangFish(lay(level));

/** The most height one can have at every place, going through the route metre by metre. More height is never worse. */
function highest(t) {
  const N = EDGE * 4 + 1, DX = 0.5, reach = Math.floor(5 / SPEED / DX + 1e-9) || 1;
  let row = new Array(N).fill(-1); row[(N - 1) / 2] = START;
  let least = 99; const way = [];
  for (let z = 0; z < t.goal; z++) {
    const next = new Array(N).fill(-1);
    for (let i = 0; i < N; i++) {
      const x = i * DX - EDGE;
      let y = -1;
      for (let d = -reach; d <= reach; d++) y = Math.max(y, row[i + d] ?? -1);
      if (y < 0) continue;
      y = Math.min(CEILING - 0.5, y + (airAt(t, x, z) * 0.8 - SINK) / SPEED);
      const blocked = t.solids.some((s) => Math.abs(z - s.z) < s.hl + 1 && Math.abs(x - s.x) < s.hw + 1 && y < s.h + 1) || t.ridges.some((r) => Math.abs(z - r.z) < 2.2 && y < ridgeAt(r, x) + 1) || t.balloons.some((b) => Math.abs(z - b.z) < 3 && Math.abs(x - b.x) < 3);
      if (!blocked && y > 0.5) next[i] = y;
    }
    row = next; if (z % 40 === 39) way.push(Math.max(...row).toFixed(0)); least = Math.min(least, Math.max(...row));
  }
  return { end: Math.max(...row), least, way };
}
const PILOTS = { good: { pause: 0.15, sloppy: 0.3, ahead: 45 }, fair: { pause: 0.4, sloppy: 1.6, ahead: 32 }, poor: { pause: 0.8, sloppy: 3.5, ahead: 18 } }, RUNS = 60;
ROUTES.forEach((_, level) => {
  const best = highest(build(level)), line = [];
  if (!(best.end > 0)) throw new Error(`route ${level + 1} cannot be flown: ${best.way.join(' ')}`);
  for (const [name, skill] of Object.entries(PILOTS)) {
    let made = 0, stars = 0, bumps = 0, fish = 0, time = 0;
    for (let run = 0; run < RUNS; run++) {
      let q = run * 7919 + level * 131 + 1;
      const f = new Flight(build(level)), a = new Autopilot(skill, () => (q = (q * 48271) % 2147483647) / 2147483647);
      while (f.state === 'fly' && f.z < f.route.goal + 30) { a.think(f, 1 / 60); bumps += f.step(1 / 60, a.want, a.dive).filter((n) => n === 'bump').length; }
      const s = f.state === 'down' ? starsFor(f.ring, f.fish, enough(f.route)) : 0;
      if (s) made++;
      stars += s; fish += f.fish; time += f.time;
    }
    line.push(`${name} lands ${String(Math.round((made / RUNS) * 100)).padStart(3)}% stars ${(stars / RUNS).toFixed(1)} bumps ${(bumps / RUNS).toFixed(1)} fish ${(fish / RUNS).toFixed(1)}`);
  }
  const t = build(level);
  console.log(`${level + 1}: ${t.goal} m, fish ${t.fish.length} (${enough(t)} needed), best height ${best.least.toFixed(1)} at the lowest, ${best.end.toFixed(1)} at the end | ${line.join(' | ')}`);
});
