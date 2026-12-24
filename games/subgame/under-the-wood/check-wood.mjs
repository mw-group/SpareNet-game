// Lets several kinds of people play the wood through and says how many days they need for eight saplings. Shows that moving threads decides, not clicking.
// node games/subgame/under-the-wood/check-wood.mjs [rounds]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { stripTypeScriptTypes } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url)), rounds = +(process.argv[2] ?? 4);
const R = await import('data:text/javascript,' + encodeURIComponent(stripTypeScriptTypes(fs.readFileSync(path.join(here, 'rules.ts'), 'utf8'), { mode: 'transform' })));
const { begin, copy, pass, ahead, connect, letGo, longer, raise, cheapest, free, cellPrice, inSight, cellsOf, TREES, PLACES, flow, price, saplingPrice } = R;
const all = [0, 1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19];
const rnd = (seed) => { let a = seed * 7919 + 5; return () => { a = (a * 48271) % 2147483647; return a / 2147483647; }; };
const sets = (w, list) => { const c = copy(w); c.threads = []; for (const t of list) if (inSight(c, t)) connect(c, t, 1); return c; };
const worth = (w, h, care) => { const a = ahead(w, h); let v = a.sugar + a.wood.stock * 0.4; if (care) for (const s of w.sick) { const q = a.wood.sick.find((x) => x.tree === s.tree), n = TREES[s.tree].buys * 10; v += (w.saplings[s.tree] ? 60 : 260) * Math.min(1, (q ? q.fed : n) / n); } return v; };
// Tries small changes and keeps the better ones.
function search(w, h, tries, r, care = true) {
  let best = w.threads.map((t) => t.to), val = worth(sets(w, best), h, care);
  for (let i = 0; i < tries; i++) { let l = best.slice(); const cut = Math.floor(r() * 3); for (let q = 0; q < cut && l.length; q++) l.splice(Math.floor(r() * l.length), 1); const more = all.filter((t) => inSight(w, t) && !l.includes(t)).sort(() => r() - 0.5); const c = sets(w, l); for (const t of more) connect(c, t, 1); l = c.threads.map((t) => t.to); const v = worth(c, h, care); if (v > val) { val = v; best = l; } }
  return best;
}
const put = (w, list, hold) => { const old = new Map(w.threads.map((t) => [t.to, t.grown])); w.threads = []; for (const t of list) connect(w, t, old.get(t) ?? (hold ? 1 : 0)); };
const KINDS = {
  good: (w, h, r) => search(w, h, 90, r), 'never saves': (w, h, r) => search(w, h, 90, r, false), ordinary: (w, _h, r) => search(w, 6, 12, r),
  'nearest and fattest': (w) => { const c = sets(w, []), rank = (t) => (t < 10 ? price(w, t) * TREES[t].buys : flow(w, t - 10)) / cellsOf(t), p = all.filter((t) => t > 9).sort((a, b) => rank(b) - rank(a)), q = all.filter((t) => t < 10).sort((a, b) => rank(b) - rank(a)); for (let i = 0; i < 10; i++) for (const t of [p[i], q[i]]) if (t !== undefined && inSight(w, t)) connect(c, t, 1); return c.threads.map((t) => t.to); },
  random: (w, _h, r) => { const c = sets(w, []); for (const t of all.filter((x) => inSight(w, x)).sort(() => r() - 0.5)) connect(c, t, 1); return c.threads.map((t) => t.to); },
  'never lets go': (w, _h, r) => { const c = copy(w); for (const t of all.filter((x) => inSight(w, x)).sort(() => r() - 0.5)) connect(c, t, 1); return c.threads.map((t) => t.to); },
};
export function play(kind, until, hold = true, times = [8, 13, 18, 23], seed = 1, days = 21) {
  const w = begin(seed * 131 + 7), r = rnd(seed); let opened = 0, changes = 0, first16 = 0;
  const visit = (gap) => { opened++; w.seen = w.hour; for (let i = 0; i < 60; i++) { if (w.cells < until ? longer(w) : false) continue; if (w.cells >= until) { const k = cheapest(w); if (k >= 0 ? raise(w, k) : longer(w)) continue; } break; } const now = w.threads.map((t) => t.to), next = KINDS[kind](w, gap, r); changes += next.filter((t) => !now.includes(t)).length; put(w, next, hold); if (w.cells >= 16 && !first16) first16 = w.hour; };
  // The first fourteen hours pass while one looks on: changes every hour or so; then the clock on the wall, beginning at ten in the evening.
  put(w, [0, 10], true); while (w.hour < 14) { visit(2); pass(w, 1); }
  let clock = 22; while (w.saplings.some((x) => !x) && w.hour < days * 24 + 14) { const next = times.find((t) => t > clock) ?? times[0] + 24; visit(next - clock); if (!w.saplings.some((x) => !x)) break; pass(w, next - clock); clock = next % 24; }
  return { days: (w.hour - 14) / 24 + 0.6, done: w.saplings.every(Boolean), opened, changes, saved: w.saved, lost: w.lost, first16 };
}
const mean = (l, f) => +(l.reduce((s, x) => s + f(x), 0) / l.length).toFixed(1);
const row = (name, ...a) => { const l = Array.from({ length: rounds }, (_x, i) => play(...a, i + 1)); const o = { days: mean(l, (x) => x.days), done: l.filter((x) => x.done).length + '/' + rounds, opened: mean(l, (x) => x.opened), moved: mean(l, (x) => x.changes), saved: mean(l, (x) => x.saved), lost: mean(l, (x) => x.lost), 'net 16 at hour': mean(l, (x) => x.first16) }; console.log(name.padEnd(30), JSON.stringify(o)); return o; };
const T = [8, 13, 18, 23];
if (!process.env.QUIET) {
  const g10 = row('good, saplings from 10', 'good', 10, true, T), g16 = row('good, from 16', 'good', 16, true, T), g = row('good, from 22', 'good', 22, true, T), g28 = row('good, from 28', 'good', 28, true, T);
  row('good, never saves', 'never saves', 22, true, T); row('good, never holds the tip', 'good', 22, false, T); const o = row('ordinary', 'ordinary', 22, true, T); row('nearest and fattest', 'nearest and fattest', 22, true, T);
  const rn = row('random', 'random', 22, true, T), n = row('never lets go', 'never lets go', 22, true, T); row('good, twice a day', 'good', 22, true, [8, 21]); row('good, once a day', 'good', 22, true, [21]);
  let wrong = 0; const say = (ok, t) => { if (!ok) wrong++; console.log(ok ? 'ok   ' : 'WRONG', t); };
  say(g.done === rounds + '/' + rounds && g.days < 9, 'a good player is done within nine days'); say(o.days < 12 && o.days >= g.days, 'an ordinary one too, but later'); say(rn.days > g.days * 1.7, 'connecting at random takes much longer'); say(+n.done[0] < rounds || n.days > g.days * 2, 'who never lets go does not get there'); say(g10.days > g.days && g28.days > g.days - 0.3, 'too short a net and too long a net both cost days'); void g16;
  console.log('wrong', wrong);
}
