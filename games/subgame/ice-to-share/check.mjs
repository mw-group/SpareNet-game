// node --experimental-transform-types check.mjs [games] : areas by hand, then three pairs of eyes on every trip.
import { TRIPS, TOOLS, PRICES, SIZE, LOOKS, JUST, along, area, corners, crackOf, cutFor, enough, fits, freeze, looks, melt, melting, part, pay, rimOf, span, tripIce, dayTrip, wanted, floe, KINDS } from './ice.ts';
const N = Number(process.argv[2] ?? 60), ok = (v, t) => { if (!v) { console.log('WRONG', t); process.exitCode = 1; } };
const sq = [[0, 0], [4, 0], [4, 4], [0, 4]];
ok(area(sq) === 16, 'area'); ok(corners(sq) === 4, 'corners of a square ' + corners(sq)); ok(Math.abs(span(sq).wide - 4) < 0.01, 'span');
{ const q = { nx: 1, ny: 0, c: 1 }, a = part(sq, q, 1), b = part(sq, q, -1); ok(Math.abs(area(a) - 12) < 1e-9 && Math.abs(area(b) - 4) < 1e-9, 'halves add up'); ok(fits(b, { kind: 'rock', bags: true }) === 1, 'long enough for bags'); }
{ const f = floe(40, 3), m = melt(f, 0.09); ok(Math.abs(area(f) - area(m) - 0.09 * rimOf(f)) < 0.35, `melts by rim times depth: ${(area(f) - area(m)).toFixed(2)} for ${(0.09 * rimOf(f)).toFixed(2)}`); ok(Math.abs(area(freeze(f, 6)) - 46) < 0.1, 'freezes back 6'); }
let seed = 7; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return ((seed ^ (seed >>> 15)) >>> 0) / 4294967296; }, bell = () => (rnd() + rnd() + rnd() + rnd() - 2) * 1.73;
const EYES = { weak: [0.12, 1], usual: [0.07, 3], good: [0.035, 14] }, seen = {};
/** One trip. Returns how many were served. */
function sail(who, ice, guests, own, t = {}, found) {
  let [err, tries] = EYES[who]; err *= own.includes('steps') ? 0.75 : own.includes('step') ? 0.87 : 1; let done = 0, run = 0, again = false, right = true; const d = melting(own), line = enough(own); let crack = t.crack ? crackOf(ice, guests.length) : null;
  for (let i = 0; i < guests.length;) {
    const g = guests[i]; if (!again) ice = melt(ice, d * (t.warm && i === t.warm ? 2 : 1)); const want = SIZE[g.kind]; if (area(ice) < want * line) return { done, ice, right: false };
    let best = null, least = 1e9; const aim = want * (1 + (who === 'good' ? 0 : err * 0.35)) * (g.bags && who === 'weak' ? 1.08 : 1);
    for (let k = 0; k < tries; k++) { const a = rnd() * 6.283, q = cutFor(ice, a, Math.min(aim, area(ice) * 0.985)), keep = part(ice, q, -1), give = part(ice, q, 1), v = rimOf(keep) + (fits(give, g) < 0.95 ? 8 : 0); if (v < least) { least = v; best = a; } }
    const size = Math.max(0.3, Math.min(area(ice) * 0.985, aim * (1 + bell() * err))), q = along(cutFor(ice, best, size), crack, ice), give = part(ice, q, 1), keep = part(ice, q, -1), r = fits(give, g), good = r >= line;
    if (Math.abs(r - 1) > JUST) { run = 0; right = false; } else run++;
    if (found) for (const l of looks({ give, keep, guest: g, ratio: r, ok: good, bigger: area(give) > area(keep), crack: false, warm: t.warm === i, run, again })) found[l] = (found[l] ?? 0) + 1;
    ice = keep; if (good) { i++; done++; again = false; } else again = true;
  }
  return { done, ice, right };
}
console.log('chance to serve all, without tools / with what is owned by then (weak usual good)');
const ownAt = (n) => TOOLS.slice(0, n < 2 ? 0 : n < 4 ? 1 : n < 7 ? 2 : n < 11 ? 3 : n < 14 ? 4 : 5);
TRIPS.forEach((t, n) => { const row = [[], ownAt(n)].map((own) => Object.keys(EYES).map((w) => { let c = 0; const M = w === 'good' ? Math.ceil(N / 3) : N; for (let i = 0; i < M; i++) c += sail(w, tripIce(n), t.guests, own, t, seen).done === t.guests.length; return Math.round((c / M) * 100); }).join('/')); console.log(`  ${n + 1}: ${t.guests.length} guests, ${wanted(t.guests)} x ${t.slack}: ${row.join('   ')}`); });
for (const w of Object.keys(EYES)) { let trips = 0, right = 0; const R = w === 'good' ? 8 : 40, worst = []; for (let r = 0; r < R; r++) { let coins = 0; const own = []; for (let n = 0; n < TRIPS.length;) { trips++; const v = sail(w, tripIce(n), TRIPS[n].guests, own, TRIPS[n]), won = v.done === TRIPS[n].guests.length; worst[n] = (worst[n] ?? 0) + 1; if (v.right) right++; coins += pay(n, won); const next = TOOLS[own.length]; if (next && coins >= PRICES[next]) { coins -= PRICES[next]; own.push(next); } if (won) n++; } } const top = Math.max(...worst); console.log(`${w}: ${(trips / R).toFixed(1)} trips, ${((trips / R) * 2.6 / 60).toFixed(1)} h, hardest ${worst.indexOf(top) + 1} with ${(top / R).toFixed(1)} tries, all just right ${(right / R).toFixed(1)} times`); }
for (const w of Object.keys(EYES)) { const l = [], day = []; for (let r = 0; r < (w === 'good' ? 12 : 40); r++) { const own = TOOLS; let ice = floe(30, r), done = 0; for (; done < 200; ) { ice = melt(ice, melting(own)); const g = { kind: KINDS[Math.floor(rnd() * 7)] }, want = SIZE[g.kind]; if (area(ice) < want * 0.88) break; const err = EYES[w][0] * 0.75, q = cutFor(ice, rnd() * 6.28, Math.min(area(ice) * 0.98, want * (1 + bell() * err))), v = fits(part(ice, q, 1), g); ice = part(ice, q, -1); if (v < 0.88) continue; done++; if (Math.abs(v - 1) <= JUST) ice = freeze(ice, 6); } l.push(done); const D = dayTrip('2026-01-' + r); day.push(sail(w, D.ice, D.guests, []).done); } l.sort((a, b) => a - b); console.log(`${w} drifting on: middle ${l[l.length >> 1]}, best tenth ${l[Math.floor(l.length * 0.9)]}; ice of the day ${(day.reduce((a, b) => a + b) / day.length).toFixed(1)} of 8`); }
console.log('album:', LOOKS.map((l) => `${l} ${seen[l] ?? 0}`).join(', '));
