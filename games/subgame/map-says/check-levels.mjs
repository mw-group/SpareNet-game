// node check-levels.mjs [--write] : reads the table of prompts-100/0407, solves every map and compares; --write makes levels.ts
import fs from 'node:fs';
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts');
const dir = new URL('../prompts-100/', import.meta.url), file = fs.readdirSync(dir).find((f) => f.startsWith('0407')), rows = fs.readFileSync(new URL(file, dir), 'utf8').split('\n').filter((l) => /^\| \d+ \| .+ \| .+ \| \d+ \| \d+ \| \d+ \|$/.test(l));
const cell = (t) => (Number(t[1]) - 1) * 5 + 'ABCDE'.indexOf(t[0]);
const levels = rows.map((r) => {
  const [, , who, map, ink, ways] = r.split('|').map((x) => x.trim());
  const walkers = [...who.matchAll(/([信商采画星])([A-E]\d)([↑→↓←])([A-E]\d)/g)].map((m) => ({ who: '信商采画星'.indexOf(m[1]), at: cell(m[2]), face: '↑→↓←'.indexOf(m[3]), to: cell(m[4]) }));
  const [had, tea] = map.split('；渍'), marks = new Array(25).fill(0);
  for (const m of had.matchAll(/([山河林塔])([A-E]\d)/g)) marks[cell(m[2])] = '山河林塔'.indexOf(m[1]) + 1;
  return { walkers, marks, stains: tea ? tea.split(' ').map(cell) : [], ink: Number(ink), ways: Number(ways) };
});
let bad = 0;
levels.forEach((l, i) => {
  const t = Date.now(), a = R.solve(l, 5, 1e8), ms = Date.now() - t;
  const ok = a && a.ink === l.ink && a.ways === l.ways, all = a && l.walkers.every((w) => R.walk(w, a.marks).end === 'home') && R.spent(l, a.marks) === a.ink;
  if (!ok || !all) { bad++; console.log(i + 1, 'table', l.ink, l.ways, 'solver', a?.ink, a?.ways, all ? '' : 'NOT WALKED'); }
  if (ms > 300) console.log(i + 1, ms, 'ms');
  const e = R.decode(R.encode(l));
  if (!e || JSON.stringify([e.walkers, e.marks, e.stains]) !== JSON.stringify([l.walkers, l.marks, l.stains])) { bad++; console.log(i + 1, 'line of letters'); }
});
console.log(levels.length, 'maps,', bad, 'faults');
let slow = 0; const seen = {};
for (let w = 2900; w < 2952; w++) { const t = Date.now(), l = R.weekly(w); slow = Math.max(slow, Date.now() - t); const k = `${l.ink} ink ${l.ways} ways`; seen[k] = (seen[k] ?? 0) + 1; }
console.log('52 weeks:', seen, 'slowest', slow, 'ms');
if (process.argv.includes('--write')) {
  const line = (l) => { const m = l.marks.map((v, i) => [i, v]).filter((x) => x[1]).flat(); return `  [[${l.walkers.map((w) => `[${w.who}, ${w.at}, ${w.face}, ${w.to}]`).join(', ')}], [${m.join(', ')}], [${l.stains.join(', ')}], ${l.ink}, ${l.ways}],`; };
  fs.writeFileSync(new URL('levels.ts', import.meta.url), `// The 36 maps, made by check-levels.mjs from the table of the design. Each: people [kind, cell, direction, goal], marks [cell, mark, ...], stains, least ink, ways to do it.\nimport type { Level } from './rules';\n\ntype Row = [[number, number, number, number][], number[], number[], number, number];\nconst ROWS: Row[] = [\n${levels.map(line).join('\n')}\n];\nexport const LEVELS: Level[] = ROWS.map(([people, marks, stains, ink, ways]) => {\n  const map = new Array<number>(25).fill(0);\n  for (let i = 0; i < marks.length; i += 2) map[marks[i]] = marks[i + 1];\n  return { walkers: people.map(([who, at, face, to]) => ({ who: who, at: at, face: face, to: to })), marks: map, stains: stains, ink: ink, ways: ways };\n});\n`);
}
