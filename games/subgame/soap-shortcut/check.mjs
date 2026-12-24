// Proves the film and all twenty-four sheets: node check.mjs
import { Film, filmOf, rings, APART } from './film.ts';
import { SHEETS } from './sheets.ts';
let bad = 0;
const say = (ok, text) => { if (!ok) bad++; console.log((ok ? 'ok   ' : 'FAIL ') + text); };
// A rectangle of eight by five has two shapes that stay: 16.66 and 18.86.
const at = [[0, 0], [8, 0], [0, 5], [8, 5]], all = new Set();
for (const pairs of [[[0, 2], [1, 3]], [[0, 1], [2, 3]]]) {
  const f = new Film(), p = at.map(([x, y]) => ({ x, y, peg: true })), a = { x: 4, y: 2.5, peg: false }, b = { x: 4.1, y: 2.6, peg: false };
  f.pegs = p; f.strips = pairs.flatMap(([i, j], k) => [{ a: p[i], b: k ? b : a }, { a: p[j], b: k ? b : a }]).concat([{ a, b }]);
  f.relax(4000, 1e-7); all.add(f.length.toFixed(2));
}
say(all.has('16.66') && all.has('18.86'), `rectangle 8 x 5: ${[...all].join(', ')}`);
SHEETS.forEach((s, i) => {
  const pegs = [...s.nailed, ...s.way], close = pegs.some((p, a) => pegs.some((q, b) => a < b && Math.hypot(p[0] - q[0], p[1] - q[1]) < APART)), f = filmOf(s.nailed, s.way), r = rings(f, s.bells);
  say(!close && r.every(Boolean), `${i + 1} ${s.name.zh}: ${r.map((v) => (v ? 'rings' : 'silent')).join(' ')}`);
  if (rings(filmOf(s.nailed, []), s.bells).every(Boolean)) say(false, `${i + 1} is solved before one starts`);
});
console.log(bad ? `${bad} faults` : 'all good');
process.exit(bad ? 1 : 0);
