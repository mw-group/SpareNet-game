// node --experimental-transform-types make-lines.mjs : twenty island lines to copy, with the fewest releases that make each of them (one slope, the sea asleep).
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, n) { try { return n(s, c); } catch (e) { if (s.startsWith('.')) return n(s + '.ts', c); throw e; } } });
import fs from 'node:fs';
const { START, erupt } = await import('./rules.ts'); let S = 812; const rnd = () => ((S = (S * 1664525 + 1013904223) >>> 0) / 4294967296);
// Everything that can be made with one, two and three releases.
const seen = new Map([[START.join(), []]]); let layer = [START];
for (let d = 1; d <= 3; d++) { const nx = []; for (const h of layer) { const w = seen.get(h.join()); for (let p = 1; p <= 40; p++) { const n = erupt(h, p).land, k = n.join(); if (!seen.has(k)) { seen.set(k, [...w, p]); if (d < 3) nx.push(n); } } } layer = nx; }
const make = (g) => g.reduce((h, p) => erupt(h, p).land, START), out = [[30, 6], [8, 8, 8], [16, 16], [40, 20, 8], [25, 25, 12]].map(make);
const humps = (h) => h.filter((v, i) => i > 0 && i < 13 && v > 0 && v > h[i - 1] && v >= h[i + 1]).length, far = (a, b) => a.reduce((n, v, i) => n + Math.abs(v - b[i]), 0), rule = [[2, 0], [2, 1], [3, 0], [3, 1], [3, 1], [3, 1], [3, 2], [3, 0], [3, 2], [3, 1], [4, 1], [4, 2], [4, 1], [4, 2], [4, 2]];
for (const [n, bumps] of rule) for (let t = 0; t < 40000; t++) { const g = Array.from({ length: n }, () => 1 + Math.floor(rnd() * 40)), h = make(g), k = seen.get(h.join()); if ((k ? k.length : 4) !== n || humps(h) < bumps || Math.max(...h) > 15 || out.some((o) => far(o, h) < 14)) continue; h.way = g; out.push(h); break; }
const L = out.map((h) => { const k = seen.get(h.join()) ?? h.way; return { goal: [...h], least: k.length, way: k }; }); fs.writeFileSync(new URL('./lines.ts', import.meta.url), '// Twenty lines to copy, written by make-lines.mjs: the heights and one of the shortest ways.\nexport const LINES: { goal: number[]; way: number[] }[] = [\n' + L.map((l) => `  { goal: ${JSON.stringify(l.goal)}, way: ${JSON.stringify(l.way)} },\n`).join('') + '];\n'); L.forEach((l, i) => console.log(i + 1, l.goal.join(' '), '|', l.least, l.way.join(' '), 'bumps', humps(l.goal)));
