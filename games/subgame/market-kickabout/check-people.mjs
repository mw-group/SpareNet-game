// Stand-ins for people of three skills against each strength of the computer. A beginner should score in the first match.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => { try { return next(s, c); } catch (e) { if (s.startsWith('.')) return next(s + '.ts', c); throw e; } } });
const { Match, LONG, OVER, way } = await import('./rules.ts');
const N = Number(process.argv[2] ?? 30);
// late: seconds behind the picture; sharp: how well he steers; pass: does he pass at all; tackle: slides a minute
const FOLK = { beginner: { late: 0.45, off: 0.6, pass: 0.0, near: 6.5, hold: [0.1, 0.8] }, usual: { late: 0.28, off: 0.3, pass: 0.5, near: 7, hold: [0.25, 0.65] }, good: { late: 0.18, off: 0.12, pass: 0.9, near: 7, hold: [0.38, 0.6] } };
export function person(m, p, f, mem) {
  const i = m.at[p], me = m.men[i], w = way(me.team), b = m.ball, pad = { x: 0, z: 0, run: false, pass: false, shoot: false };
  mem.t = (mem.t ?? 0) - 1 / 60;
  if (m.owner === i) {
    const d = Math.hypot(w * LONG - me.x, me.z);
    if (mem.hold > 0) { mem.hold -= 1 / 60; pad.shoot = mem.hold > 0; pad.z = mem.side; return pad; }
    if (mem.t <= 0) {
      mem.t = f.late + Math.random() * 0.2;
      const lane = Math.max(...[-1.2, 1.2].map((q) => m.clear(me.team, me.x, me.z, w * LONG, q, false)));
      if (d < f.near && (lane > 0.4 || Math.random() < f.off * 0.5)) { mem.hold = f.hold[0] + Math.random() * (f.hold[1] - f.hold[0]); mem.side = f.off > 0.5 ? 0 : m.clear(me.team, me.x, me.z, w * LONG, 1.2, true) > m.clear(me.team, me.x, me.z, w * LONG, -1.2, true) ? 0.9 : -0.9; return pad; }
      // The freest way ahead, seen as well as he can.
      const free = (a, l) => Math.min(...m.men.filter((o) => o.team !== me.team && o.post).map((o) => Math.hypot(o.x - me.x - Math.cos(a) * l, o.z - me.z - Math.sin(a) * l)));
      let e = -9;
      for (let k = -4; k <= 4; k++) { const a = Math.atan2(-me.z * 0.6, w * LONG - me.x) + k * 0.35, z = me.z + Math.sin(a) * 1.8, g = Math.min(2.5, free(a, 1.6)) - Math.abs(k) * 0.18 - (Math.abs(z) > 5.6 ? 2 : 0) + (Math.random() - 0.5) * f.off * 3; if (g > e) { e = g; mem.a = a; } }
      if (e < 1.1 && Math.random() < f.pass) { const c = m.men.filter((o) => o.team === me.team && o.post && o !== me).map((o) => ({ o, v: Math.min(1.5, m.clear(me.team, me.x, me.z, o.x, o.z)) + o.x * w * 0.1 })).sort((a, c) => c.v - a.v)[0]; if (c.v > 0.6) { mem.a = Math.atan2(c.o.z - me.z, c.o.x - me.x); pad.pass = true; } }
    }
  } else {
    if (mem.t <= 0) {
      mem.t = f.late + Math.random() * 0.2; mem.hold = 0;
      const bx = b.x + b.vx * 0.2, bz = b.z + b.vz * 0.2, d = Math.hypot(bx - me.x, bz - me.z);
      mem.a = Math.atan2(bz - me.z, bx - me.x) + (Math.random() - 0.5) * f.off;
      if (d > 4 && !(m.owner >= 0 && m.men[m.owner].team === me.team) && Math.random() < 0.4) pad.pass = true;
      if (d < 1.5 && m.owner >= 0 && Math.random() < 0.3) pad.shoot = true;
    }
  }
  pad.x = Math.cos(mem.a ?? 0); pad.z = Math.sin(mem.a ?? 0); pad.run = true;
  return pad;
}
if (!process.argv[3]) for (const [name, f] of Object.entries(FOLK)) for (const k of [0, 1, 2]) {
  let won = 0, lost = 0, mine = 0, theirs = 0, none = 0;
  // His team mates are as good as the foe, but never worse than usual.
  for (let q = 0; q < N; q++) { const m = new Match({ seed: 300 + q * 13, people: [0], skill: [Math.max(1, k), k] }), mem = {}; while (m.phase !== OVER) { m.step([person(m, 0, f, mem)]); m.news.length = 0; } mine += m.score[0]; theirs += m.score[1]; none += m.score[0] ? 0 : 1; if (m.winner === 0) won++; else if (m.winner === 1) lost++; }
  console.log(name.padEnd(9), 'against', k, `won ${won} lost ${lost} level ${N - won - lost} | goals ${(mine / N).toFixed(1)} : ${(theirs / N).toFixed(1)} | matches without an own goal ${none}`);
}
