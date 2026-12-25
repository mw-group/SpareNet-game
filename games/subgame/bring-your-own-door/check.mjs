// node --experimental-transform-types check.mjs [skill] [runs] : the program walks every house; prints time, walls, how often it was caught.
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, n) { try { return n(s, c); } catch (e) { if (s.startsWith('.')) return n(s + '.ts', c); throw e; } } });
import fs from 'node:fs';
const { House } = await import('./rules.ts'), H = await import('./house.ts'), { LEVELS, PUZZLES } = await import('./levels.ts'), { makePilot } = await import('./pilot.mjs'), pilot = makePilot(H);
const skill = +(process.argv[2] ?? 0.6), runs = +(process.argv[3] ?? 3), only = process.env.ONLY?.split(',').map(Number), dice = (s) => () => { s = (s * 16807 + 11) % 2147483647; return s / 2147483647; };
let bad = 0, min = 0, caughtAll = 0, purse = 0; const fits = [], M = (a) => a.sort((x, y) => x - y)[a.length >> 1];
for (let i = 0; i < LEVELS.length; i++) {
  if (only && !only.includes(i + 1)) continue; const l = LEVELS[i], T = [], C = [], F = [], Q = []; let lost = '';
  for (let n = 0; n < runs; n++) { const w = new House(l, fits.map((f) => f.id), i * 31 + n * 7 + 3), p = pilot(w, skill, dice(n * 97 + i + 5)); let tr = 0; while (!w.over && w.t < 600) { w.step(p()); if (process.env.TR && w.t > tr) { tr += +process.env.TR; const h = w.hero; console.log(w.t.toFixed(1), 'room', h.r.id, 'pos', h.r.pos, h.st, h.x.toFixed(1), h.y.toFixed(1), 'goal', w.goalNow(), 'door', w.door && [w.door.r.id, w.door.side], w.men.map((m) => m.st + m.r.id).join(' ')); } for (const e of w.told) if (process.env.TR && e.k !== 'jump') console.log('  ', w.t.toFixed(1), e.k, e.s ?? '', e.n); w.told.length = 0; } if (w.over !== 'won') { lost += 'x'; } T.push(w.t); C.push(w.caught); F.push(w.followed); Q.push(w.walls); }
  if (lost) bad++; min += M([...T]) / 60; caughtAll += M([...C]); purse += H.income(i) + 8 + 6 * M([...C]); const got = []; for (const f of H.FITS) if (!fits.includes(f) && f.cost <= purse) { purse -= f.cost; fits.push(f); got.push(f.id); break; } else if (!fits.includes(f)) break;
  console.log(`${Math.floor(i / 7) + 1}-${(i % 7) + 1}`, lost ? 'LOST ' + lost : 'ok', 'time', Math.round(M(T)), 'of', l.time, 'walls', M(Q), 'of', l.par, 'caught', M(C), 'followed', M(F), got.join(' '));
}
console.log(bad ? `${bad} HOUSES NOT PASSED` : 'all well', 'minutes', Math.round(min), 'caught', caughtAll, 'fits', fits.length);
const W = JSON.parse(fs.readFileSync(new URL('./ways.json', import.meta.url), 'utf8')); let solved = 0;
PUZZLES.forEach((l, i) => { const w = new House(l, [], 5), p = pilot(w, 1, dice(9)); w.script = W[i]; while (!w.over && w.t < 200) { w.step(p()); if (process.env.PZ == i + 1) for (const e of w.told) if (e.k !== 'jump') console.log(w.t.toFixed(1), e.k, e.s ?? '', e.n, 'room', w.hero.r.id, 'step', w.at, w.hero.x.toFixed(1), w.hero.y.toFixed(1)); w.told.length = 0; } if (w.over === 'won') solved++; else console.log('PUZZLE', i + 1, 'not solved: room', w.hero.r.id, 'step', w.at, JSON.stringify(W[i][w.at]), 'goal', w.goalNow(), 'x', w.hero.x.toFixed(1), w.hero.y.toFixed(1), 'door', w.door && [w.door.r.id, w.door.side], w.puts); });
console.log('puzzles solved', solved, 'of', PUZZLES.length);
