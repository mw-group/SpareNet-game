// Plays every night with stand-ins for people of three skills and says how often each one wins.
//   node games/meteor/check-nights.mjs [runs]
import { BASKET, GROUND, RADIUS, Sky, STEP, W, isStone, later } from './rules.ts';
import NIGHTS, { limits } from './content/nights.ts';
import ROUNDS, { limits as most } from './content/endless.ts';

const endless = (r) => r < ROUNDS.length ? ROUNDS[r] : later(ROUNDS.at(-1), ROUNDS.length, ROUNDS[r % ROUNDS.length], r);

const runs = Number(process.argv[2]) || 40;
const dice = (a) => () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** late: seconds between two looks. miss: share of stones not noticed. far: how early a stone is seen, in seconds. */
const PEOPLE = { beginner: { late: 0.36, miss: 0.2, far: 0.7, dash: 0.15 }, usual: { late: 0.24, miss: 0.09, far: 0.95, dash: 0.5 }, good: { late: 0.15, miss: 0.03, far: 1.3, dash: 0.85 } };

function play(night, who, seed, more) {
  const rnd = dice(seed), own = dice(seed + 999), sky = new Sky(night, rnd), p = PEOPLE[who], blind = new Map();
  let look = 0, to = 0, dash = 0, rounds = 0;
  while (sky.time < 400) {
    if (sky.done === 'won' && more) { rounds++; sky.carryOn(endless(rounds)); }
    if (sky.done) break;
    if ((look -= STEP) <= 0) {
      look = p.late * (0.7 + 0.6 * own());
      const bad = [];
      for (const t of sky.things) if (isStone(t.kind)) {
        if (!blind.has(t.id)) blind.set(t.id, own() < p.miss);
        const when = t.slide > 0 || t.kind === 'pebble' ? 0.2 : (t.y - GROUND - 130) / -t.vy;
        if (!blind.get(t.id) && when < p.far) bad.push({ x: t.x + t.vx * Math.max(0, when), r: RADIUS[t.kind] * 0.75 + 48, when });
      }
      for (const f of sky.flames) bad.push({ x: f.x, r: 78, when: 0 });
      const goals = sky.things.filter((t) => !isStone(t.kind)).map((t) => ({ x: t.x + t.vx * Math.max(0, (t.y - GROUND - 120) / -t.vy), when: (t.y - GROUND - 120) / -t.vy })).filter((g) => g.when > -0.2 && Math.abs(g.x - sky.x) / 480 < g.when + 0.35 && Math.abs(g.x) < W / 2).sort((a, b) => a.when - b.when);
      let best = -1e9;
      for (let x = -300; x <= 300; x += 20) {
        let v = -Math.abs(x - sky.x) * 0.01;
        for (const b of bad) {
          if (Math.abs(b.x - x) < b.r) v -= 60;
          if ((b.x - sky.x) * (b.x - x) < 0 && b.when < 0.35) v -= 25; // running through it
        }
        if (goals[0]) v += Math.abs(goals[0].x - x) < BASKET * 0.8 ? 20 : 8 - Math.abs(goals[0].x - x) * 0.02;
        if (v > best) { best = v; to = x + (own() - 0.5) * (who === 'beginner' ? 50 : 20); }
      }
      const near = bad.some((b) => Math.abs(b.x - sky.x) < b.r && b.when < 0.16);
      dash = near && own() < p.dash ? Math.sign(to - sky.x) || 1 : 0;
    }
    sky.step({ move: 0, to, dash });
    dash = 0;
    sky.news.length = 0;
  }
  return { sky, rounds };
}

console.log('night  goal | ' + Object.keys(PEOPLE).map((w) => w + ': won, seconds, stars').join(' | '));
NIGHTS.forEach((n, i) => {
  const row = Object.keys(PEOPLE).map((who) => {
    let won = 0, time = 0, stars = 0;
    for (let k = 0; k < runs; k++) { const { sky } = play(n, who, 100 * i + k); if (sky.done === 'won') { if (sky.time < limits[i].seconds * 1.5) throw new Error('night ' + (i + 1) + ' was won in ' + sky.time + ' s: its limit is too close'); won++; time += sky.time; stars += sky.medals().filter(Boolean).length; } }
    return `${String(Math.round((won / runs) * 100)).padStart(3)} %  ${won ? Math.round(time / won) : '-'} s  ${won ? (stars / won).toFixed(1) : '-'}`;
  });
  console.log(String(i + 1).padStart(5), String(n.goal).padStart(5), '|', row.join(' | '));
});
for (const who of Object.keys(PEOPLE)) {
  const all = Array.from({ length: runs }, (_, k) => play(endless(0), who, 7000 + k, true)).sort((a, b) => a.sky.score - b.sky.score), m = all[runs >> 1];
  for (const { sky, rounds } of all) if (sky.score > most[Math.min(rounds, ROUNDS.length - 1)].score * 0.8) throw new Error('endless: ' + sky.score + ' points in round ' + rounds + ': the limit is too close');
  console.log('endless,', who + ': middle score', m.sky.score, 'pictures', m.rounds, 'seconds', Math.round(m.sky.time));
}
