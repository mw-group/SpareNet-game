// Three made-up players walk the six roads, dodging and swinging in the real clearings of rules.ts, with different ways
// of feeding. node check.mjs [walks] [table|help|rice|charms|grounds|cost]
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts');
const { ROADS, Fight, begin, W, H } = R;

/** see: seconds until a warning is understood; late: how much that varies; blind: warnings missed; greedy: swings on although it swells up. */
export const PLAYERS = { good: { see: 0.2, late: 0.05, blind: 0.03, greedy: 0.04 }, usual: { see: 0.32, late: 0.1, blind: 0.13, greedy: 0.2 }, weak: { see: 0.44, late: 0.16, blind: 0.27, greedy: 0.36 } };

function away(f, p) {
  // Which way out of the marked place: straight out of a circle, sideways out of a lane.
  if (p.move === 'lane') { const s = (f.x - f.bx) * -p.dy + (f.y - f.by) * p.dx >= 0 ? 1 : -1; let v = [-p.dy * s, p.dx * s]; const x = f.x + v[0] * 1.5, y = f.y + v[1] * 1.5; if (x < 0.4 || x > W - 0.4 || y < 0.9 || y > H - 0.4) v = [-v[0], -v[1]]; return v; }
  const dx = f.x - p.x, dy = f.y - p.y, d = Math.hypot(dx, dy); if (d > 0.2) return [dx / d, dy / d]; const a = Math.atan2(f.y - f.by, f.x - f.bx); return [Math.cos(a), Math.sin(a)];
}
export function fight(w, fat, P, rnd, hold = 0) {
  const f = new Fight(w); for (let i = 0; i < fat; i++) { if (!f.feed()) break; for (let q = 0; q < 50; q++) f.step(1 / 60, 0, 0); }
  let saw = -1, how = 0, plan = null, out = null, rolled = false, t = 0; f.news.length = 0; const start = w.hearts;
  while (!f.over && t < 200) {
    t += 1 / 60; let ix = 0, iy = 0; const d = Math.hypot(f.bx - f.x, f.by - f.y), reach = 1 + f.r;
    if (f.plan !== plan) { plan = f.plan; saw = -1; out = null; rolled = false; if (plan) { saw = t + P.see + rnd() * P.late; how = rnd() < P.blind ? 1 : rnd() < P.greedy ? 2 : 0; } }
    const danger = plan && t >= saw && how !== 1 && !(how === 2 && f.t < 0.5);
    const hungry = w.rice > hold && w.hearts <= w.most - R.heals(w) && (w.hearts <= 2 || (w.hearts <= 3 && w.rice > hold + 2));
    if (danger) { out ??= away(f, plan); if (plan.locked) out = away(f, plan); [ix, iy] = out; const near = plan.move === 'lane' ? Math.abs((f.x - f.bx) * -plan.dy + (f.y - f.by) * plan.dx) < plan.r + 0.45 : Math.hypot(f.x - plan.x, f.y - plan.y) < plan.r + 0.3; if (near && plan.locked && !rolled && f.doing !== 'swing') { rolled = true; f.roll(ix, iy); } if (!near) ix = iy = 0; }
    else if (hungry && (f.mood === 'rest' || f.mood === 'sit' || d > 3) && f.doing === 'free') f.eat();
    else if (f.doing === 'free') { if (d <= reach + 0.7) f.hit(); else { const u = [(f.bx - f.x) / d, (f.by - f.y) / d]; ix = u[0]; iy = u[1]; } }
    f.step(1 / 60, ix, iy);
  }
  return { won: f.over === 'won', horns: f.horns, lost: start - w.hearts, time: t, f };
}

// ── What a feeding costs in hearts, tried out beforehand for the clever way of feeding
const COST = {};
export function costs(P, name, n = 60) { const c = (COST[name] = {}); for (const id of R.BEAST_IDS) c[id] = [0, 1, 2, 3].map((fat) => { let s = 0; for (let i = 0; i < n; i++) { const w = begin(3, 'plum', null, 0, 77 + i); w.at = 5; w.order[5] = id; w.grounds[5] = 'grass'; w.hearts = w.most = 60; w.rice = 9; s += lossOf(fight(w, fat, P, new R.Dice(i * 7 + fat).next.bind(new R.Dice(i * 7 + fat)), 99)); } return s / n; }); return c; }
const lossOf = (r) => r.f.lost;

