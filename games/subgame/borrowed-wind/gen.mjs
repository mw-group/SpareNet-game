// node gen.mjs : chooses three skies for every race and works out the times to beat. Writes skies.ts.
import { register } from 'node:module'; import { writeFileSync } from 'node:fs';
register('data:text/javascript,export async function resolve(s,c,n){return s.startsWith(".")&&!/\\.\\w+$/.test(s)?n(s+".ts",c):n(s,c)}', import.meta.url);
const { RACES, draw, dice } = await import('./races.ts'), W = await import('./wind.ts');
const gearFor = (n) => { const g = { climb: 0, burner: 0, vent: 0, basket: 0 }, order = ['climb', 'burner', 'vent', 'climb', 'basket', 'climb', 'vent', 'burner', 'climb', 'basket', 'vent']; for (const k of order.slice(0, n)) g[k]++; return g; };
const out = [], only = process.argv[2] ? process.argv[2].split(',').map(Number) : RACES.map((_, i) => i);
for (const i of only) {
  const r = RACES[i], g = gearFor(r.parts), found = [];
  for (let s = 1; s < 60 && found.length < 7; s++) { const sky = draw(r, i * 1000 + s), eye = W.fly(sky, g, 0), think = W.fly(sky, g, 1), one = i === 8 ? Math.min(think, eye) : think, two = think, st = W.still(sky, g), me = one; if (i > 0 && (st < me * 1.25 || (i !== 8 && eye < me * 1.06))) continue; const low = W.best(sky, g); if (one > low * 1.35) continue; if (i === 0 && st < 60) continue; found.push({ s, eye, one, two, low, st }); }
  // In the calm of the morning (race 9) looking is as good as thinking: the better of both counts there.
  // The three whose best times lie closest together.
  found.sort((a, b) => a.low - b.low); let k = 0, near = 1e9; for (let q = 0; q + 2 < found.length; q++) if (found[q + 2].low / found[q].low < near) { near = found[q + 2].low / found[q].low; k = q; } const three = found.slice(k, k + 3); if (three.length < 3) { console.log(i + 1, 'only', found.length); continue; }
  const mean = (f) => three.reduce((a, q) => a + f(q), 0) / 3, d = dice(5), plain = [], fresh = []; for (const q of three) for (let n = 0; n < 12; n++) { plain.push(W.fly(draw(r, i * 1000 + q.s), g, i === 8 ? 0 : 1, 0.12, d)); fresh.push(W.fly(draw(r, i * 1000 + q.s), g, n % 2 ? 0 : 1, 0.2, d)); } plain.sort((a, b) => a - b); fresh.sort((a, b) => a - b);
  // The time of somebody who asks whether a layer is worth the way, with a margin that shrinks from race to race;
  // three in ten of the fair pilots should pass, as far as that is within a third over a good time.
  const limit = Math.round(Math.min(mean((q) => q.one) * 1.36, Math.max(mean((q) => q.one) * (i ? 1.24 - i * 0.009 : 1.14), Math.max(...three.map((q) => q.low)) * 1.07, plain[Math.floor(plain.length * 0.3)]))), rate = (l) => Math.round((l.filter((t) => t <= limit).length / l.length) * 100); out[i] = { seeds: three.map((q) => i * 1000 + q.s), limit };
  console.log([0.1, 0.3, 0.5, 0.8].map((q) => Math.round(plain[Math.floor(plain.length * q)])).join(' '), `${i + 1} ${r.kind}`.padEnd(12), 'eye', mean((q) => q.eye).toFixed(0), 'think', mean((q) => q.one).toFixed(0), 'next', mean((q) => q.two).toFixed(0), 'best', three.map((q) => q.low.toFixed(0)).join('/'), 'still', mean((q) => q.st).toFixed(0), 'limit', limit, 'plain', rate(plain) + '%', 'fresh', rate(fresh) + '%');
}
if (process.argv[2]) writeFileSync(`/tmp/p2g06/sky-${only[0]}.json`, JSON.stringify(out));
