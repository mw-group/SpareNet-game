// Helpers alone cook every kitchen: node --experimental-transform-types check-galley.mjs [rounds] [cooks] [skill] [kitchens]
// Shows points, dishes and lost guests: 3 stars must be reachable, and no kitchen may get stuck.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { default: LEVELS, limits } = await import('./content/levels.ts'), { Galley, DT } = await import('./rules.ts'), { Helper, Rooms } = await import('./helper.ts');
const rounds = +(process.argv[2] ?? 4), many = (process.argv[3] ?? '2,3,4').split(',').map(Number), skill = +(process.argv[4] ?? 1), only = process.argv[5]?.split(',').map(Number);
LEVELS.forEach((l, n) => {
  if (only && !only.includes(n + 1)) return;
  const out = many.map((m) => {
    const g = new Galley(l, m), rooms = new Rooms(g), sum = { score: [], served: 0, missed: 0, lost: 0 };
    for (let r = 0; r < rounds; r++) {
      const w = g.fresh(r * 977 + 5), h = Array.from({ length: m }, (_, i) => new Helper(g, rooms, i, skill));
      while (w.left > 0) {
        g.step(w, h.map((x) => x.pose));
        h.forEach((x, i) => x.update(DT, w, h.filter((y) => y !== x).map((y) => ({ pose: y.pose, goal: y.goal })), (c) => g.act(w, i, c)));
      }
      sum.score.push(w.score); sum.served += w.served; sum.missed += w.missed; sum.lost += w.lost;
    }
    const a = (k) => (sum[k] / rounds).toFixed(1), mean = sum.score.reduce((x, y) => x + y) / rounds;
    return `${m}: ${String(Math.round(mean)).padStart(4)} (${Math.min(...sum.score)}..${Math.max(...sum.score)}) ${g.stars(mean)} stars, ${a('served')} served ${a('missed')} missed ${a('lost')} lost`;
  });
  console.log(String(n + 1).padStart(2), out.join(' | '), `limit ${limits[n].score}`);
});
