// node --experimental-strip-types games/subgame/seven-pieces/check-trips.mjs [runs]
// Three kinds of travellers walk all trips; the best packing of each place is searched, and no piece may be in all of them.
import * as R from './rules.ts';
const { PIECES, PLACES, OWNED, pack, dice, roll, walk, need, MANY } = R; let faults = 0; const bad = (t) => { faults++; console.log('FAULT', t); };
if ([22, 5, -5].map(need).join() !== '3,8,11') bad('need ' + [22, 5, -5].map(need));
if (PIECES.reduce((a, q) => a + q.price, 0) !== 324) bad('prices ' + PIECES.reduce((a, q) => a + q.price, 0));
const want = [[25, 24, 27, 25, 26, 24, 26, 26, 20, 26, 26, 23], [24, 23, 25, 24, 24, 22, 25, 23, 20, 20, 23, 19], [23, 19, 18, 18, 20, 16, 14, 17, 17, 13, 17, 15]], RUNS = Number(process.argv[2] ?? 4);
const guess = (p) => [...PLACES[p].sure, ...PLACES[p].maybe.map((m) => m[0])], all = Array.from({ length: MANY }, (_v, i) => i);
/** The expert buys what makes the coming trip better, the others what they can pay for. */
function shop(own, money, p, g) { const now = pack(p, false, own, guess(p), 30, g).value; for (let k = 0; k < 2; k++) { let best = null; for (const i of all) if (!own.includes(i) && PIECES[i].price <= money) { const v = pack(p, false, [...own, i], guess(p), 12, g).value - now + PIECES[i].price * 0.02; if (!best || v > best.v) best = { i, v }; } if (!best) break; own.push(best.i); money -= PIECES[best.i].price; } return money; }
function any(own, money, g) { for (let k = 0; k < 4; k++) { const l = all.filter((i) => !own.includes(i) && PIECES[i].price <= money); if (!l.length) break; const i = l[Math.floor(g() * l.length)]; own.push(i); money -= PIECES[i].price; } return money; }
const kinds = ['expert', 'usual', 'new'], tries = [90, 10, 0], part = [1, 0.5, 0.15];
for (let k = 0; k < 3; k++) {
  const sum = Array(12).fill(0), bag = Array(12).fill(0);
  for (let n = 0; n < RUNS; n++) {
    const g = dice(n * 77 + k), own = OWNED.slice(), take = k ? () => g() < part[k] : undefined; let money = 0;
    for (let p = 0; p < 12; p++) { const c = p ? pack(p, false, own, guess(p), tries[k], g) : { list: R.FIRST, coat: 14 }, v = walk(p, false, c.list, c.coat, roll(PLACES[p], g).days, take); sum[p] += v; money = k ? any(own, money + v, g) : shop(own, money + v, Math.min(11, p + 1), g); }
    for (let p = 0; p < 12; p++) { const c = pack(p, true, all, guess(p), tries[k], g); bag[p] += walk(p, true, c.list, c.coat, roll(PLACES[p], g).days, take); }
  }
  const a = sum.map((v) => v / RUNS); console.log(kinds[k].padEnd(7), a.map((v) => v.toFixed(0).padStart(3)).join(''), ' earned', a.reduce((x, y) => x + y, 0).toFixed(0), ' small bag', bag.map((v) => (v / RUNS).toFixed(0).padStart(3)).join('')); console.log('  table', want[k].map((v) => String(v).padStart(3)).join(''), ' more than 2 off:', a.filter((v, i) => Math.abs(v - want[k][i]) > 2.5).length);
}
const often = Array(MANY).fill(0), top = []; for (let p = 0; p < 12; p++) { let best = null; for (let s = 0; s < 3; s++) { const c = pack(p, false, all, guess(p), 200, dice(p * 9 + s)); if (!best || c.value > best.value) best = c; } top.push(best.value); for (const i of best.list) if (pack(p, false, all.filter((q) => q !== i), guess(p), 160, dice(p + i * 31)).value < best.value) often[i]++; }
console.log('best of each place', top.join(' ')); console.log('missed when left at home', often.join(' ')); often.forEach((n, i) => { if (n >= 10) bad(`piece ${i} in ${n} of 12`); });
console.log('with the first six', Array.from({ length: 6 }, (_v, p) => pack(p, false, OWNED, guess(p), 40, dice(p)).value).join(' '), '(table 25 21 17 15 22 17)');
console.log('without thick coats, places 9 12 6', [8, 11, 5].map((p) => pack(p, false, all.filter((i) => ![17, 18, 19].includes(i)), guess(p), 150, dice(p)).value).join(' '), '(table 22 22 same)');
const T = Date.now(); for (let s = 0; s < 5; s++) R.letter(s * 7 + 1); console.log('letters', Math.round((Date.now() - T) / 5), 'ms each'); console.log(faults ? faults + ' faults' : 'all right');
