// Draws the 30 levels and writes content/levels.ts. Every level that is kept has been solved by solve.mjs
// with fewer shots than the player gets, and an ordinary player wins it about as often as planned.
// node games/subgame/dew-dye/make-levels.mjs [first] [last]     (levels outside the range stay)
import { readFileSync, writeFileSync } from 'node:fs';
import { COLS, EXTRA, fieldOf, group, loose, real, xOf } from './rules.ts';
import { solve, stroll } from './solve.mjs';

const here = new URL('./', import.meta.url);
const first = +(process.argv[2] ?? 1), last = +(process.argv[3] ?? 30);

export function chance(seed) {
  let s = seed >>> 0;
  return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// u is 0 in the middle and 1 at the wall, v is 0 at the top and 1 in the last row.
const SHAPES = {
  full: () => true,
  bowl: (u, v) => v <= 0.35 + u * 0.75,
  point: (u, v) => v <= 1.1 - u * 0.8,
  arch: (u, v) => u > 0.42 || v < 0.45,
  strands: (u, v, row, col) => row < 2 || Math.round(u * 4) % 2 === 0,
  window: (u, v) => v < 0.3 || v > 0.75 || u > 0.55 || u < 0.15,
  wings: (u, v) => u > 0.2 || v < 0.3,
  bell: (u, v) => v < 0.25 || Math.abs(u - v * 0.7) < 0.32,
  rings: (u, v) => Math.abs(Math.hypot(u, (v - 0.45) * 1.3) - 0.62) < 0.3 || v < 0.15,
  comb: (u, v, row) => row < 3 || Math.floor(u * 3.99) % 2 === 1,
};

// rows, shape, colours, ladybugs, clear dew, pebbles, best way (from, to), spare shots, how often an ordinary player wins
const PLAN = [
  [3, 'full', 'ryb', 2, 0, 0, 2, 3, 7, 0.9, 1], [4, 'point', 'ryb', 2, 0, 0, 2, 4, 7, 0.9, 1], [4, 'arch', 'ryb', 3, 0, 0, 3, 4, 7, 0.85, 1],
  [5, 'full', 'ryb', 2, 0, 0, 3, 5, 7, 0.8, 1], [5, 'strands', 'ryb', 4, 0, 0, 3, 5, 7, 0.8, 1], [5, 'point', 'rybo', 3, 0, 0, 3, 5, 7, 0.75, 1],
  [5, 'bowl', 'rybg', 4, 0, 0, 4, 6, 7, 0.7, 0.98], [6, 'wings', 'rybp', 4, 0, 0, 4, 6, 7, 0.7, 0.97], [6, 'arch', 'rybog', 4, 0, 0, 4, 6, 7, 0.65, 0.95],
  [6, 'rings', 'rybopg', 5, 0, 0, 5, 7, 7, 0.6, 0.93], [5, 'full', 'ryb', 3, 5, 0, 3, 6, 7, 0.7, 0.98], [6, 'bell', 'rybo', 4, 6, 0, 4, 7, 7, 0.65, 0.95],
  [6, 'comb', 'rybpg', 5, 6, 0, 5, 7, 7, 0.6, 0.93], [7, 'point', 'rybog', 5, 5, 0, 5, 8, 7, 0.55, 0.9], [7, 'strands', 'rybopg', 6, 6, 0, 5, 8, 7, 0.55, 0.9],
  [5, 'full', 'ryb', 3, 0, 4, 4, 7, 7, 0.6, 0.93], [6, 'wings', 'rybo', 4, 0, 5, 5, 8, 7, 0.55, 0.9], [6, 'arch', 'rybpg', 5, 0, 6, 5, 8, 7, 0.5, 0.88],
  [7, 'bell', 'rybop', 5, 0, 6, 6, 9, 7, 0.5, 0.85], [7, 'rings', 'rybopg', 6, 0, 6, 6, 9, 7, 0.45, 0.8], [7, 'full', 'rybg', 5, 5, 4, 6, 9, 7, 0.45, 0.8],
  [7, 'window', 'rybop', 6, 5, 5, 6, 9, 6, 0.4, 0.75], [8, 'point', 'rybog', 6, 5, 5, 6, 10, 6, 0.4, 0.75], [8, 'strands', 'rybpg', 7, 5, 6, 7, 10, 6, 0.35, 0.7],
  [8, 'bowl', 'rybopg', 7, 5, 6, 7, 11, 6, 0.35, 0.7], [8, 'comb', 'rybopg', 7, 4, 7, 7, 11, 6, 0.3, 0.65], [8, 'wings', 'rybopg', 8, 5, 7, 7, 12, 6, 0.3, 0.65],
  [8, 'rings', 'rybopg', 8, 4, 8, 8, 12, 6, 0.25, 0.6], [9, 'window', 'rybopg', 8, 5, 8, 8, 13, 6, 0.25, 0.55], [9, 'full', 'rybopg', 9, 5, 8, 8, 14, 6, 0.2, 0.5],
];

/** A field that is the same on both sides, in patches of colour. */
function draw([rows, shape, colors, bugs, clear, pebbles], rnd) {
  const f = Array(COLS * 12).fill('.');
  const twin = (cell) => { const row = Math.floor(cell / COLS), col = cell % COLS; return row * COLS + (COLS - 1 - (row % 2) - col); };
  const cells = [];
  for (let row = 0; row < rows; row++) for (let col = 0; col < COLS; col++) {
    if (!real(row, col)) continue;
    const cell = row * COLS + col;
    if (xOf(cell) <= 0.1 && SHAPES[shape](Math.abs(xOf(cell)) / 304, rows > 1 ? row / (rows - 1) : 0, row, col)) cells.push(cell);
  }
  for (const cell of cells) {
    const by = [cell - 1, cell - COLS, cell - COLS + 1].map((n) => f[n]).filter((c) => c && c !== '.');
    f[cell] = f[twin(cell)] = by.length && rnd() < 0.42 ? by[Math.floor(rnd() * by.length)] : colors[Math.floor(rnd() * colors.length)];
  }
  const put = (kind, count, from) => {
    let left = count;
    for (let t = 0; t < 200 && left > 0; t++) {
      const cell = cells[Math.floor(rnd() * cells.length)];
      if (Math.floor(cell / COLS) < from || !/[a-z]/.test(f[cell]) || 'lsw'.includes(f[cell])) continue;
      const two = twin(cell) !== cell;
      // The last one of an odd number goes to the middle if there is room, else to one side.
      if (left === 1 && two && t < 100) continue;
      f[cell] = kind;
      if (two && left > 1) { f[twin(cell)] = kind; left--; }
      left--;
    }
    return left <= 0;
  };
  if (!put('l', bugs, 1) || !put('s', pebbles, 1) || !put('w', clear, 0)) return null;
  for (const c of loose(f)) f[c] = '.';
  if (f.filter((c) => c === 'l').length < bugs) return null;
  // No ready-made big groups: they would pop at the first touch.
  for (let c = 0; c < f.length; c++) if (f[c] !== '.' && !'lsw'.includes(f[c]) && group(f, c).length > 4) return null;
  return f.join('');
}

function queueOf(count, rnd) {
  let out = '', bag = [];
  while (out.length < count) {
    if (!bag.length) bag = [...'rryybb'].sort(() => rnd() - 0.5);
    out += bag.pop();
  }
  return out;
}

const file = new URL('content/levels.ts', here);
const old = (await import('./content/levels.ts')).default;
const levels = [];
for (let n = 1; n <= PLAN.length; n++) {
  if (n < first || n > last) { if (old[n - 1]) levels[n - 1] = old[n - 1]; continue; }
  const plan = PLAN[n - 1];
  const [, , , , , , low, high, spare, lose, win] = plan;
  let found = null;
  for (let seed = 1; seed < 20000 && !found; seed++) {
    const rnd = chance(n * 10007 + seed * 7919);
    const field = draw(plan, rnd);
    if (!field) continue;
    const queue = queueOf(high + spare + EXTRA + 2, rnd);
    const way = solve(field, queue, high, 12);
    if (!way || way.length < low) continue;
    const best = (solve(field, queue, way.length, 60) ?? way).length;
    if (best < low) continue;
    const shots = best + spare;
    let won = 0;
    for (let i = 0; i < 60; i++) if (stroll(field, queue, shots, rnd) >= 0) won++;
    if (won / 60 < lose || won / 60 > win) continue;
    const rows = field.match(/.{9}/g).map((r) => r.replace(/\.+$/, ''));
    while (!rows[rows.length - 1]) rows.pop();
    found = { rows, queue: queue.slice(0, shots + EXTRA + 1), shots, stars: [Math.ceil(spare * 0.35), Math.ceil(spare * 0.65)] };
    console.log(`level ${n}: seed ${seed}, best ${best}, shots ${shots}, ordinary player ${Math.round((won / 60) * 100)}%`);
  }
  if (!found) { console.log(`level ${n}: nothing found`); found = old[n - 1] ?? levels[n - 2]; }
  levels[n - 1] = found;
}
const text = levels.map((l) => `  { rows: [${l.rows.map((r) => `'${r}'`).join(', ')}], queue: '${l.queue}', shots: ${l.shots}, stars: [${l.stars}] },`).join('\n');
// Only the list is written anew; the head and the limits below it stay.
const was = readFileSync(file, 'utf8');
writeFileSync(file, was.slice(0, was.indexOf('= [\n') + 4) + text + was.slice(was.indexOf('\n];')));
