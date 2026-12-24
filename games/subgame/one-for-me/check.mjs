// node --no-warnings --experimental-transform-types check.mjs [low]   walks every jar the way of the table; `low` searches the fewest sweets left
import { bite, canEat, costOf, count, finished, heaps, JARS, most, pack, shuffled, unpack } from './rules.ts';
let bad = 0; const say = (ok, t) => { if (!ok) { bad++; console.log('FAULT', t); } };
let seed = 7; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
for (const t of JARS) {
  say(!heaps(t.jar).length, `jar ${t.id} has a heap before the first bite`); say(t.jar.every((c) => c.length === t.rows), `jar ${t.id} size`);
  let j = t.jar, left = t.bites, sum = 0; for (const at of t.walk) { say(canEat(j, at, left), `jar ${t.id}: cannot eat`); left -= costOf(j[at.c][at.r]); const b = bite(j, at); sum += b.packed; j = b.jar; }
  say(sum === t.packs, `jar ${t.id}: packs ${sum}, table ${t.packs}`); say(t.gold <= t.best && t.need < t.gold && t.packs >= t.gold - (t.id === 29 ? 2 : 0), `jar ${t.id}: gold`);
}
for (let i = 0; i < 40; i++) { const j = shuffled(4 + (i % 4), 5 + (i % 5), 3 + (i % 4), rnd), b = 3 + (i % 12), u = unpack(pack(j, b)); say(!heaps(j).length && u && JSON.stringify(u.jar) === JSON.stringify(j) && u.bites === b, 'own jar'); }
const t0 = Date.now(), m = most(JARS[29].jar, 12, 300, rnd); console.log('300 tries of the largest jar:', Date.now() - t0, 'ms, most', m.packed);
if (process.argv[2] === 'low') {
  const out = []; for (const t of JARS) {
    let beam = [{ j: t.jar, left: t.bites }], low = count(t.jar); const wide = 6000;
    while (beam.length) { const next = new Map(); for (const s of beam) for (let c = 0; c < s.j.length; c++) for (let r = 0; r < s.j[c].length; r++) if (canEat(s.j, { c, r }, s.left)) { const b = bite(s.j, { c, r }), left = s.left - costOf(s.j[c][r]), n = count(b.jar); if (n < low) low = n; if (left > 0 && n) { const key = b.jar.map((q) => q.join('')).join('|') + left; if (!next.has(key)) next.set(key, { j: b.jar, left, v: n - left * 1.5 }); } } beam = [...next.values()].sort((a, b) => a.v - b.v).slice(0, wide); }
    out.push(low);
  } console.log('LOW', JSON.stringify(out));
}
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
