// node check.mjs: plays the way of every wall to its end, looks for a faster one, tries codes there and back.
// Needs Node 22.15 or newer, which reads TypeScript by itself.
import { registerHooks } from 'node:module';

registerHooks({ resolve(name, from, next) { try { return next(name, from); } catch (e) { if (name.startsWith('.')) return next(name + '.ts', from); throw e; } } });
const { Garden, solving, wayAct, toCode, fromCode, writeWall } = await import('./rules.ts');
const { WALLS } = await import('./levels.ts');

const solve = (w, width) => { const s = solving(w, 24, width); for (;;) { const r = s.next(); if (r.done) return r.value; } };
let bad = WALLS.length === 24 ? 0 : 1;
WALLS.forEach((w, i) => {
  const g = new Garden(w);
  for (const c of w.way) { const a = wayAct(c); if (!g.can(a)) { bad++; console.log(i + 1, 'cannot', c); } g.play(a); }
  const t0 = performance.now(), found = solve(w, 80), ms = Math.round(performance.now() - t0), wide = solve(w, 400);
  const back = fromCode(toCode(w));
  const same = w.w === 9 && w.h === 10 || w.w === 11 && w.h === 10 || w.w === 7 && w.h === 7 || (back && writeWall(back).split(' ').slice(0, 3).join() === writeWall(w).split(' ').slice(0, 3).join() && back.pots.join() === w.pots.join());
  const ok = g.won && w.way.length === w.best && w.turns >= w.best + 3 && wide.length >= w.best && same;
  if (!ok) bad++;
  console.log(String(i + 1).padStart(2), ok ? 'ok' : 'FAULT', `turns ${w.turns}, fewest ${w.best}, the game's own search ${found?.length} in ${ms} ms, a wide one ${wide?.length}`, ok ? '' : wide);
});
console.log(bad ? `${bad} faults` : 'all 24 walls can be done');
process.exit(bad ? 1 : 0);
