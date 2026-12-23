// Matches of the computer against itself, without a picture: node --experimental-strip-types check-match.mjs [matches]
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const { Match, TICK } = await import('./match.ts'); const { Bot } = await import('./bot.ts');
const N = +(process.argv[2] ?? 12);
let seed = 5; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
for (const [a, b] of [[0, 0], [1, 1], [2, 2], [1, 0], [2, 1]]) {
  const s = { wins: [0, 0], points: 0, len: [], why: {}, kinds: {}, time: 0, blockBack: 0 };
  for (let m = 0; m < N; m++) {
    const g = new Match(11, m % 2, rnd), bots = [0, 1, 2, 3].map((i) => new Bot(g, i, i < 2 ? a : b, rnd));
    let t = 0; while (g.phase !== 'over' && t < 1500) { g.update(TICK, bots.map((q) => q.hands(TICK))); t += TICK;
      for (const e of g.news.splice(0)) { if (e.kind === 'point') { s.points++; s.len.push(e.touches); s.why[e.why] = (s.why[e.why] ?? 0) + 1; } if (e.kind === 'touch' && e.what === 'spike') (s.sp ??= []).push(e.fast); if (e.kind === 'touch') s.kinds[e.what + e.grade] = (s.kinds[e.what + e.grade] ?? 0) + 1; } }
    if (g.phase !== 'over') console.log('STUCK', g.phase, g.t, g.score); else s.wins[g.winner]++; s.time += t;
  }
  s.len.sort((p, q) => p - q);
  s.sp.sort((p, q) => p - q); console.log(`spike m/s ${s.sp[s.sp.length >> 1].toFixed(1)} ${a} v ${b}`, s.wins.join(':'), 'touches/rally median', s.len[s.len.length >> 1], 'p90', s.len[(s.len.length * 0.9) | 0], 'min/match', (s.time / N / 60).toFixed(1), JSON.stringify(s.why), JSON.stringify(s.kinds));
}
