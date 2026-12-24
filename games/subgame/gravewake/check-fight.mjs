// Plays the road without a screen: node check-fight.mjs [runs]
// 1. A careful fighter who deflects, rolls out of grabs and strikes into openings reaches the end of the road.
// 2. One who uses the shield parry instead of the deflect gets there too.
// 3. One who only strikes and never defends does not: the road must not be won by hammering one button.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { Fight, ROAD, SORTS, dist, bearing, PARRY_FROM } = await import('./rules.ts');
const runs = +(process.argv[2] ?? 20), DT = 1 / 60;
const rnd = (seed) => () => (seed = (seed * 48271) % 2147483647) / 2147483647;

/** How the fighter answers: 'deflect', 'parry' or 'none'. `slip` is the share of blows it reads wrongly. */
function play(seed, answer, slip) {
  const r = rnd(seed), fight = new Fight(ROAD, rnd(seed + 7));
  const h = fight.hero, seen = new Map();
  const tally = { deflected: 0, parried: 0, dodged: 0, hit: 0, laid: 0, rests: 0 };
  let guardUntil = 0, rested = false;
  for (let t = 0; t < 60 * 60 * 12 && !fight.won && fight.deaths < 40; t++) {
    const live = fight.foes.filter((f) => f.stance !== 'dead');
    const target = live.filter((f) => f.alert || dist(f, h) < 9).sort((a, b) => dist(a, h) - dist(b, h))[0] ?? null;
    const w = { x: 0, z: 0, cut: false, guard: fight.now < guardUntil, parry: false, roll: false, heal: false, target };
    // Rest at the second grave once, on the way.
    if (!rested && !target && dist(h, ROAD.graves[1]) < 2) { fight.rest(1); rested = true; tally.rests++; }
    const goal = target ?? (!rested ? ROAD.graves[1] : { x: 0, z: h.z + 5 });
    const a = bearing(h, goal) / 180 * Math.PI, d = dist(h, goal);
    const reach = target ? SORTS[target.kind].radius + 1.9 : 0.5;
    if (d > reach) { w.x = Math.sin(a); w.z = Math.cos(a); }
    // Walk round the stones.
    if (!target && Math.abs(h.x) > 0.3 && (Math.abs(h.z - 40) < 3 || Math.abs(h.z - 76) < 3)) { w.x = -Math.sign(h.x); w.z = 0.2; }
    if (target) {
      const m = target.move, left = target.stance === 'windup' && m ? m.windup - target.t : 9;
      const inReach = m ? dist(h, target) - SORTS.hero.radius <= m.reach + 0.4 : false;
      if (target.stance === 'windup' && m && inReach && !seen.has(target.id + m.name + Math.floor(fight.now - target.t + 0.001))) {
        // Decide once per blow whether it is read rightly.
        seen.set(target.id + m.name + Math.floor(fight.now - target.t + 0.001), r() >= slip);
      }
      const read = target.stance === 'windup' && m ? seen.get(target.id + m.name + Math.floor(fight.now - target.t + 0.001)) : false;
      if (read && inReach && answer !== 'none') {
        if (m.grab) { if (left < 0.2 && h.stance === 'idle') { w.roll = true; w.x = Math.sin(a + 2.6); w.z = Math.cos(a + 2.6); } }
        else if (answer === 'parry') { if (left < PARRY_FROM + 0.1 && left > PARRY_FROM + 0.05) w.parry = true; }
        else if (left < 0.12) { guardUntil = fight.now + 0.25; w.guard = true; }
      }
      const open = target.stance === 'recover' || target.stance === 'broken' || target.stance === 'hurt' || (target.stance === 'idle' && target.wait > 0.5) || answer === 'none';
      if (open && d < reach + 0.4 && left > 0.5 && h.stamina > 25) w.cut = true;
      if (target.stance === 'broken' && d < reach + 0.8) w.cut = true;
      if (h.hp < 45 && h.flasks > 0 && left > 1.2 && d > 3) w.heal = true;
      if (h.hp < 45 && h.flasks > 0 && target.stance === 'recover' && d > 2.5) w.heal = true;
    } else if (h.hp < 60 && h.flasks > 0) w.heal = true;
    fight.step(DT, w);
    for (const n of fight.news) if (n.what in tally && (n.what !== 'hit' || n.on === h)) tally[n.what]++;
    fight.news.length = 0;
  }
  return { won: fight.won, deaths: fight.deaths, minutes: fight.now / 60, ...tally };
}

let bad = 0;
const say = (name, list, want) => {
  const won = list.filter((x) => x.won), mean = (k) => (list.reduce((s, x) => s + x[k], 0) / list.length).toFixed(1);
  const ok = want(won.length / list.length);
  if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'BAD '} ${name}: reached the end ${won.length}/${list.length}, deaths ${mean('deaths')}, minutes ${mean('minutes')}, hit ${mean('hit')}, deflected ${mean('deflected')}, parried ${mean('parried')}, dodged ${mean('dodged')}`);
};
const many = (answer, slip) => Array.from({ length: runs }, (_, i) => play(1000 + i * 37, answer, slip));
say('careful, deflects (reads 9 of 10)', many('deflect', 0.1), (p) => p >= 0.9);
say('careful, shield parry (reads 9 of 10)', many('parry', 0.1), (p) => p >= 0.9);
say('average, deflects (reads 6 of 10)', many('deflect', 0.4), (p) => p >= 0.6);
say('never defends', many('none', 1), (p) => p <= 0.2);
process.exit(bad ? 1 : 0);
