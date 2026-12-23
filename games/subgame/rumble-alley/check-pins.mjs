// Looks at the pins: how often throws of different kinds strike, that every pin can fall, that the same throw ends the same.
//   node games/subgame/rumble-alley/check-pins.mjs
import { Sim, SPOTS } from './pins.ts';
const go = (t, up, at) => { const s = new Sim(up, at); s.roll(t); let n = 0; const t0 = performance.now(); let kinds = {}; while (!s.done) { s.run(10); n += 10; for (const h of s.hits) kinds[h.kind] = (kinds[h.kind] ?? 0) + 1; s.hits = []; } return { s, down: s.pins.filter((p) => !p.gone && !s.stands(p)).length, left: s.pins.filter((p) => s.stands(p)).map((p) => p.n + 1), ms: performance.now() - t0, time: s.time, kinds }; };
const show = (name, t) => { const r = go(t); console.log(name.padEnd(26), r.down, 'left', r.left.join(' ').padEnd(12), r.time.toFixed(1) + ' s', r.ms.toFixed(0) + ' ms', 'ball at', r.s.ball.x.toFixed(2), JSON.stringify(r.kinds), r.s.checksum()); return r; };
show('straight, middle', { x: 0, aim: 0, speed: 7.5, spin: 0 });
show('straight, pocket', { x: 0.06, aim: 0, speed: 7.5, spin: 0 });
show('hook', { x: 0.2, aim: -0.004, speed: 7.8, spin: 0.5 });
show('slow', { x: 0.05, aim: 0, speed: 4, spin: 0 });
show('gutter', { x: 0.4, aim: 0.02, speed: 7, spin: 0 });
for (const spin of [0, 0.3, 0.6, 1]) for (const speed of [5.5, 7.5, 9.5]) {
  // Find where the ball arrives, then go over the pocket.
  let line = ''; let strikes = 0, all = 0, sum = 0;
  const drift = (() => { const s = new Sim(Array(10).fill(false)); s.roll({ x: 0, aim: 0, speed, spin }); while (s.ball.z < 18.29 && !s.done) s.run(1); return [s.ball.x, s.ball.vx / s.ball.vz]; })();
  for (let hit = -0.16; hit <= 0.161; hit += 0.02) { const r = go({ x: Math.max(-0.5, Math.min(0.5, hit - drift[0] / 2)), aim: (hit - drift[0] - Math.max(-0.5, Math.min(0.5, hit - drift[0] / 2))) / 18.29, speed, spin }); line += r.down === 10 ? ' X' : ' ' + r.down; all++; sum += r.down; if (r.down === 10) strikes++; }
  console.log(`spin ${spin} speed ${speed}  drift ${drift[0].toFixed(2)} angle ${(drift[1] * 57.3).toFixed(1)}  -16cm${line} +16cm  strikes ${strikes}/${all} mean ${(sum / all).toFixed(1)}`);
}
const a = go({ x: 0.311, aim: -0.003, speed: 7.123, spin: 0.41 }).s.checksum(), b = go({ x: 0.311, aim: -0.003, speed: 7.123, spin: 0.41 }).s.checksum();
console.log(a === b ? 'same throw, same end' : 'DIFFERENT ENDS', a);
