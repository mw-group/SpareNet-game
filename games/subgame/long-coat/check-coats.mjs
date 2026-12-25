// Proves the six garments: everybody can be satisfied, how many ways stay open, how far somebody comes who looks 0, 1, 2 owners ahead. node --experimental-strip-types check-coats.mjs
import { GARMENTS, START, reach, misses, fortune, LEARN, family, dice, replay, regret, sewn, LEN, SLEEVE, WARM, CLOTH, TONE } from './rules.ts';
const NAMES = ['coat', 'apron', 'cape', 'shawl', 'gown', 'work'], key = (s) => s.join(); let bad = 0;
const g = dice(7), any = (l) => l[Math.floor(g() * l.length)];
GARMENTS.forEach((own, n) => {
  const can = fortune(own); let alive = new Map([[key(START), START]]); const left = [];
  own.forEach((o, i) => { const next = new Map(); for (const s of alive.values()) for (const q of reach(s)) if (!misses(q.s, o.wish).length && can(q.s, i + 1)) next.set(key(q.s), q.s); alive = next; left.push(next.size); });
  if (!left[7]) bad++;
  // Somebody who looks `far` owners ahead: takes at random one of the results that make the most of them content, with the least work.
  const cache = new Map(), worth = (s, i, far) => { if (i > 7 || far < 0) return 0; const k = key(s) + i + ',' + far; if (cache.has(k)) return cache.get(k); let v = 0; for (const q of reach(s)) { v = Math.max(v, (misses(q.s, own[i].wish).length ? 0 : 1) + worth(q.s, i + 1, far - 1)); if (v > far || v >= 8 - i) break; } cache.set(k, v); return v; };
  const mean = (far, runs) => { let sum = 0; for (let r = 0; r < runs; r++) { let s = START; own.forEach((o, i) => { const l = reach(s).map((q) => ({ q, v: (misses(q.s, o.wish).length ? 0 : 1) + worth(q.s, i + 1, far - 1) })), top = Math.max(...l.map((x) => x.v)), good = l.filter((x) => x.v === top), few = Math.min(...good.map((x) => x.q.way.length)), pick = any(far ? good.filter((x) => x.q.way.length === few) : good); s = pick.q.s; if (!misses(s, o.wish).length) sum++; }); } return (sum / runs).toFixed(1); };
  console.log(NAMES[n].padEnd(6), 'open', left.join(' '), '| sees 0:', mean(0, 60), '1:', mean(1, 40), '2:', mean(2, 30));
});
// The first garment with the crafts that are known by then.
{ const own = GARMENTS[0], can = (s, i) => i > 7 || reach(s, LEARN[i]).some((q) => !misses(q.s, own[i].wish).length && can(q.s, i + 1)); const t = Date.now(); const ok = can(START, 0); console.log('first time, tools one after another:', ok, Date.now() - t, 'ms'); if (!ok) bad++; }
// Families: always a way for all eight.
let slow = 0; for (let s = 1; s <= 40; s++) { const t = Date.now(), own = family(s, [1, 2, 3, 4, 5, 6, 7, 8]); slow = Math.max(slow, Date.now() - t); if (!fortune(own)(START, 0)) { bad++; console.log('family', s, 'has no way'); } } console.log('40 families, slowest', slow, 'ms');
// What is seen on the cloth agrees with the numbers.
for (let r = 0; r < 500; r++) { const ways = []; for (let i = 0; i < 8; i++) ways.push([0, 1, 2].map(() => Math.floor(g() * 8))); const q = replay(ways), c = sewn(q.ways), s = q.states[7]; if (c.body.length !== s[LEN] || c.arm.length !== s[SLEEVE] || c.warm !== s[WARM] || c.box.length !== s[CLOTH] || (c.body[0] & 7) !== s[TONE]) { bad++; console.log('cloth differs', s, JSON.stringify(c)); break; } }
console.log('regret of a careless coat:', regret(GARMENTS[0], [[1, 1, 1], [5, 5], [5, 5], [], [], [], [], []]));
console.log(bad ? 'FAULTS ' + bad : 'all right');
