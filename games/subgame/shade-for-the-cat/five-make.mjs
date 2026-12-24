// node five-make.mjs : looks for twenty little riddles (five things in a given order, a whole day of shade) and writes five.ts.
import { register } from 'node:module'; import fs from 'node:fs';
register('data:text/javascript,' + encodeURIComponent("export async function resolve(s,c,n){return n(s.startsWith('./')&&!/\\.[a-z]+$/.test(s)?s+'.ts':s,c)}"));
const { Yard } = await import('./yard.ts');
let seed = 7; const rnd = () => ((seed = (seed * 48271) % 2147483647) / 2147483647), pick = (a) => a[Math.floor(rnd() * a.length)], tenth = (v) => Math.round(v * 10) / 10;
const KINDS = ['stool', 'crate', 'tub', 'plank', 'broom', 'mat'], NAMES = ['sesame', 'persimmon', 'tofu'];
const sleeps = (f, xs) => { const y = new Yard(50, f.cats, {}, { borrow: 99, rope: 0 }); for (let i = 0; i < xs.length; i++) { const s = y.spot(f.things[i], xs[i]); if (!s.ok || s.slip) return -1; y.put(f.things[i], xs[i]); } y.news.length = 0; let bad = 0; while (y.t < 50) { y.step(0.25); } return y.news.some((n) => n.what === 'wake') ? Math.min(0.99, y.slept / 50 / f.cats.length) : 1; };
const found = [], end = Date.now() + 140000;
while (Date.now() < end) {
  const n = pick([1, 2, 2, 2, 2, 2]), gap = tenth(2.2 + rnd() * 2.2), cats = Array.from({ length: n }, (_, i) => ({ name: pick(NAMES), x: tenth((i - (n - 1) / 2) * gap + (rnd() - 0.5) * (n > 1 ? 0.6 : 3)) })), things = Array.from({ length: 5 }, () => pick(KINDS)); if (!things.includes('plank') && rnd() < 0.8) continue;
  const f = { cats, things }; let good = 0, way = null, T = 260;
  for (let t = 0; t < T; t++) {
    // A random start and a short climb, about what a patient person tries.
    let xs = null, v = -1; for (let q = 0; q < 12 && v < 0; q++) { xs = things.map(() => tenth(pick(cats).x + (rnd() - 0.5) * 5)); v = sleeps(f, xs); } if (v < 0) continue;
    for (let q = 0; q < 45 && v < 1; q++) { const ys = [...xs], j = Math.floor(rnd() * 5); ys[j] = tenth(rnd() < 0.4 ? pick(cats).x + (rnd() - 0.5) * 5 : ys[j] + (rnd() - 0.5) * 1.6); const u = sleeps(f, ys); if (u >= v) { v = u; xs = ys; } }
    if (v >= 1) { good++; way = xs; } if (t === 59 && !good) break;
  }
  if (way && good < 200) found.push({ ...f, way, ease: good / T });
}
found.sort((a, b) => b.ease - a.ease); const all = []; for (const [n, many] of [[1, 6], [2, 14]]) { const q = found.filter((f) => f.cats.length === n); for (let i = 0; i < many; i++) all.push(q[Math.round((i * (q.length - 1)) / (many - 1))]); }
console.log(found.length, all.map((f) => `${f.cats.length}:${f.ease.toFixed(3)}`).join(' '));
fs.writeFileSync('five.ts', "// Written by five-make.mjs. Five things in this order, a whole day of shade; `way` is one that works.\nimport type { Kind, Name } from './yard';\nexport interface Five { cats: { name: Name; x: number }[]; things: Kind[]; way: number[] }\nexport const FIVE: Five[] = [\n" + all.map((f) => '  ' + JSON.stringify({ cats: f.cats, things: f.things, way: f.way }).replace(/"(\w+)":/g, '$1: ').replace(/"/g, "'").replace(/,(?=\S)/g, ', ').replace(/([{}])/g, (m) => m === '{' ? '{ ' : ' }')).join(',\n') + ',\n];\n');
