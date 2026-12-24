// Proves the 30 shops: node games/subgame/boxes-in-boxes/check-levels.mjs.
// Every shop can be finished in the number of steps and torn seals written in its line, both at once.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, context, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, context) });
const R = await import('./rules.ts'), { LEVELS } = await import('./levels.ts');

let bad = 0;
const fail = (...t) => { bad++; console.log('FAULT', ...t); };
LEVELS.forEach((l, i) => {
  const a = R.solve(l, R.begin(l)), b = R.solve(l, R.begin(l), 0);
  if (!a) return fail(i + 1, 'cannot be finished');
  if (a.steps !== l.steps || b.steps !== l.steps || a.seals !== l.seals) fail(i + 1, 'table', l.steps, l.seals, 'found', a.steps, a.seals, 'fewest steps', b.steps);
  const back = R.decode(R.encode(l));
  if (!back || JSON.stringify(back.asks) !== JSON.stringify(l.asks)) fail(i + 1, 'code');
});
let slow = 0; const kinds = [];
for (let d = 0; d < 60; d++) { const t = Date.now(), l = R.daily(20800 + d); slow = Math.max(slow, Date.now() - t); kinds.push(l.steps + '/' + l.seals); if (JSON.stringify(R.daily(20800 + d)) !== JSON.stringify(l)) fail('day', d); }
console.log('60 daily shops (steps/seals):', kinds.join(' '), '- slowest', slow, 'ms');
console.log(bad ? bad + ' faults' : '30 shops, 0 faults');
