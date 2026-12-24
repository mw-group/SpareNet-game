// Plays the whole game with four kinds of people: node --experimental-strip-types check-pots.mjs [runs]
import { POTS, POND, MARKED, NET, SPOONS, START, cook, scoop, half, right, pay, few, unlucky, BORDER } from './rules.ts';
const runs = +(process.argv[2] ?? 400);
const kinds = { good: { sure: 1.35, stir: 0.97, wall: 0.95, hours: 1 }, usual: { sure: 1, stir: 0.75, wall: 0.7, hours: 0.75 }, new: { sure: 0.65, stir: 0.45, wall: 0.4, hours: 0.4 }, 'one spoon': { sure: 0, stir: 0, wall: 0, hours: 0 } };
const med = (l) => l.sort((a, b) => a - b)[l.length >> 1];
for (const [name, K] of Object.entries(kinds)) {
  const asks = [], left = [], per = Array(12).fill(0), spoonsAt = Array(12).fill(0), sp = [], ladle = Array(12).fill(0);
  for (let r = 0; r < runs; r++) {
    let coins = START, tool = 0, row = 0, n = 0;
    for (let no = 0; no < 12; no++) {
      while (tool < 5 && coins >= SPOONS[tool + 1].price + (tool ? 10 : 0)) coins -= SPOONS[++tool].price; ladle[no] += SPOONS[tool].size;
      for (const ask of [0, 1]) for (let tries = 0; ; tries++) {
        n++; per[no]++; const pot = cook(no, ask, Math.random), R = POTS[no], learn = 1 + tries * 0.5; let seen = [], cost = 0;
        if (pot.sunk && Math.random() < K.stir * learn) { pot.sunk = false; cost += R.cost; } if (pot.stuck && Math.random() < K.wall * learn) { pot.stuck = false; cost += R.cost; }
        const round = Math.random() < K.hours * learn, size = no === POND ? NET : SPOONS[tool].size;
        for (let i = 0; i < R.max; i++) {
          seen.push(...scoop(pot, size, 0.65 + Math.random() * 0.3, 0, round ? i % 3 : 1, Math.random)); cost += R.cost; if (K.sure === 0) break; if (pot.hours.length && round && i % 3 !== 2) continue;
          const m = seen.length, a = seen.filter((q) => q === 0).length / m, h = half(m) / 100;
          if (no === POND ? (ask ? m >= 90 * K.sure : Math.abs(a - MARKED / BORDER) > h * 0.6 * K.sure) : ask ? h * 100 * K.sure <= R.gap : Math.abs(a - 0.5) >= h * 0.75 * K.sure) break;
        }
        const m = seen.length, a = seen.filter((q) => q === 0).length / m; spoonsAt[no] += m / size;
        const ans = no === POND ? (ask ? MARKED / Math.max(0.05, a) : MARKED / Math.max(0.01, a) > BORDER ? 1 : 0) : ask ? a * 100 : a >= 0.5 ? 0 : 1, ok = right(pot, ask, ans); coins = Math.max(0, coins - cost);
        if (ok) { coins += pay(no, tries, row); if (!tries) row++; break; } row = 0; if (tries > 30) break;
      }
    }
    asks.push(n); left.push(coins); sp.push(SPOONS[tool].size);
  }
  console.log(name.padEnd(10), 'guests asked', med(asks), 'max', Math.max(...asks), 'coins left', med(left), 'spoon', med(sp)); console.log('   per pot', per.map((x) => (x / runs).toFixed(1)).join(' ')); console.log('   spoons ', spoonsAt.map((x, i) => (x / per[i]).toFixed(1)).join(' ')); console.log('   beans  ', ladle.map((x) => (x / runs).toFixed(0)).join(' '));
}
