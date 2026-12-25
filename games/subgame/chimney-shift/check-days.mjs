// node --experimental-transform-types --no-warnings check-days.mjs [runs] [kind]: thirty days with three kinds of players.
import { Day, Self, advise, dayRules, EMPTY, PRICES, helpersAt, keep } from './rules.ts';
const runs = +(process.argv[2] ?? 10), only = process.argv[3];
for (const [name, sharp, wise] of [['good', 0.95, 0.9], ['usual', 0.7, 0.65], ['new', 0.42, 0.4]]) { if (only && only !== name) continue; const all = [], tries = Array(30).fill(0), fed = Array(30).fill(0), last = [];
  for (let r = 0; r < runs; r++) { let f = 0, n = 0, left = 0; const kit = { ...EMPTY }; for (let d = 1; d <= 30 && n < 120; ) {
      for (let again = true; again; ) { again = false; const ks = ['crop', 'down', 'wing'].sort((a, b) => kit[a] - kit[b]); if (kit[ks[0]] < 4 && f >= PRICES[kit[ks[0]]]) { f -= PRICES[kit[ks[0]]]; kit[ks[0]]++; again = true; } }
      const h = helpersAt(d), day = new Day(dayRules(d, h.length ? h[Math.floor(Math.random() * h.length)] : -1), kit, Math.random, left), s = [new Self(day, 0, sharp, Math.random), new Self(day, 1, sharp, Math.random, 0.7)]; let wait = 2;
      while (!day.over) { s[0].step(); s[1].step(); day.step(1 / 20); if (!day.flying && day.meet <= 0 && !day.smoke && day.t < day.long - 8) { wait -= 1 / 20; if (wait <= 0) { wait = 2 + (1 - wise) * 2; const a = advise(day); let p = a.place; if (Math.random() > wise) { const o = [0, 1, 2, 3].filter((q) => day.open(q)); p = o[Math.floor(Math.random() * o.length)]; } day.leave(a.pair ? [0, 1] : [a.side], p); } } day.notes.length = 0; }
      n++; tries[d - 1]++; fed[d - 1] += day.fed; f += day.feathers; if (day.enough) { d++; left = 0; } else left = keep(day.fed); } all.push(n); last.push(kit.crop + kit.wing + kit.down + ':' + f); }
  all.sort((a, b) => a - b); console.log(name, 'days', all[runs >> 1], 'most', all.at(-1), 'kit', last[0], '\n tries', tries.map((t) => (t / runs).toFixed(1)).join(' '), '\n fed  ', fed.map((t, i) => (t / tries[i]).toFixed(0)).join(' ')); }
