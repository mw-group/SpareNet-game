// node --experimental-transform-types check.mjs [runs] : three thumbs run every street; then whole games with buying.
import { STREETS, RINGS, TOOLS, PRICE, fresh, step, middle, sign, pay, longWay, streetAt, PER } from './hoop.ts';
const N = Number(process.argv[2] ?? 120); let seed = 9; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return ((seed ^ (seed >>> 15)) >>> 0) / 4294967296; }, bell = () => (rnd() + rnd() + rnd() + rnd() - 2) * 1.73;
/** late: seconds the thumb is behind; shake: how unsteady it is. */
export const HANDS = { weak: { late: 0.2, shake: 0.24 }, usual: { late: 0.17, shake: 0.17 }, good: { late: 0.13, shake: 0.1 } };
export function run(w, hand, ring, own, free = false) {
  const o = fresh(w), wait = Math.round(hand.late / PER), line = []; let n = 0;
  while (!o.done && !o.out) {
    const ahead = middle(w, o.s + 3.2), here = middle(w, o.s), want = ahead.h * 0.9 + (here.x - o.x) * 0.24 + (ahead.x - o.x) * 0.1, lean = Math.max(-0.3, Math.min(0.3, (want - o.h) * 0.85)); n = n * 0.93 + bell() * 0.36 * hand.shake;
    const turn = (o.lean - (o.was ?? o.lean)) / PER; o.was = o.lean; line.push(Math.max(-1, Math.min(1, (lean - o.lean) * 2 - o.lean * 0.25 - turn * 0.12)) + n); step(w, o, line.length > wait ? line[line.length - 1 - wait] : 0, ring, own, free);
  }
  return o;
}
if (process.argv[1].endsWith('check.mjs')) {
  let bad = false; const pc = (x) => String(Math.round(x * 100)).padStart(3);
  for (const w of STREETS) { const t = []; for (const h of Object.values(HANDS)) { let ok = 0, f = 0, s = 0; for (let i = 0; i < N; i++) { const o = run(w, h, 'bucket', []); ok += o.done; f += o.falls; s += o.time; } t.push(`${pc(ok / N)}% ${(f / N).toFixed(1)} falls ${(s / N).toFixed(0)} s`); } console.log(String(w.n + 1).padStart(2), w.long, 'sign', sign(w), '|', t.join(' | ')); if (w.pts.some(([, x]) => Math.abs(x) > 6)) bad = true; }
  for (const own of [[], ['hook'], ['hook', 'soft']]) console.log('street 13 with', own.join('+') || 'nothing', Object.values(HANDS).map((h) => { let ok = 0; for (let i = 0; i < N; i++) ok += run(STREETS[12], h, 'bucket', own).done; return pc(ok / N); }).join('/')); for (const r of ['bike', 'cart']) console.log('street 13', r, Object.values(HANDS).map((h) => { let ok = 0; for (let i = 0; i < N; i++) ok += run(STREETS[12], h, r, ['hook', 'soft']).done; return pc(ok / N); }).join('/'));
  for (const [name, h] of Object.entries(HANDS)) { let runs = 0, sec = 0, last = 0; const G = Math.min(60, N); for (let g = 0; g < G; g++) { let coins = 0; const own = []; for (let n = 0; n < 16;) { const ring = own.includes('cart') && name !== 'good' && n > 10 ? 'cart' : 'bucket', o = run(STREETS[n], h, ring, own); runs++; if (n === 15) last++; sec += o.time + 18; coins += pay(n, o.done, o.done && o.time <= sign(STREETS[n])); const t = TOOLS[own.length]; if (t && coins >= PRICE[t]) { coins -= PRICE[t]; own.push(t); } if (o.done) n++; if (runs > G * 200) { bad = true; break; } } } console.log(`${name}: ${(runs / G).toFixed(1)} runs, ${(sec / G / 60).toFixed(0)} min, last street ${(last / G).toFixed(1)} times`); }
  { const w = longWay(); console.log('long way, three falls:', Object.entries(HANDS).map(([k, h]) => { const a = []; for (let i = 0; i < 40; i++) a.push(streetAt(w, run(w, h, 'bucket', ['hook', 'soft'], true).s) + 1); a.sort((x, y) => x - y); return `${k} ${a[20]}`; }).join(', ')); }
  void RINGS; if (bad) { console.log('WRONG'); process.exitCode = 1; }
}
