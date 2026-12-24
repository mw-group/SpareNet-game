// Fights every sort without a screen, one against one on a bare floor: node check-fight.mjs [runs]
// A careful fighter (deflects, rolls out of grabs, cuts into openings; reads 9 blows of 10) with the bare starting
// build, and the same with a grown build (level 31, weapon +3), and one who only hammers the cut button.
// Wanted: the careful one beats every soldier and elite; the grown one beats every head more often than not;
// the hammering one beats no head.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { Fight, HERO, PARRY_FROM, dist, bearing } = await import('./rules.ts');
const { SORTS } = await import('./sorts.ts');
const { build, fresh } = await import('./gear.ts');
const runs = +(process.argv[2] ?? 10), DT = 1 / 60;
const rnd = (seed) => () => (seed = (seed * 48271) % 2147483647) / 2147483647;
const bare = fresh(), grown = { ...fresh(), stats: { vigor: 10, breath: 6, might: 8, skill: 6 }, up: { spade: 3 }, have: ['spade', 'shroud', 'shard-1'] };

function duel(kind, seed, answer, slip, state) {
  const land = { floors: [{ x0: -20, z0: -20, x1: 20, z1: 20, y: 0 }], walls: [], graves: [{ x: 0, y: 0, z: -12, face: 0 }], foes: [{ kind, x: 0, y: 0, z: 2, face: 180 }], yards: [] };
  const r = rnd(seed), fight = new Fight(land, SORTS, build(state), rnd(seed + 7));
  const h = fight.hero, foe = fight.foes[0], sort = SORTS[kind], seen = new Map();
  let guardUntil = 0;
  for (let t = 0; t < 60 * 240; t++) {
    if (foe.stance === 'dead') return { won: true, seconds: fight.now };
    if (h.stance === 'dead') return { won: false, seconds: fight.now };
    const w = { x: 0, z: 0, cut: false, guard: fight.now < guardUntil, parry: false, roll: false, heal: false, target: foe };
    const a = bearing(h, foe) / 180 * Math.PI, d = dist(h, foe), reach = sort.radius + 1.9;
    if (d > reach) { w.x = Math.sin(a); w.z = Math.cos(a); }
    const m = foe.move, left = foe.stance === 'windup' && m ? m.windup - foe.t : 9;
    const inReach = m && !m.shot ? d - HERO.radius <= m.reach + 0.4 : false;
    const id = m ? m.name + Math.floor((fight.now - foe.t) * 20) : '';
    if (foe.stance === 'windup' && m && !seen.has(id)) seen.set(id, r() >= slip);
    const read = foe.stance === 'windup' && m ? seen.get(id) : false;
    if (read && inReach && answer !== 'none') {
      if (m.grab) { if (left < 0.2 && h.stance === 'idle') { w.roll = true; w.x = Math.sin(a + 2.6); w.z = Math.cos(a + 2.6); } }
      else if (answer === 'parry') { if (left < PARRY_FROM + 0.1 && left > PARRY_FROM + 0.05) w.parry = true; }
      else if (left < 0.12) { guardUntil = fight.now + 0.25; w.guard = true; }
    }
    // Things thrown: turn them aside in the last moment as well.
    if (answer !== 'none') for (const b of fight.bolts) if (dist(b, h) < b.speed * 0.1 + 0.75 && r() >= slip * 0.5) { guardUntil = fight.now + 0.22; w.guard = true; }
    const open = foe.stance === 'recover' || foe.stance === 'broken' || foe.stance === 'hurt' || foe.stance === 'down' || (foe.stance === 'idle' && foe.wait > 0.5) || answer === 'none';
    if (open && d < reach + 0.4 && left > 0.5 && h.stamina > 25) w.cut = true;
    if ((foe.stance === 'broken' || foe.stance === 'down') && d < reach + 0.8) w.cut = true;
    if (h.hp < fight.build.hp * 0.45 && h.flasks > 0 && (left > 1.2 && d > 3 || foe.stance === 'recover' && d > 2.5)) w.heal = true;
    fight.step(DT, w);
    fight.news.length = 0;
  }
  return { won: false, seconds: fight.now };
}

let bad = 0;
const rate = (kind, answer, slip, state) => { const list = Array.from({ length: runs }, (_, i) => duel(kind, 1000 + i * 37, answer, slip, state)); return { p: list.filter((x) => x.won).length / runs, s: list.reduce((n, x) => n + x.seconds, 0) / runs }; };
for (const [kind, sort] of Object.entries(SORTS)) {
  const low = sort.tier === 'soldier' || sort.tier === 'elite';
  const a = rate(kind, 'deflect', 0.1, bare), b = rate(kind, 'deflect', 0.1, grown), c = rate(kind, 'none', 1, bare);
  const ok = low ? a.p >= 0.7 : b.p >= 0.5 && c.p <= 0.2;
  if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'BAD '} ${kind.padEnd(12)} ${sort.tier.padEnd(8)} careful bare ${(a.p * 100).toFixed(0).padStart(3)}% ${a.s.toFixed(0).padStart(3)}s   careful grown ${(b.p * 100).toFixed(0).padStart(3)}% ${b.s.toFixed(0).padStart(3)}s   hammering ${(c.p * 100).toFixed(0).padStart(3)}%`);
}
console.log(bad ? `BAD  ${bad} sorts out of bounds` : 'ok   all sorts within bounds');
process.exit(bad ? 1 : 0);
