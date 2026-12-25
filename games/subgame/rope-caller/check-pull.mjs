// node --experimental-transform-types check-pull.mjs: three kinds of players from the bakery to the old team.
import { TEAMS, Bout, powerOf, price, wins, loses, COST, CALL } from './rules.ts';
let seed = 5; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(6.283 * rnd());
function round(team, own, err, wild) {
  const b = new Bout(team, own, rnd), dt = 1 / 60; let plan = null, more = null, no = -1; while (!b.over) {
    const c = b.now; if (c.no !== no && c.at >= -0.01) { no = c.no; const seen = c.quirk === 'halves' ? 1.1 : 1; plan = c.at + c.inhale * 0.5 + gauss() * err * seen; more = null; if (0 && c.inhale > 1.15 && b.breath > COST * 2.4 && !c.fake) { plan -= 0.42; more = plan + 0.95; } if (c.fake && rnd() < Math.min(0.9, err * 1.1)) plan = b.fakeAt(c) + 0.2; if (b.breath < COST && rnd() > wild) plan = null; }
    if (plan !== null && b.t >= plan) { b.call(); plan = more; more = null; } if (wild && b.breath > COST * 2.2 && b.t - b.busy > 1.4 && rnd() < wild * dt) b.call(); b.dug = b.breath < COST && b.t - c.at > c.inhale; b.step(dt); }
  return b;
}
for (const [name, err0, wild] of [['good', 0.2, 0.05], ['usual', 0.38, 0.12], ['new', 0.62, 0.3]]) {
  const runs = 40, per = TEAMS.map(() => 0), most = TEAMS.map(() => 0); let all = 0, max = 0, sec = 0, lv0 = [0, 0, 0], first = 0, len = TEAMS.map(() => []);
  for (let r = 0; r < runs; r++) { let err = err0, badges = 0, lv = [0, 0, 0], n = 0;
    for (let k = 0; k < 12; k++) for (let tries = 1; ; tries++) { let a = 0, z = 0; while (a < 2 && z < 2) { const b = round(TEAMS[k], powerOf(lv), err, wild); len[k].push(b.t); sec += b.t + 8; if (b.over > 0) a++; else z++; } n++; per[k]++; if (k === 0 && tries === 1 && a > z) first++; most[k] = Math.max(most[k], tries); err *= 0.988; badges += a > z ? wins(k) : loses(k); for (;;) { const i = lv.indexOf(Math.min(...lv)); if (badges < price(lv[i])) break; badges -= price(lv[i]); lv[i]++; } if (a > z) break; if (tries > 60) { console.log(name, 'stuck at', TEAMS[k].id, lv); process.exit(1); } }
    all += n; max = Math.max(max, n); lv0 = lv0.map((v, i) => v + lv[i]); }
  console.log(name.padEnd(6), 'matches', (all / runs).toFixed(1), 'most', max, 'minutes', (sec / runs / 60).toFixed(0), 'levels', (lv0.reduce((a, b) => a + b) / runs).toFixed(0), 'first won', first + '/' + runs); console.log('   per team', per.map((v) => (v / runs).toFixed(1)).join(' '), '| round s', len.map((l) => (l.reduce((a, b) => a + b) / l.length).toFixed(0)).join(' '));
}
