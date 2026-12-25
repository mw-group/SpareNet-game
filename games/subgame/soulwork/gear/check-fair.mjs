// Is every blow of every foe avoidable, and how exact must one be? node gear/check-fair.mjs [foe]
// For each blow and each grade of burden, at the distances from which it is begun: the hero stands still and rolls once, in eight
// directions, beginning at every second step. Printed: the longest span of moments (seconds) at which the best direction saves him,
// how many directions have a span of at least 0.1 s, whether walking away or sideways alone is enough, and what a raised lid costs.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const F = await import('../fight/index.ts'), { Yard, still } = await import('../fight/yard.ts'), G = await import('./gear.ts');
const gear = (await import('../content/gear.ts')).default, blows = (await import('../content/blows.ts')).default, foes = (await import('../content/foes.ts')).default;
const SORTS = Array.isArray(foes) ? Object.fromEntries(foes.map((s) => [s.id, s])) : foes;
G.learn(gear, blows); F.prepare(blows.common);
const DT = 1 / 60, only = process.argv[2], LOADS = { light: 0, even: 20, heavy: 45, pressed: 70 };
const deeds = (weight) => ({ weight, drop: null, ...G.freshGear(), worn: { body: 'rags-body', right: 'sword', left: 'lid' } });
let bad = 0;

function once(sort, id, dist, weight, act) {
  const s = SORTS[sort], m = s.moves[id], y = new Yard(G.build(deeds(weight)), SORTS, [], 7, 30), h = y.hero, b = y.call(sort, { x: 0, y: 0, z: dist + s.radius + h.r }, 180);
  let hurt = false;
  for (let i = 0; i * DT < m.miss + 0.4; i++) {
    y.step({ ...still(), target: b, ...act(i) }, new Map([[b.id, { vx: 0, vz: 0, face: F.bearing(b, h), turn: 0, ...(i === 0 ? { begin: id } : {}) }]]));
    for (const n of y.take()) if (n.who === h && (n.t === 'hit' || n.t === 'caught' || n.t === 'guard-broken')) hurt = true;
  }
  return { hurt, stamina: h.stamina, hp: h.hp };
}
const dir = (k) => ({ x: Math.sin(k * Math.PI / 4), z: Math.cos(k * Math.PI / 4) });

for (const [sort, s] of Object.entries(SORTS)) {
  if (only && sort !== only) continue;
  for (const m of Object.values(s.moves)) {
    if (!m.damage || (m.dir ?? 0) > 90) continue;
    const c = s.choices.find((q) => q.do === m.id), at = c ? (c.gap[0] + Math.min(c.gap[1], m.reach + (m.step ?? 0))) / 2 : 0.8;
    if (!once(sort, m.id, at, 0, () => ({})).hurt) { console.log(`${sort}.${m.id}`.padEnd(22), `does not reach a hero who stands still ${at.toFixed(1)} m away`); continue; }
    let line = `${sort}.${m.id}`.padEnd(22) + ` seen ${m.hit.toFixed(2)}  bites ${(m.miss - m.hit).toFixed(2)} `;
    for (const [load, weight] of Object.entries(LOADS)) {
      let best = 0, ways = 0;
      for (let k = 0; k < 8; k++) {
        let run = 0, long = 0;
        for (let i = 0; i * DT < m.miss; i += 2) { if (!once(sort, m.id, at, weight, (q) => (q === i ? { roll: true, ...dir(k) } : {})).hurt) { run += 2 * DT; long = Math.max(long, run); } else run = 0; }
        best = Math.max(best, long); if (long >= 0.1) ways++;
      }
      line += `| ${load} ${best.toFixed(2)}s ${ways}/8 `;
      if (load === 'light' || load === 'even') if (best < 0.13) { bad++; line += '(!) '; }
    }
    // Somebody who sees it after 0.35 s and only walks.
    const walks = [2, 4, 6].filter((k) => !once(sort, m.id, at, 20, (i) => (i * DT > 0.35 ? dir(k) : {})).hurt).length;
    const g = m.grab ? null : once(sort, m.id, at, 20, () => ({ guard: true }));
    line += `| walking ${walks ? 'is enough' : 'is not'} | lid: ${g ? `-${Math.round(100 - g.stamina)} breath -${Math.round(100 - g.hp)} life` : 'no use'}`;
    console.log(line);
  }
}
console.log(bad ? `BAD  ${bad} times less than 0.13 s for a light or an even hero` : 'ok');
