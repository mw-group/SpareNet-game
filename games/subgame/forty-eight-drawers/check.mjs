// node --experimental-transform-types check.mjs [runs] : the words are looked through, then three memories keep the shop for twenty days.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (n, c, next) => next(/^\.\/\w+$/.test(n) ? n + '.ts' : n, c) });
const { GOODS, WHO } = await import('./goods.ts');
const { STOCK, GOALS, DAYS, TOOLS, PRICES, CELLS, KIND_FROM, visits, coins, labels, patience, slip, wage } = await import('./shop.ts');
const N = Number(process.argv[2] ?? 400), ok = (v, t) => { if (!v) { console.log('WRONG', t); process.exitCode = 1; } };
ok(GOODS.length === CELLS, 'one thing for each drawer');
for (const l of ['en', 'ja', 'zh']) for (let k = 0; k < 4; k++) { const all = GOODS.map((g) => g.say[l][k]); ok(new Set(all).size === 48, `${l} ${k}: two things with the same words`); for (const s of all) ok(s.length <= (l === 'en' ? 46 : 18), `${l} too long: ${s}`); }
for (const g of GOODS) ok(!g.say.zh[1].includes(g.say.zh[0]) && !g.say.ja[1].includes(g.say.ja[0]) && !g.say.en[1].toLowerCase().includes(g.say.en[0].toLowerCase()), `the use names the thing: ${g.id}`);
console.log('things of each customer:', WHO.map((w) => `${w} ${GOODS.filter((g) => g.who === w).length}`).join(', '));
for (let d = 0; d < DAYS; d++) { const v = visits(d), all = v.flatMap((x) => x.want); ok(new Set(all).size === all.length, `day ${d + 1}: something asked for twice`); ok(all.every((x) => x < STOCK[d]), `day ${d + 1}: asks for what is not there`); ok(v.every((x) => x.kind.every((k) => KIND_FROM[k] <= d)), `day ${d + 1}: a way of asking too early`); }
let seed = 5; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return ((seed ^ (seed >>> 15)) >>> 0) / 4294967296; };
// The first number is the chance to open the right drawer at once with 8 things, the second what every further thing takes away, the third the chance of every further try, the fourth seconds of thinking.
const HEADS = { weak: [0.62, 0.007, 0.3, 4], usual: [0.78, 0.005, 0.42, 3.2], good: [0.92, 0.002, 0.6, 2.4] };
function day(who, d, own, again) {
  const [p0, less, next, think] = HEADS[who], stock = STOCK[d], lab = labels(own); let got = 0, clean = true, tries = 0;
  for (const v of visits(d)) {
    let left = patience(v, own);
    for (let i = 0; i < v.want.length; i++) {
      let p = p0 - less * (stock - 8) - (v.kind[i] ? 0.04 : 0) + (again ? 0.12 : 0); if (rnd() < (lab / stock) * 1.6) p = 0.97; if (i) p += 0.06; // two things of one person often lie together
      let t = 1; left -= think * (0.7 + rnd() * 0.6);
      while (left > 0 && !(rnd() < (t === 1 ? p : next))) { t++; tries++; left -= slip(own) + think * 0.45; clean = false; }
      if (left <= 0) { clean = false; break; } got += coins(t, own);
    }
  }
  return { got, clean, tries };
}
const ownAt = (d) => { let c = 0, i = 0; for (let k = 0; k < d; k++) { c += wage(k, true); while (TOOLS[i] && c >= PRICES[TOOLS[i]]) { c -= PRICES[TOOLS[i]]; i++; } } return TOOLS.slice(0, i); };
console.log('day: things, goal, middle takings and chance to reach it (weak usual good)');
for (let d = 0; d < DAYS; d++) { const own = ownAt(d), row = Object.keys(HEADS).map((w) => { const l = []; for (let i = 0; i < N; i++) l.push(day(w, d, own).got); l.sort((a, b) => a - b); return `${l[N >> 1]} ${Math.round((l.filter((x) => x >= GOALS[d]).length / N) * 100)}%`; }); console.log(`  ${d + 1}: ${STOCK[d]}, ${GOALS[d]}: ${row.join('  ')}   ${own.length} helpers`); }
for (const w of Object.keys(HEADS)) { let days = 0, clean = 0; const hard = []; for (let r = 0; r < 200; r++) { let c = 0; const own = []; for (let d = 0, again = false; d < DAYS;) { days++; hard[d] = (hard[d] ?? 0) + 1; const v = day(w, d, own, again), won = v.got >= GOALS[d]; if (v.clean) clean++; c += wage(d, won); while (TOOLS[own.length] && c >= PRICES[TOOLS[own.length]]) { c -= PRICES[TOOLS[own.length]]; own.push(TOOLS[own.length]); } again = !won; if (won) d++; } } const top = Math.max(...hard); console.log(`${w}: ${(days / 200).toFixed(1)} days, ${((days / 200) * 3.1 / 60).toFixed(1)} h, hardest day ${hard.indexOf(top) + 1} with ${(top / 200).toFixed(1)} tries, days without a wrong drawer ${(clean / 200).toFixed(1)}`); }
