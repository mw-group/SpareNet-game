// The particular habits of the foes of the second area, each tried in the real fight without a picture.
// node foes/check/cases.mjs : prints one line for each, "no" where it does not do what docs/FOES.md says.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { Ring, NO, bearing } = await import('./ring.mts'), { Pack } = await import('../pack.ts'), foes = (await import('../../content/foes.ts')).default;
let bad = 0;
const say = (what, ok, more = '') => { if (!ok) bad++; console.log(`${ok ? 'yes' : 'no '}  ${what}  ${more}`); };
const make = (place, seed = 7) => {
  const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647, ring = new Ring(foes, place, rnd), pack = new Pack(foes, rnd), seen = [];
  const run = (secs, each = () => {}, wish = () => NO) => {
    for (let i = 0; i < secs * 60; i++) {
      each(ring); const o = pack.step(1 / 60, ring.hero, ring.foes, ring.field); ring.step(wish(ring), o);
      for (const f of ring.foes) if (f.stance === 'act' && f.t < 1 / 50 + 1 / 60 && seen.at(-1)?.move !== f.move) seen.push({ id: f.id, move: f.move, at: ring.now });
      for (const [id, q] of o) if (q.take) seen.push({ id, move: 'take', at: ring.now });
    }
  };
  return { ring, pack, run, seen };
};
const well = (r) => { r.hero.hp = r.hero.hpMax = 9999; };

// The house runs to what falls and catches it.
{
  const { ring, run, seen } = make([{ sort: 'household', x: 0, z: 5 }]); ring.hero.x = 0; ring.hero.z = -4; ring.foes[0].hp = 1000;
  run(4, well); ring.field.falls = [{ x: 4, z: 2, r: 1.2, at: ring.now + 2.6 }]; let near = 99;
  run(4, (r) => { well(r); if (Math.abs(r.now - r.field.falls[0].at) < 0.05) near = Math.min(near, Math.hypot(r.foes[0].x - 4, r.foes[0].z - 2)); });
  const c = seen.find((q) => q.move === 'catch'); say('household catches what falls', !!c, c ? `at ${c.at.toFixed(1)} s, due ${ring.field.falls[0].at.toFixed(1)} s, ${near.toFixed(1)} m off, life ${ring.foes[0].hp.toFixed(0)} from 1000` : `${near.toFixed(1)} m off`);
}
// In phase two nobody catches any more.
{
  const { ring, run, seen } = make([{ sort: 'household', x: 0, z: 5 }]); ring.hero.x = 0; ring.hero.z = 0; ring.foes[0].hp = 600;
  run(8, well); ring.field.falls = [{ x: 4, z: 8, r: 1.2, at: ring.now + 2.6 }]; run(4, well);
  say('the family round the table lets it fall', seen.some((q) => q.move === 'collapse') && !seen.some((q) => q.move === 'catch'));
}
// The catcher: silent one is not noticed, a runner is, a falling one is taken out of the air.
{
  const a = make([{ sort: 'catcher', x: 0, z: 5 }]); a.ring.hero.x = 0; a.ring.hero.z = 1; a.run(12, well); say('catcher: who stands still 4 m off is left alone', !a.seen.length);
  const b = make([{ sort: 'catcher', x: 0, z: 5 }]); b.ring.hero.x = -4; b.ring.hero.z = 1; b.run(4, well, (r) => ({ ...NO, x: 1, run: true })); say('catcher: hears a runner', b.seen.some((q) => q.move === 'catch'), b.seen.map((q) => q.move).join(' '));
  const c = make([{ sort: 'catcher', x: 0, z: 5 }]); const h = c.ring.hero; h.x = 0; h.z = 3; h.y = 6; c.run(1.6, (r) => { h.way = r.now < 1.1 ? 'fall' : 'walk'; h.vy = 9; h.y = Math.max(0, 6 - 5 * r.now * r.now); }); say('catcher: catches one who falls past it', c.seen.some((q) => q.move === 'catch'), `life ${h.hp.toFixed(0)} of ${h.hpMax.toFixed(0)}, ${c.seen.map((q) => q.move).join(' ')}`);
}
// The rummager: takes the heap that lies about, is slower with it, and leaves it when it dies.
{
  const { ring, run, seen } = make([{ sort: 'rummager', x: 0, z: 5 }]); ring.hero.x = 0; ring.hero.z = -1; ring.field.heap = { x: 5, y: 0, z: 8 };
  run(10, (r) => { well(r); if (seen.some((q) => q.move === 'take')) r.field.heap = null; });
  const t = seen.find((q) => q.move === 'take'); say('rummager: takes the heap', !!t, t ? `after ${t.at.toFixed(1)} s, then ${[...new Set(seen.filter((q) => q.at > t.at).map((q) => q.move))].join(' ')}` : '');
}
// Alone with one who waits by the wall: does a wardrobe look like a wardrobe?
{
  const { ring, run, seen } = make([{ sort: 'shutin', x: 0, z: 5 }]); ring.hero.x = 0; ring.hero.z = 0; run(10, well); say('wardrobe: still while nobody comes near', !seen.length && Math.hypot(ring.foes[0].x, ring.foes[0].z - 5) < 0.05);
  ring.hero.z = 2; run(6, well); say('wardrobe: opens when one stands before it', seen.length > 0, seen.map((q) => q.move).join(' '));
}
console.log(bad ? `${bad} wrong` : 'all right'); process.exitCode = bad ? 1 : 0;
