// node games/subgame/air-upstairs/check-ships.mjs [--write] : reads the table of prompts-100/ships-0411.md, proves the least steps of all 24 ships,
// and with --write makes levels.ts from it.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { begin, solve } from './rules.ts';

const here = path.dirname(fileURLToPath(import.meta.url)), table = fs.readFileSync(path.join(here, '../prompts-100/ships-0411.md'), 'utf8');
const ships = [];
for (const line of table.split('\n')) {
  const c = line.split('|').map((x) => x.trim());
  if (!/^\d+$/.test(c[1] ?? '') || !/^\d×\d$/.test(c[2] ?? '')) continue;
  const [rows, cols] = c[2].split('×').map(Number), room = (n) => (Number(n[1]) - 1) * cols + n.charCodeAt(0) - 65, air = Array(rows * cols).fill(0), ways = [];
  for (const x of c[3].split(' ')) { const [n, v] = x.split(':'); air[room(n)] = Number(v); }
  const add = (text, door) => text.split(' ').filter(Boolean).forEach((x, i) => { const [a, b] = x.split(/[-竖]/); ways.push({ a: room(a), b: room(b), door: door ? i : -1 }); });
  add(c[7], false); add(c[8], true);
  ships.push({ rows, cols, air, start: room(c[4]), thing: room(c[5]), exit: room(c[6]), ways, doors: c[8].split(' ').length, pail: c[9] === '有', least: Number(c[10]), star: Number(c[11]) });
}
let bad = 0;
ships.forEach((s, i) => {
  const t = Date.now(), r = solve(s, begin(s)), ok = r && r.path.length === s.least;
  if (!ok) bad++;
  console.log(String(i + 1).padStart(2), `${s.rows}x${s.cols}`, 'least', s.least, 'found', r?.path.length ?? 'none', 'states', r?.seen ?? '-', Date.now() - t + ' ms', ok ? '' : 'WRONG');
});
console.log(ships.length, 'ships,', bad, 'wrong');
if (process.argv.includes('--write') && !bad) {
  fs.writeFileSync(path.join(here, 'levels.ts'), "// The 24 ships, made by check-ships.mjs from the table; the least steps are proved there.\nimport type { Ship } from './rules';\n\nexport const SHIPS: Ship[] = [\n" + ships.map((s) => '  ' + JSON.stringify(s).replace(/"(\w+)":/g, '$1: ').replace(/,(?=\S)/g, ', ')).join(',\n') + ',\n];\n');
  console.log('levels.ts written');
}
