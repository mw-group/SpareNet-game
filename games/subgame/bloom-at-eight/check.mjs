// node --experimental-transform-types check.mjs [walks] : every garden can open completely, and three pairs of eyes walk all twenty nights.
import { NIGHTS, KINDS, TOOLS, PRICE, WELL, FILL, best, far, off, pay, pour, speed, volume, code, decode } from './garden.ts';
const N = Number(process.argv[2] ?? 60), bad = (t) => { console.log('WRONG', t); process.exitCode = 1; };
let seed = 5; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return ((seed ^ (seed >>> 15)) >>> 0) / 4294967296; }, bell = () => (rnd() + rnd() + rnd() + rnd() - 2) * 1.73;
if (off(KINDS[0], 25) !== 0 || off(KINDS[0], 60) !== 10 || off(KINDS[0], 12) !== -8) bad('off');
{ const c = code(NIGHTS[19].spots, 125), d = decode(c); if (!d || code(d.spots, d.long) !== c) bad('code'); if (decode('55-1a11a1')) bad('two on one plot'); }
/** What a usual player owns when a night comes, buying in the order of the list. */
const ownAt = (n) => { let c = 0; const own = []; for (let i = 0; i < n; i++) { c += pay(i, true); const t = TOOLS[own.length]; if (t && c >= PRICE[t]) { c -= PRICE[t]; own.push(t); } } return own; };
NIGHTS.forEach((g, n) => { if (new Set(g.spots.map((s) => s.c + ',' + s.r)).size !== g.spots.length) bad('two on one plot, night ' + (n + 1)); const b = best(g.spots, g.long, ownAt(n), g.stream, 200); console.log(`${n + 1}: ${g.spots.length} flowers, wants ${g.need}, perfect ${b.got}${g.must.length ? ' must ' + g.must.length : ''} (${ownAt(n).length} things)`); if (b.got < g.need + (g.need < g.spots.length ? 1 : 0)) bad('night ' + (n + 1)); });
/** Someone who reads the time wrongly by `err` seconds and takes what seems to come next. */
function walk(g, own, err) {
  const v = speed(own), p = pour(own), full = volume(own); let t = 0, at = WELL, can = full, open = 0; const left = new Set(g.spots.map((_, i) => i)), fine = new Set();
  while (left.size) {
    let pick = -1, least = 1e9, end = 0, fill = false;
    for (const i of left) { const k = KINDS[g.spots[i].k]; for (const f of can === full ? [false] : can ? [false, true] : [true]) { const go = f ? far(at, WELL, g.stream) / v + FILL + far(WELL, g.spots[i], g.stream) / v : far(at, g.spots[i], g.stream) / v, from = g.long - k.wait - k.open, e = Math.max(t + go + p, from + k.open * 0.2), last = g.long - k.wait; if (e > last - 1) continue; const cost = e + (last - e) * 0.35 + go * 0.8 + (f ? 2 : 0); if (cost < least) { least = cost; pick = i; end = e; fill = f; } } }
    if (pick < 0) break; const k = KINDS[g.spots[pick].k], real = Math.max(t + (end - t) * 0.5, end + bell() * err); left.delete(pick); at = g.spots[pick]; can = (fill ? full : can) - 1; t = Math.max(end, real); if (off(k, g.long - t) === 0) { open++; fine.add(pick); }
  }
  return { open, ok: open >= g.need && g.must.every((i) => fine.has(i)), all: open === g.spots.length };
}
for (const [name, err] of [['weak', 8], ['usual', 4.5], ['good', 2]]) {
  let nights = 0, sec = 0, all = 0; const tries = NIGHTS.map(() => 0);
  for (let w = 0; w < N; w++) { let coins = 0; const own = []; for (let n = 0; n < 20;) { const r = walk(NIGHTS[n], own, own.includes('watch') ? err * 0.7 : err); nights++; tries[n]++; sec += NIGHTS[n].long + 55; coins += pay(n, r.ok); const t = TOOLS[own.length]; if (t && coins >= PRICE[t]) { coins -= PRICE[t]; own.push(t); } if (r.all) all++; if (r.ok || tries[n] > N * 40) n++; } }
  console.log(`${name}: ${(nights / N).toFixed(1)} nights, ${(sec / N / 3600).toFixed(1)} h, all open ${(all / N).toFixed(1)}, tries a night: ${tries.map((t) => (t / N).toFixed(1)).join(' ')}`);
}
