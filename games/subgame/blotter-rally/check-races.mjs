// The computer drives every track against itself, without any picture:
//   node --experimental-strip-types check-races.mjs [races for each track and level]
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const { ORDER, track } = await import('./tracks.ts'), { Race } = await import('./rules.ts'), { Rival } = await import('./rival.ts');
const n = Number(process.argv[2] ?? 4), KINDS = ['light', 'even', 'heavy', 'nimble', 'light', 'even', 'heavy', 'nimble'];
const wins = {}, things = {};
for (const id of ORDER) for (const level of [0, 1, 2]) {
  const c = {}; let first = 0, last = 0, changes = 0, best = 99, stuck = 0;
  for (let g = 0; g < n; g++) {
    const race = new Race(track(id), KINDS.map((_, i) => KINDS[(i * 3 + g) % 8]), [], g + 1), rivals = KINDS.map((_, i) => new Rival(race, i, level, g * 8 + i));
    let lead = -1;
    while (!race.over && race.time < 400) {
      for (const e of race.step(rivals.map((r) => r.hands()))) { const k = e.what === 'burst' ? 'burst-' + e.from : e.what; c[k] = (c[k] ?? 0) + 1; if (e.what === 'got') things[e.thing] = (things[e.thing] ?? 0) + 1; }
      const o = race.order[0]; if (o !== lead) { lead = o; changes++; }
      if (race.riders.some((r) => !Number.isFinite(r.s + r.d + r.v + r.yaw))) throw new Error(`${id}: not a number`);
      if (race.time > 5) stuck += race.riders.filter((r) => !r.time && !r.spin && r.v < 6).length;
    }
    if (race.time >= 400) console.log('NOT FINISHED', id, level);
    const o = race.order; first += race.riders[o[0]].time; last += race.riders[o[7]].time; wins[race.riders[o[0]].kart.id] = (wins[race.riders[o[0]].kart.id] ?? 0) + 1;
    for (const r of race.riders) best = Math.min(best, ...r.laps.map((t, i) => t - (r.laps[i - 1] ?? 0)));
  }
  const per = (k) => ((c[k] ?? 0) / n / 8).toFixed(1);
  console.log(`${id.padEnd(5)} ${level}  first ${(first / n).toFixed(1)} last ${(last / n).toFixed(1)} best lap ${best.toFixed(1)}  leads change ${(changes / n).toFixed(0)}  slow ${(stuck / 60 / n / 8).toFixed(1)} s; each kart: wall ${per('wall')} bump ${per('bump')} off ${per('off')} jump ${per('jump')} slide ${per('slide')} push ${per('burst-slide')} dash ${per('burst-dash')} got ${per('got')} hit ${per('hit')} pop ${per('pop')}`);
}
console.log('wins', wins, 'things', things);
