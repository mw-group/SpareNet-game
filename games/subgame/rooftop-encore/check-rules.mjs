// Dances every song on every level through the rules, without pictures:
//   node --experimental-transform-types games/subgame/rooftop-encore/check-rules.mjs
// Proves: rows are well formed and get longer with the level, exact play earns everything, a beginner gets a star on the
// first level, and nobody gets one for doing nothing, for hammering, or for striking without the arrows.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, context, next) => next(/^\.\.?\//.test(name) && !/\.\w+$/.test(name) ? name + '.ts' : name, context) });
const { Dance, dice } = await import('./judge.ts'), { SONGS, rowsOf, mapOf } = await import('./songs.ts');

let faults = 0;
const want = (ok, text) => { if (!ok) { faults++; console.log('  FAULT ' + text); } };
const random = dice(3), bell = () => (random() + random() + random() + random() - 2) * Math.sqrt(3);

/** `spread` seconds of error, `wrong` share of wrong arrows, `slow` seconds an arrow takes, `late` everything is late. */
function dance(song, level, seed, { spread = 0, wrong = 0, slow = 0.12, late = 0 }) {
  const d = new Dance(rowsOf(song, level, seed), level);
  let t = 3;
  while (d.row) {
    const row = d.row;
    t = Math.max(t, (d.rows[d.index - 1]?.t ?? row.t - 2) + 0.4);
    while (d.row === row && d.at < row.keys.length) {
      t += slow;
      d.advance(t);
      if (d.row !== row) break;
      d.press(random() < wrong ? (row.keys[d.at] + 1) % 4 : row.keys[d.at]);
    }
    if (d.row !== row) continue;
    t = Math.max(t, row.t + late + bell() * spread);
    d.advance(t);
    if (d.row === row) d.strike(t);
  }
  return d;
}
const mean = (n, fn) => Array.from({ length: n }, (_, i) => fn(i + 1)).reduce((s, v) => s + v, 0) / n, pc = (v) => Math.round(v * 100) + '%';
for (const song of SONGS) {
  const map = mapOf(song), size = [];
  for (let level = 0; level < 3; level++) {
    const rows = rowsOf(song, level, 11), arrows = rows.reduce((s, r) => s + r.keys.length, 0);
    size.push(arrows);
    want(rows.every((r) => r.keys.length >= 2 && r.keys.length <= 8), 'a row has 2 to 8 arrows');
    want(rows.every((r, i) => !i || r.t - rows[i - 1].t >= 1.9), 'there is time for every row');
    want(rows.at(-1).t === map.last * 240 / map.bpm && rows.at(-1).t < map.seconds, 'the last row ends on the last hit');
    for (let seed = 1; seed < 60; seed++) for (const r of rowsOf(song, level, seed)) want(!r.keys.some((k, i) => i > 1 && k === r.keys[i - 1] && k === r.keys[i - 2]), 'never three equal arrows');
    const best = dance(song, level, 5, {}), idle = new Dance(rowsOf(song, level, 5), level), only = new Dance(rowsOf(song, level, 5), level);
    want(best.score === 1000000 && best.stars === 3, `exact play earns everything, got ${best.score}`);
    idle.advance(1e9); want(idle.stars === 0 && idle.score === 0, 'nothing for doing nothing');
    for (let t = 0; t < map.seconds; t += 0.1) { only.advance(t); only.strike(t); } only.advance(1e9); want(only.score === 0, 'nothing for striking without arrows');
    const hammer = mean(12, (s) => { const d = new Dance(rowsOf(song, level, s), level); for (let t = 0, k = 0; t < map.seconds; t += 0.05, k++) { d.advance(t); d.press(Math.floor(random() * 4)); if (k % 2) d.strike(t); } d.advance(1e9); return d.shine; });
    want(hammer < 0.45, `hammering gets no star, got ${pc(hammer)}`);
    const shine = (o) => mean(30, (s) => dance(song, level, s, o).shine), beginner = shine({ spread: 0.09, wrong: 0.12, slow: 0.42 }), fair = shine({ spread: 0.05, wrong: 0.05, slow: 0.24 }), good = shine({ spread: 0.025, wrong: 0.02, slow: 0.16 });
    if (!level) want(beginner > 0.5, 'a beginner gets a star on the first level');
    want(good > 0.85 && good > fair && fair > beginner, 'better play earns more');
    console.log(`${song.id} level ${level}: ${rows.length} rows, ${arrows} arrows; beginner ${pc(beginner)}, fair ${pc(fair)}, good ${pc(good)}, hammering ${pc(hammer)}`);
  }
  want(size[0] < size[1] && size[1] < size[2], 'levels grow');
}
console.log(faults ? faults + ' faults' : 'all rules hold');
process.exit(faults ? 1 : 0);
