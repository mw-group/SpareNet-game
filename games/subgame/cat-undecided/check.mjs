// Proves the whole street: node --experimental-strip-types check.mjs
// Every house can be done in the questions it gives, whatever the cat says; the best lines of the prompt's table (lines.json) go exactly as written there; codes go there and back.
import { readFileSync } from 'node:fs';
import { all, fromCode, finish, Mind, rooms, size, toCode } from './rules.ts';
import { bribe, BRIBES, HOUSES, LIVES, SNEEZE } from './houses.ts';
const lines = JSON.parse(readFileSync(new URL('lines.json', import.meta.url), 'utf8')); let bad = 0; const wrong = (...a) => { bad++; console.log('WRONG', ...a); };
const first = [];
HOUSES.forEach((h, n) => {
  const t = performance.now(), mind = new Mind(h), need = mind.need(all(h), 0, 0);
  if (need !== h.ask - (n < 2 ? 1 : 0)) wrong(n + 1, 'needs', need, 'gives', h.ask);
  let m = all(h), used = 0, asked = 0;
  for (const [kind, yes, left, then] of lines[n]) {
    const c = h.cards.findIndex((q) => q.kind === kind), says = mind.answer(m, used, asked, c), s = mind.sides(m, used, asked, c);
    if (says !== !!yes) wrong(n + 1, 'answer', asked + 1, says, 'rooms', rooms(m).map((r) => r + 1).join(' '));
    m = yes ? s.yes : s.no; if (m !== left) wrong(n + 1, 'rooms left', asked + 1);
    asked++; used |= 1 << c; m = mind.after(m, asked); if (m !== then) wrong(n + 1, 'rooms after the door', asked);
  }
  if (size(m) !== 1 || asked !== need) wrong(n + 1, 'line does not end', asked);
  const slips = h.slips.length; if ((slips === 0) !== (LIVES[n] < 3) || (slips === 2) !== (LIVES[n] === 4)) wrong(n + 1, 'lives');
  for (const [a, b] of h.doors) if (!(b - a === h.cols || (b - a === 1 && b % h.cols))) wrong(n + 1, 'door', a, b);
  first.push(mind.good(all(h), 0, 0, h.ask).length + (SNEEZE.includes(n) ? '*' : '') + ':' + Math.round(performance.now() - t) + 'ms');
});
const own = finish({ ...HOUSES[2], cards: [...HOUSES[2].cards].sort((a, b) => a.kind - b.kind), ask: 0 });
if (!own || toCode(fromCode(toCode(own))) !== toCode(own)) wrong('code', JSON.stringify(own), own && JSON.stringify(fromCode(toCode(own))));
let paid = 0; for (let i = 0; i < BRIBES; i++) paid += bribe(i);
console.log('right first cards:time', first.join(' '), '| fish 72, all bribes', paid, '| code', own && toCode(own));
console.log(bad ? bad + ' wrong' : '24 houses all right');
