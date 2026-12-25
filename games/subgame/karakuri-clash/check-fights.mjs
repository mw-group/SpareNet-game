#!/usr/bin/env node
// Let the computer play against itself, without pictures, to see whether the four are about equally strong and
// whether a better player really wins more.
//
//   node games/subgame/karakuri-clash/check-fights.mjs [fights per pair] [level 0-4]

import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, context, next) => next(/^\.\/\w+$/.test(name) ? name + '.ts' : name, context) });
const { Fight } = await import('./rules.ts');
const { Brain } = await import('./ai.ts');
const { ORDER, learn } = await import('./fighters.ts');
const { default: ladder } = await import('./content/ladder.ts');
learn((await import('./content/fighters.ts')).default);
// Three weaker computers, only to see whether the better one really wins more; the game has the last two.
const SKILLS = [
  { late: 30, guard: 0.1, height: 0.5, punish: 0.1, chain: 0.05, antiAir: 0.05, drive: 0.3, think: 44, breaks: 0, super: 0.05 },
  { late: 24, guard: 0.3, height: 0.65, punish: 0.25, chain: 0.25, antiAir: 0.2, drive: 0.45, think: 34, breaks: 0.1, super: 0.2 },
  { late: 19, guard: 0.5, height: 0.8, punish: 0.45, chain: 0.5, antiAir: 0.4, drive: 0.6, think: 26, breaks: 0.25, super: 0.45 },
  ladder[0].skill, ladder[3].skill,
];

const runs = Number(process.argv[2] ?? 60), level = Number(process.argv[3] ?? 3);
const use = {}, dealt = {};
const sum = { frames: 0, rounds: 0, times: 0, ko: 0, combo: 0, supers: 0, breaks: 0 };

function play(a, b, la, lb, seed, count = false) {
  const fight = new Fight(a, b), brains = [new Brain(SKILLS[la], seed * 7 + 1), new Brain(SKILLS[lb], seed * 13 + 5)];
  for (let i = 0; i < 40000 && fight.phase !== 'over'; i++) {
    fight.step(brains[0].keys(fight, 0), brains[1].keys(fight, 1));
    for (const g of fight.figs) if (!Number.isFinite(g.x + g.y + g.hp) || g.y < 0 || Math.abs(g.x) > 600) throw new Error(`${a}-${b} seed ${seed}: broken state ${fight.mark()}`);
    if (Math.abs(fight.figs[0].x - fight.figs[1].x) > 830) throw new Error(`too far apart: ${fight.mark()}`);
    if (count) for (const e of fight.events) {
      const g = fight.figs[e.side], key = g?.def.id, name = e.move && Object.keys(g.def.moves).find((n) => g.def.moves[n] === e.move);
      if (e.kind === 'swing' || e.kind === 'throw' || e.kind === 'super') (use[key] ??= {})[name] = (use[key][name] ?? 0) + 1;
      if (e.kind === 'hit' || e.kind === 'slam') { (dealt[key] ??= {})[name] = (dealt[key][name] ?? 0) + 1; sum.combo = Math.max(sum.combo, e.combo ?? 0); }
      if (e.kind === 'ko') sum.ko++; if (e.kind === 'time') sum.times++; if (e.kind === 'super') sum.supers++; if (e.kind === 'break') sum.breaks++;
    }
  }
  if (fight.phase !== 'over') throw new Error(`${a}-${b} seed ${seed}: never ended, ${fight.mark()}`);
  if (count) { sum.frames += fight.frame; sum.rounds += fight.round; }
  return { winner: fight.winner, mark: fight.mark() };
}

// The same seeds must give the same fight.
for (let s = 0; s < 8; s++) { const a = play('sao', 'hibana', 3, 4, s).mark, b = play('sao', 'hibana', 3, 4, s).mark; if (a !== b) throw new Error('two runs of one fight differ'); }

const total = {};
console.log(`level ${level + 1}, ${runs} fights a pair: wins of the row against the column in %`);
console.log(' '.repeat(10) + ORDER.map((n) => n.padStart(9)).join(''));
for (const a of ORDER) {
  let line = a.padEnd(10);
  for (const b of ORDER) {
    let won = 0;
    for (let s = 0; s < runs; s++) { const flip = s % 2 === 1, r = play(flip ? b : a, flip ? a : b, level, level, s + 1, true).winner; won += r === 2 ? 0.5 : r === (flip ? 1 : 0) ? 1 : 0; }
    const p = Math.round((won / runs) * 100);
    if (a !== b) total[a] = (total[a] ?? 0) + p / 3;
    line += String(p).padStart(9);
  }
  console.log(line + `   all ${Math.round(total[a])}`);
}
let left = 0;
for (let s = 0; s < runs * 4; s++) { const n = ORDER[s % 4]; left += play(n, n, level, level, s + 99).winner === 0 ? 1 : 0; }
console.log(`left side wins ${Math.round((left / runs / 4) * 100)}% of equal fights`);
console.log('stronger computer against the next weaker one: ' + SKILLS.slice(1).map((_, i) => { let w = 0; for (let s = 0; s < runs; s++) w += play(ORDER[s % 4], ORDER[(s >> 2) % 4], i + 1, i, s + 7).winner === 0 ? 1 : 0; return `${i + 2}>${i + 1} ${Math.round((w / runs) * 100)}%`; }).join('  '));
console.log(`round ${(sum.frames / sum.rounds / 60).toFixed(0)} s, by time ${Math.round((sum.times / sum.rounds) * 100)}%, longest combo ${sum.combo}, supers a fight ${(sum.supers / runs / 16).toFixed(1)}`);
if (process.argv[4]) for (const n of ORDER) console.log(n, Object.entries(use[n]).map(([m, c]) => `${m} ${c}/${dealt[n]?.[m] ?? 0}`).join('  '));
