// Searches the thirty laid-out yards of the six-shot book and proves the ones already there.
//   node make-puzzles.mjs            checks puzzles.ts: every yard can be cleared, and in how few shots
//   node make-puzzles.mjs find 30    looks for new ones and writes puzzles.ts
import { existsSync, writeFileSync } from 'node:fs';
import { copy, R } from './check-yards.mjs';

const left = (y) => y.things.reduce((s, t) => s + (t.gone || R.isScrap(t.kind) ? 0 : Math.max(t.hp, 0) + 4), 0);
const rest = (y) => { for (let i = 0; i < 300 && !y.over && !R.settled(y); i++) R.step(y, 1 / 30); };
const ready = (y) => { for (let i = 0; i < 40 && y.ready > 0; i++) R.step(y, 1 / 30); };
/** Fewest shots found by a beam search over "which thing, and wait or go on at once"; 0 when it found none. */
export function solve(p, width = 50) {
  let beam = [{ y: R.openPuzzle(p), way: [] }];
  for (let n = 1; n <= 6; n++) {
    const next = [];
    for (const { y, way } of beam) for (const t of [...y.things.filter((o) => R.canAim(y, o) && o.kind !== 'rubber' && o.kind !== 'plusbot'), { id: 0 }]) for (const wait of [0, 1]) {
      const c = copy(y);
      if (!R.shoot(c, t.id)) continue;
      if (wait) rest(c); else ready(c);
      const end = copy(c); rest(end);
      if (end.over === 'won') return { shots: n, way: [...way, [t.id, wait]] };
      next.push({ y: c, way: [...way, [t.id, wait]], v: left(end) + (wait ? 0 : left(end) * 0.01) });
    }
    next.sort((a, b) => a.v - b.v);
    // Half of the beam goes to what looks best, half to unfinished pairs, whose first shot never shows a gain.
    const open = next.filter((s) => s.way.at(-1)[1] === 0 && s.y.things.some((t) => t.mark));
    beam = [...next.slice(0, width >> 1), ...open.filter((_, i) => i % Math.max(1, Math.floor(open.length / width)) === 0).slice(0, width)].filter((s, i, a) => a.indexOf(s) === i);
  }
  return { shots: 0, way: [] };
}
/** Share of blind tries that clear the yard: how easy it is to stumble on the answer. */
function luck(p, tries, rnd) {
  let won = 0;
  for (let k = 0; k < tries; k++) {
    const y = R.openPuzzle(p);
    while (!y.over && y.shots < 6) {
      const l = y.things.filter((t) => R.canAim(y, t) && t.kind !== 'rubber' && t.kind !== 'plusbot');
      const a = l[Math.floor(rnd() * l.length)];
      const near = l.filter((t) => t !== a && Math.abs(t.x - a.x) < 420), b = near[Math.floor(rnd() * near.length)];
      R.shoot(y, a.id); ready(y); R.shoot(y, b ? b.id : 0); rest(y);
    }
    rest(y); won += y.over === 'won';
  }
  return won / tries;
}
const SETS = [
  // From page 1 on: what may stand in the yard, how many machines, how many pieces of scrap.
  { foes: ['dog', 'dog', 'drum'], n: [2, 3], scrap: ['engine', 'barrel', 'car'], m: [2, 3], luck: [0.08, 0.6], best: [2, 4] },
  { foes: ['dog', 'drum', 'drum', 'rubber'], n: [3, 4], scrap: ['engine', 'barrel', 'car', 'pipe'], m: [2, 3], luck: [0.02, 0.2], best: [3, 5] },
  { foes: ['drum', 'plusbot', 'rubber', 'dog'], n: [3, 5], scrap: ['engine', 'engine', 'car', 'pipe', 'barrel'], m: [2, 4], luck: [0.005, 0.08], best: [4, 6] },
  { foes: ['drum', 'plusbot', 'rubber', 'dozer', 'dog'], n: [3, 5], scrap: ['engine', 'car', 'pipe', 'cube', 'engine'], m: [2, 4], luck: [0, 0.035], best: [4, 6] },
  { foes: ['drum', 'plusbot', 'dozer', 'tower', 'rubber', 'truck'], n: [4, 6], scrap: ['engine', 'car', 'cube', 'pipe', 'engine'], m: [3, 4], luck: [0, 0.015], best: [5, 6] },
];
if (process.argv[2] === 'find') {
  let seed = Number(process.argv[4] ?? 11);
  const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 2 ** 32; };
  const pick = (l) => l[Math.floor(rnd() * l.length)], many = ([a, b]) => a + Math.floor(rnd() * (b - a + 1));
  const old = existsSync('puzzles.ts') ? [...(await import('./puzzles.ts')).PUZZLES] : [], want = Number(process.argv[3] ?? 30), end = Date.now() + 160000;
  const found = old.map((p) => ({ things: p.things, best: p.best }));
  while (found.length < want && Date.now() < end) {
    const set = SETS[Math.min(4, Math.floor(found.length / 6))], things = [], used = [];
    const place = (k, up) => { for (let i = 0; i < 40; i++) { const x = Math.round((rnd() * 1080 - 540) / 10) * 10; if (used.every(([u, r, h]) => h !== up || Math.abs(u - x) > r + R.SPEC[k].r + 12)) { used.push([x, R.SPEC[k].r, up]); things.push(up ? [k, x, 1] : [k, x]); return; } } };
    for (let i = many(set.n); i > 0; i--) { const k = pick(set.foes); if ((k === 'tower' || k === 'truck') && things.some((t) => t[0] === k)) continue; place(k, 0); }
    if (new Set(things.map((t) => t[0])).size < (found.length < 6 ? 1 : 2)) continue;
    for (let i = many(set.m); i > 0; i--) { const k = pick(set.scrap); place(k, k === 'car' && rnd() < 0.6 ? 1 : 0); }
    const p = { things, best: 0 }, l = luck(p, 60, rnd);
    if (l > set.luck[1]) continue;
    const s = solve(p, 24);
    if (!s.shots || s.shots < set.best[0] || s.shots > set.best[1]) continue;
    if (l < set.luck[0] && found.length < 12) continue;
    p.best = s.shots; found.push(p);
    console.log(found.length, s.shots, l.toFixed(3), JSON.stringify(things));
  }
  writeFileSync('puzzles.ts', `// Written by make-puzzles.mjs: laid-out yards that can be cleared with six shots, and the fewest shots it found.\nimport type { Puzzle } from './levels';\n\nexport const PUZZLES: Puzzle[] = [\n${found.map((p) => `  { best: ${p.best}, things: ${JSON.stringify(p.things).replaceAll('"', "'").replaceAll(',', ', ')} },`).join('\n')}\n];\n`);
} else {
  const { PUZZLES } = await import('./puzzles.ts');
  let bad = 0;
  PUZZLES.forEach((p, i) => { const s = solve(p, 30); if (!s.shots) bad++; console.log(i + 1, s.shots, 'written', p.best); });
  process.exit(bad ? 1 : 0);
}
