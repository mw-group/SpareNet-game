// node check.mjs : how long each pond takes, that every wooden sign can be done in at least twenty ways with the
// frogs of its pond, and that a good arrangement goes on working while things drift about.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { Water, settle } = await import('./rules.ts'), { FROGS, PONDS, PRICES } = await import('./ponds.ts');
let seed = +(process.argv[2] ?? 5), bad = 0;
const R = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
const free = (p, f, l) => l.every((g) => g === f || Math.hypot(g.x - f.x, g.y - f.y) > 10) && p.buds.every((b) => Math.hypot(b.x - f.x, b.y - f.y) > 9.5);
const spot = (p, l, id, fixed) => { for (;;) { const f = { id, x: 6 + R() * 88, y: 8 + R() * 124, beat: fixed ? FROGS[id].beat : (R() * 8) | 0, face: R() * 360 }; if (free(p, f, l)) return f; } };

// 1. Minutes until the pond is full. A player tries a few places for a new frog and moves some old ones now and then.
const WHO = { good: { tries: 20, moves: 8, hand: 30, eye: 0.75 }, average: { tries: 6, moves: 3, hand: 20, eye: 0.6 }, weak: { tries: 2, moves: 1, hand: 12, eye: 0.45 } };
function fill(i, k) {
  const p = PONDS[i], fixed = i < 2, pool = [...p.frogs]; let t = 0, dew = 0, l = [], rate = 0;
  while (l.length < p.most) {
    const price = PRICES[l.length] * p.dear, inc = rate * 7.5 * k.eye + k.hand, wait = Math.max(0.25, (price - dew) / inc);
    t += wait; dew += wait * inc - price;
    const id = pool.shift(); let best = null, b = -1;
    for (let q = 0; q < k.tries; q++) { const f = spot(p, l, id, fixed), v = settle(p, p.buds, [...l, f], null).dew; if (v > b) { b = v; best = f; } }
    l.push(best);
    for (let q = 0; q < k.moves * l.length; q++) { const o = l[(R() * l.length) | 0], f = spot(p, l.filter((x) => x !== o), o.id, fixed), m = l.map((x) => (x === o ? f : x)), v = settle(p, p.buds, m, null).dew; if (v > b) { b = v; l = m; } }
    rate = b;
  }
  return [t, l, rate * 7.5];
}
PONDS.forEach((p, i) => {
  const line = Object.entries(WHO).map(([n, k]) => { const r = [1, 2, 3, 4].map(() => fill(i, k)[0]), a = r.reduce((x, y) => x + y) / 4; if (n === 'average' && (a < 14 || a > 32)) bad++; return `${n} ${a.toFixed(0)} min`; });
  // 2. The best arrangement, run for twenty minutes with everything that drifts.
  const l = fill(i, WHO.good)[1], w = new Water(p), per = []; w.frogs = l;
  for (let m = 0; m < 20; m++) { const b = w.given; for (let q = 0; q < 1800; q++) { w.update(1 / 30); w.news.length = 0; } per.push(w.given - b); }
  const top = Math.max(...per), held = per.filter((v) => v > top * 0.6).length; if (held < 10) bad++;
  console.log(p.id.padEnd(7), line.join(', '), `| ${held} of 20 minutes above 60% of the best (${top})`);
});

// 3. The signs.
const win = (o, w, v = () => 1) => { let b = 0; for (const a of o) { const m = new Map(); for (const c of o) if ((c.at - a.at + 8) % 8 < w) m.set(c.bud, v(c)); b = Math.max(b, [...m.values()].reduce((x, y) => x + y, 0)); } return b; };
const GOAL = {
  two: (p, v) => win(v.open, 0.95) / 2, nohand: (p, v) => new Set(v.open.map((o) => o.bud)).size / p.buds.length, three: (p, v) => Math.max(0, ...v.open.map((o) => o.n)) / 3, beat3: (p, v) => win(v.open, 0.95) / 3,
  trio: (p, v) => win(v.open, 3.9) / 5, round: (p, v) => win(v.open, 3.9) / p.buds.length, neat: (p, v, l) => (l.length < 4 ? 0 : 1 - v.waste / 20), lilies: (p, v) => win(v.open.filter((o) => p.buds[o.bud].lily), 0.95) / 3,
  mirror: (p, v) => win(v.open, 3.9) / 6, cloud: (p, v) => Math.max(0, ...v.open.filter((o) => Math.hypot(p.buds[o.bud].x - 30, p.buds[o.bud].y - 84) < 21).map((o) => o.n)) / 3, beat10: (p, v) => win(v.open, 0.95) / 10,
};
const COUNT = { two: 4, nohand: 5, three: 4, beat3: 6, trio: 3, neat: 4, lilies: 6, mirror: 8, cloud: 5, shore: 4, wheel: 4 };
PONDS.forEach((p, i) => { for (const sign of p.signs) {
  if (sign === 'hand') continue;
  const n = COUNT[sign] ?? p.most, fixed = i < 2, twin = sign === 'mirror', t0 = Date.now(); let ways = 0, starts = 0;
  const both = (m) => { if (twin) for (let k = 0; k + 1 < m.length; k += 2) m[k + 1] = { ...m[k + 1], x: 100 - m[k].x, y: m[k].y, beat: m[k].beat }; return m; };
  while (ways < 20 && Date.now() - t0 < 6000) {
    starts++;
    const ids = twin ? p.frogs.filter((q) => !['late', 'monk', 'twice', 'parasol'].includes(q)) : sign === 'shore' ? ['drum', 'moon', ...p.frogs.filter((q) => q !== 'drum' && q !== 'moon')] : p.frogs;
    let l = []; for (let k = 0; k < n; k++) l.push(spot(p, l, ids[k], fixed)); l = both(l);
    const val = (m) => { if (!GOAL[sign]) return 1; const v = settle(p, p.buds, m, null); return GOAL[sign](p, v, m) + v.dew * 0.0002; };
    let b = val(l);
    for (let q = 0; q < 1500 && b < 1; q++) { const o = l[(R() * l.length) | 0], f = R() < 0.4 && !fixed ? { ...o, beat: (R() * 8) | 0 } : R() < 0.5 ? { ...o, x: Math.min(94, Math.max(6, o.x + R() * 12 - 6)), y: Math.min(132, Math.max(8, o.y + R() * 12 - 6)) } : spot(p, l, o.id, fixed), m = both(l.map((x) => (x === o ? f : x))), v = val(m); if (v >= b) { b = v; l = m; } }
    if (b < 1 || !l.every((f) => free(p, f, l))) continue;
    const w = new Water(p); w.frogs = l; let hit = false;
    for (let q = 0; q < 2400 && !hit; q++) { w.update(1 / 60); hit = w.news.some((e) => e.kind === 'page' && e.page === sign); w.news.length = 0; }
    if (hit) ways++;
  }
  if (ways < 20) bad++;
  console.log(p.id.padEnd(7), sign.padEnd(7), ways, 'ways from', starts, 'starts');
} });
console.log(bad ? `${bad} FAULTS` : 'all good'); process.exit(bad ? 1 : 0);
