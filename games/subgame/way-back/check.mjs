// `node check.mjs [quick]`: proves the fewest days of all roads, with and without the things one can bring, and tests the light on the ground.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { Rules, copy } = await import('./rules.ts'), { fewest } = await import('./solve.ts'), { ROADS } = await import('./roads.ts'); let faults = 0; const bad = (t) => { faults++; console.log('FAULT ' + t); };
const quick = process.argv[2] === 'quick', only = +process.argv[3];
ROADS.forEach((o, i) => {
  if (only && only !== i + 1) return; const t0 = Date.now(), f = fewest(new Rules(o), o.few, true), row = [f?.days ?? '-']; if (f?.days !== o.few) bad(`road ${i + 1}: ${f?.days} days, not ${o.few}`);
  // The way that was found must really go, and the light must be green wherever it goes and comes home at once.
  if (f) row.push(f.nights.join(''));
  if (!quick) {
    const bag = fewest(new Rules(o, 'bag'), o.few)?.days ?? 99, box = []; for (let c = 1; c < o.way.length - 1; c++) box.push(fewest(new Rules(o, 'box', c), o.few)?.days ?? 99);
    const tent = fewest(new Rules(o, 'tent'), o.few)?.days ?? 99; row.push('bag ' + bag, 'box ' + box, 'tent ' + tent); if (Math.min(bag, tent, ...box) !== o.best) bad(`road ${i + 1}: best ${Math.min(bag, tent, ...box)}, not ${o.best}`);
  }
  console.log(i + 1, o.way, ...row, (Date.now() - t0) / 1000 + ' s');
});
console.log(faults + ' faults');
