// node check.mjs: is every colour within reach when its glaze is there, does every order and every theme have an answer,
// and how many firings do three kinds of potters need until everything is bought?
import { registerHooks } from 'node:module';
registerHooks({ resolve(name, from, next) { try { return next(name, from); } catch (e) { if (name.startsWith('.')) return next(name + '.ts', from); throw e; } } });
const R = await import('./rules.ts'), { TONES, TONE, WARES, THEMES } = R;
let bad = 0; const say = (ok, ...t) => { if (!ok) bad++; console.log(ok ? 'ok   ' : 'FAULT', ...t); };
const own = []; let known = [];
for (const w of [{ id: '' }, ...WARES]) { if (w.id) own.push(w.id); const r = R.reachable(own), fresh = r.filter((t) => !known.includes(t)); known = [...new Set([...known, ...r])]; console.log((w.id || 'start').padEnd(8), r.length, 'colours', fresh.length ? '+ ' + fresh.join(' ') : ''); }
say(known.length === 17, 'all seventeen colours can be made');
const plans = (() => { const l = []; for (let h = 0; h <= 9; h++) for (let p = 0; p + h <= 9; p++) for (let s = 0; s <= Math.min(5, 9 - h - p); s++) { const rest = 9 - h - p - s; l.push([...Array(p).fill('pine'), ...Array(rest).fill('rest'), ...Array(h).fill('hard'), ...Array(s).fill('shut')]); } return l.filter((d) => d.filter((x, i) => i < 2 && x === 'hard').length === 0 || d[0] !== 'hard'); })();
const full = WARES.map((w) => w.id), K = R.kilnOf(full);
// Orders: each has to be possible with what the potter owns at that time.
{ let n = 0, miss = 0; for (let own2 = 0; own2 <= WARES.length; own2++) { const o = full.slice(0, own2), can = R.reachable(o); for (let id = 1; id <= 60; id++) { const q = R.orderFor(id, o, 6); n++; if (!q.want.every((w) => can.includes(w.tone))) miss++; } } say(!miss, `${n} orders, all within reach`); }
// Themes: search the plans, the best glaze in every place.
for (const t of THEMES) {
  let found = null;
  for (const d of plans) {
    const load = {}, opts = {}; for (const p of R.places(K)) opts[p] = R.glazesOf(full).map((g) => ({ glaze: g, tone: R.cracked(d, p) ? 'crack' : R.toneOf(g, R.airOf(K, d, p)) })).filter((x) => TONE[x.tone]);
    const tries = [];
    const base = (score) => { const l = {}; for (const p of R.places(K)) { const b = [...opts[p]].sort((a, c) => score(c, p, l) - score(a, p, l))[0]; if (b) l[p] = { shape: 'cup', glaze: b.glaze, tone: b.tone }; } return l; };
    tries.push(base((x, p, l) => (Object.values(l).some((q) => q.tone === x.tone) ? 0 : 1) * 10 + TONE[x.tone].worth), base((x) => TONE[x.tone].worth));
    for (const g of R.GLAZES) for (const tone of TONES.filter((q) => q.glaze === g)) tries.push(base((x) => (x.tone === tone.id ? 5 : 0)));
    for (const set of [['persimmon', 'honey', 'bark', 'peach', 'rust', 'tea'], ['water', 'green', 'milk', 'snow', 'mist']]) tries.push(base((x, p, l) => (set.includes(x.tone) ? 10 : 0) + (Object.values(l).some((q) => q.tone === x.tone) ? 0 : 1)));
    { const c = {}; tries.push(base((x) => -Object.values(c).length)); const l = {}; let q = 0; for (const p of R.places(K)) { const g = R.GLAZES[q % 4], o = opts[p].find((x) => x.glaze === g) ?? opts[p][0]; if (o) { l[p] = { shape: 'cup', glaze: o.glaze, tone: o.tone }; } q++; } tries.push(l); }
    { const LIGHT = ['snow', 'shell', 'milk', 'blush', 'peach', 'honey', 'plain', 'water', 'green', 'mist', 'persimmon', 'jade', 'bark', 'rust', 'tea', 'oil', 'black']; for (let r = 0; r < 3; r++) { const l = {}; let min = -1, good = true; for (let c = 0; c < K.cols; c++) { const p = R.at(c, r), o = opts[p].map((x) => [LIGHT.indexOf(x.tone), x]).filter((x) => x[0] > min).sort((a, b) => a[0] - b[0]); const pick = c === K.cols - 1 ? o[o.length - 1] : o[0]; if (!pick) { good = false; break; } min = pick[0]; l[p] = { shape: 'cup', glaze: pick[1].glaze }; } if (good) tries.push(l); } }
    if (t.id === 'jars') { const l = {}; for (let c = 0; c < K.cols; c++) { const p = R.at(c, 0), used = Object.values(l).map((x) => x.tone), o = opts[p].find((x) => !used.includes(x.tone)); if (o) l[p] = { shape: 'jar', glaze: o.glaze, tone: o.tone }; } tries.push(l); }
    if (t.id === 'one') for (const tone of TONES) { const l = {}; for (const p of R.places(K)) if (opts[p].some((x) => x.tone === tone.id)) l[p] = { shape: 'cup', glaze: tone.glaze }; tries.push(l); }
    if (t.id === 'rare') { const l = {}, left = ['jade', 'mist', 'oil', 'water']; for (const p of R.places(K)) { const o = opts[p].find((x) => left.includes(x.tone)) ?? opts[p][0]; if (o) { l[p] = { shape: 'cup', glaze: o.glaze }; const i = left.indexOf(o.tone); if (i >= 0) left.splice(i, 1); } } tries.push(l); }
    for (const l of tries) { const b = R.fire(K, d, l); if (t.ok(b, d, K)) { found = [d, b]; break; } }
    if (found) break;
  }
  say(found, `theme ${t.id}: ${found ? found[0].map((x) => x[0]).join('') + ' ' + [...new Set(found[1].map((b) => b.tone))].join(' ') : 'nobody found a way'}`);
}
// Potters: each guesses the heat a little wrong, less so with every firing, and tries a few plans in the head.
function career(err0, tries, seed) {
  let s = seed * 48271 + 1; const rnd = () => ((s = (s * 48271) % 2147483647) / 2147483647), gauss = () => (rnd() + rnd() + rnd() - 1.5) * 1.4;
  let own = [], money = 0, last = {}, seen = [], id = 0, orders = [], n = 0, bought = [], earn = [];
  while (own.length < 12 && n < 150) {
    const k = R.kilnOf(own); while (orders.length < (n < 4 ? 2 : 3)) orders.push(R.orderFor(++id, own, n));
    const err = err0 * 0.965 ** n * gauss(); let best = null;
    for (let q = 0; q < tries; q++) {
      const d = plans[Math.floor(rnd() * plans.length)], load = {}, need = orders.flatMap((o) => o.want.map((w) => ({ ...w, left: w.n - w.have }))); let v = 0; const cnt = {};
      for (const p of R.places(k)) { if (R.covered(load, p)) continue; const a = R.airOf(k, d, p); a.heat += err; let top = null; for (const g of R.glazesOf(own)) { const tone = R.cracked(d, p) ? 'crack' : R.toneOf(g, a), w = need.find((x) => x.tone === tone && x.left > 0 && R.fits(k, load, p, x.shape)); const sh = w ? w.shape : R.shapesOf(own).filter((x) => R.fits(k, load, p, x)).sort((x, y) => R.PRICE[y] / (y === 'jar' ? 2 : 1) - R.PRICE[x] / (x === 'jar' ? 2 : 1))[0]; const half = (cnt[tone] ?? 0) + (last[tone] ?? 0) >= 3 ? 0.5 : 1, pr = R.priceOf({ shape: sh, tone }, own) * (w ? 2.2 : half) + (TONE[tone] && !seen.includes(tone) ? 12 : 0); if (!top || pr > top.pr) top = { pr, g, sh, tone, w }; } load[p] = { shape: top.sh, glaze: top.g }; if (top.w) top.w.left--; else cnt[top.tone] = (cnt[top.tone] ?? 0) + 1; v += top.pr; }
      v -= R.cost(d, load); if (!best || v > best.v) best = { v, d, load };
    }
    const out = R.sell(R.fire(k, best.d, best.load), orders, own, last, seen); last = out.counts; orders = out.orders; seen.push(...out.fresh); const net = out.total - Math.min(money, R.cost(best.d, best.load)); money += net; earn.push(net); n++;
    if (n % 3 === 0 && orders.length) orders.shift();
    while (own.length < 12 && money >= WARES[own.length].price) { money -= WARES[own.length].price; own.push(WARES[own.length].id); bought.push(n); }
  }
  return { bought, n, seen: seen.length, earn };
}
for (const [name, e, t] of [['good', 5, 60], ['usual', 12, 25], ['weak', 24, 9]]) { const l = Array.from({ length: 30 }, (_, i) => career(e, t, i + 1)), mid = (i) => l.map((x) => x.bought[i] ?? 150).sort((a, b) => a - b)[15]; console.log(name.padEnd(6), WARES.map((w, i) => `${w.id} ${mid(i)}`).join('  '), ' colours', Math.round(l.reduce((a, x) => a + x.seen, 0) / 30)); }
console.log(bad ? `${bad} faults` : 'the kiln keeps its word'); process.exit(bad ? 1 : 0);
