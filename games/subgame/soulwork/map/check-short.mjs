// What every short cut is worth: node map/check-short.mjs [area ...]
// Everything that opens is open. Then one door, ladder or lift after the other is taken away, and the way from one of its
// ends to the other is measured without it, both ways round, and from the nearest lamp to its far end. Metres on foot;
// a ladder counts twice its height, a ride ten metres. Lifts that ask for a weight are never part of the other way.
// AREAS=file and STEP as in check-map.mjs.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { Land } = await import('./ground.ts'), { asOf } = await import('../borders.ts'), { default: WHOLE } = await import(process.env.AREAS ?? '../content/areas.ts');
const step = Number(process.env.STEP ?? 3), only = process.argv.slice(2), AREAS = WHOLE.filter((a) => !a.when || a.when.includes(step)).map((a) => asOf(a, { step, done: [] }));
const R = 0.35, G = 0.5, SAFE = 4, all = (k) => AREAS.flatMap((a) => (a[k] ?? []).map((o) => ({ ...o, area: a.id }))), land = new Land(AREAS), doors = all('doors'), links = all('links'), rests = all('rests');
for (const d of doors) land.open(d.id);

/** Every place that can be walked to, with a number, and the steps from it: [to, metres, door it goes through]. */
const spots = [], numbers = new Map(), steps = [], name = (i, j, y) => `${i},${j},${Math.round(y * 2)}`;
const get = (i, j, y) => { const k = name(i, j, y); let n = numbers.get(k); if (n === undefined) { n = spots.length; numbers.set(k, n); spots.push([i, j, y]); steps.push([]); } return n; };
const near = ([x, y, z], far = 3) => { let best = null, d = 9; for (let u = -far; u <= far; u++) for (let v = -far; v <= far; v++) { const i = Math.round(x / G) + u, j = Math.round(z / G) + v, g = land.floorAt(i * G, j * G, y + 0.2), q = Math.hypot(i * G - x, j * G - z); if (g !== null && Math.abs(g - y) < 0.7 && q < d && !land.blocked(i * G, j * G, g, R)) { d = q; best = [i, j, g]; } } return best && get(...best); };
/** The door between two points: its own line runs across the way through it. */
const through = (x0, z0, x1, z1, y) => { for (const d of doors) { if (Math.abs(y - d.at[1]) > 1.5) continue; const r = d.yaw * Math.PI / 180, ax = Math.cos(r), az = -Math.sin(r), f = (x, z) => [(x - d.at[0]) * ax + (z - d.at[2]) * az, (x - d.at[0]) * -az + (z - d.at[2]) * ax], p = f(x0, z0), q = f(x1, z1); if (p[1] * q[1] <= 0 && p[1] !== q[1] && Math.abs(p[0] + q[0]) / 2 < d.wide / 2 + 0.3) return d.id; } return null; };
const middle = (j) => [(j.a[0] + j.b[0]) / 2, j.y0, (j.a[1] + j.b[1]) / 2], jumps = [];
for (const l of links) { const c = l.kind === 'ladder' ? 2 * (l.high[1] - l.low[1]) : 10; if (l.needs) { if (l.floats) jumps.push([l.high, l.low, 4, l.id]); continue; } if (!(l.one && l.first === 'high')) jumps.push([l.low, l.high, c, l.id]); if (!(l.one && l.first === 'low')) jumps.push([l.high, l.low, c, l.id]); }
for (const j of all('joins')) { const to = all('joins').find((q) => q.id === j.at); if (to) jumps.push([middle(j), middle(to), 0, null]); }
if (AREAS.some((a) => a.id === 'low')) jumps.push([[300, -106, 6], [300, -111, 6], 5, null], [[300, -111, 6], [300, -116, 6], 5, null]);
for (const r of rests) near([r.at[0], r.at[1], r.at[2] + 1]);
for (const [a, b, c, id] of jumps) { const p = near(a), q = near(b); if (p === null || q === null) console.log('no ground at an end of', id); else steps[p].push([q, c, id]); }
for (let n = 0; n < spots.length; n++) { const [i, j, y] = spots[n]; for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const x = (i + u) * G, z = (j + v) * G, to = land.move(i * G, j * G, y, u * G, v * G, R); if (Math.hypot(to.x - x, to.z - z) > 0.02) continue; const g = land.floorAt(x, z, y); if (g === null || y - g > SAFE || land.blocked(x, z, g, R)) continue; steps[n].push([get(i + u, j + v, g), Math.hypot(u, v) * G, through(i * G, j * G, x, z, y)]); } }

