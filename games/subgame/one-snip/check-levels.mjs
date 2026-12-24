// node check-levels.mjs [--write] : unfolds the table of prompts-100/0409, solves every pattern and compares; --write makes levels.ts; --show prints the patterns
import fs from 'node:fs';
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts');
const dir = new URL('../prompts-100/', import.meta.url), file = fs.readdirSync(dir).find((f) => f.startsWith('0409')), rows = fs.readFileSync(new URL(file, dir), 'utf8').split('\n').filter((l) => /^\| \d+[^|]* \| [竖横斜反]+ \| .+ \| \d+ \| \d+ \|$/.test(l));
const cell = (t) => (Number(t.slice(1)) - 1) * 12 + 'ABCDEFGHIJKL'.indexOf(t[0]), KIND = '点长角方条梯', FOLD = { 竖: 'V', 横: 'H', 斜: 'D', 反: 'A' };
const span = (t) => { const m = t.match(/^([A-L]\d+)–([A-L]\d+)$/); if (!m) return [...t.matchAll(/[A-L]\d+/g)].map((x) => cell(x[0])); const a = cell(m[1]), b = cell(m[2]), out = []; for (let y = Math.floor(a / 12); y <= Math.floor(b / 12); y++) for (let x = a % 12; x <= b % 12; x++) out.push(y * 12 + x); return out; };
let bad = 0;
const levels = rows.map((r, i) => {
  const [, , folds, cuts, least, flat] = r.split('|').map((x) => x.trim()), order = [...folds].map((f) => FOLD[f]).join(''), holes = new Set(), tools = new Set();
  let n = 0;
  for (const part of cuts.split('；')) {
    const k = { 平: 0, 一: 1, 二: 2, 三: 3 }[part[0]], f = order.slice(0, k);
    for (const c of part.slice(2).split('，')) {
      const cells = span(c.slice(1)); tools.add(KIND.indexOf(c[0])); n++;
      if (!R.HOLDS[KIND.indexOf(c[0])].some((h) => { const x = Math.min(...cells.map((q) => q % 12)), y = Math.min(...cells.map((q) => Math.floor(q / 12))); return JSON.stringify(h.map(([a, b]) => (y + b) * 12 + x + a).sort((a, b) => a - b)) === JSON.stringify([...cells].sort((a, b) => a - b)); })) { bad++; console.log(i + 1, c, 'is no such shape'); }
      for (const q of cells) { if (!R.inHand(f, q)) { bad++; console.log(i + 1, c, 'not in the hand'); } for (const s of R.shadows(f, q)) holes.add(s); }
    }
  }
  const l = { holes: [...holes].sort((a, b) => a - b), folds: order.length, tools: [...tools].sort(), least: Number(least), flat: Number(flat) }, t = Date.now(), a = R.solve(l.holes, l.folds, l.tools), b = R.solve(l.holes, l.folds - 1, l.tools), ms = Date.now() - t;
  if (n !== l.least || a?.snips.length !== l.least || b?.snips.length !== l.flat) { bad++; console.log(i + 1, 'table', n, l.least, l.flat, 'solver', a?.snips.length, b?.snips.length); }
  if (ms > 400) console.log(i + 1, ms, 'ms');
  if (process.argv.includes('--show')) for (let y = 0; y < 12; y++) console.log([...Array(12)].map((_, x) => (holes.has(y * 12 + x) ? '#' : '.')).join(''), y ? '' : i + 1);
  return l;
});
console.log(levels.length, 'patterns,', bad, 'faults');
let slow = 0; const seen = {};
for (let d = 20810; d < 20840; d++) { const t = Date.now(), l = R.daily(d); slow = Math.max(slow, Date.now() - t); const k = `${l.least} snips, else ${l.flat}`; seen[k] = (seen[k] ?? 0) + 1; }
console.log('30 days:', seen, 'slowest', slow, 'ms');
if (process.argv.includes('--write')) fs.writeFileSync(new URL('levels.ts', import.meta.url), `// The 36 patterns, made by check-levels.mjs from the table of the design. Each: holes (12 rows of 12, as numbers), folds allowed, scissors, least snips, least with one fold less.\nimport type { Level } from './rules';\n\ntype Row = [number[], number, number[], number, number];\nconst ROWS: Row[] = [\n${levels.map((l) => { const rows = [...Array(12)].map((_, y) => l.holes.filter((h) => Math.floor(h / 12) === y).reduce((n, h) => n | (1 << (h % 12)), 0)); return `  [[${rows.join(', ')}], ${l.folds}, [${l.tools.join(', ')}], ${l.least}, ${l.flat}],`; }).join('\n')}\n];\nexport const LEVELS: Level[] = ROWS.map(([rows, folds, tools, least, flat]) => {\n  const holes: number[] = [];\n  rows.forEach((r, y) => { for (let x = 0; x < 12; x++) if (r & (1 << x)) holes.push(y * 12 + x); });\n  return { holes: holes, folds: folds, tools: tools, least: least, flat: flat };\n});\n`);
