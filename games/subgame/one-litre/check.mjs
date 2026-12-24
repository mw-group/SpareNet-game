// node check.mjs [runs]: made-up drivers go through the twelve roads, earn, buy, and try again.
import { best, drive, floor, steady } from './lines-make.mjs';
const { ROADS, PRICES, LIFT, endless } = await import('./roads.ts'), { PLAIN, WARP, FULL, Track, Truck } = await import('./truck.ts'), { LINES } = await import('./lines.ts');
/** sure: how many stretches are driven as the best plan would; off: how wrongly speed is judged (km/h); learn: gain with every try. */
export const SORTS = { good: { sure: 0.9, off: 1.5, learn: 0.03 }, plain: { sure: 0.5, off: 3, learn: 0.05 }, fresh: { sure: 0.2, off: 5, learn: 0.05 } };
const memo = new Map(), plan = (i, kit) => { const k = `${i}|${kit.tyres}${kit.nose}${kit.body}`; if (!memo.has(k)) memo.set(k, best(ROADS[i], kit, ROADS[i].time * 0.94) ?? best(ROADS[i], kit, 999)); return memo.get(k).p; };
const g = () => { let s = 0; for (let i = 0; i < 6; i++) s += Math.random(); return (s - 3) * 1.41; };
/** One long burn, then rolling down to a low speed: what people do without thinking far ahead. */
export function human(sort, p, tries) {
  let part = -1, wise = true, off = 0, late = 0; const sure = Math.min(0.97, sort.sure + sort.learn * tries);
  return (t) => {
    const q = Math.floor(t.x / 600); if (q !== part) { part = q; wise = Math.random() < sure; off = g() * sort.off; }
    if (wise && p) { const v = t.v; t.v = Math.max(0, v + off / 3.6); const b = p(t); t.v = v; return b; }
    const v = t.v * 3.6 + off, lim = t.track.limit(t.x) - 2, crest = t.track.slope(t.x + 60) < -0.01; if (crest && v > 18) return false; return t.on ? v < Math.min(58, lim) : v < Math.min(27, lim - 8);
  };
}
export function career(sort, buys = ['tyres', 'nose', 'body'], cap = 40) {
  const kit = { ...PLAIN }, log = []; let ml = 0, all = 0;
  for (let i = 0; i < ROADS.length; i++) for (let k = 1; ; k++) {
    all++; const r = ROADS[i], t = drive(r, kit, human(sort, plan(i, kit), k - 1)), there = t.x >= new Track(r).len, ok = there && t.t / WARP <= r.time && t.fuel >= r.need; ml += there ? Math.round(ok ? t.fuel : t.fuel / 2) : LIFT; if (k === 1) log[i] = { fuel: there ? t.fuel : 0, sec: t.t / WARP, there, tries: 1, kit: kit.tyres + kit.nose + kit.body };
    for (;;) { const c = buys.filter((b) => PRICES[b][kit[b]] <= ml).sort((a, b) => PRICES[a][kit[a]] - PRICES[b][kit[b]])[0]; if (!c) break; ml -= PRICES[c][kit[c]]; kit[c]++; }
    if (ok || k >= cap) { log[i].tries = k; if (!ok) return { all, log, stuck: i + 1 }; break; }
  }
  return { all, log, stuck: 0 };
}
if (process.argv[1].endsWith('check.mjs')) {
  const N = +(process.argv[2] ?? 60), mean = (a) => a.reduce((s, v) => s + v, 0) / Math.max(1, a.length), mid = (a) => [...a].sort((p, q) => p - q)[a.length >> 1];
  for (const [n, s] of Object.entries(SORTS)) { const c = Array.from({ length: N }, () => career(s)); console.log(n, 'runs', mean(c.map((q) => q.all)).toFixed(1), 'stuck', c.filter((q) => q.stuck).length); if (process.argv[3]) ROADS.forEach((r, i) => { const a = c.map((q) => q.log[i]).filter(Boolean); console.log(`  ${i + 1}: left ${mid(a.map((q) => q.fuel)).toFixed(0)} need ${r.need}, sec ${mid(a.map((q) => q.sec)).toFixed(0)}/${r.time}, tries ${mean(a.map((q) => q.tries)).toFixed(1)} most ${Math.max(...a.map((q) => q.tries))}, kit ${mean(a.map((q) => q.kit)).toFixed(1)}`); }); }
  console.log('without any part, stuck at', [1, 2, 3, 4, 5].map(() => career(SORTS.plain, []).stuck).join(' '), ' only tyres', [1, 2, 3].map(() => career(SORTS.plain, ['tyres']).stuck).join(' '));
  for (const [n, f] of [['always forty', steady(36, 47)], ['floor', floor]]) console.log(n, ROADS.map((r) => { const t = drive(r, PLAIN, f); return t.x >= new Track(r).len && t.fuel >= r.need && t.t / WARP <= r.time ? 'yes' : 'no'; }).join(' '));
  const full = { tyres: 4, nose: 4, body: 3 }; console.log('fully fitted plain driver beats Qin', ROADS.map((r, i) => { let w = 0; for (let q = 0; q < 20; q++) { const t = drive(r, full, human(SORTS.plain, plan(i, full), 0)); if (FULL - t.fuel < LINES[i].qin.used && t.x > 4000) w++; } return w; }).join(' '), 'of 20');
  // The road without an end, plain truck.
  const far = (f) => { const a = []; for (let q = 0; q < 30; q++) { const r = endless(), t = new Truck(new Track(r)); while (t.t < 6000 && !(t.fuel <= 0 && t.still)) t.step(0.1, f()(t)); a.push(t.x / 1000); } a.sort((p, q) => p - q); return `${a[15].toFixed(1)} best ${a[29].toFixed(1)}`; };
  const roll = (hi, lo) => () => (t) => { const v = t.v * 3.6, lim = t.track.limit(t.x) - 1; if (t.track.slope(t.x + 60) < -0.01 && v > 12) return false; return t.on ? v < Math.min(hi, lim) : v < Math.min(lo, lim - 8); };
  console.log('endless: long burns', far(roll(50, 16)), ' plain', far(roll(58, 27)), ' floor', far(() => floor));
}
