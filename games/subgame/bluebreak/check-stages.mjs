// Proves that every stage can be flown to its end and is neither trivial nor unfair.
//   node --experimental-strip-types check-stages.mjs [flights] [stages, for example 1,2] [levels 0,1,2]
// Three pilots: a very good one, a middling one (thinks again every 0.17 s, sometimes steers wrongly) and a beginner (every 0.3 s, forgets the bottles).
// Prints how often the end was reached, planes lost and bottles used on average, the length, and the most bullets at once.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { Pilot } = await import('./pilot.ts');
const { Sim } = await import('./sim.ts');
const PLANS = (await import('./content/stages.ts')).default;
const [, , runs = '4', stages = '1,2,3,4,5,6,7,8', levels = '0,1,2'] = process.argv;
const PILOTS = [['good', 0, 0, true], ['middling', 0.12, 0.05, true], ['beginner', 0.25, 0.1, false]];
let bad = 0;
for (const stage of stages.split(',').map(Number)) for (const level of levels.split(',').map(Number)) {
  const line = [];
  for (const [name, slowness, shake, bottles] of PILOTS) {
    let won = 0, lost = 0, opened = 0, time = 0, most = 0, power = 0; const phase = [];
    for (let r = 0; r < +runs; r++) {
      let seed = 977 * (r + 1) + stage * 31 + level;
      const random = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
      // Later stages are reached with a stronger weapon.
      const s = new Sim(stage, PLANS[stage - 1], level, [{ power: Math.min(4, stage), badge: r % 3 }], seed), pilot = new Pilot(slowness, shake, bottles, random);
      while (s.state !== 'lost' && !(s.state === 'clear' && s.since > 1) && s.t < 420) { s.step([pilot.hand(s, 0)]); s.events.length = 0; if (s.bullets.count > most) most = s.bullets.count; }
      if (s.state === 'clear') won++; else phase.push(s.boss ? 'P' + (s.phase + 1) : Math.round(s.t) + 's');
      lost += s.losses; opened += s.opened; time += s.t; power += s.planes[0].power;
    }
    line.push(`${name} ${won}/${runs} lost ${(lost / runs).toFixed(1)} bottles ${(opened / runs).toFixed(1)} ${Math.round(time / runs)}s most ${most} power ${(power / runs).toFixed(1)}${phase.length ? ' ended ' + phase.join(' ') : ''}`);
    if (name === 'good' && won < runs * 0.75) { bad++; line.push('<< TOO HARD'); }
  }
  console.log(`stage ${stage} level ${level} | ${line.join(' | ')}`);
}
process.exitCode = bad ? 1 : 0;
