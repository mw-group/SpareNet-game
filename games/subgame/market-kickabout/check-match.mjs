// Computer against computer, without pictures: do matches flow, are there goals, does strength show?
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => { try { return next(s, c); } catch (e) { if (s.startsWith('.')) return next(s + '.ts', c); throw e; } } });
const { Match, LONG, WIDE, OVER, SKILLS } = await import('./rules.ts');
const N = Number(process.argv[2] ?? 40);
let bad = 0;
for (const [a, b] of [[0, 0], [1, 1], [2, 2], [2, 0], [2, 1], [1, 0]]) {
  const sum = { goals: 0, a: 0, b: 0, level: 0, shots: 0, pass: 0, win: 0, slide: 0, catch: 0, parry: 0, post: 0, held: 0, ticks: 0, stuck: 0 };
  for (let k = 0; k < N; k++) {
    const m = new Match({ seed: 1000 + k * 77, people: [], skill: [a, b] });
    let still = 0;
    while (m.phase !== OVER && m.tick < 40000) {
      m.step([]);
      for (const e of m.news) if (e.k in sum) sum[e.k]++;
      m.news.length = 0;
      if (m.owner >= 0) sum.held++;
      still = Math.hypot(m.ball.vx, m.ball.vz) < 0.1 && m.phase === 0 && m.owner < 0 ? still + 1 : 0;
      if (still > 180) { sum.stuck++; still = 0; }
      const v = m.ball; if (![v.x, v.y, v.z, ...m.men.flatMap((o) => [o.x, o.z, o.face])].every(Number.isFinite) || Math.abs(v.x) > LONG + 1.2 || Math.abs(v.z) > WIDE) { console.log('broken', k, m.tick, v); bad++; break; }
    }
    sum.ticks += m.tick; sum.goals += m.score[0] + m.score[1]; sum.shots += m.shots[0] + m.shots[1];
    if (m.winner === 0) sum.a++; else if (m.winner === 1) sum.b++; else sum.level++;
  }
  const p = (v) => (v / N).toFixed(1);
  console.log(`${a} against ${b}: won ${sum.a}, lost ${sum.b}, level ${sum.level} | a match: goals ${p(sum.goals)} shots ${p(sum.shots)} passes ${p(sum.pass)} won balls ${p(sum.win)} slides ${p(sum.slide)} catches ${p(sum.catch)} parries ${p(sum.parry)} posts ${p(sum.post)} | at feet ${((sum.held / sum.ticks) * 100) | 0}% stuck ${sum.stuck}`);
}
// Packed and put back it has to run on in the same way.
const x = new Match({ seed: 5, people: [0, 1], skill: [1, 1] });
for (let i = 0; i < 1500; i++) x.step([{ x: 1, z: Math.sin(i / 50), run: false, pass: i % 90 < 5, shoot: i % 200 > 170 }]);
const y = new Match({ seed: 9, people: [0, 1], skill: [1, 1] }); y.unpack(x.pack());
for (let i = 0; i < 30; i++) { x.step([]); y.step([]); }
const off = Math.max(...x.men.map((m, i) => Math.hypot(m.x - y.men[i].x, m.z - y.men[i].z)));
console.log('half a second after packing the figures are', off.toFixed(4), 'm apart; the list has', x.pack().length, 'numbers,', JSON.stringify(x.pack()).length, 'bytes');
if (off > 0.05 || bad) { console.log('FAILED'); process.exit(1); }
