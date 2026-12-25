// Which seatings fall into step, how fast, and with how much difference between the voices.
// node --experimental-transform-types check-pond.mjs
import { CELLS, GUESTS, PULL, Pond, SEATING, apart, cellAt, underBridge } from './rules.ts';
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const RUNS = +(process.argv[2] ?? 30);
/** taps: 0 none, 1 a helper who taps a frog that is out of its part, every two seconds. */
function run(n, spread, lvl, taps) {
  const G = GUESTS[n], P = new Pond(rnd); P.pull = PULL[lvl]; P.bridge = !!G.bridge; const cells = SEATING[n].map(([q, r]) => cellAt(q, r)); cells.forEach((c, i) => P.add(i === 8 ? 11 : i, c, 1.2 + (rnd() * 2 - 1) * spread));
  // The helper picks three (or two) neighbours and taps them one after the other, a part of a beat apart. Again if it did not help.
  const parts = G.parts, first = cells.map((c, i) => i); let held = 0, drip = 4, scared = false, plan = [], again = 3; const group = () => { for (const a of first) for (const b of first) if (P.hears(cells[a], cells[b]) === 1) { if (parts < 3) return [a, b]; for (const c of first) if (P.hears(cells[a], cells[c]) === 1 && P.hears(cells[b], cells[c]) === 1) return rnd() < 0.5 ? [a, b, c] : [c, b, a]; } return [0]; };
  for (let t = 0; t < 90; t += 1 / 30) { P.step(1 / 30); if (taps && t > again && held < 1) { again = t + 11; plan = group().map((k, i) => ({ k, t: t + (i * 1.2) / parts + (rnd() - 0.5) * 0.12 })); } while (plan.length && plan[0].t <= t) P.nudge(P.frogs[plan.shift().k]); const j = P.judge(G); if (G.rain && taps) { drip -= 1 / 30; if (drip <= 0) { drip = 4; const f = P.frogs[Math.floor(rnd() * 9)]; f.at = (f.at + 0.7) % 1; } } if (G.heron && taps && !scared && held > 8) { scared = true; for (const f of P.frogs) f.quiet = 1000; plan = [{ k: 0, t: t + 1.5 }]; } if (scared && P.frogs.some((f) => f.quiet > 100)) continue; held = j.right ? held + 1 / 30 : taps ? Math.max(0, held - (G.rain ? 0.15 : 0.5) / 30) : 0; if (held >= 20) return Math.max(0, t - 20); }
  return -1;
}
if (process.argv[3] !== 'spread') GUESTS.forEach((G, n) => { const bad = SEATING[n].filter(([q, r]) => { const c = cellAt(q, r); return c < 0 || c >= G.leaves || (G.bridge && underBridge(c)); }).length; const out = [[0.01, 0], [0.01, 1]].map(([s, tp]) => { const l = Array.from({ length: RUNS }, () => run(n, s, n < 8 ? 0 : n < 13 ? 1 : 2, tp)), ok = l.filter((v) => v >= 0).sort((a, b) => a - b); return `${Math.round((100 * ok.length) / RUNS)}% ${ok.length ? ok[ok.length >> 1].toFixed(0) : '-'}s`; }); console.log(n + 1, SEATING[n].length === G.frogs ? '' : 'WRONG COUNT', bad ? `BAD ${bad}` : '', 'alone', out[0], ' with taps', out[1]); });
else for (const n of [0, 2, 3, 4, 6, 8, 10, 12, 13]) console.log(n + 1, [0, 1, 2, 3].map((l) => { let best = 0; for (const s of [0.02, 0.04, 0.06, 0.09, 0.13, 0.18]) { let k = 0; for (let i = 0; i < 12; i++) if (run(n, s, l, n === 8 || n === 13 || n === 10 ? 1 : 0) >= 0) k++; if (k >= 9) best = s; } return best; }).join('  '));
void apart;
