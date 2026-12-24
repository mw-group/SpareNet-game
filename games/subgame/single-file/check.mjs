// Plays every stage: `node check.mjs [quick]`. A good player looks three turns ahead, a common one at this turn only and errs once in four,
// a beginner errs twice in three. Says also whether the golden pole can be reached, and tries every stage with one ally fewer.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts'), { STAGES, line, turn, copy, over, maySwap, isAlly, ALLIES } = R;
const worth = (s) => { const e = over(s); if (e) return e === 'won' ? 900 - s.turn * 3 + s.q.reduce((n, o) => n + o.hp, 0) : -900; let v = 0; for (const o of s.q) v += isAlly(o.id) ? o.hp + 5 : -(o.hp * 1.15 + 5); return v; };
const ways = (s) => { const w = [-1]; for (let i = 0; i + 1 < s.q.length; i++) if (maySwap(s, i)) w.push(i); return w; };
export function best(s, deep) { let b = -1e9, m = -1; for (const w of ways(s)) { const c = copy(s); turn(c, w); const v = deep > 1 && !over(c) ? best(c, deep - 1).v : worth(c); if (v > b) { b = v; m = w; } } return { v: b, m: m }; }
export function game(s, deep, err, rnd) { while (!over(s)) { const w = ways(s); turn(s, rnd() < err ? w[Math.floor(rnd() * w.length)] : best(s, deep).m); } return over(s) === 'won'; }
let seed = 1; const rnd = () => { seed = (seed * 48271) % 2147483647; return seed / 2147483647; };
/** The fewest turns a wide search finds. */
function fast(s0, whole = 0, wide = 260) { let now = [s0]; for (let t = 1; t < 26; t++) { const next = new Map(); for (const s of now) for (const w of ways(s)) { const c = copy(s); turn(c, w); if (whole && c.q.filter((o) => isAlly(o.id)).length < whole) continue; if (over(c) === 'won') return t; if (over(c)) continue; next.set(c.q.map((o) => o.key + ':' + o.hp + ':' + o.again).join() + c.tired, c); } now = [...next.values()].map((c) => [c, c.q.reduce((n, o) => n + (isAlly(o.id) ? o.hp * 0.4 + 1 : -o.hp - 1.5), 0)]).sort((a, b) => b[1] - a[1]).slice(0, wide).map((v) => v[0]); if (!now.length) return 0; } return 0; }
let bad = 0;
const ONE = Object.fromEntries(R.ALL.map((a) => [a, 1])), quick = process.argv[2] === 'quick';
STAGES.forEach((g, n) => {
  const acts = n >= 5 ? ONE : {}, open = () => line(g.queue, acts), s = open(), ok = game(s, 3, 0, rnd), bare = game(line(g.queue, {}), 3, 0, rnd), N = quick ? 60 : 300;
  let mid = 0, low = 0; for (let i = 0; i < N; i++) { mid += game(open(), 1, 0.25, rnd); low += game(open(), 1, 0.67, rnd); }
  const few = [...g.queue], last = few.findLastIndex(isAlly); few[last] = null;
  const f = fast(open()), w = fast(open(), g.queue.filter(isAlly).length), lazy = [open(), line(g.queue, {})].map((q) => { while (!over(q)) turn(q, -1); return over(q); });
  // One fewer: the best of the first ways or the third.
  const TWO = Object.fromEntries(R.ALL.map((a) => [a, 2])), less = [acts, ONE, TWO].some((v) => game(line(few, v), 3, 0, rnd));
  if (!ok || !bare || !f || f > g.gold || !w || lazy.includes('won') || !less) { bad++; console.log('FAULT below'); }
  console.log(`${n + 1}: good ${ok ? 'wins in ' + s.turn + ', sat down ' + (g.queue.filter(isAlly).length - s.q.length) : 'LOSES'}, nothing learned ${bare ? 'wins' : 'LOSES'}, common ${(mid / N * 100).toFixed(0)} %, beginner ${(low / N * 100).toFixed(0)} %, golden ${f}/${g.gold}, nobody sits down ${w || 'NEVER'}, never swapping ${lazy.join('/')}, one fewer ${less ? 'wins' : 'loses'}`);
});
console.log(bad + ' faults');
