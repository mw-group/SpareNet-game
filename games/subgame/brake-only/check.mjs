// node check.mjs: made-up lift boys of three sorts run the twelve days with what the tips buy, then the endless day.
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent("export async function resolve(s,c,n){return n(s.startsWith('./')&&!/\\.[a-z]+$/.test(s)?s+'.ts':s,c)}"));
const { Lift, seatsOf } = await import('./lift.ts'), { DAYS, PRICES, guests, kitOf, FAIR, nextGuest, dice } = await import('./days.ts');
const gauss = () => { let s = 0; for (let i = 0; i < 6; i++) s += Math.random(); return (s - 3) * 1.41; };
/** Chooses the next stop: what is gained there, divided by the seconds until then. */
export function choose(l, p) {
  let best = null; const here = Math.round(l.a), high = l.high, w = [l.weight(0), l.weight(1)];
  for (let t = 0; t < l.n; t++) {
    if (t === here) continue; const up = t > here, natural = up ? w[1] - w[0] : w[0] - w[1], sinks = up ? 1 : 0; let pour = 0;
    if (natural < 60) { if (sinks !== high) continue; pour = 90 - natural; if (pour > l.tank - l.cars[high].water) continue; }
    const diff = natural + pour, acc = (diff / (w[0] + w[1] + pour + 200)) * 2.6, d = Math.abs(t - here), top = Math.min(3.2, Math.sqrt(2 * acc * d)), time = pour / l.kit.pour + d / top + top / 2 / acc + 1.2; let gain = 0;
    [t, l.n - 1 - t].forEach((f, c) => { gain += l.cars[c].riders.filter((r) => r.to === f).length; let free = l.free(c) + l.cars[c].riders.filter((r) => r.to === f).reduce((s, r) => s + seatsOf(r.kind), 0); for (const r of l.waiting) if (r.from === f && free >= seatsOf(r.kind)) { free -= seatsOf(r.kind); gain += 0.5; } });
    const v = gain / time; if (gain && (!best || v * (1 + (Math.random() - 0.5) * p.dull) > best.v)) best = { t, v, pour };
  }
  return best;
}
/** Runs until the end; the lift boy decides, holds and lets go. */
export function play(l, p, until, feed) {
  let plan = null, think = 0, target = 0, err = 0;
  while (!until(l)) {
    feed?.(l); l.news.length = 0; l.pour = false;
    if (l.state === 'open' && l.idle && (think -= 0.02) <= 0) { plan = choose(l, p); think = p.think; if (plan) { target = l.cars[l.high].water + plan.pour; err = gauss() * p.miss; } }
    if (l.state === 'stop' && !plan) l.door();
    if (plan) { const hi = l.cars[l.high]; if (l.state !== 'run' && l.state !== 'align' && plan.pour && hi.water < target - 1) l.pour = true; else if (l.state === 'open' || l.state === 'stop' || l.go) { l.go = true; const d = Math.abs(plan.t - l.a), stop = (l.v * l.v) / 2 / l.kit.brake; if (d <= stop + 0.02 + err || (Math.sign(plan.t - l.a) !== Math.sign(l.v) && l.v)) { l.go = false; plan = null; l.wish = true; think = p.think; } } }
    l.step(0.02);
  }
  return l;
}
export const BOYS = { good: { think: 0.25, miss: 0.07, dull: 0.1 }, plain: { think: 0.5, miss: 0.13, dull: 0.4 }, new: { think: 0.9, miss: 0.22, dull: 0.9 } };
const med = (a) => [...a].sort((x, y) => x - y)[a.length >> 1], avg = (a) => a.reduce((s, x) => s + x, 0) / a.length;
if (process.argv[1].endsWith('check.mjs')) {
  // The riddles: their known way is driven by the real cars.
  const { DRY } = await import('./dry.ts'), { person } = await import('./days.ts');
  DRY.forEach((d, i) => { const l = new Lift(d.floors, { ...FAIR, seats: 3 }, d.people.map(([k, f, t], q) => ({ ...person(q, k, f, t, 0, () => 0), left: 1e9 }))); l.step(0.02); l.door(); for (const t of d.way) { while (!l.idle) l.step(0.02); l.go = true; for (let q = 0; q < 5000 && l.state !== 'stop' && l.state !== 'align'; q++) { if (Math.abs(t - l.a) <= (l.v * l.v) / 2 / l.kit.brake + 0.02) { l.go = false; l.wish = true; } l.step(0.02); } } while (!l.idle) l.step(0.02); const ok = l.home === d.people.length && !l.used; console.log('riddle', i + 1, ok ? 'solved' : 'NOT SOLVED ' + l.home, d.way.join('-')); if (!ok) process.exitCode = 1; });
  const runs = 24;
  for (const [name, p] of Object.entries(BOYS)) {
    const rows = DAYS.map(() => ({ first: [], tries: 0, tips: [], water: [], walked: [], dry: [] })), total = [];
    for (let r = 0; r < runs; r++) {
      const own = { pipe: 0, seat: 0, brake: 0, door: 0 }; let money = 0, plays = 0;
      DAYS.forEach((d, i) => { for (let k = 0; k < 12; k++) {
        const l = play(new Lift(d.floors, kitOf(own), guests(i)), p, (q) => q.time >= d.seconds || q.home === d.people), ok = l.home >= d.quota; plays++; rows[i].tries++; if (!k) { rows[i].first.push(l.home); rows[i].water.push(l.used); rows[i].walked.push(l.walked); rows[i].dry.push(l.dry); } const got = ok ? l.tips : l.home; money += got; rows[i].tips.push(got);
        for (;;) { const buy = Object.keys(PRICES).filter((q) => PRICES[q][own[q]] <= money && (q !== 'seat' || i >= 2 + own.seat * 4)).sort((x, y) => PRICES[x][own[x]] - PRICES[y][own[y]])[0]; if (!buy) break; money -= PRICES[buy][own[buy]]; own[buy]++; } if (ok) break; } });
      total.push(plays);
    }
    console.log(name, 'plays', avg(total).toFixed(1), rows.map((q, i) => `\n  ${i + 1}: home ${avg(q.first).toFixed(1)}/${DAYS[i].quota}/${DAYS[i].people} tries ${(q.tries / runs).toFixed(1)} tips ${avg(q.tips).toFixed(0)} water ${Math.round(med(q.water))} walked ${avg(q.walked).toFixed(1)} dry ${avg(q.dry).toFixed(1)}`).join(''));
  }
  for (const [name, p] of Object.entries(BOYS)) { const r = Array.from({ length: 12 }, () => { let id = 0, at = 0; const rnd = dice(Math.floor(Math.random() * 1e6)), l = new Lift(6, FAIR); play(l, p, (q) => q.walked >= 6 || q.time > 2400, (q) => { while (at < q.time + 20) { const g = nextGuest(id, at, 6, rnd); id += g.length; at = g[0].at; q.coming.push(...g); } }); return [l.home, l.time]; }); console.log('endless', name, med(r.map((q) => q[0])), Math.round(med(r.map((q) => q[1]))) + 's'); }
}
