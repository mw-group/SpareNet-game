// Solves all 23 maps, writes the fewest steps and the first three into ways.ts, lets a stand-in walk all roads with the game's own clock
// and mashes the button ten thousand times on every map: node games/subgame/compass-legs/check.mjs [write]
import { writeFileSync } from 'node:fs';
import { MAPS, ROADS } from './maps.ts';
import { LONG, SHORT, SLIPS, SOLE, SPIN, W, Walk, at, home, parse, plant } from './road.ts';
export const land = (n) => parse(MAPS[n].rows);
export const rng = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const TS = []; for (let i = 2; i <= 21; i++) TS.push(i / 10);
/** Where the foot is after t seconds, with the leg r long at the end. */
export function swing(L, s, t, r1, got) { const w = Object.assign(new Walk(L, 0), { px: s[0], py: s[1], x: s[2], y: s[3], d: s[4], got, a: Math.atan2(s[3] - s[1], s[2] - s[0]) }); w.r = w.from = Math.hypot(s[2] - s[0], s[3] - s[1]); w.since = 0; const grow = r1 > SHORT ? (r1 - SHORT) / 2 : 0; w.turn(Math.max(0.001, t - grow)); if (grow) { w.state = 'long'; w.turn(grow); } return [w.x, w.y, w.d, w.got]; }
const key = (s, m) => ((((Math.round(s[0] * 2) * 36 + Math.round(s[1] * 2)) * 12 + ((Math.round((Math.atan2(s[3] - s[1], s[2] - s[0]) / 6.2832) * 12) + 12) % 12)) * 2 + (s[4] > 0 ? 1 : 0)) * 2 + (Math.hypot(s[2] - s[0], s[3] - s[1]) > 2.3 ? 1 : 0)) * 256 + m;
export function solve(L, cap = 60000) {
  const s0 = [L.start[0], L.start[1], L.start[0] + 2, L.start[1], 1], k0 = key(s0, 0), st = new Map([[k0, [s0, 0]]]), pre = new Map(), dist = new Map(), q = [k0], goals = [];
  for (let h = 0; h < q.length && st.size < cap; h++) { const k = q[h], [s, m] = st.get(k), mud = at(L, s[0], s[1]) === 'm'; for (const r of [SHORT, LONG]) for (const t of TS) { if ((r > 2 && t < 0.6) || (mud && t > 1.4)) continue; const [x, y, d, hit] = swing(L, s, t, r, m), pm = plant(L, x, y, hit); if (pm == null) continue; const n = [x, y, s[0], s[1], d], nk = key(n, pm); if (!pre.has(nk)) pre.set(nk, []); pre.get(nk).push(k); if (!st.has(nk)) { st.set(nk, [n, pm]); if (home(L, x, y, pm)) goals.push(nk); else q.push(nk); } } }
  const b = [...goals]; goals.forEach((g) => dist.set(g, 0)); for (let h = 0; h < b.length; h++) for (const p of pre.get(b[h]) ?? []) if (!dist.has(p)) { dist.set(p, dist.get(b[h]) + 1); b.push(p); } const co = new Map(); for (const [k, v] of dist) { const [n, m] = st.get(k), c = (Math.round(n[0]) * 20 + Math.round(n[1])) * 256 + m, e = co.get(c) ?? [0, 0]; e[0] += v; e[1]++; co.set(c, e); } dist.co = co; return { dist, min: dist.get(k0) ?? Infinity };
}
/** The best moment for the next step, with a hand that is `sig` seconds off. */
export function think(L, V, w, sig) {
  const s = [w.px, w.py, w.x, w.y, w.d], m = w.got, mud = at(L, w.px, w.py) === 'm'; const val = (x, y, d, pm) => (pm == null ? 14 : (V.get(key([x, y, s[0], s[1], d], pm)) ?? (() => { const e = V.co.get((Math.round(x) * 20 + Math.round(y)) * 256 + pm); return e ? e[0] / e[1] + 0.5 : 15; })())); let best = null, bv = 1e9;
  for (const rr of [SHORT, LONG]) for (const T of TS) { if ((rr > 2 && T < 0.6) || (mud && T > 1.4)) continue; let v = T * 0.25; for (const e of [-1, 0, 1]) { const [x, y, d, h] = swing(L, s, Math.max(0.05, T + e * sig * 1.1), rr, m); v += (e ? 0.3 : 0.4) * val(x, y, d, plant(L, x, y, h, w.sole)); } if (v < bv) { bv = v; best = [T, rr]; } } return best;
}
/** Walks one map with the game's clock: presses and releases like a hand. */
export function walkMap(L, V, sole, sig, r, slips) {
  const w = new Walk(L, sole), f = 1 / 60, g = () => Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(6.283 * r()); let n = 0;
  while (w.state !== 'home' && w.time < 200 && slips + w.slips < 99 && n++ < 90) { const [T, rr] = think(L, V, w, sig), when = Math.max(0.03, T + g() * sig) - (rr > 2 ? 0.6 : 0); let t = w.lead; const was = w.steps + w.slips; while (t < when && w.steps + w.slips === was) { w.tick(f); t += f; } if (w.state === 'spin') { w.press(); if (rr > 2) for (let q = 0; q < 0.75 && w.state !== 'trip'; q += f) w.tick(f); else for (let q = 0; q < 0.08; q += f) w.tick(f); w.release(); } while (w.state === 'trip') w.tick(f); } return w;
}
if (process.argv[1]?.endsWith('check.mjs')) {
  let bad = 0; const fault = (s) => { bad++; console.log('FAULT', s); }, SV = [], DOC = [5, 5, 7, 5, 7, 7, 5, 6, 6, 5, 7, 7, 6, 7, 5, 7, 7, 6, 7, 7, 7, 7, 7], ways = [];
  for (let n = 0; n < 23; n++) { const L = land(n), S = solve(L); SV.push(S.dist); if (!(S.min < 40)) fault(`map ${n + 1} has no way`); const w = new Walk(L, 0), first = []; for (let i = 0; i < 3 && w.state !== 'home'; i++) { const [T, rr] = think(L, S.dist, w, 0.06), s = [w.px, w.py, w.x, w.y, w.d], [x, y, d, h] = swing(L, s, T, rr, w.got); first.push([+x.toFixed(2), +y.toFixed(2), rr > 2 ? 1 : 0]); w.got = plant(L, x, y, h) ?? w.got; Object.assign(w, { px: x, py: y, x: s[0], y: s[1], d }); } ways.push([S.min, first]); if (S.min !== DOC[n]) console.log(`map ${n + 1}: ${S.min} steps, the paper says ${DOC[n]}`); }
  if (process.argv[2] === 'write') writeFileSync(new URL('./ways.ts', import.meta.url), `// Written by check.mjs: for every map the fewest steps, and where the first three land (1 = with the long leg).\nexport const WAYS: [number, [number, number, number][]][] = ${JSON.stringify(ways)};\n`);
  for (const [who, sig, sole, slips] of [['skilled, bare', 0.06, 0, 3], ['usual, bare', 0.1, 0, 3], ['usual, two soles, trousers', 0.07, 2, 4], ['unskilled, all bought', 0.1, 4, 5]]) { const out = ROADS.map((maps, i) => { let ok = 0, t = 0; for (let q = 0; q < 24; q++) { const r = rng(i * 100 + q); let s = 0, time = 0, won = true; for (const m of maps) { const w = walkMap(land(m), SV[m], SOLE[sole], sig, r, s); s += w.slips; time += w.time; if (s >= slips || w.state !== 'home') { won = false; break; } } if (won) ok++; t += time; } return Math.round((ok / 24) * 100); }); console.log(who.padEnd(28), out.join(' ')); }
  const r = rng(11); for (let n = 0; n < 23; n++) { const L = land(n); let w = new Walk(L, 0.12), held = 0, stuck = 0; for (let i = 0; i < 60 * 1200; i++) { if (w.state === 'home' || w.time > 90) w = new Walk(L, r() < 0.5 ? 0 : 0.24); if (held > 0 && --held === 0) w.release(); if (!held && r() < 0.05) { w.press(); held = 1 + Math.floor(r() * 50); } const x = w.x, y = w.y, s = w.state; w.tick(1 / 60); const c = at(L, w.x, w.y); if (c === '#' || (c === 'D' && !(w.got & L.key))) { fault(`map ${n + 1}: foot in the wall`); break; } stuck = s === 'spin' && w.state === 'spin' && x === w.x && y === w.y ? stuck + 1 : 0; if (stuck > 60) { fault(`map ${n + 1}: foot is stuck`); break; } const q = at(L, w.px, w.py); if (q === '#' || !Number.isFinite(w.x)) { fault(`map ${n + 1}: stands in the wall`); break; } } }
  console.log(bad ? bad + ' FAULTS' : 'all right'); process.exitCode = bad ? 1 : 0;
}
void SPIN; void W;
