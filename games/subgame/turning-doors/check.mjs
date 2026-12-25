// node --experimental-strip-types check.mjs: works out all fourteen houses to the end and looks through the texts.
import { BEST, Builder, Butler, caught, dice, folk, FOLK, HOUSES, moves, net, play, ROUNDS, start } from './rules.ts';
import { PEOPLE, SHOE, WORDS } from './words.ts';
let bad = 0; const fault = (t) => { bad++; console.log('FAULT', t); };
const all = [...Object.entries(WORDS), ...Object.entries(SHOE), ...PEOPLE.flatMap((p, i) => Object.entries(p).map(([k, v]) => [`${i} ${k}`, v]))]; for (const [k, l] of all) if (l.length !== 3 || l.some((t) => !t.trim())) fault('text ' + k);
if (HOUSES.length !== 14 || FOLK.length !== 14 || PEOPLE.length !== 15) fault('numbers');
HOUSES.forEach((h, i) => {
  const n = net(h), b = new Butler(n), s = start(h); b.work(60000); if (b.value(s) !== BEST[i]) fault(`house ${i + 1}: ${b.value(s)} instead of ${BEST[i]}`);
  // Two who never err end exactly in that round; somebody from the hotel only ever makes moves that are allowed.
  let q = s, r = 1; const roll = dice(i + 1); while (r <= ROUNDS) { q = play(q, b.best(q, roll)); if (caught(q)) break; q = play(q, b.best(q, roll)); r++; } if (r !== BEST[i]) fault(`house ${i + 1}: played ${r}`);
  for (let g = 0; g < 20; g++) { let p = s; const was = [null, null]; for (let k = 0; k < 24 && !caught(p); k++) { const m = folk(n, p, i, was[p.turn], roll); if (!moves(n, p).some((v) => v.to === m.to && v.by === m.by)) fault(`house ${i + 1}: step not allowed`); was[p.turn] = p.at[p.turn]; p = play(p, m); } }
});
for (let i = 0; i < 5; i++) { const b = new Builder(i * 77 + 1); if (!b.work(20000) || b.best < 4 || b.best > 8) fault('built house ' + i); }
console.log(bad ? bad + ' faults' : 'all good');
