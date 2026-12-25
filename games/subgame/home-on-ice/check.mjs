// node check.mjs [road|dumb|winter] [people] : programs drift home many times, without pictures.
// road: three kinds of players on the way south. dumb: one-sided ways to share the hours. winter: the three on the long way.
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, n) { try { return n(s, c); } catch (e) { if (s.startsWith('.')) return n(`${s}.ts`, c); throw e; } } });
const R = await import('./ice.ts'); const { Ice, key, SIDES, dice } = R;
/** good: looks a day ahead and pours new cells outside. mid: now and then. poor: thickens whatever is blue and miscounts the hours. */
const HAND = { good: { miss: 0.04, ring: 1, move: 1, tools: ['hook', 'pump', 'net', 'rack', 'apron'] }, mid: { miss: 0.14, ring: 0.6, move: 0.85, tools: ['hook', 'net', 'pump', 'rack', 'apron'] }, poor: { miss: 0.3, ring: 0.25, move: 0.6, tools: ['net', 'apron', 'hook', 'rack', 'pump'] } };
function share(g, h, rnd) {
  const { s } = g, H = g.hours, off = () => 1 + (rnd() * 2 - 1) * h.miss * 2, tool = h.tools.find((t) => !g.has(t)), left = (g.route.seas.length * 5 - g.days), cost = tool && left > 9 ? R.COST[tool] : 0;
  const f = Math.max(0, g.eat * 1.35 - s.food) / g.fishRate * off(), roomy = s.cells.length >= g.most - 2 && s.cells.reduce((n, c) => n + c.t, 0) / s.cells.length > 30;
  const base = Math.max(0, g.need * 1.6 + (s.warm < 60 ? g.need * 0.4 : 0) - s.wood) / g.woodRate * off(); let fish = Math.min(H, Math.round(f)), wood = Math.min(H - fish, Math.round(base)); if (cost) wood = Math.min(H - fish, wood + Math.max(0, Math.round(Math.min((H - fish - wood) * (roomy || s.sea < 3 ? 0.55 : 0.3), Math.max(0, cost + g.need * 1.1 - s.wood - wood * g.woodRate) / g.woodRate)))); const water = H - fish - wood; return { fish, wood, water };
}
function evening(g, h, rnd, how = '') {
  const { s } = g; if (!how) for (const t of h.tools) if (!g.has(t)) { if (s.wood >= R.COST[t] + g.need * 1.05 && 40 - g.days > 6) g.build(t); break; }
  s.fire = s.warm < 45 && s.wood > g.need * 1.6 ? 2 : 1; const f = g.where('stove'); if (f && rnd() < h.move) { const c = s.cells.filter((c) => !c.item && c.t >= 20 && g.open(c) === 0).sort((a, b) => b.t - a.t)[0] ?? s.cells.filter((c) => !c.item && c.t >= 20).sort((a, b) => b.t - a.t)[0]; if (c && c.t > f.t + 5) g.move(key(f.q, f.r), key(c.q, c.r)); }
  const ring = rnd() < h.ring, next = g.loss(true, g.seaNext), short = g.most - s.cells.length;
  // New cells where they cover most of the rim, as long as they last a day themselves.
  if (ring || short > 2) for (let i = 0; i < 9; i++) { const p = new Set(s.pour), opt = new Map(); for (const c of s.cells) for (const [a, b] of SIDES) { const k = key(c.q + a, c.r + b); if (g.bar(k) || p.has(k) || g.at(k)) continue; const q = { q: c.q + a, r: c.r + b }; let v = 0; for (const [x, y] of SIDES) { const o = g.at(key(q.q + x, q.r + y)); if (o) v += 1 + (g.open(o, p) === 1 ? 3 : 0) + (o.t < 30 ? 0.5 : 0); } opt.set(k, v + rnd() * (ring ? 0.3 : 4)); } const b = [...opt].sort((a, b) => b[1] - a[1])[0]; if (!b || 30 - next < 8 && s.cells.length > g.least + 4 && !ring) break; g.pour(b[0]); }
  const order = s.cells.filter((c) => !g.bar(key(c.q, c.r))).map((c) => ({ c, v: g.morrow(key(c.q, c.r)).dusk + rnd() * h.miss * 60 })).filter((o) => o.v + 7.5 >= 8 || o.v > 0).sort((a, b) => a.v - b.v); for (const { c } of order) { if (!g.left) break; g.pour(key(c.q, c.r)); }
}
export function voyage(hand, seed, route = 0, how = '', cap = 90) {
  const rnd = dice(seed * 7919 + 3), h = HAND[hand]; let s = R.fresh(route, route ? seed : 1), g = new Ice(s), from = JSON.stringify(s), days = 0, all = 1; const tries = [], cells = [], why = {}; let t = 1;
  while (all < cap) {
    const H = g.hours, p = how === 'fish' ? { fish: Math.ceil(H * 0.6), wood: Math.floor(H * 0.2), water: 0 } : how === 'water' ? { fish: Math.floor(H * 0.25), wood: Math.floor(H * 0.2), water: 0 } : how === 'even' ? { fish: Math.round(H / 3), wood: Math.floor(H / 3), water: 0 } : share(g, h, rnd); if (how && how !== 'notool') p.water = H - p.fish - p.wood; g.work(p); evening(g, h, rnd, how === 'notool' ? 'x' : ''); const o = g.night(); days++;
    if (o.ended === 'small' || o.ended === 'cold') { why[o.ended] = (why[o.ended] ?? 0) + 1; t++; all++; s = Ice.again(JSON.parse(from), t, all); g = new Ice(s); } else if (o.ended) { tries.push(t); cells.push(s.cells.length); if (o.ended === 'home') return { all, days, tries, cells, why, tools: s.tools.length, warm: s.warm }; g.next(); t = 1; from = JSON.stringify(g.s); }
  } return { all, days, tries, cells, why, lost: true };
}
if (process.env.W) { const [a, b] = process.env.W.split(',').map(Number); R.WINTER.seas.forEach((z, i) => { const m = a + (b - a) * i / 11; z.thin *= m; z.rim *= m; }); }
if (process.env.M) process.env.M.split(',').forEach((m, i) => { const z = R.SOUTH.seas[i]; z.thin *= +m; z.rim *= +m; });
const mode = process.argv[2] ?? 'road', N = +(process.argv[3] ?? 100), mean = (l) => l.reduce((a, b) => a + b, 0) / l.length, show = (name, l) => { const ok = l.filter((v) => !v.lost), n = l[0].tries.length || 8, per = Array.from({ length: Math.max(...l.map((v) => v.tries.length)) }, (_, i) => mean(l.filter((v) => v.tries[i]).map((v) => v.tries[i])).toFixed(1)); void n; console.log(name.padEnd(8), 'home', `${ok.length}/${l.length}`, 'seas', mean(l.map((v) => v.all)).toFixed(1), 'days', mean(l.map((v) => v.days)).toFixed(0), 'most', Math.max(...l.flatMap((v) => v.tries)), '|', per.join(' '), '| cells', ok.length ? mean(ok.map((v) => v.cells.at(-1))).toFixed(1) : '-', Array.from({ length: per.length }, (_, i) => Math.round(mean(l.filter((v) => v.cells[i]).map((v) => v.cells[i])))).join(' '), 'last', ok.map((v) => v.cells.at(-1)).sort((a, b) => a - b).filter((_, i) => i % 5 === 0).join('/'), 'tools', ok.length ? mean(ok.map((v) => v.tools)).toFixed(1) : '-', JSON.stringify(l.reduce((a, v) => { for (const k in v.why) a[k] = (a[k] ?? 0) + v.why[k]; return a; }, {}))); };
if (mode === 'dumb') for (const how of ['fish', 'notool', 'water', 'even']) show(how, Array.from({ length: Math.min(N, 40) }, (_, i) => voyage('mid', i + 1, 0, how)));
else for (const hand of ['good', 'mid', 'poor']) show(hand, Array.from({ length: N }, (_, i) => voyage(hand, i + 1, mode === 'winter' ? 1 : 0, '', 140)));
