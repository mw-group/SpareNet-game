// You Cut, I Choose: every guest is visited many times by players who watch more or less well; prints how often a visit is enough.
//   node --experimental-strip-types --no-warnings check.mjs [visits] [guest]
import { registerHooks } from "node:module";
registerHooks({ resolve: (s, c, next) => next(s.startsWith(".") && !/\.\w+$/.test(s) ? s + ".ts" : s, c) });
const { GUESTS, lay, taste, mine, cutter, accuracy, serve, seen, even } = await import("./guests.ts"), R = await import("./rules.ts");
const table = new Map(), laid = (n, no) => { const k = n + "-" + no; if (!table.has(k)) table.set(k, lay(n, no)); return table.get(k); };
const N = +(process.argv[2] ?? 20), only = process.argv[3], avg = (a) => a.reduce((p, q) => p + q, 0) / Math.max(1, a.length);

/** What somebody would guess from the notes: many possible tastes, those that fit count more. A note: [kinds counted in the piece taken, in the others, kind eaten first, kind left]. */
function guess(notes, plain, rnd) {
  const sum = [0, 0, 0, 0, 0]; let all = 0;
  for (let i = 0; i < 260; i++) { const w = sum.map(() => Math.floor(rnd() * 10)); let e = 0; for (const q of notes) { const v = (n) => n.reduce((a, b, k) => a + b * w[k], 0); if (v(q.took) < v(q.left)) e++; if (q.first >= 0) q.took.forEach((n, k) => { if (n && w[k] > w[q.first]) e += 1.2; }); if (q.rim >= 0 && w[q.rim] > 0) e += 1.5; } const p = Math.exp(-1.6 * e); all += p; w.forEach((v, k) => { sum[k] += v * p; }); }
  return { w: sum.map((v) => v / all), plain: plain };
}
/** One visit; `care` 0 to 1 says how much of what can be seen is noted, below 0 the player only cuts evenly. The notes stay for the next visit. */
export function visit(n, no, notes, care, rnd) {
  const g = GUESTS[n], T = laid(n, no), me = mine(g), people = g.w.length + 1, times = people === 2 ? 1 : people === 3 ? 1.5 : 2, got = []; let believed = g.knows ? me : even(g);
  for (let i = 0; i < g.cakes; i++) {
    const c = T.cakes[i], who = cutter(g, i), all = g.w.map((_, w) => taste(g, w, i)), page = (w) => notes[w + (g.moody ? 4 * Math.min(2, Math.floor(i / 2)) : 0)] ??= []; let cuts;
    if (who === 0) {
      const say = g.w.map((_, w) => guess(page(w), me.plain, rnd));
      if (care < 0) cuts = R.evenCuts(c, me, people);
      else if (g.exact) { let low = 1e9; R.scan(c, [say[0]], 36, 9, (q, [v]) => { const d = Math.abs(v - 50); if (d < low) { low = d; cuts = [q]; } }); cuts = cuts.map((q) => ({ ...q, d: q.d + (rnd() - 0.5) * 24 * (1 - care) })); }
      else if (people === 2) { let top = -1; R.scan(c, [me, say[0]], 24, 22, (q, [m, o]) => { const p = 1 / (1 + Math.exp((o - 50) * 2 / 9)), keep = p * m + (1 - p) * (100 - m) + (rnd() - 0.5) * 16 * (1 - care); if (keep > top) { top = keep; cuts = [q]; } }); }
      else cuts = R.bestCuts(c, me, say, R.dice(77 + i), 150 + 500 * care).cuts;
    } else cuts = R.guestCuts(c, all[who - 1], seen(all, believed, who));
    const likes = [me, ...all.map((t) => g.hide === 1 && i === 2 ? { w: t.w.map((v) => 9 - v), plain: t.plain } : t)], s = serve(c, cuts, likes, who), v = R.worth(c, cuts, me)[s[0]];
    if (!g.exact) got.push(v * times); else if (who === 0) got.push(accuracy(c, cuts, all[0]));
    if (who && people === 2) believed = R.learn(believed, c, cuts, s[0], [1 - s[0]], g.quick);
    const k = R.counts(c, cuts); all.forEach((t, w) => { if (rnd() > 0.3 + 0.7 * care || care < 0 || who === w + 1 && people === 2 && false) return; const p = s[w + 1], e = R.eating(c, cuts, p, t), rest = k.filter((_, q) => q !== p), choice = who !== w + 1; page(w).push({ took: choice ? k[p] : k[p], left: choice ? rest.reduce((a, b) => a.map((x, j) => x + b[j] / rest.length), [0, 0, 0, 0, 0]) : [0, 0, 0, 0, 0], first: g.hide === 2 ? -1 : e.eat.length ? c.bits[e.eat[0]].k : -1, rim: e.leave.length ? c.bits[e.leave[0]].k : -1 }); });
  }
  return { sum: avg(got), goal: T.goal, low: avg(T.low), high: avg(T.high) };
}
if (process.argv[1].endsWith("check.mjs")) for (let n = 0; n < GUESTS.length; n++) {
  if (only !== undefined && n !== +only) continue; const g = GUESTS[n], rows = [];
  for (const care of [-1, 0.2, 0.6, 1]) { const rnd = R.dice(n * 31 + care * 100 + 3), first = [], tries = [], s = [], m = [], lo = [], hi = []; for (let q = 0; q < N; q++) { const notes = []; let t = 0; for (; t < 8; t++) { const v = visit(n, (q + t) % 12, notes, care, rnd); if (!t) { s.push(v.sum); m.push(v.goal); lo.push(v.low); hi.push(v.high); first.push(v.sum >= v.goal ? 1 : 0); } if (v.sum >= v.goal || care < 0) break; } tries.push(t + 1); } rows.push(`${care}: ${avg(s).toFixed(1)} pass ${(avg(first) * 100).toFixed(0)}%${care < 0 ? "" : " tries " + avg(tries).toFixed(1)}`); if (care < 0) rows.unshift(`low ${avg(lo).toFixed(1)} high ${avg(hi).toFixed(1)} goal ${avg(m).toFixed(1)}`); }
  console.log(String(n + 1).padStart(2), rows.join(" | "));
}
