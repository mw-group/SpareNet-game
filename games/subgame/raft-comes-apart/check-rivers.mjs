// Reads the six rivers of prompts-100/rivers-0412.md, finds the most bells of each by trying everything, and compares with the table. With --write it writes levels.ts.
// node games/subgame/raft-comes-apart/check-rivers.mjs [--write]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { stripTypeScriptTypes } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url));
const { Pilot, begin, go, cut, board, stuck } = await import('data:text/javascript,' + encodeURIComponent(stripTypeScriptTypes(fs.readFileSync(path.join(here, 'rules.ts'), 'utf8'), { mode: 'transform' })));
const text = fs.readFileSync(path.join(here, '../prompts-100/rivers-0412.md'), 'utf8');
const WOOD = { 松: 'pine', 橡: 'oak', 竹: 'bamboo' }, table = [...text.matchAll(/^\| (\d) \S+ \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|/gm)].map((m) => m.slice(1).map(Number));
const parts = text.split(/^## \d /m).slice(1, 7), rivers = [];
// The twenty-eight people, spread over the rivers so that nobody is twice on one river and most come back later.
const CAST = [[0, 1, 2, 3, 4, 5], [6, 1, 7, 8, 9, 10, 0, 11, 12, 13, 14], [15, 2, 16, 6, 17, 3], [18, 19, 1, 8, 20, 12, 21, 5, 22, 10, 23, 7, 24, 15], [25, 9, 0, 20, 14, 26, 17, 11, 4, 19], [21, 8, 13, 1, 24, 16, 2, 18, 23, 6, 22, 3, 25, 27, 26, 15]];
let wrong = 0;
parts.forEach((p, i) => {
  const line = (k) => p.match(new RegExp('^' + k + '：(.+)$', 'm'))[1], at = (c) => c.charCodeAt(0) - 65, st = line('站').trim().split(' '), [, n, days, guests, best, dry] = table[i];
  const r = { days, best, goal: Math.ceil(best * 0.6 - 0.01), woods: st.map((s) => [...s.slice(1)].filter((c) => WOOD[c]).map((c) => WOOD[c])), ways: st.map(() => []), guests: [] };
  for (const e of line('水路').split('；')) {
    const [, a, b, w] = e.match(/([A-Z])→([A-Z]) (.+)/);
    r.ways[at(a)].push({ to: at(b), water: w.trim().split('、').map((x) => { const g = x.match(/峡(\d)×(\d)/); if (g) return { kind: 'gorge', n: g[1] * g[2], w: +g[1], l: +g[2] }; return { kind: { 湖: 'lake', 浅: 'shoal', 礁: 'reef' }[x[0]], n: +x.slice(1) }; }) });
  }
  line('客人').split('；').forEach((g, k) => { const m = g.match(/([A-Z])→([A-Z]) (\d+)重 (\d+)铃/); r.guests.push({ from: at(m[1]), to: at(m[2]), weight: +m[3], bells: +m[4], who: CAST[i][k] }); });
  const t = Date.now(), P = new Pilot(r), got = P.best(begin()), ms = Date.now() - t, noBamboo = new Pilot({ ...r, woods: r.woods.map((w) => w.filter((x) => x !== 'bamboo')) }).best(begin());
  // Walk the best way once with the same calls as the game.
  let s = begin(), log = '';
  while (s.at < r.ways.length - 1) { const q = P.step(s); if (!q) break; for (const c of q.cuts) s = cut(r, s, c) ?? { ...s, [c]: s[c] + 1, day: s.day + 1, over: 1 }; for (const w of ['pine', 'oak', 'bamboo']) s = { ...s, [w]: s[w] - q.leave[w] }; for (const g of q.board) s = board(r, s, g); if (stuck(r, s)) log += ' STUCK?'; s = go(r, s, r.ways[s.at].find((w) => w.to === q.to)).state; log += String.fromCharCode(65 + s.at); }
  const fits = st.length === n && r.guests.length === guests && got === best && noBamboo === dry && s.bells === best && new Set(r.guests.map((g) => g.who)).size === guests; if (!fits) wrong++;
  console.log(i + 1, 'landings', st.length, 'days', days, 'guests', r.guests.length, 'most', got, '/', best, 'without bamboo', noBamboo, '/', dry, 'way', log, s.bells, 'in', s.day, 'days,', ms, 'ms', fits ? '' : '  WRONG'); rivers.push(r);
});
console.log('people used', new Set(CAST.flat()).size, 'wrong', wrong);
if (process.argv.includes('--write') && !wrong) fs.writeFileSync(path.join(here, 'levels.ts'), '// Made and proved by check-rivers.mjs from prompts-100/rivers-0412.md. Do not edit by hand.\nimport type { River } from \'./rules\';\n\nexport const RIVERS: River[] = [\n' + rivers.map((r) => '  { days: ' + r.days + ', best: ' + r.best + ', goal: ' + r.goal + ',\n    woods: ' + JSON.stringify(r.woods).replaceAll('"', "'").replaceAll(',', ', ') + ',\n    ways: [\n' + r.ways.map((w) => '      ' + JSON.stringify(w).replace(/"(\w+)":/g, '$1: ').replaceAll('"', "'").replaceAll(',', ', ')).join(',\n') + ',\n    ],\n    guests: [\n' + r.guests.map((w) => '      ' + JSON.stringify(w).replace(/"(\w+)":/g, '$1: ').replaceAll(',', ', ')).join(',\n') + ',\n    ] },').join('\n') + '\n];\n');
