// Proves the fifty doors: how many looks get in, that every friend can, that the first three guests teach something and that three cards can be laid.
// node games/subgame/dress-code/check-doors.mjs
import * as R from './rules.ts';
const TABLE = [[75, [75, 75, 75]], [80, [80, 80, 80]], [33, [33, 33, 33]], [17, [17, 17, 17]], [69, [83, 83, 69]], [80, [80, 80, 80]], [25, [25, 25, 25]], [67, [67, 67, 67]], [17, [17, 17, 17]], [33, [33, 33, 33]], [31, [31, 31, 17]], [33, [33, 33, 33]], [40, [40, 40, 40]], [50, [50, 50, 50]], [69, [69, 69, 69]], [95, [75, 80, 95]], [75, [67, 67, 75]], [81, [75, 75, 81]], [73, [67, 67, 20]], [76, [20, 20, 69]], [35, [35, 35, 35]], [80, [20, 75, 75]], [83, [83, 83, 83]], [60, [60, 33, 60]], [22, [33, 33, 33]], [96, [75, 75, 96]], [56, [33, 33, 33]], [44, [67, 67, 67]], [42, [83, 42, 42]], [65, [65, 65, 65]], [78, [33, 78, 78]], [92, [67, 75, 75]], [14, [14, 14, 6]], [41, [41, 35, 41]], [45, [45, 56, 56]], [78, [78, 78, 78]], [79, [79, 79, 79]], [38, [80, 38, 38]], [55, [50, 50, 50]], [42, [42, 50, 67]], [50, [50, 50, 50]], [56, [67, 67, 69]], [7, [40, 40, 17]], [32, [25, 27, 32]], [52, [56, 62, 62]], [12, [12, 8, 7]], [18, [11, 10, 24]], [21, [33, 33, 25]], [63, [27, 58, 63]], [23, [41, 38, 35]]];
let bad = 0, sum = 0, tries = 0; const say = [];
R.NIGHTS.forEach((n, i) => {
  const w = Math.round(R.share(n.rules) * 100), p = n.friends.map((f) => { const c = R.could(f); return Math.round((c.filter((o) => R.lets(n.rules, o)).length / c.length) * 100); }), says = [];
  if (Math.abs(w - TABLE[i][0]) > 1) says.push(`share ${w}, table ${TABLE[i][0]}`); p.forEach((v, j) => { if (Math.abs(v - TABLE[i][1][j]) > 1) says.push(`friend ${n.friends[j]}: ${v}, table ${TABLE[i][1][j]}`); if (!v) says.push('friend cannot get in'); });
  let need = 0; const T = 12;
  for (let t = 0; t < T; t++) {
    const roll = R.dice(i * 977 + t * 31 + 1), seen = R.opening(n.rules, roll, i === 0); if (!seen.some((g) => g.ok) || seen.every((g) => g.ok)) says.push('first three all the same'); if (R.apart(seen[0].look, seen[1].look).length !== 1) says.push('no pair with one difference');
    const c = R.cards(n.rules, seen, roll); if (c.length !== 3) says.push('only ' + c.length + ' cards');
    // Guests until only the true card is left, for somebody who forgets nothing.
    let k = 3; const open = () => c.filter((h) => seen.every((g) => R.lets(h, g.look) === g.ok)).length; while (open() > 1 && k < 20) { const o = R.next(n.rules, seen, roll); seen.push({ look: o, ok: R.lets(n.rules, o), who: 0 }); k++; } need += k;
  }
  sum += need / T; tries++; if (says.length) { bad++; console.log(i + 1, [...new Set(says)].join('; ')); } say.push((need / T).toFixed(1));
});
console.log('guests until two of the three cards are ruled out:', say.join(' ')); console.log('on average', (sum / tries).toFixed(1));
let codes = 0; for (let a = 1; a <= 40; a++) for (let b = 0; b <= 40; b++) { const r = b ? [a, b] : [a], c = R.toCode(r), q = R.fromCode(c); if (!q || q.join() !== r.join()) { bad++; } codes++; } console.log(codes, 'codes', R.toCode([1]), R.toCode([40, 40]));
console.log(bad ? bad + ' FAULTS' : 'all right'); process.exit(bad ? 1 : 0);
