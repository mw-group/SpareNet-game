#!/usr/bin/env node
// Which deals can be won? Solves them with all cards known and plays every solution through the rules of the game.
//
//   node games/subgame/klondike/check-deals.mjs [last deal] [first deal] [positions per round]   a report
//   node games/subgame/klondike/check-deals.mjs 3000 --write                                     also writes deals.ts

import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';

registerHooks({ resolve: (name, context, next) => next(/^\.\/[\w-]+$/.test(name) ? name + '.ts' : name, context) });
const { deal, play, allowed, won } = await import('./rules.ts');
const { Solver } = await import('./solve.ts');

const args = process.argv.slice(2).filter((a) => a !== '--write'), write = process.argv.includes('--write');
const upTo = Number(args[0] ?? 200), first = Number(args[1] ?? 1), limit = Number(args[2] ?? 60000);
const marks = { 1: [], 3: [] };

for (const step of [1, 3]) {
  const sum = { yes: 0, no: 0, unknown: 0 }, began = Date.now();
  let slow = 0, moves = 0;
  for (let n = first; n <= upTo; n++) {
    const t = performance.now(), solver = new Solver(deal(n), step, limit, 6);
    while (!solver.verdict) solver.run(5000);
    slow = Math.max(slow, performance.now() - t);
    sum[solver.verdict]++;
    marks[step].push(solver.verdict);
    if (solver.verdict !== 'yes') continue;
    let s = deal(n);
    const path = solver.path();
    for (const m of path) {
      if (!allowed(s, m)) throw new Error(`deal ${n}, step ${step}: the solution makes a move that is not allowed: ${m}`);
      s = play(s, m, step);
    }
    if (!won(s)) throw new Error(`deal ${n}, step ${step}: the solution does not end the game`);
    moves += path.length;
  }
  const all = upTo - first + 1;
  console.log(`turn ${step}: ${all} deals, ${sum.yes} can be won (${((100 * sum.yes) / all).toFixed(1)}%), ${sum.no} cannot, ${sum.unknown} open; ${((Date.now() - began) / all).toFixed(0)} ms each, slowest ${slow.toFixed(0)} ms, ${(moves / Math.max(1, sum.yes)).toFixed(0)} moves`);
}

if (write) {
  // Two bits a deal and mode: 0 open, 1 can be won, 2 cannot. Three deals make one character.
  const code = { unknown: 0, yes: 1, no: 2 };
  const pack = (list) => { let out = ''; for (let i = 0; i < list.length; i += 3) out += String.fromCharCode(48 + code[list[i]] + 4 * code[list[i + 1] ?? 'unknown'] + 16 * code[list[i + 2] ?? 'unknown']); return out; };
  const lines = (text) => text.match(/.{1,150}/g).map((l) => `  '${l}'`).join(' +\n');
  writeFileSync(new URL('./deals.ts', import.meta.url), `// Written by check-deals.mjs: which of the first ${upTo} deals can be won. Two bits each (0 open, 1 yes, 2 no), three deals a character.\n\nexport const DEALS = ${upTo};\nconst ONE =\n${lines(pack(marks[1]))};\nconst THREE =\n${lines(pack(marks[3]))};\n
/** 'yes', 'no' or 'unknown' for deal \`n\`, turning \`step\` cards at a time. */
export function known(n: number, step: number): 'yes' | 'no' | 'unknown' {
  if (n < 1 || n > DEALS) return 'unknown';
  const v = ((step === 3 ? THREE : ONE).charCodeAt(Math.floor((n - 1) / 3)) - 48) >> (2 * ((n - 1) % 3));
  return (['unknown', 'yes', 'no'] as const)[v & 3];
}
`);
}
