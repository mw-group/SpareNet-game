// Chooses the 40 boards and writes the list in content/boards.ts. Every board can be solved by reasoning alone; later
// boards are larger, have stones and numbers that are not shown, and need more thought.
// node games/subgame/hedgehog-basket/make-boards.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { around, BAD, count, GOOD, read, solve } from './rules.ts';

const LEVELS = 40;
let seed = 20261103;
const roll = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const mix = (a, b, k) => a + (b - a) * k;
const out = [], used = new Set();
for (let n = 1; n <= LEVELS; n++) {
  const k = (n - 1) / (LEVELS - 1);
  const w = n < 4 ? 5 : n < 11 ? 6 : 7, h = n < 4 ? 5 : n < 8 ? 6 : n < 16 ? 7 : n < 26 ? 8 : 9;
  const good = Math.round(w * h * mix(0.12, 0.15, k)), bad = Math.round(w * h * mix(0.08, 0.17, k));
  const stones = n < 9 ? 0 : (n % 3) * 2, blind = n < 13 ? 0 : Math.round(mix(2, 9, (n - 13) / 27));
  const wantHard = n < 6 ? 0 : n < 16 ? 1 : n < 30 ? 2 : 4;
  let best = null;
  for (let t = 0; t < 12000 && !(best && t > (n < 20 ? 700 : 3000)); t++) {
    const cells = Array(w * h).fill('.'), put = (c, m) => { for (let i = 0; i < m;) { const at = Math.floor(roll() * w * h); if (cells[at] === '.') { cells[at] = c; i++; } } };
    put('#', stones); put('g', good); put('b', bad);
    const rows = () => Array.from({ length: h }, (_, y) => cells.slice(y * w, y * w + w).join(''));
    let b = read(rows(), 0);
    // Begin on a leaf with nothing around it, as near to the middle as there is.
    const mid = (i) => Math.hypot((i % w) - (w - 1) / 2, Math.floor(i / w) - (h - 1) / 2);
    const starts = cells.map((_, i) => i).filter((i) => cells[i] === '.' && !count(b, i, GOOD) && !count(b, i, BAD) && around(b, i).length >= 5).sort((p, q) => mid(p) - mid(q));
    if (!starts.length) continue;
    const tells = cells.map((_, i) => i).filter((i) => cells[i] === '.' && count(b, i, GOOD) + count(b, i, BAD) > 0);
    for (let i = 0; i < blind && tells.length; i++) { const at = tells.splice(Math.floor(roll() * tells.length), 1)[0]; cells[at] = roll() < 0.5 ? '1' : '2'; }
    b = read(rows(), starts[0]);
    const found = solve(b);
    if (!found) continue;
    // Enough steps to be a puzzle, and as many hard places as wanted.
    if (used.has(rows().join('/')) || found.rounds < mix(4, 9, k)) continue;
    const off = Math.abs(found.hard - wantHard) * 3 + Math.abs(found.rounds - mix(5, 16, k)) * 0.5;
    if (!best || off < best.off) best = { off, rows: rows(), start: starts[0], hard: found.hard, rounds: found.rounds };
  }
  if (!best) throw new Error(`level ${n}: no board found`);
  used.add(best.rows.join('/'));
  out.push(`  { start: ${best.start}, rows: [${best.rows.map((r) => `'${r}'`).join(', ')}] },`);
  console.log(`level ${n}  ${w}x${h}  ${good} good ${bad} poisonous  rounds ${best.rounds}  hard ${best.hard}`);
}
// Only the list is written anew; the head and the limits below it stay.
const file = new URL('./content/boards.ts', import.meta.url), was = readFileSync(file, 'utf8');
writeFileSync(file, was.slice(0, was.indexOf('= [\n') + 4) + out.join('\n') + was.slice(was.indexOf('\n];')));
