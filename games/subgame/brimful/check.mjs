// node --experimental-transform-types check.mjs [skill 0..1] [runs] [sunny] : a program walks all roads with the same keys a player has.
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, n) { try { return n(s, c); } catch (e) { if (s.startsWith('.')) return n(s + '.ts', c); throw e; } } });
const M = await import('./world.ts'), { SHOP } = await import('./shop.ts'), { makePilot } = await import('./pilot.mjs'), { World, LEVELS, bare } = M, pilot = makePilot(M);
const dice = (seed) => { let s = seed * 9973 + 7; return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; };
export function ride(i, kit, skill, seed, sunny = false, limit = 700, want = false) {
  const w = new World(M.road(i, sunny), kit, sunny, 0, seed), p = pilot(w, skill, dice(seed), want); let downs = 0, far = 0, farT = 0;
  for (let k = 0; k < limit * 60; k++) { w.step(p()); if (process.env.TR) for (const e of w.told) if (/ouch|dead|down|fell|clear/.test(e.k)) console.log('   ', w.t.toFixed(1), e.k, e.n, 'hp', w.hp, 'w', w.water.toFixed(1), 'x', w.x.toFixed(1), w.foes.map((f) => f.k + f.st + f.hp.toFixed(0) + '@' + f.x.toFixed(1)).join(' '), 'shots', w.shots.map((s) => s.k).join()); w.told.length = 0; if (w.over === 'won') return { ok: true, t: w.t, downs, w }; if (w.over === 'down') { if (++downs > 40) return { ok: false, why: 'too hard at ' + w.x.toFixed(0) + (w.boss ? ' boss ' + w.boss.hp.toFixed(0) : ''), w, downs }; w.again(); farT = w.t; } if (w.x > far + 0.5) { far = w.x; farT = w.t; } if (process.env.TR && k % 30 === 0) console.log(w.t.toFixed(1), 'x', w.x.toFixed(1), 'y', w.y.toFixed(1), 'w', w.water.toFixed(1), 'hp', w.hp, JSON.stringify(p.q ?? ''), w.foes.map((f) => f.k + f.st).join()); if (w.t - farT > 90 && !w.fights.some((f) => f.on)) break; }
  return { ok: false, why: 'stands at ' + w.x.toFixed(1) + ' of ' + w.h.length + ' water ' + w.water.toFixed(1) + (w.boss ? ' boss ' + w.boss.hp.toFixed(0) + w.boss.st : '') + ' foes ' + w.foes.map((f) => f.k + f.st + f.hp.toFixed(0) + '@' + f.x.toFixed(0)), w, downs };
}
const skill = Number(process.argv[2] ?? 0.6), runs = Number(process.argv[3] ?? 2); let bad = 0;
for (let r = 0; r < runs; r++) {
  const kit = process.env.KIT ? { ribs: 4, cloth: 3, shoes: 1, flask: 1, hearts: 1 } : bare(), line = []; let coins = 0, t = 0, downs = 0;
  for (let i = 0; i < 25; i++) { if (process.env.ONLY && +process.env.ONLY !== i + 1) continue; const o = ride(i, { ...kit }, skill, r * 100 + i + 1); coins += o.w.coins; if (!o.ok) { bad++; console.log('FAULT road', i + 1, o.why); line.push('X'); continue; } t += o.t; downs += o.downs; line.push(Math.round(o.t) + (o.downs ? '/' + o.downs : '')); for (;;) { const c = SHOP.filter((s) => kit[s.id] < s.cost.length && s.cost[kit[s.id]] <= coins).sort((a, b) => a.cost[kit[a.id]] - b.cost[kit[b.id]])[0]; if (!c) break; coins -= c.cost[kit[c.id]]; kit[c.id]++; } }
  console.log('run', r, (t / 60).toFixed(0), 'min, downs', downs, JSON.stringify(kit), 'coins left', coins, '\n ', line.join(' '));
}
if (process.argv[4]) for (let i = 0; i < 25; i++) if ((!process.env.SUN || +process.env.SUN === i + 1)) { const o = ride(i, { ribs: 3, cloth: 2, shoes: 1, flask: 1, hearts: 2 }, skill, 7 + i, true); if (!o.ok) { bad++; console.log('FAULT sunny', i + 1, o.why); } }
if (process.argv[5]) for (let i = 0; i < 25; i++) { if (process.env.SUN && +process.env.SUN < 90 && +process.env.SUN !== i + 1) continue; const o = ride(i, { ribs: 4, cloth: 3, shoes: 1, flask: 1, hearts: 3 }, 1, 50 + i, false, 400, true); if (!o.w.item) { bad++; console.log('NOT GOT the lost thing of', i + 1, o.why ?? ''); } }
console.log(bad ? 'FAULTS ' + bad : 'all well');
