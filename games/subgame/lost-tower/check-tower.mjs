// Proves the tower, zone after zone: node check-tower.mjs [width] [levels] [zones] [-v]
//
// Three ways of playing go through all zones one after another. "master" always takes the best end the search finds.
// "planner" is an attentive person: a narrow search, and of the ends found the one in the middle. Each goes into the
// next zone with what is left. For every zone it also tells how many of 200 people who plan nothing would get through
// from where the planner stands; the game's bird warns those and takes them back.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { addZone } = await import('./rules.ts');
(await import('./content/zones.ts')).default.forEach((z) => addZone(z));
const { begin, copy, TOWER, CELLS, fight } = await import('./rules.ts');
const { Solver, toState, way } = await import('./solve.ts');
const args = process.argv.slice(2).filter((a) => a !== '-v'), show = process.argv.includes('-v');
const width = +(args[0] ?? 120), levels = (args[1] ?? '0,1,2').split(',').map(Number), zones = +(args[2] ?? 5);
const seeded = (n) => () => { n = (Math.imul(n, 1664525) + 1013904223) >>> 0; return n / 4294967296; };
let bad = 0;
for (const level of levels) for (const who of ['master', 'planner']) {
  let s = begin(level), line = '';
  for (let zone = 0; zone < zones; zone++) {
    const ends = [];
    for (let more = 0; more < 5; more++) { const solver = new Solver(s, who === 'master' ? width : 24, zone, more), q = solver.all(who === 'planner'); if (who === 'master') { if (q.best) ends.push(q.best); } else ends.push(...q.ends); }
    ends.sort((a, b) => b.hp - a.hp);
    const end = who === 'master' ? ends[0] : ends[ends.length >> 1];
    if (!end) { console.log(`level ${level} ${who} zone ${zone + 1}: NO WAY from ${s.hp} ${s.atk}/${s.def} keys ${s.keys}`); bad++; break; }
    const lord = fight(end.last, TOWER.flatMap((p) => p.plan).find((w) => w.kind === 'beast' && w.beast.lord && w.beast.id === ['stand', 'bear', 'index', 'clock', 'gloam'][zone]).beast, level).loss;
    let folk = '';
    if (who === 'planner') {
      const v = new Solver(s, 1, zone), rnd = seeded(7 + level); let ok = 0; const N = 60;
      for (let i = 0; i < N; i++) { let n = v.root(); for (;;) { const l = v.next(n), w = l.find((c) => c.won); const r = l.filter((c) => !c.won); if (w && (!r.length || w.hp > n.hp * 0.5)) { ok++; break; } if (!r.length) break; n = r.map((c) => [c, (n.hp - c.hp > n.hp * 0.35 ? -500 : 0) + rnd() * 100]).sort((a, b) => b[1] - a[1])[0][0]; } }
      folk = `; without a plan ${Math.round((ok / N) * 100)} of 100`;
    }
    console.log(`level ${level} ${who.padEnd(7)} zone ${zone + 1}: from ${s.hp} ${s.atk}/${s.def} k${s.keys} to ${end.hp} ${end.atk}/${end.def} k${end.keys} gold ${end.gold} light ${end.light}, lord cost ${lord}, bought ${end.bought - s.bought}+${end.lit - s.lit}, ends ${ends.length}${folk}`);
    if (show) console.log('   ' + way(end).join(' > '));
    s = toState(end, s, zone);
  }
}
console.log(bad ? bad + ' faults' : 'all good');
