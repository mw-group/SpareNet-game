// Plays every hill many times without a picture: can it be won, is it neither trivial nor unfair, is no water made or lost?
//   node check-hills.mjs [first] [last] [runs] [hardness]
import { Game, STEP } from './rules.ts';
import { MAPS } from './maps.ts';
import { Bot, PLAYERS } from './bot.mjs';

const [first = 1, last = MAPS.length, runs = 10, hard = 1] = process.argv.slice(2).map(Number);
export function play(level, nature, seed, hardness = 1, crowd = 1) {
  const g = new Game(MAPS[level], hardness, crowd, seed), bot = new Bot(nature, seed + 1);
  while (!g.result) { bot.act(g); g.step(); g.take(); if (g.time > 1500) throw new Error(`hill ${level + 1}: does not end, wave ${g.wave}, ${g.bugs.map((b) => b.bug + b.grip.toFixed(1))}`); }
  const { ledger: l } = g, off = l.start + l.in - l.out - l.drunk - l.used - g.held();
  if (Math.abs(off) > 1e-6) throw new Error(`hill ${level + 1}: ${off} water has come from nowhere`);
  return g;
}
for (let i = first - 1; i < last; i++) {
  const line = Object.entries(PLAYERS).map(([name, n]) => {
    const l = Array.from({ length: runs }, (_, k) => play(i, n, k + 1, hard)), won = l.filter((g) => g.result === 'won');
    return `${name} ${String(Math.round((won.length / runs) * 100)).padStart(3)}% ${(won.reduce((a, g) => a + g.stars, 0) / Math.max(1, won.length)).toFixed(1)}* w${(l.reduce((a, g) => a + g.wave + 1, 0) / runs).toFixed(1)}`;
  });
  const t = play(i, PLAYERS.good, 1, hard);
  console.log(`${String(i + 1).padStart(2)} ${line.join(' | ')} | ${Math.round(t.time)}s washed ${t.washed} beaten ${t.beaten}`);
}
