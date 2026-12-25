// Plays every level with simple players and prints how they do. Run: node check-levels.mjs [--tune]
// "block" always sends the water the long way, "wheel" always over the wheel, "choose" looks at how much
// water is up there, "late" chooses but reacts slowly and never upgrades, "idle" builds nothing.
import { CELL, COLS, Game, ROWS, TOOLS, learn, starsFor } from './rules.ts';
import LEVELS from './content/levels.ts';
import tables from './content/tables.ts';

learn(tables);

const RUNS = 20;

function play(level, plan, seed, safe = 5) {
  let s = seed * 7919 + 13;
  const rnd = () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296);
  const g = new Game(level), slow = plan === 'late', dist = (t, [c, r]) => Math.hypot(t.c - c, t.r - r) * CELL;
  const used = Object.entries(g.roads).filter(([name]) => {
    for (const q of g.gates) if ((plan === 'block' && q.def.b === name) || (plan === 'wheel' && q.def.a === name)) return false;
    return true;
  }).flatMap(([name, r]) => r.cells.map((c) => [...c, plan !== 'block' && plan !== 'wheel' && g.gates.some((q) => q.def.a === name || q.def.b === name) ? 0.5 : 1]));
  // What lies behind each gate when the water goes over the wheel, up to the next gate.
  const after = Object.fromEntries(g.gates.map((q) => { const list = []; let r = g.roads[q.def.b]; for (;;) { list.push(...r.cells); if (!g.roads[r.to]) break; r = g.roads[r.to]; } return [q.name, list]; }));
  const wish = ['umbrella', 'umbrella', 'sponge', 'stove', 'umbrella', 'fan', 'stove', 'umbrella', 'stove', 'umbrella'].filter((k) => level.tools.includes(k));
  while (wish.length < 10) wish.push(level.tools[wish.length % level.tools.length]);
  let think = 0;
  while (!g.over && g.time < 3000) {
    g.step(1 / 30);
    if ((think -= 1 / 30) > 0) continue;
    think = slow ? 2.5 : 0.5;
    if (plan === 'idle') { g.call(); continue; }
    for (const q of g.gates) {
      let want = plan === 'wheel' ? 'b' : 'a';
      if (plan === 'choose' || slow) {
        const load = g.water.filter((w) => w.road !== q.def.a).reduce((n, w) => n + w.left, 0);
        const power = g.tools.filter((t) => after[q.name].some((c) => dist(t, c) < TOOLS[t.kind][t.level].range)).reduce((n, t) => n + TOOLS[t.kind][t.level].hit / TOOLS[t.kind][t.level].every, 0);
        want = load < power * safe ? 'b' : 'a';
      }
      if (q.open !== want) g.turn(q);
    }
    const next = wish[g.tools.length], up = slow ? null : g.tools.filter((t) => g.upgradeCost(t) !== null).sort((a, b) => g.upgradeCost(a) - g.upgradeCost(b))[0];
    if (next && (g.tools.length < 3 || !up || rnd() < 0.5)) {
      if (g.money >= TOOLS[next][0].cost) {
        let best = [-1, 0, 0];
        for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) if (g.free(c, r)) {
          const n = used.reduce((sum, q) => sum + (dist({ c, r }, q) <= TOOLS[next][0].range ? q[2] : 0), 0) + rnd() * (slow ? 3 : 1.2);
          if (n > best[0]) best = [n, c, r];
        }
        g.build(next, best[1], best[2]);
      }
    } else if (up && g.money >= g.upgradeCost(up)) g.upgrade(up);
    if (g.shower === 0 && g.money < 50) g.call();
    if (g.shower === 0 && g.time > 20) g.call();
  }
  return { dry: g.dry, win: g.over === 'win', time: g.time, shower: g.shower };
}

const mean = (list) => list.reduce((a, b) => a + b, 0) / list.length;
function many(level, plan, safe) {
  const all = Array.from({ length: RUNS }, (_, i) => play(level, plan, i + 1, safe));
  return { wins: mean(all.map((r) => (r.win ? 100 : 0))), dry: mean(all.map((r) => r.dry)), stars: mean(all.map((r) => (r.win ? starsFor(r.dry) : 0))), time: mean(all.map((r) => r.time)), shower: mean(all.map((r) => r.shower)) };
}
const best = (level) => [1.5, 3, 5, 8].map((safe) => many(level, level.gates ? 'choose' : 'block', safe)).sort((a, b) => b.stars - a.stars || b.dry - a.dry)[0];

const tune = process.argv.includes('--tune');
LEVELS.forEach((level, i) => {
  if (tune) {
    // The hardest growth at which the best player still keeps this much dry.
    const goal = 19.4 - i * 0.55;
    let lo = 0, hi = 1.2;
    for (let k = 0; k < 7; k++) { const mid = (lo + hi) / 2; if (best({ ...level, growth: mid }).dry >= goal) lo = mid; else hi = mid; }
    level = { ...level, growth: Math.round(lo * 100) / 100 };
  }
  const plans = { choose: best(level), ...(level.gates ? { block: many(level, 'block'), wheel: many(level, 'wheel') } : {}), late: many(level, 'late', 5), idle: many(level, 'idle') };
  console.log(`${String(i + 1).padStart(2)} growth ${level.growth} ${Math.round(plans.choose.time / 6) / 10} min | ` + Object.entries(plans).map(([n, r]) => `${n} ${Math.round(r.wins)}% ${r.stars.toFixed(1)}* dry ${r.dry.toFixed(0)}`).join(' | '));
});
