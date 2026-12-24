// Walks the stairs: `node check.mjs [quick]`. A good player looks three turns ahead and thinks of the next floors at every door,
// a common one sees this turn only and errs once in four, a beginner errs six times in ten. Proves also every thing alone at the bottom, and the way up.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts'), { begin, copy, over, turn, beat } = R;
let seed = 7; const roll = () => { seed = (seed * 48271) % 2147483647; return seed / 2147483647; }, quick = process.argv[2] === 'quick';
export const worth = (f) => { const e = over(f); if (e) return e === 'won' ? 500 + f.hp * 3 - f.turn : -500 - f.foes.reduce((n, o) => n + o.hp, 0); return f.hp * 1.6 - f.foes.reduce((n, o) => n + (o.hp > 0 ? o.hp + 3 + beat(o) * 0.8 - o.burn * 3 : 0), 0) + (f.horn ? 3 : 0); };
const ways = (f) => f.cards.flatMap((c, i) => c.down ? [] : [i]);
export function best(f, deep) { let b = -1e9, m = 0; for (const w of ways(f)) { const c = copy(f); turn(c, w); const v = deep > 1 && !over(c) ? best(c, deep - 1).v : worth(c); if (v > b) { b = v; m = w; } } return { v: b, m: m }; }
export function fight(f, deep, err) { while (!over(f)) { const w = ways(f); turn(f, roll() < err ? w[Math.floor(roll() * w.length)] : best(f, deep).m); } return over(f) === 'won'; }
const TYPE = { good: [3, 0], common: [1, 0.25], low: [1, 0.6] };
/** Every choice at a door is judged by the next floors, played plainly. */
function door(cards, hp, max, floor, who, said) {
  const all = []; cards.forEach((_, i) => R.sides(cards, i).forEach((s) => all.push([i, s])));
  if (who !== 'good') {
    // Whoever looks at the row only: leaves what is worth least now, gives to the better neighbour.
    if (roll() < TYPE[who][1]) return all[Math.floor(roll() * all.length)];
    const val = (c) => { const g = R.gives({ hp: hp, max: max, last: 0, horn: false }, { id: c.id, w: 1 }); return g.hit + g.all * 1.5 + g.block * 0.6 + g.heal * 0.8 + g.less + g.burn * 2 + g.thorns; };
    return all.map((o) => [o, -val(cards[o[0]]) + val(cards[o[0] + o[1]]) * 0.6]).sort((a, b) => b[1] - a[1])[0][0];
  }
  let b = -1e9, m = all[0];
  for (const o of all) { const left = R.leave(cards, ...o); let v = 0; for (let k = 1; k <= 3 && floor + k < 10; k++) for (const kind of said?.[floor + k] ? [said[floor + k]] : R.FLOORS[floor + k]) { const f = begin(kind, left.length > 6 && k === 3 ? left : left, Math.max(20, hp + 10), max); let n = 0; while (!over(f) && n++ < 40) turn(f, best(f, 1).m); v += (over(f) === 'won' ? 40 + f.hp : -f.foes.reduce((x, y) => x + y.hp, 0)) / R.FLOORS[floor + k].length / k; } if (v > b) { b = v; m = o; } }
  return m;
}
export function down(steps, who) {
  const [deep, err] = TYPE[who], max = R.health(steps), crowd = R.crowd(roll); let cards = R.deal(steps, roll), hp = max, again = true, turns = 0;
  for (let n = 0; n < 10; n++) {
    let f = begin(crowd[n], cards, hp, max), ok = fight(f, deep, err); turns += f.turn;
    if (!ok && again) { again = false; f = begin(crowd[n], cards, hp, max); ok = fight(f, deep, err); turns += f.turn; }
    if (!ok) return { floors: n, turns: turns };
    hp = Math.min(max, f.hp + R.HEAL); if (n < 9) cards = R.leave(cards, ...door(cards, hp, max, n, who, n >= 6 ? crowd : null));
  }
  return { floors: 10, turns: turns };
}
function up(who) {
  const [deep, err] = TYPE[who], max = R.health(8); const ids = R.IDS.filter((id) => !R.QUIET.includes(id)); let cards = [{ id: ids[Math.floor(roll() * ids.length)], w: 14, down: false }], hp = max, again = true;
  const crowd = R.crowd(roll).reverse();
  for (let n = 0; n < 10; n++) { let f = begin(crowd[n], cards, hp, max), ok = fight(f, deep, err); if (!ok && again) { again = false; f = begin(crowd[n], cards, hp, max); ok = fight(f, deep, err); } if (!ok) return n; hp = Math.min(max, f.hp + R.HEAL_UP); if (n < 9) { const [a, b] = R.offer(cards, roll); const need = cards.some((c) => R.skill(c.id).block || R.skill(c.id).heal); cards = R.take(cards, !need && (R.skill(b).block || R.skill(b).heal) ? b : a); } }
  return 10;
}
let bad = 0; const fault = (t) => { bad++; console.log('FAULT ' + t); };
for (const id of R.IDS) { const f = begin('you', [{ id: id, w: 10, down: false }], R.health(0), R.health(0)); while (!over(f)) turn(f, 0); if (over(f) !== 'won') fault(`${id} alone cannot reach the bottom: ${f.hp} against ${f.foes[0].hp}`); else if (!quick) console.log(id, 'alone', f.turn, 'turns, left', f.hp); }
const N = quick ? 30 : 150;
for (const steps of [0, 2, 4, 6, 8]) console.log('steps', steps, Object.keys(TYPE).map((who) => { let b = 0, s = 0, t = 0; for (let i = 0; i < N; i++) { const r = down(steps, who); b += r.floors === 10; s += r.floors; t += r.turns; } if (steps === 8 && b === 0) fault(who + ' never reaches the bottom'); return `${who} ${(b / N * 100).toFixed(0)} % ${(s / N).toFixed(1)} floors ${(t / N).toFixed(0)} turns`; }).join(' | '));
for (const who of Object.keys(TYPE)) { const trips = [], full = []; for (let i = 0; i < (quick ? 10 : 40); i++) { let steps = 0, bells = 0, n = 0, first = 0; while ((!first || steps < 8) && n < 60) { n++; const r = down(steps, who); if (r.floors === 10 && !first) first = n; bells += R.bells(r.floors, r.floors === 10); while (steps < 8 && bells >= R.STEPS[steps]) bells -= R.STEPS[steps++]; } trips.push(first || 99); full.push(n); } trips.sort((a, b) => a - b); full.sort((a, b) => a - b); if (trips.at(-1) > 60) fault(who + ' may never get there'); console.log(who, 'first at the bottom in trip', trips[trips.length >> 1], 'at most', trips.at(-1), '; stairs full after', full[full.length >> 1]); }
console.log('up', Object.keys(TYPE).map((who) => { let b = 0; for (let i = 0; i < N; i++) b += up(who) === 10; if (!b) fault(who + ' never gets up'); return `${who} ${(b / N * 100).toFixed(0)} %`; }).join(' | '));
// Lazy ways: always the leftmost card that is face up; always leave the first and give to the right.
{ let b = 0; for (let i = 0; i < N * 2; i++) { const max = R.health(8), crowd = R.crowd(roll); let cards = R.deal(8, roll), hp = max, n = 0; for (; n < 10; n++) { const f = begin(crowd[n], cards, hp, max); while (!over(f)) turn(f, ways(f)[0]); if (over(f) === 'lost') break; hp = Math.min(max, f.hp + 10); if (n < 9) cards = R.leave(cards, 0, 1); } b += n === 10; } console.log('without thinking, stairs full:', (b / N / 2 * 100).toFixed(0) + ' %'); if (b / N / 2 > 0.15) fault('not thinking is enough'); }
console.log(bad + ' faults');
