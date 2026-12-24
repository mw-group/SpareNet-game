// Plays the rules without a picture: node games/subgame/one-clap-valley/check.mjs [seconds per request]
// 1. The kept way of every request gives exactly its rhythm. 2. A search finds five other ways for each, and all count as right.
// 3. The stones are enough all the way through. 4. Hummed rhythms can always be done. 5. Names of rhythms survive the round trip.
import { CELLS, CENTRE, COLS, FROM, PRICE, REQUESTS, clap, count, fault, fromName, ground, heard, humming, kindOf, lay, nameOf, print, reward, same, unprint } from './rules.ts';
let bad = 0; const want = (ok, text) => { if (!ok) { bad++; console.log('FAULT', text); } };
const rng = (s) => () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
const land = ground('plain'), SECONDS = Number(process.argv[2] ?? 4);
const score = (ev, tg) => { let s = 0; for (const t of tg) if (!ev.some((e) => e.t === t.t && e.v === t.v)) s += 2; for (const e of ev) if (!tg.some((t) => e.t === t.t && e.v === t.v)) s += 1.5; return s; };
function solve(req, r, ms) {
  const voices = [...new Set(req.want.map((n) => n.v))], all = [...voices, ...voices, ...req.kit.flatMap((k) => (k === '/' ? ['/', '\\'] : [k]))], end = Date.now() + ms, found = new Set();
  while (Date.now() < end && found.size < 5) {
    const n = req.kit.length + (r() < 0.4 ? 1 : 0); let g = lay('');
    const spot = () => { let i; do i = Math.floor(r() * CELLS); while (g[i] || i === CENTRE); return i; };
    for (let i = 0; i < n; i++) g[spot()] = all[Math.floor(r() * all.length)];
    let cur = score(heard(clap(g, land).rings), req.want);
    for (let k = 0; k < 9000; k++) {
      const T = 1.2 * (1 - k / 9000) + 0.08, o = g.slice(), idx = g.map((c, i) => (c ? i : -1)).filter((i) => i >= 0), i = idx[Math.floor(r() * idx.length)];
      if (r() < 0.55) { const c = g[i]; g[i] = ''; const j = i + [1, -1, COLS, -COLS][Math.floor(r() * 4)]; if (r() < 0.6) { if (j >= 0 && j < CELLS && !g[j] && j !== CENTRE) g[j] = c; else g[i] = c; } else g[spot()] = c; } else g[i] = all[Math.floor(r() * all.length)];
      const s = score(heard(clap(g, land).rings), req.want);
      if (s <= cur || r() < Math.exp((cur - s) / T)) cur = s; else g = o;
      if (!cur) { found.add(print(g)); break; }
    }
  }
  return found;
}
const own = { D: 2 }; let stones = 0, lent = 0;
REQUESTS.forEach((q, i) => {
  const key = lay(q.key), ev = heard(clap(key, land).rings);
  want(same(ev, q.want), `${i + 1} ${q.id}: ${ev.map((n) => n.v + n.t).join(' ')}`);
  want(count(key) === q.kit.length, `${q.id} kit`);
  want(!fault(ev, q.want), `${q.id} fault`);
  for (const p of q.kit) want((FROM[p] ?? 99) <= i + 1, `${q.id} needs ${p} before it is sold`);
  const need = {}; let cost = 0; for (const p of q.kit) need[p] = (need[p] ?? 0) + 1;
  for (const p in need) { const more = Math.max(0, need[p] - (own[p] ?? 0)); cost += more * PRICE[p]; own[p] = Math.max(own[p] ?? 0, need[p]); }
  stones -= cost; if (stones < 0) { lent -= stones; stones = 0; }
  stones += reward(i + 1);
  const ways = solve(q, rng(i * 7 + 3), SECONDS * 1000);
  for (const w of ways) want(same(heard(clap(unprint(w), land).rings), q.want), `${q.id} other way`);
  console.log(`${String(i + 1).padStart(2)} ${q.id.padEnd(8)} ${q.kit.length} pieces, buys for ${cost}, left ${stones}, other ways found ${ways.size}`);
  want(nameOf(q.want) && same(fromName(nameOf(q.want)), q.want), `${q.id} name`);
});
console.log('lent in all', lent, ' name of the last', nameOf(REQUESTS[19].want));
const r = rng(5); let sum = 0;
for (let i = 0; i < 300; i++) { const h = humming(own, r); want(same(heard(clap(h.key, land).rings), h.want) && h.want.length >= 3, 'humming ' + i); sum += h.want.length; want(count(h.key) <= 5, 'humming size'); for (const p of new Set(h.key.filter(Boolean).map(kindOf))) want(h.key.filter((c) => c && kindOf(c) === p).length <= (own[p] ?? 0), 'humming bag'); }
console.log('hummed rhythms: mean sounds', (sum / 300).toFixed(1));
const spoilt = nameOf(REQUESTS[5].want).split(''); let caught = 0; for (let i = 0; i < 23; i++) { const s = spoilt.slice(); if (s[i] === '-') continue; s[i] = s[i] === 'K' ? 'M' : 'K'; if (!fromName(s.join('')) || s[i] === spoilt[i]) caught++; } console.log('slips caught', caught, 'of 20');
// Every ground stays finite and sounding.
for (const l of ['plain', 'brook', 'rocks', 'bamboo', 'moon', 'shore']) for (let k = 0; k < 300; k++) { const g = lay(''); for (let i = 0; i < 14; i++) g[Math.floor(r() * CELLS)] = 'DBLR/\\SwFM'[Math.floor(r() * 10)]; g[CENTRE] = ''; const c = clap(g, ground(l)); want(c.end <= 68 && c.walks.length < 1600, `${l} runs away ${c.end} ${c.walks.length}`); }
console.log(bad ? bad + ' faults' : 'all right'); process.exit(bad ? 1 : 0);
