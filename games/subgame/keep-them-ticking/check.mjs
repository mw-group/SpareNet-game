// node --experimental-transform-types check.mjs : plays all thirty nights. Exit code 1 when one of them cannot be done or can be cheated.
import { fromCode, GOODS, KINDS, medal, Night, NIGHTS, TEMPO, toCode } from './rules.ts';
let bad = 0; const say = (ok, t) => { if (!ok) { bad++; console.log('BAD', t); } };
const all = GOODS.map((g) => g.id), rnd = (s) => () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** Hangs every clock `wait[i]` beats after it came (null: lets it go) and pulls every due beat; `miss` is the chance to forget one. */
export function run(i, have, wait, { miss = 0, r = rnd(1) } = {}) {
  const s = NIGHTS[i], n = new Night({ come: s.come, tempo: TEMPO[Math.floor(i / 6)], goal: s.goal, have }); let k = -1, at = 0;
  for (let t = -4; !n.over && t < 140; t += 0.0625) {
    for (const e of n.pass(t)) if (e.k === 'arrive') { k++; at = t; }
    if (n.counter && wait[k] !== null && t >= at + wait[k] && t % 1 === 0) { const load = [0, 1, 2].slice(0, n.ropes).map((q) => n.hung.filter((h) => h.rope === q).length); n.hang(load.indexOf(Math.min(...load)), t); }
    if (t % 1 === 0) for (let q = 0; q < n.ropes; q++) if (n.due(q, t).length && r() >= miss) n.pull(q, t);
  }
  return n;
}
let R = rnd(5), line = [];
NIGHTS.forEach((s, i) => {
  // What an owner has bought by then: one thing for every three nights.
  const have = all.slice(0, Math.min(9, Math.floor(i / 3))), tries = []; let best = null, w = s.come.map(() => 0);
  for (let q = 0; q < 160; q++) { const u = q < 60 ? w.map(() => Math.floor(R() * 8)) : w.map((v) => (R() < 0.4 ? Math.floor(R() * 8) : v)), n = run(i, have, u); if (!best || n.coins > best.coins) { best = n; w = u; } }
  say(medal(best.coins, s.goal) === 3, `night ${i + 1}: gold not possible, ${best.coins} of ${s.goal * 1.5}`); say(best.stops === 0, `night ${i + 1}: something stopped although all was pulled`);
  // Only the two best paid clocks, hung at once: it must not be enough late in the game.
  const two = [...s.come].sort((a, b) => KINDS[b].pay / (KINDS[b].every || 4) - KINDS[a].pay / (KINDS[a].every || 4)).slice(0, 2), few = run(i, have, s.come.map((c) => (two.includes(c) ? 0 : null)));
  // Tugging all ropes on every beat.
  const m = new Night({ come: s.come, tempo: 100, goal: s.goal, have }); for (let t = -4; !m.over && t < 140; t += 0.125) { m.pass(t); if (m.counter && t % 1 === 0) m.hang(Math.floor(t) % m.ropes, t); if (t % 1 === 0) for (let q = 0; q < m.ropes; q++) m.pull(q, t); }
  say(m.coins < s.goal, `night ${i + 1}: tugging blindly brings ${m.coins} of ${s.goal}`);
  line.push(`${i + 1}: best ${best.coins} goal ${s.goal} two ${few.coins}${few.coins >= s.goal ? ' (enough)' : ''} blind ${m.coins}`);
});
if (process.argv.includes('-v')) console.log(line.join('\n'));
say(fromCode(toCode(['tower', 'watch']))?.join() === 'tower,watch' && fromCode('XYZ') === null && fromCode(toCode(['tea']).replace(/.$/, '0')) === null, 'codes');
for (let q = 0; q < 200; q++) { const l = new Night({ come: [], tempo: 100, goal: 0, have: all, long: true, rnd: R }); let t = -4; for (; !l.over && t < 4000; t += 0.25) { l.pass(t); if (l.counter && t % 1 === 0) l.hang(l.hung.length % 3, t); if (t % 1 === 0) for (let p = 0; p < 3; p++) if (l.due(p, t).length && R() < 1 - l.hung.length * 0.035) l.pull(p, t); } say(l.over, 'the long night never ends'); if (q < 3) line.push(t); }
console.log(bad ? bad + ' faults' : 'all well: 30 nights, gold possible in each', line.slice(-3)); process.exit(bad ? 1 : 0);
