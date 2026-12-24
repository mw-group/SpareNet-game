// node lines-make.mjs : works out for every road, backwards from its end, the line that burns least and still arrives in
// time; and how the two other drivers go. Writes lines.ts. Old Qin leaves himself a twentieth of slack.
import { register } from 'node:module'; import fs from 'node:fs';
register('data:text/javascript,' + encodeURIComponent("export async function resolve(s,c,n){return n(s.startsWith('./')&&!/\\.[a-z]+$/.test(s)?s+'.ts':s,c)}"));
const { Track, Truck, WARP, SPARK, BURN, PLAIN } = await import('./truck.ts'), { ROADS } = await import('./roads.ts');
const DX = 20, DV = 0.25, NV = 80;
/** For a price per second: what to do at every place and speed. Cost in ml plus price times time. */
export function plan(track, kit, price) {
  const n = Math.ceil(track.len / DX), probe = new Truck(track, kit); let next = [new Float64Array(NV), new Float64Array(NV)]; const act = Array.from({ length: n }, () => [new Uint8Array(NV), new Uint8Array(NV)]);
  const val = (a, v) => { const u = Math.min(NV - 1.001, v / DV), i = Math.floor(u), f = u - i; return a[i] * (1 - f) + a[i + 1] * f; };
  for (let k = n - 1; k >= 0; k--) {
    const x = k * DX, cap = track.limit(x + DX) / 3.6, cur = [new Float64Array(NV), new Float64Array(NV)];
    for (let i = 0; i < NV; i++) { const v = Math.max(0.3, i * DV); probe.v = v; const a0 = probe.pull(x + DX / 2, v), res = [0, 1].map((b) => { const a = a0 + (b ? Math.min(9000, 34000 / Math.max(1, v)) / probe.mass : 0), e = v * v + 2 * a * DX; if (e < 0.09) return 1e9; let u = Math.sqrt(e); const t = (2 * DX) / (v + u); u = Math.min(u, cap); return (b ? BURN * t : 0) + price * t + val(next[b], u); });
      cur[0][i] = Math.min(res[0], res[1] + SPARK); act[k][0][i] = res[1] + SPARK < res[0] ? 1 : 0; cur[1][i] = Math.min(res[0], res[1]); act[k][1][i] = res[1] <= res[0] ? 1 : 0; }
    next = cur;
  }
  return (t) => { const k = Math.min(n - 1, Math.floor(t.x / DX)), i = Math.min(NV - 1, Math.round(t.v / DV)); return !!act[k][t.on ? 1 : 0][i]; };
}
export function drive(road, kit, decide, dt = 0.1) { const track = new Track(road), t = new Truck(track, kit); while (t.x < track.len && t.t < 3000) { t.step(dt, decide(t)); if (t.fuel <= 0 && t.still) break; } return t; }
/** The cheapest plan that arrives within `time` seconds of the player. */
export function best(road, kit, time = road.time) { const track = new Track(road); let lo = 0, hi = 12, good = null; for (let q = 0; q < 14; q++) { const m = q ? (lo + hi) / 2 : 0, p = plan(track, kit, m), t = drive(road, kit, p); if (t.x >= track.len && t.t / WARP <= time) { good = { p, t, m }; hi = m; if (!q) break; } else lo = m; } return good; }
export const steady = (lo, hi) => (t) => { const lim = t.track.limit(t.x) - 1, top = Math.min(hi, lim), low = Math.min(lo, lim - 6); return t.on ? t.v * 3.6 < top : t.v * 3.6 < low; };
export const floor = (t) => t.v * 3.6 < t.track.limit(t.x) - (t.on ? 0.3 : 4);
if (process.argv[1].endsWith('lines-make.mjs')) {
  const out = ROADS.map((r, i) => { const q = best(r, PLAIN, r.time * 0.985), a = drive(r, PLAIN, steady(32, 43)), f = drive(r, PLAIN, (t) => t.v * 3.6 < t.track.limit(t.x) + (t.on ? 0 : -9)); const used = (t) => Math.round(1000 - t.fuel), line = (t) => t.burnt.map(([a, b]) => [Math.round(a), Math.round(b)]); console.log(i + 1, 'qin', used(q.t), (q.t.t / WARP).toFixed(0) + '/' + r.time, 'sparks', q.t.sparks, 'hui', used(a), (a.t / WARP).toFixed(0), 'feng', used(f), (f.t / WARP).toFixed(0), 'need', r.need); return { qin: { used: used(q.t), burn: line(q.t) }, hui: { used: used(a), burn: line(a) }, feng: { used: used(f), burn: line(f) } }; });
  fs.writeFileSync('lines.ts', '// Written by lines-make.mjs: where each of the three drivers burns on each road, in metres, and what it costs them.\nexport interface Line { used: number; burn: [number, number][] }\nexport type Driver = \'qin\' | \'hui\' | \'feng\';\nexport const LINES: Record<Driver, Line>[] = [\n' + out.map((o) => '  ' + JSON.stringify(o).replace(/"(\w+)":/g, '$1: ').replace(/,/g, ', ')).join(',\n') + ',\n];\n');
}
