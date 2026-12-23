// Whole races without pictures: node --experimental-strip-types check-races.mjs [track ...]
// Rides six computer riders of three strengths on every track and says how long the rounds take, who wins and what goes wrong.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const { ORDER, track } = await import('./tracks.ts');
const { Race, TICK } = await import('./rules.ts');
const { Rival } = await import('./rival.ts');
const { apart } = await import('./track.ts');

const names = process.argv.slice(2).filter((n) => ORDER.includes(n));
for (const id of names.length ? names : ORDER) {
  const t = track(id), n = t.marks.length;
  let tight = 0, close = 1e9, steep = 0;
  for (let i = 0; i < n; i++) {
    tight = Math.max(tight, Math.abs(t.marks[i].bend)); steep = Math.max(steep, Math.abs(t.marks[i].rise));
    for (let j = i + 45; j < n - 45 + Math.min(0, i); j++) { if (n - j + i < 45) continue; close = Math.min(close, Math.hypot(t.marks[i].x - t.marks[j].x, t.marks[i].z - t.marks[j].z)); }
  }
  let turn = 0; for (let i = 0; i < n; i++) turn += apart(t.marks[(i + 1) % n].turn, t.marks[i].turn);
  const race = new Race(t, ['heron', 'swift', 'boar', 'marten', 'heron', 'swift']), levels = [2, 2, 1, 1, 0, 0];
  const rivals = levels.map((l, i) => new Rival(race, i, l, i + 1)), seen = {};
  let fast = 0, air = 0;
  for (let k = 0; k < 60 * 400 && !race.over; k++) {
    for (const e of race.step(rivals.map((r) => r.hands()))) { const key = e.what + (e.from ? '-' + e.from : ''); (seen[key] ??= levels.map(() => 0))[e.rider]++; }
    for (const r of race.riders) { fast = Math.max(fast, r.v); air = Math.max(air, r.air); }
  }
  console.log(`${id}: ${t.length} m, tightest ${(1 / tight).toFixed(0)} m, nearest other part ${close.toFixed(0)} m, steepest ${(steep * 100).toFixed(0)}%, whole turn ${(turn / 6.283).toFixed(2)}, top ${(fast * 3.6).toFixed(0)} km/h, air ${air.toFixed(2)} s`);
  console.log('  times', race.riders.map((r) => (r.time ? r.time.toFixed(1) : 'NOT DONE')).join(' '), ' best round', Math.min(...race.riders.flatMap((r) => r.laps.map((v, i) => v - (r.laps[i - 1] ?? 0)))).toFixed(1));
  console.log('  ' + Object.entries(seen).map(([k, v]) => `${k} ${v.join('/')}`).join('  '));
}
