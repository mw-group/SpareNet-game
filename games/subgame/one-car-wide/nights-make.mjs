// node nights-make.mjs [how many]: looks for evenings on which reading the lights pays: whoever always goes and whoever
// always waits is late, whoever looks is in time with something to spare. Writes nights.ts.
import { writeFileSync } from 'node:fs';
import { drive, dig, SORTS } from './check.mjs';
// The first two are for learning, the last two were too kind.
const BY_HAND = { 0: 100, 1: 115, 10: 280, 11: 260 };
const { Lane, NATURE } = await import('./lane.ts'), { TRIPS, traffic } = await import('./trips.ts');
const N = +(process.argv[2] ?? 160), out = []; const wise = { wise: 1, learn: 0 };
for (const [i, r] of TRIPS.entries()) {
  const bays = [...NATURE]; for (let k = 0; k < Math.round(i * 0.4); k++) { const d = dig(bays, r.len); if (d) bays.push(d); }
  const all = []; for (let q = 0; q < N; q++) { const seed = 1000 * (i + 1) + q, run = (s) => drive(new Lane(r.len, bays, traffic(r, seed)), s, 0, 500), g = run(wise); if (g.thanks < 1 + Math.floor(i / 3) || g.backs > 30) continue; all.push({ seed, g: g.t, th: g.thanks, go: run(SORTS.greedy).t, wait: run(SORTS.timid).t }); }
  let best = { n: 0 }; for (let L = r.len / 11 + 15; L < 400; L += 5) { const ok = all.filter((a) => a.g < L * (i < 2 ? 0.7 : 0.8) && a.g > L * 0.5 && a.go > L * (i < 2 ? 0.8 : 1.04) && a.wait > L * (i < 2 ? 0.75 : 1.04)); if (ok.length > best.n) best = { n: ok.length, L, ok }; }
  if (!best.n) { console.log(i + 1, 'none of', all.length); out.push({ time: 200, seeds: [1000 * (i + 1)] }); continue; }
  best.ok.sort((a, b) => Math.min(b.go, b.wait) / b.g - Math.min(a.go, a.wait) / a.g); const pick = best.ok.slice(0, 5); out.push({ time: BY_HAND[i] ?? Math.round(best.L / 5) * 5, seeds: pick.map((p) => p.seed) }); console.log(i + 1, 'limit', best.L, 'fit', best.n, '/', all.length, pick.map((p) => `${p.g.toFixed(0)} (go ${p.go.toFixed(0)}, wait ${p.wait.toFixed(0)}, thanks ${p.th})`).join('; '));
}
writeFileSync(new URL('nights.ts', import.meta.url), `// Written by nights-make.mjs: how long each trip may take, and the evenings on which it is worth looking at the lights.\nexport const NIGHTS: { time: number; seeds: number[] }[] = [\n${out.map((o) => `  { time: ${o.time}, seeds: [${o.seeds.join(', ')}] },`).join('\n')}\n];\n`);
