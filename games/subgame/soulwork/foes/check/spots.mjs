// Is there a place at which nothing happens to one who just stands there? The foe has its back to a wall and cannot give way (nor step forward: far off it misses).
// node foes/check/spots.mjs : for each distance from skin to skin (across) and each way he moves (down: metres a second round it) the longest wait for a move and the hits in a minute.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { Ring, NO } = await import('./ring.mts'), { Pack } = await import('../pack.ts'), foes = (await import('../../content/foes.ts')).default;
const GAPS = [0.05, 0.4, 0.8, 1.2, 1.6, 2, 2.4, 2.8, 3.4, 4, 5];
let bad = 0; // The catcher is not here: whoever stands still is not heard, and that is its way round.
for (const [sort, phase] of [['tethered', 0], ['leadback', 0], ['hookarm', 0], ['swallower', 0], ['swallower', 1], ['shutin', 0], ['household', 0], ['household', 1], ['leaner', 0], ['recarver', 0], ['straightener', 0], ['straightener', 1]]) {
  const s = foes[sort], far = s.phases[phase].keep[1], gaps = GAPS.filter((g) => g <= far);
  console.log(`\n${sort} phase ${phase}  keeps ${s.phases[phase].keep.join('-')}\n${''.padEnd(7)}${gaps.map((g) => String(g).padStart(9)).join('')}`);
  for (const v of [0, 2.2, 4.4, 6.6]) {
    const row = gaps.map((g) => {
      let seed = 11; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
      const ring = new Ring(foes, [{ sort, x: 0, z: 5 }], rnd), pack = new Pack(foes, rnd), h = ring.hero, f = ring.foes[0], d = g + s.radius + h.r;
      let idle = 0, worst = 0, hits = 0; f.face = 0;
      let a = 0; const put = () => { a += v / d / 60; f.x = 0; f.z = 5; h.x = Math.sin(a) * d; h.z = 5 + Math.cos(a) * d; h.hp = h.hpMax = 9999; f.hp = phase ? s.hp * 0.4 : f.hpMax; };
      for (let i = 0; i < 60 * 60; i++) {
        put();
        ring.step(NO, pack.step(1 / 60, h, ring.foes, ring.field));
        idle = f.stance === 'act' ? 0 : idle + 1 / 60; if (i > 300) worst = Math.max(worst, idle);
      }
      hits = ring.news.filter((n) => n.t === 'hit' && n.who === h).length;
      if (worst > 6) bad++;
      return `${worst.toFixed(1)}/${hits}`.padStart(9) ;
    });
    console.log(String(v).padEnd(7) + row.join(''));
  }
}
console.log(`\nplaces with a wait over 6 s: ${bad}`);
