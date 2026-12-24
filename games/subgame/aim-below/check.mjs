// Proves the lakes: `node check.mjs`. Every lake is walked through with the way written beside it, and two lazy ways are tried.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { cast, seen, LIE, WIDE } = await import('./rules.ts'), { LAKES } = await import('./lakes.ts');

let bad = 0;
const say = (ok, text) => { if (!ok) { bad++; console.log('FAULT ' + text); } };
const table = { clear: [4.5, 4.2, 3.3, 2.1], sugar: [4, 3.6, 2.4, 1.3], moon: [3.3, 2.8, 1.5, 0.8], hollow: [7.5, 7.8, 8.5, 9.7] };
for (const w in table) table[w].forEach((v, i) => say(Math.abs(seen(i * 3, 6, LIE[w]) - v) < 0.06, `${w} at ${i * 3} steps: ${seen(i * 3, 6, LIE[w]).toFixed(2)}, written ${v}`));

const lazy = [0, 0];
LAKES.forEach((lake, n) => {
  const lit = new Set();
  let room = 9, at = -1;
  for (const [boat, angle] of lake.way) {
    say(boat >= at && boat <= WIDE, `lake ${n + 1}: the boat would go back`); at = boat;
    // The angle is written in whole degrees; the best place near it counts, and how much room there is around it.
    let best = [];
    for (let a = angle - 1.2; a <= angle + 1.2; a += 0.05) { const t = cast(lake, boat, a); if (!t.ice) { const h = t.hits.map((v) => v.lamp); if (h.length > (best[0]?.length ?? 0)) best = [h]; else if (h.length && h.length === best[0]?.length) best.push(h); } }
    room = Math.min(room, best.length * 0.05);
    for (const l of best[0] ?? []) lit.add(l);
  }
  say(lit.size === lake.lamps.length, `lake ${n + 1}: the way lights ${lit.size} of ${lake.lamps.length}`);
  say(lake.way.length === lake.least, `lake ${n + 1}: ${lake.way.length} poles, written ${lake.least}`);
  // Lazy: throwing at what one sees, from three steps before each lamp; or always from straight above.
  const order = lake.lamps.map((p, i) => [p[0], i]).sort((a, b) => a[0] - b[0]);
  for (const kind of [0, 1]) {
    const on = new Set(); let boat = 0, left = lake.poles;
    for (const [x, i] of order) {
      if (on.has(i) || left <= 0) continue;
      boat = Math.max(boat, kind ? x : x - 3);
      const d = lake.lamps[i][1], angle = kind ? Math.atan2(x - boat, d + 1) : Math.atan2(x - boat, seen(x - boat, d, LIE[lake.water]) + 1), t = cast(lake, boat, angle * 180 / Math.PI);
      if (t.ice) continue;
      left--; for (const h of t.hits) on.add(h.lamp);
    }
    if (on.size === lake.lamps.length) lazy[kind]++;
  }
  console.log(`${n + 1} ${lake.name.zh}: ${lake.least}/${lake.poles} poles, narrowest throw ${room.toFixed(2)} degrees wide`);
});
say(lazy[0] <= 1, `${lazy[0]} lakes fall to throwing at what one sees`);
say(lazy[1] <= 2, `${lazy[1]} lakes fall to throwing from straight above`);
console.log(`lazy: at what one sees ${lazy[0]} lakes, from above ${lazy[1]} lakes; ${bad} faults`);
process.exit(bad ? 1 : 0);
