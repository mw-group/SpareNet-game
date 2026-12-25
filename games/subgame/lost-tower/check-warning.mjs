// Is the bird right? node check-warning.mjs [level]: goes the best way through every zone and asks after each act, as the
// game does, whether a way is still seen. Every "no" is a false alarm, since the way that is being gone does exist.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { addZone } = await import('./rules.ts');
(await import('./content/zones.ts')).default.forEach((z) => addZone(z));
const { begin } = await import('./rules.ts');
const { Solver, toState, asState, way } = await import('./solve.ts');
for (const level of process.argv[2] ? [+process.argv[2]] : [0, 1, 2]) {
  let s = begin(level);
  for (let zone = 0; zone < 5; zone++) {
    const ends = [0, 1, 2, 3, 4].map((m) => new Solver(s, 80, zone, m).all().best).filter(Boolean).sort((a, b) => b.hp - a.hp), end = ends[0], line = [];
    if (!end) { console.log(`level ${level} zone ${zone + 1}: no way`); break; }
    for (let n = end.last; n; n = n.last) line.unshift(n);
    let alarms = 0, second = 0, slow = 0;
    line.forEach((n) => {
      const st = asState(n, s, zone), t = Date.now();
      let seen = !!new Solver(st, 26, zone).all().best;
      for (let m = 1; m < 5 && !seen; m++) { second += m === 1; seen = !!new Solver(st, 40, zone, m).all().best; }
      slow = Math.max(slow, Date.now() - t); if (!seen) alarms++;
    });
    console.log(`level ${level} zone ${zone + 1}: ${line.length} positions, ${second} needed a second look, ${alarms} false alarms, longest ${slow} ms`);
    s = toState(end, s, zone);
  }
}