/** Metres from one place to all others, without what is called so. Buckets of a quarter of a metre. */
function away(from, without) {
  const d = new Float64Array(spots.length).fill(Infinity), rows = [[from]]; d[from] = 0;
  for (let b = 0; b < rows.length; b++) for (const n of rows[b] ?? []) { if (Math.floor(d[n] * 4) !== b) continue; for (const [m, c, by] of steps[n]) { if (by && by === without) continue; const q = d[n] + c; if (q < d[m] - 1e-9) { d[m] = q; const k = Math.floor(q * 4); (rows[k] ??= []).push(m); } } }
  return d;
}
const m = (v) => (v === Infinity || v === undefined ? 'no way' : v.toFixed(0));
const lamps = rests.map((r) => [r.id, near([r.at[0], r.at[1], r.at[2] + 1])]).filter((r) => r[1] !== null);
console.log(spots.length, 'places'); const whole = new Map(lamps.map(([id, l]) => [id, away(l)]));
for (const s of [...doors.map((d) => { const r = d.yaw * Math.PI / 180, n = [Math.sin(r), Math.cos(r)], e = (k) => [d.at[0] + n[0] * k, d.at[1], d.at[2] + n[1] * k]; return { ...d, what: 'door', ends: [e(1.2), e(-1.2)], opens: d.side }; }), ...links.filter((l) => !l.needs).map((l) => ({ ...l, what: l.kind, ends: [l.low, l.high], opens: l.first && l[l.first] }))]) {
  if (only.length && !only.includes(s.area)) continue; const [p, q] = s.ends.map((e) => near(e)); if (p === null || q === null) { console.log(s.id, 'has no ground at an end'); continue; }
  const a = away(p, s.id), b = away(q, s.id), before = lamps.map(([id, l]) => [id, away(l, s.id), whole.get(id)]);
  const best = (e, k) => before.map((r) => [r[0], r[k][e]]).sort((x, y) => x[1] - y[1])[0], line = (e) => { const u = best(e, 1), v = best(e, 2); return `${u[0]} ${m(u[1])} > ${v[0]} ${m(v[1])}`; };
  console.log(`${s.id} (${s.what}${s.opens ? ', set going at ' + s.opens.map((v) => v.toFixed(0)).join(' ') : ''}): one end to the other without it ${m(a[q])}, back ${m(b[p])}; from the nearest lamp to ${s.ends[0].map((v) => v.toFixed(0)).join(' ')}: ${line(p)}, to ${s.ends[1].map((v) => v.toFixed(0)).join(' ')}: ${line(q)}`);
  // What it does for the way from any lamp of its area to all that is worth going to.
  const gain = []; for (const [id, x, y] of before) for (const k of ['foes', 'items', 'rests']) for (const o of all(k)) { if (!(o.area === s.area) || (k === 'foes' && !AREAS.some((r) => r.rooms.some((t) => t.boss === o.kind)))) continue; const n = near(o.at); if (n !== null && x[n] - y[n] > 15) gain.push([x[n] - y[n], `${id} to ${o.id} ${m(x[n])} > ${m(y[n])}`]); }
  for (const g of gain.sort((x, y) => (y[0] === x[0] ? 0 : y[0] - x[0])).slice(0, 4)) console.log('     ' + g[1]);
}
