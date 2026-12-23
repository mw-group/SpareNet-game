#!/usr/bin/env node
// Which deals can be won? Looks for a way with all cards known and plays every one through the rules of the game.
//
//   node games/subgame/spider/check-deals.mjs [last deal] [first deal] [widths, as 12,60]   a report
//   node games/subgame/spider/check-deals.mjs 300 --write                                   also writes deals.ts

import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';

registerHooks({ resolve: (name, context, next) => next(/^\.\/[\w-]+$/.test(name) ? name + '.ts' : name, context) });
const { deal, play, allowed, won } = await import('./rules.ts');
const { Solver } = await import('./solve.ts');

const args = process.argv.slice(2).filter((a) => a !== '--write'), write = process.argv.includes('--write');
const upTo = Number(args[0] ?? 40), first = Number(args[1] ?? 1), widths = args[2]?.split(',').map(Number) ?? [12, 60, 250];
const good = {};

for (const suits of [1, 2, 4]) {
  const began = Date.now(), list = (good[suits] = []);
  let slow = 0, moves = 0;
  for (let n = first; n <= upTo; n++) {
    const t = performance.now(), solver = new Solver(deal(n, suits), widths);
    while (!solver.verdict) solver.run(5000);
    slow = Math.max(slow, performance.now() - t);
    if (solver.verdict !== 'yes') continue;
    list.push(n);
    let s = deal(n, suits);
    const path = solver.path();
    for (const m of path) {
      if (!allowed(s, m)) throw new Error(`deal ${n}, ${suits} suits: the solution makes a move that is not allowed: ${m}`);
      s = play(s, m);
    }
    if (!won(s)) throw new Error(`deal ${n}, ${suits} suits: the solution does not end the game`);
    moves += path.length;
  }
  const all = upTo - first + 1;
  console.log(`${suits} suits: ${all} deals, a way to win found for ${list.length} (${((100 * list.length) / all).toFixed(1)}%); ${((Date.now() - began) / all).toFixed(0)} ms each, slowest ${slow.toFixed(0)} ms, ${(moves / Math.max(1, list.length)).toFixed(0)} moves`);
}

if (write) {
  // One bit a deal, four deals a letter from A to P.
  const pack = (list) => { let out = ''; for (let i = 1; i <= upTo; i += 4) out += String.fromCharCode(65 + [0, 1, 2, 3].reduce((v, k) => v + (list.includes(i + k) ? 1 << k : 0), 0)); return out; };
  const lines = (text) => text.match(/.{1,150}/g).map((l) => `'${l}'`).join(' +\n    ');
  writeFileSync(new URL('./deals.ts', import.meta.url), `// Written by check-deals.mjs: for which of the first ${upTo} deals a way to win is known. One bit each, four deals a letter.\n\nexport const DEALS = ${upTo};\nconst GOOD: Record<number, string> = {\n${[1, 2, 4].map((n) => `  ${n}: ${lines(pack(good[n]))},`).join('\n')}\n};\n
/** 'yes' when a way to win deal \`n\` with so many suits is known. */
export function known(n: number, suits: number): 'yes' | 'unknown' {
  return n > 0 && n <= DEALS && ((GOOD[suits].charCodeAt((n - 1) >> 2) - 65) >> ((n - 1) & 3)) & 1 ? 'yes' : 'unknown';
}
`);
}
