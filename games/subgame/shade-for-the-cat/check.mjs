// node check.mjs: made-up neighbours of three sorts play the twelve days again and again.
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent("export async function resolve(s,c,n){return n(s.startsWith('./')&&!/\\.[a-z]+$/.test(s)?s+'.ts':s,c)}"));
const { Yard, HALF } = await import('./yard.ts'), { DAYS, Bringer, kitOf, PRICES, NAP } = await import('./days.ts');
/** far: seconds a player looks ahead; slip: how badly the hand aims; think: seconds before a decision. */
export const SORTS = { good: { far: 99, slip: 0.05, think: 0.6 }, plain: { far: 26, slip: 0.12, think: 1.3 }, fresh: { far: 13, slip: 0.25, think: 2.2 } };
/** Cat-seconds of shade in the next `far` seconds, a nearer second counting a little more. */
export function worth(y, far, more) { let s = 0; for (const st of y.ahead(more)) for (let t = Math.max(st.from, y.t) + 0.5; t < Math.min(st.to, y.t + far); t += 1) for (let i = 0; i < y.cats.length; i++) if (y.cool(i, t, st.things)) s += 1 - 0.3 * (t - y.t) / 60; return s; }
export function choose(y, hand, far, step = 0.3, least = 0.8) {
  const now = worth(y, far); let best = null, gain = least;
  for (const k of new Set(hand)) for (let x = -HALF; x <= HALF; x += step) { const spot = y.spot(k, x); if (!spot.ok || spot.slip) continue; const g = worth(y, far, { kind: k, spot }) - now; if (g > gain) { gain = g; best = { k, x: spot.x, g }; } }
  return best;
}
export function day(d, sort, kit, every) {
  const y = new Yard(d.len, d.cats, d.special, kit), b = new Bringer(d), hand = [b.next()]; let come = every, wait = sort.think, next = b.next();
  while (y.t < y.len) {
    y.step(0.1); y.news.length = 0; come -= 0.1; wait -= 0.1;
    if (come <= 0 && hand.length < d.hands) { hand.push(next); next = b.next(); come = every; }
    if (wait <= 0 && hand.length && y.used < (sort.cap ?? 99)) { wait = sort.think; const c = choose(y, hand, sort.far, 0.3, sort.least); if (c) { if (y.put(c.k, c.x + (Math.random() * 2 - 1) * sort.slip * 1.7)) hand.splice(hand.indexOf(c.k), 1); } else if (hand.length === d.hands && come <= 0) { for (const x of [-6, 6, -5, 5]) if (y.put(hand[0], x)) { hand.shift(); break; } } }
  }
  return y;
}
export function nap(sort) {
  let sun = 0, wakes = 0;
  for (;;) { const y = new Yard(NAP.len, NAP.cats, {}, { borrow: NAP.borrow(sun), rope: 3 }), b = new Bringer(NAP), hand = [b.next()]; let come = NAP.every, wait = sort.think; while (y.t < y.len) { y.step(0.1); wakes += y.news.splice(0).filter((n) => n.what === 'wake').length; if (wakes >= NAP.wakes) return sun; come -= 0.1; wait -= 0.1; if (come <= 0 && hand.length < 3) { hand.push(b.next()); come = NAP.every; } if (wait <= 0 && hand.length) { wait = sort.think; const c = choose(y, hand, sort.far); if (c && y.put(c.k, c.x + (Math.random() * 2 - 1) * sort.slip * 1.7)) hand.splice(hand.indexOf(c.k), 1); } } sun++; }
}
if (process.argv[1].endsWith('check.mjs')) {
  if (process.argv[3] === 'nap') for (const [name, sort] of Object.entries(SORTS)) { const a = []; for (let r = 0; r < 16; r++) a.push(nap(sort)); console.log('nap', name, a.sort((p, q) => p - q).join(' ')); }
  const N = +(process.argv[2] ?? 40), mean = (a) => a.reduce((s, v) => s + v, 0) / a.length;
  for (const [name, sort] of Object.entries(SORTS)) {
    const plays = [], per = DAYS.map(() => ({ s: [], tries: [], calm: [], used: [], first: [] }));
    for (let r = 0; r < N; r++) {
      const g = { borrow: 0, quick: 0, rope: 0 }; let fish = 0, n = 0;
      const buy = () => { for (;;) { const c = Object.keys(PRICES).filter((k) => PRICES[k][g[k]] <= fish).sort((a, b) => PRICES[a][g[a]] - PRICES[b][g[b]])[0]; if (!c) return; fish -= PRICES[c][g[c]]; g[c]++; } };
      DAYS.forEach((d, i) => { for (let t = 1; ; t++) { n++; const k = kitOf(i, g), y = day(d, sort, k, d.every * k.every), ok = y.slept >= d.need; const q = per[i]; q.s.push(y.slept); q.calm.push(y.best); q.used.push(y.used); fish += ok ? 3 : 1; buy(); if (ok || t > 11) { q.tries.push(t); break; } } });
      plays.push(n);
    }
    if (name === 'good') DAYS.forEach((d, i) => { let few = 0, calm = 0; const g = { borrow: Math.min(5, i), quick: Math.min(4, i >> 1), rope: Math.min(3, i >> 2) }, k = kitOf(i, g); for (let r = 0; r < 30; r++) { const a = day(d, { ...sort, least: 4, cap: d.few }, k, d.every * k.every), b = day(d, sort, k, d.every * k.every); if (a.slept >= d.need && a.used <= d.few) few++; if (b.best >= d.calm) calm++; } console.log(`  paws of day ${i + 1}: few ${few}/30, calm ${calm}/30`); });
    console.log(name, 'plays', mean(plays).toFixed(1));
    per.forEach((q, i) => console.log(`  ${i + 1}: slept ${mean(q.s).toFixed(0)} of ${DAYS[i].len * DAYS[i].cats.length}, need ${DAYS[i].need} (${(mean(q.s) / DAYS[i].need).toFixed(2)}), tries ${mean(q.tries).toFixed(1)}, calm ${mean(q.calm).toFixed(0)}, used ${mean(q.used).toFixed(1)}`));
  }
  // The nap without end.
  for (const [name, sort] of Object.entries(SORTS)) { const a = []; for (let r = 0; r < N; r++) a.push(nap(sort)); a.sort((p, q) => p - q); console.log('nap', name, 'middle', a[N >> 1], 'best', a[N - 1]); }
  const { FIVE } = await import('./five.ts'); FIVE.forEach((f, i) => { const y = new Yard(50, f.cats, {}, { borrow: 99, rope: 0 }); f.things.forEach((k, j) => y.put(k, f.way[j])); while (y.t < 50) y.step(0.1); console.log('five', i + 1, y.news.some((n) => n.what === 'wake') ? 'NOT SOLVED' : 'solved'); });
}
