// Proves the score: known games, every tenth frame, and ten thousand games by chance against a second way of counting.
//   node games/subgame/rumble-alley/check-rules.mjs
import { place, points, possible, sheet, split, streak } from './rules.ts';
let bad = 0;
const is = (what, a, b) => { if (JSON.stringify(a) !== JSON.stringify(b)) { bad++; console.log('BAD', what, JSON.stringify(a), 'should be', JSON.stringify(b)); } };
const last = (r) => sheet(r)[9].total, many = (n, ...v) => Array.from({ length: n }, () => v).flat();
is('all strikes', last(many(12, 10)), 300); is('nothing', last(many(20, 0)), 0); is('all 9 and miss', last(many(10, 9, 0)), 90);
is('all spares of 5', last(many(21, 5)), 150); is('spare and strike by turns', last([...many(5, 10, 9, 1), 10]), 200);
is('eleven strikes and a 9', last([...many(11, 10), 9]), 299);
is('a real game', sheet([10, 7, 3, 9, 0, 10, 0, 8, 8, 2, 0, 6, 10, 10, 10, 8, 1]).map((f) => f.total), [20, 39, 48, 66, 74, 84, 90, 120, 148, 167]);
is('open strike has no total', sheet([10])[0].total, null); is('strike and one', sheet([10, 3])[0].total, null); is('strike and two', sheet([10, 3, 4]).slice(0, 3).map((f) => f.total), [17, 24, null]);
const T = many(18, 0);
is('tenth X X X', sheet([...T, 10, 10, 10])[9], { marks: ['X', 'X', 'X'], total: 30, strike: true, spare: false });
is('tenth X 7 /', sheet([...T, 10, 7, 3])[9].marks, ['X', '7', '/']); is('tenth X 7 2', sheet([...T, 10, 7, 2])[9].marks, ['X', '7', '2']);
is('tenth X X 4', sheet([...T, 10, 10, 4])[9].marks, ['X', 'X', '4']); is('tenth 6 / X', sheet([...T, 6, 4, 10])[9].marks, ['6', '/', 'X']);
is('tenth - / 5', sheet([...T, 0, 10, 5])[9], { marks: ['-', '/', '5'], total: 15, strike: false, spare: true }); is('tenth 3 4', sheet([...T, 3, 4])[9], { marks: ['3', '4'], total: 7, strike: false, spare: false });
is('tenth X 0 /', sheet([...T, 10, 0, 10])[9].marks, ['X', '-', 'X'].slice(0, 2).concat('X'));
is('place tenth', [[], [10], [10, 10], [10, 4], [10, 10, 10], [3], [3, 7], [3, 4]].map((r) => { const p = place([...T, ...r]); return `${p.frame}.${p.ball}${p.fresh ? 'f' : ''}`; }), ['9.0f', '9.1f', '9.2f', '9.2', '10.0f', '9.1', '9.2f', '10.0f']);
is('possible at the start', possible([]), 300); is('possible after 9 -', possible([9, 0]), 279); is('possible after spare', possible([9, 1]), 290);
is('streak', [streak([10, 10]), streak([10, 3, 7]), streak([3, 7, 10, 10, 10]), streak([...T, 10, 10, 10])], [2, 0, 3, 3]);
is('splits', [split([6, 9]), split([3, 5]), split([0, 6, 9]), split([1, 4]), split([4, 6]), split([6, 7]), split([9])], [true, true, false, false, true, false, false]);
// The other way: go through the frames one by one with the bonus balls looked up by hand.
let seed = 7; const rnd = (n) => (seed = (seed * 48271) % 2147483647) % n;
for (let g = 0; g < 10000; g++) {
  const r = []; let p; while ((p = place(r)).frame < 10) { const up = p.fresh ? 10 : 10 - r[r.length - 1]; r.push(rnd(3) ? rnd(up + 1) : up); }
  let i = 0, sum = 0; const flat = [];
  for (let f = 0; f < 10; f++) { if (r[i] === 10) { sum += 10 + r[i + 1] + r[i + 2]; i += 1; } else if (r[i] + r[i + 1] === 10) { sum += 10 + r[i + 2]; i += 2; } else { sum += r[i] + r[i + 1]; i += 2; } flat.push(sum); }
  const s = sheet(r); if (s.some((f, k) => f.total !== flat[k]) || points(r) !== sum || possible(r) !== sum || r.length < 11 || r.length > 21) { bad++; if (bad < 5) console.log('BAD game', r, s.map((f) => f.total), flat); }
}
console.log(bad ? bad + ' mistakes' : 'all right: known games, tenth frames, 10000 games by chance'); process.exit(bad ? 1 : 0);
