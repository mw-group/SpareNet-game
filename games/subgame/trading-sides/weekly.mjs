// Makes the boards of the week and tries each: node weekly.mjs <how many> <seed> prints rows for weekly.ts
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts');
const [many, seed] = process.argv.slice(2).map(Number), rnd = R.dice(seed), pick = (l) => l[Math.floor(rnd() * l.length)], shuffle = (l) => { for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };
const name = (i) => 'ABCDEF'[i % 6] + (Math.floor(i / 6) + 1);
let done = 0;
while (done < many) {
  const big = shuffle(['T', 'H', 'E', 'C', 'T', 'H', 'E']).slice(0, 4), row = shuffle(['J', ...big, rnd() < 0.3 ? 'S' : '.']).join(''), second = shuffle([...'SSSS', rnd() < 0.4 ? 'S' : '.', '.']).join('');
  const third = shuffle([12, 13, 14, 15, 16, 17]), mines = third.slice(0, rnd() < 0.45 ? 2 : 1), stones = third.slice(2, 2 + pick([0, 0, 1, 2]));
  const text = `${row}|${second}|${mines.map(name).join(' ')}|${stones.map(name).join(' ')}`, q = { home: row, second, mines, stones, deep: 2, more: 0 };
  let a = 0, b = 0, n = 0; const test = (k) => { for (let i = 0; i < k; i++) { const g = R.start(q, 0); while (!R.over(g)) R.play(g, R.answer(g, 2, 0.15, rnd)); const d = g.coins[0] - g.coins[1]; if (d > 0) a++; if (d < 0) b++; n++; } return Math.abs(a - b) / n; };
  if (test(60) > 0.2 || test(140) > 0.1) continue;
  console.log(`'${text}',`); done++;
}
