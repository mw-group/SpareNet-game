// node --experimental-transform-types --no-warnings check-nights.mjs [runs] : three kinds of players go through the ten nights.
import { NIGHTS, Night, EMPTY, PRICES, SPARE, LOST, pay, complete, think } from './rules.ts';
const runs = +(process.argv[2] ?? 12), KINDS = [['good', 160, 5, 10], ['usual', 50, 4, 40], ['new', 16, 3, 80]], only = process.argv[3];
for (const [name, many, deep, blind] of KINDS) { if (only && only !== name) continue; const tries = Array(10).fill(0), all = []; let steps = Array(10).fill(0), stuck = 0;
  for (let r = 0; r < runs; r++) { let coal = 0, nights = 0; const kit = { ...EMPTY }; for (let i = 0; i < 10; ) {
      for (let again = true; again; ) { again = false; const o = Object.entries(PRICES).map(([k, p]) => [k, p[kit[k]]]).filter(([, p]) => p && p <= coal).sort((a, b) => a[1] - b[1])[0]; if (o) { coal -= o[1]; kit[o[0]]++; again = true; } } kit.spareCandle = 0; if (complete(kit) && coal >= SPARE) { coal -= SPARE; kit.spareCandle = 1; }
      const n = new Night(NIGHTS[i], kit); while (!n.over) if (!n.act(think(n, many, deep, blind, Math.random))) n.act({ do: 'wait' }); tries[i]++; nights++; if (n.over > 0) { steps[i] += n.step; coal += pay(i, n.candles, n.wood); i++; } else coal += LOST; if (nights > 80) { stuck++; break; } } all.push(nights); }
  all.sort((a, b) => a - b); console.log(name, 'nights', all[runs >> 1], 'most', all.at(-1), 'stuck', stuck, 'tries', tries.map((t) => (t / runs).toFixed(1)).join(' '), 'steps', steps.map((t) => Math.round(t / runs)).join(' ')); }
