// Plays every song in every difficulty through the rules, without pictures:
//   node --experimental-transform-types games/subgame/lantern-drums/check-rules.mjs
// Proves: the parts can be struck by two hands, each difficulty is denser than the one before, exact play lights
// everything and stays below what the platform allows, a beginner on the first difficulty gets a lantern, and hammering without listening gets one at most.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, context, next) => next(/^\.\.?\//.test(name) && !/\.\w+$/.test(name) ? name + '.ts' : name, context) });
const { Round } = await import('./judge.ts'), { SONGS, chartOf, sheetAt } = await import('./songs.ts'), { default: SHEETS, limits } = await import('./content/charts.ts');
const sheetOf = (song, level) => SHEETS[sheetAt(SONGS.indexOf(song), level)];

let faults = 0;
const want = (ok, text) => { if (!ok) { faults++; console.log('  FAULT ' + text); } };
let seed = 7;
const random = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 2 ** 32; };
const bell = () => (random() + random() + random() + random() - 2) * Math.sqrt(3);

/** `spread` seconds of error, `lost` share of lanterns not seen, `one` finger only. */
function play(song, level, { spread = 0, lost = 0, one = false, late = 0 }) {
  const chart = chartOf(sheetOf(song, level)), r = new Round(chart, level), strokes = [];
  for (const n of chart.notes) {
    if (random() < lost) continue;
    const t = n.t + late + bell() * spread;
    strokes.push([t, n.hand === 'B' ? 'L' : n.hand]);
    if (n.hand === 'B' && !one) strokes.push([t + 0.02, 'R']);
  }
  for (const roll of chart.rolls) for (let t = roll.t; t < roll.end; t += 0.13) strokes.push([t, random() < 0.5 ? 'L' : 'R']);
  strokes.sort((a, b) => a[0] - b[0]);
  for (const [t, hand] of strokes) { r.advance(t); r.strike(hand, t); }
  r.advance(1e9);
  return r;
}
function hammer(song, level, every) {
  const r = new Round(chartOf(sheetOf(song, level)), level);
  for (let t = 0; t < sheetOf(song, level).seconds; t += every) { r.advance(t); r.strike('L', t); r.strike('R', t + 0.001); }
  r.advance(1e9);
  return r;
}
const mean = (n, fn) => Array.from({ length: n }, fn).reduce((s, v) => s + v, 0) / n, percent = (v) => Math.round(v * 100) + '%';

for (const song of SONGS) {
  const p = sheetOf(song, 0);
  console.log(`${song.id}: ${p.bpm} bpm, ${p.seconds} s`);
  let before = 0;
  for (const level of [0, 1, 2]) {
    const { notes, rolls } = chartOf(sheetOf(song, level)), last = { L: -9, R: -9 };
    want(sheetOf(song, level).song === song.id, `level ${level}: content/charts.ts does not keep the order of songs.ts`);
    let tight = 9, same = 9;
    notes.forEach((n, i) => { if (i) tight = Math.min(tight, n.t - notes[i - 1].t); for (const h of n.hand === 'B' ? ['L', 'R'] : [n.hand]) { same = Math.min(same, n.t - last[h]); last[h] = n.t; } });
    want(notes[0].t >= 2.5, `level ${level}: the first lantern comes after ${notes[0].t.toFixed(2)} s`);
    want(notes.at(-1).t < p.seconds, `level ${level}: a lantern after the end`);
    want(tight >= [0.45, 0.2, 0.09][level], `level ${level}: two lanterns only ${tight.toFixed(3)} s apart`);
    want(same >= [0.45, 0.2, 0.12][level], `level ${level}: one hand twice within ${same.toFixed(3)} s`);
    want(notes.length > before * 1.2, `level ${level}: hardly denser than the one before`);
    for (const r of rolls) want(!notes.some((n) => n.t > r.t - 0.1 && n.t < r.end + 0.1), `level ${level}: a lantern inside a roll`);
    before = notes.length;
    const exact = play(song, level, {}), late = play(song, level, { late: 0.03 }), good = mean(200, () => play(song, level, { spread: 0.03, lost: 0.02 }).light), child = mean(200, () => play(song, level, { spread: 0.075, lost: 0.12, one: true }).light), wild = Math.max(...[0.0513, 0.0787, 0.1093, 0.1417, 0.1931, 0.2391, 0.3137].map((e) => hammer(song, level, e).light));
    want(exact.light === 1 && exact.best === notes.length, `level ${level}: exact play does not light everything`);
    want(exact.score <= limits[sheetAt(SONGS.indexOf(song), level)].score, `level ${level}: the platform would refuse a faultless song`);
    want(late.light === 1, `level ${level}: 30 ms late is punished`);
    want(good >= 0.8, `level ${level}: a good player gets only ${percent(good)}`);
    if (level === 0) want(child >= 0.6, `a beginner gets only ${percent(child)}`);
    want(wild < 0.8, `level ${level}: hammering gets ${percent(wild)}`);
    console.log(`  level ${level}: ${notes.length} lanterns, ${(notes.length / (notes.at(-1).t - notes[0].t)).toFixed(1)} a second, closest ${tight.toFixed(2)} s, same hand ${same.toFixed(2)} s, ${rolls.length} rolls; good player ${percent(good)}, beginner ${percent(child)}, hammering ${percent(wild)}`);
  }
}
console.log(faults ? `${faults} fault(s)` : 'all rules hold');
process.exit(faults ? 1 : 0);