const FEED = {
  none: () => 0, one: () => 1, full: () => 3, early: (w) => (w.at < ROADS[w.road].n / 2 ? 3 : 0), late: (w) => (w.at < ROADS[w.road].n / 2 ? 0 : 3),
  clever: (w, name) => {
    const r = ROADS[w.road], id = w.order[w.at], c = COST[name], toll = r.toll && w.at < r.toll.after ? r.toll.n - w.horns : null, left = w.order.slice(w.at), need = R.owed(w) - w.horns + 2;
    const upto = toll !== null ? w.order.slice(w.at, r.toll.after) : left; const lack = Math.max(need / Math.max(1, left.length + left.filter((b) => b === 'king').length), toll !== null ? (toll + 1) / Math.max(1, upto.length + upto.filter((b) => b === 'king').length) : 0);
    let best = 0, top = -1e9; const spare = w.hearts + w.rice * R.heals(w);
    for (let f = 0; f <= Math.min(3, w.rice); f++) { const loss = c[id][f] * (1 + 0.02 * w.at), h = R.hornsFor(w, id, f), k = id === 'king' ? 2 : 1; if (f && loss > w.hearts - 0.5 && w.hearts < w.most) continue;
      const v = Math.min(h / k, lack * 1.7 + 1) * (lack > 0 ? 1 : 0) - (loss * 1.5 + f * 1.1) * (spare < 9 ? 1.25 : 0.62) * (lack > 5 ? 0.55 : 1); if (v > top) { top = v; best = f; } }
    return best;
  },
};
const WORTH = ['pestle', 'coat', 'tea', 'lunch', 'clogs', 'abacus', 'grind', 'stuffed', 'gulp', 'back'];
export function walk(road, feed, name, seed, o = {}) {
  const P = PLAYERS[name], w = begin(road, o.rice ?? 'plum', o.charm ?? null, o.extra ?? 0, seed), r = ROADS[road], dice = new R.Dice(seed ^ 0x5bd1), rnd = () => dice.next(); let time = 0;
  while (w.at < r.n) {
    const fat = Math.min(w.rice, FEED[feed](w, name)); w.fats = (w.fats ?? 0) + fat; const q = fight(w, fat, P, rnd); time += q.time + 6; if (o.log) o.log(w, q);
    if (!q.won) return { ok: false, why: 'hearts', at: w.at + 1, time, w }; w.horns += q.horns; w.at++;
    if (r.toll && w.at === r.toll.after) { if (w.horns < r.toll.n) return { ok: false, why: 'toll', at: w.at, time, w }; w.horns -= r.toll.n; w.paid = r.toll.n; }
    if (R.teaAfter(r, w.at)) { R.rest(w); const p = R.priceNow(w), l = R.shelf(w).sort((a, b) => WORTH.indexOf(a) - WORTH.indexOf(b)), after = w.horns - p, rest = R.owed(w); w.teas++; const left = r.n - w.at; if (after >= 0 && w.at <= r.n * 0.62 && (rest - after) / left < 4.2 && !(r.toll && w.at < r.toll.after && after + (r.toll.after - w.at) * 3 < r.toll.n)) { w.horns = after; R.take(w, l[0]); w.bought = (w.bought ?? 0) + 1; } }
    // Between two clearings there is time to eat.
    while (w.rice > 3 && w.hearts <= w.most - R.heals(w) - 1) { w.rice--; w.ate++; w.hearts += R.heals(w); }
  }
  return { ok: w.horns >= R.owed(w), why: 'gate', at: w.at, time, w };
}
const pct = (a, n) => String(Math.round((100 * a) / n)).padStart(4) + '%';
const n = +(process.argv[2] ?? 200), what = process.argv[3] ?? 'table';
if (process.argv[1]?.endsWith('check.mjs')) {
  for (const p in PLAYERS) costs(PLAYERS[p], p);
  if (what === 'cost') for (const p in PLAYERS) { console.log(p); for (const id of R.BEAST_IDS) { const w = begin(3, 'plum', null, 0, 5); w.at = 5; console.log(' ', id.padEnd(6), COST[p][id].map((v, f) => `${R.hitsFor(w, id, f)}/${v.toFixed(1)}`).join('  ')); } }
  const row = (label, feed, name, f) => { const l = []; for (let r = 0; r < 6; r++) { let ok = 0, h = 0, t = 0, fat = 0; const why = {}; for (let i = 0; i < n; i++) { const q = walk(r, feed, name, 1000 + i * 17, f?.(r) ?? {}); ok += q.ok; h += q.w.horns; t += q.time; fat += (q.w.fats ?? 0) / q.at; if (!q.ok) why[q.why] = (why[q.why] ?? 0) + 1; } l.push(pct(ok, n) + (what === 'why' ? ` ${JSON.stringify(why).replace(/"/g, '')} ${(t / n / 60).toFixed(1)}m f${(fat / n).toFixed(1)} h${(h / n).toFixed(0)}` : '')); } console.log(label.padEnd(16), l.join(what === 'why' ? '\n' + ' '.repeat(17) : ' ')); return l; };
  const RICE = (r) => ({ rice: r > 1 ? 'salmon' : 'plum' });
  if (what === 'table') { for (const f in FEED) row(f, f, 'usual'); row('usual, salmon', 'clever', 'usual', RICE); row('good', 'clever', 'good'); }
  if (what === 'why') row('usual', 'clever', 'usual', RICE);
  if (what === 'help') { for (const x of [0, 2, 4]) row('weak +' + x, 'clever', 'weak', (r) => ({ ...RICE(r), extra: x })); row('good', 'clever', 'good', RICE); }
  if (what === 'rice') for (const x of R.RICES) row(x, 'clever', 'usual', () => ({ rice: x }));
  if (what === 'charms') for (const x of R.CHARMS) row(x, 'clever', 'usual', () => ({ charm: x }));
  if (what === 'grounds') for (const g of [...R.GROUNDS, 'ring']) { const o = []; for (const id of R.BEAST_IDS) for (const fat of [0, 3]) { let s = 0; for (let i = 0; i < 60; i++) { const w = begin(3, 'plum', null, 0, 77 + i); w.at = 5; w.order[5] = id; w.grounds[5] = g; w.hearts = w.most = 60; const d = new R.Dice(i * 7 + fat); s += fight(w, fat, PLAYERS.usual, () => d.next(), 99).f.lost; } o.push((s / 60).toFixed(1)); } console.log(g.padEnd(7), o.join('  ')); }
}
