// node check.mjs [runs]    made-up players walk all twelve villages; then a perfect hand runs every obstacle at every speed
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), runs = Number(process.argv[2] ?? 60);
const WHO = { good: { hand: 0.5, head: 0.92 }, usual: { hand: 1, head: 0.7 }, weak: { hand: 1.9, head: 0.4 } };
for (const [name, p] of Object.entries(WHO)) {
  const tries = Array(12).fill(0), over = Array(12).fill(0), first = Array(12).fill(0), pick = {}, held = {}; let minutes = 0, stuck = 0;
  for (let g = 0; g < runs; g++) {
    const roll = R.dice(g * 7919 + 11), wares = []; let purse = 0;
    for (let i = 0; i < 12; i++) {
      const v = R.VILLAGES[i]; let won = false, t = 0;
      const day = () => {
        const d = new R.Day(v.laps, R.gearOf(wares), v.has); let before = [];
        for (;;) {
          minutes += (R.cellTime(d.lap) * 20 + 6) / 60;
          const r = R.lapBy(d, p, roll); d.stride = r.stride; d.milk += r.milk; d.extra = r.extra; d.buttons = r.buttons; d.lap = r.lap;
          if (d.buttons <= 0 || d.lap >= v.laps) return d.milk;
          before = R.offer(i + 1, d.gear.many, roll, before); for (const k of before) held[k] = (held[k] ?? 0) + 1;
          const [k, c] = R.plan(d, before, p, roll); d.place(k, c); pick[k] = (pick[k] ?? 0) + 1;
        }
      };
      while (!won && t < 40) {
        t++; const m = day(); won = m >= v.goal; if (t === 1) { over[i] += m / v.goal; first[i] += won ? 1 : 0; }
        purse += R.marks(m, v.goal, won); for (const w of R.WARES) if (!wares.includes(w.id) && purse >= w.price) { purse -= w.price; wares.push(w.id); }
      }
      tries[i] += t; if (!won) stuck++;
    }
  }
  console.log(name, '\n   tries', tries.map((t) => (t / runs).toFixed(1)).join(' '), '\n   milk/goal first go', over.map((t) => (t / runs).toFixed(2)).join(' '), '\n   first go passed %', first.map((t) => Math.round((t / runs) * 100)).join(' '), ' minutes', Math.round(minutes / runs), 'stuck', stuck, '\n   picked when held out', R.NAMES.map((k) => `${k} ${Math.round(((pick[k] ?? 0) / (held[k] ?? 1)) * 100)}%`).join(', '));
}
// The hand: presses at the best moment, every obstacle beside every other, lap 1 to 31.
let bad = 0, n = 0; const solid = R.NAMES.filter((k) => R.THINGS[k].how !== 'pass');
for (let lap = 0; lap <= 30; lap++) for (const a of solid) for (const b of solid) {
  const d = new R.Day(99, R.gearOf([]), [[a, 5], [b, 6], [a, 7]]), p = new R.Pilot(); d.lap = lap;
  for (let i = 0; i < 4000 && d.pos < 9; i++) { p.step(d); d.step(1 / 120); }
  n++; if (d.shoes.some(Boolean)) { bad++; if (bad < 8) console.log('  trips', a, b, a, 'lap', lap + 1); }
}
console.log('perfect hand, three in a row:', n - bad, 'of', n, 'clean');
