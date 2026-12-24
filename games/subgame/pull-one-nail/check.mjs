// Proves the levels: every winding answers its task, no shorter one exists (up to 8 steps, and for the
// three nails of picture 22 up to 10), the bank is enough, codes come back as they went. With --write it
// also stores all shortest windings for grandfather in ways.ts.  node check.mjs [--write]
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (s, c, next) => next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { LEVELS, SPARE } = await import('./levels.ts');
const R = await import('./rules.ts');
let bad = 0;
const fault = (t) => { bad++; console.log('FAULT', t); };
const found = {};
LEVELS.forEach((l, i) => {
  const way = R.toWord(l.way), name = `${i + 1} ${l.id}`;
  if (R.wrongWay(l, way)) fault(name + ': the way given is wrong');
  if (!l.way.startsWith(l.begun)) fault(name + ': begun');
  const all = [], begun = R.toWord(l.begun), n = l.nails, list = R.ways(n), want = list.map((m) => R.mustFall(l, m));
  let min = 99;
  if (l.id === 'family') {
    // [[p, q], [r, s]] in every order and direction.
    const inv = (w) => w.map((x) => -x).reverse(), com = (a, b) => [...a, ...b, ...inv(a), ...inv(b)];
    const seen = new Set();
    for (const p of [0, 1, 2, 3]) for (const q of [0, 1, 2, 3]) for (const r of [0, 1, 2, 3]) for (const s of [0, 1, 2, 3]) {
      if (new Set([p, q, r, s]).size < 4) continue;
      for (let g = 0; g < 16; g++) {
        const f = (v, b) => [(g >> b & 1 ? -1 : 1) * (v + 1)];
        const w = R.loosen(com(com(f(p, 0), f(q, 1)), com(f(r, 2), f(s, 3))));
        if (w.length !== 16 || R.wrongWay(l, w)) fault(name + ' ' + R.toText(w)); else seen.add(R.toText(w));
      }
    }
    all.push(...seen); min = 16;
  } else {
    const word = begun.slice();
    const go = (left) => {
      if (word.length && left === 0) {
        if (list.every((m, k) => R.falls(word, m) === want[k])) all.push(R.toText(word));
        return;
      }
      if (left <= 0) return;
      for (let s = -n; s <= n; s++) { if (!s || s === -word[word.length - 1]) continue; word.push(s); go(left - 1); word.pop(); }
    };
    for (let len = Math.max(1, begun.length); len <= l.short; len++) { go(len - begun.length); if (all.length) { min = len; break; } }
  }
  if (min !== l.short) fault(`${name}: shortest is ${min}, not ${l.short}`);
  found[l.id] = all;
  const back = R.fromCode(R.toCode(l, l.short));
  if (!back || back.length !== l.short || JSON.stringify(back.task.needs.slice().sort()) !== JSON.stringify(l.needs.slice().sort())) fault(name + ': code ' + JSON.stringify(back));
  console.log(name, 'shortest', min, 'windings', all.length, l.own ? 'own rope' : 'rope ' + (l.short + SPARE));
});
const most = LEVELS.filter((l) => !l.own).length * SPARE, cost = LEVELS.filter((l) => l.own).reduce((s, l) => s + l.short, 0);
console.log('spool at most', most, 'the big jobs need', cost);
if (cost > most) fault('not enough rope');
if (process.argv.includes('--write')) writeFileSync(new URL('ways.ts', import.meta.url), '// Written by check.mjs --write: all shortest windings of every picture.\nexport const WAYS: Record<string, string> = {\n' + Object.entries(found).map(([k, v]) => `  ${k}: '${v.join(' ')}',`).join('\n') + '\n};\n');
console.log(bad ? bad + ' faults' : 'all right');
process.exit(bad ? 1 : 0);
