// Counts the most that can be scored in every place, for `limits` in content/stages.ts: node check-limits.mjs
// Two planes that cannot be hit and never fire: every wave stays as long as it can, every part of the big machine lasts
// its full time, so more bullets come than in any real flight. Then every one of them is taken for a close call that
// turns into a sun, everything is stopped, and every gift is one too many.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { Sim, LEVEL } = await import('./sim.ts');
const { default: PLANS, limits } = await import('./content/stages.ts');
/** What a sun is worth: itself and its part of a bottle, which counts 10000 when all are full. */
const SUN = 100 + 1.3 * 100;
let bad = 0, sum = 0;
PLANS.forEach((plan, i) => {
  let most = 0;
  for (const seed of [3, 77, 4021]) {
    const s = new Sim(i + 1, plan, LEVEL, [{}, {}], seed);
    let bullets = 0, points = 0, foes = 0, gifts = 0, life = 0;
    const add = s.bullets.add.bind(s.bullets);
    s.bullets.add = (...a) => { bullets++; return add(...a); };
    const seen = new Set();
    while (s.state !== 'clear' && s.t < 900) {
      for (const p of s.planes) { p.safe = 9; p.fire = 9; p.y = -500; }
      s.step([]); s.events.length = 0;
      for (const f of s.foes) if (!seen.has(f.id) && f !== s.boss) { seen.add(f.id); foes++; points += f.def.points; life += f.hp; if (f.gift) gifts++; points += Math.min(9, 1 + Math.floor(f.full / 9)) * SUN; }
    }
    const phases = plan.boss.phases;
    for (const p of phases) { life += p.hp * 1.6; gifts++; points += 5000 * (i + 1) + 10 * SUN; }
    points += 20000 * (i + 1) + 26 * SUN;
    // A lost plane leaves a badge, a bar that is full a bottle.
    gifts += 12;
    const all = bullets * (50 + 0.45 * 100 + 10 + 0.12 * SUN) + points + life * 10 + gifts * 11000;
    most = Math.max(most, all);
    if (process.argv[2] === 'show') console.log(`   ${bullets} bullets, ${foes} machines, ${Math.round(s.t)} s`);
  }
  const l = limits[i];
  sum += l.score;
  if (l.score < most || l.rank !== sum) bad++;
  console.log(`stage ${i + 1}: at most ${Math.round(most)}, limit ${l.score}, ranking ${l.rank}${l.score < most ? '  << TOO LOW' : ''}`);
});
console.log(bad ? bad + ' problems' : 'all good');
process.exitCode = bad ? 1 : 0;
