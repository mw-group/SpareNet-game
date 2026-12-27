// The Mud Bed, ninth area (docs/MUD.md): straight under the weighing hall and the pillar, y -205 .. -235. Soft open ground, no walls, no
// steps, no boards. Nobody has to come here. Everybody has a hollow in it, and those the hero has beaten lie in theirs.
//
//   -4, -208   under the great pan: down out of the brick, the clay, the roots, onto grass. The first hollow
//   -112, -238 the only lamp
//   -140, -170 hollows that belong to somebody; one that is not at rest in one that is not its own
//   -125, -80  the shallow water, the planted, the spade
//   -90, 0     knolls, and behind each of them one mound at the most
//   0, 0       the foot of the pillar, and in it a door to the dead wall in the lower pillar
//   -4, -112   the broad hollow and the one beside it; the shaft up to the pit. From the brow behind it one looks down on where one began
import { area } from '../build.mjs';
import { berth, line } from './berth.mjs';
import { refine, writePart } from '../mesh.mjs';

const t = area('mud', ['gate', 'low']);
const { pad, wall, block, foe, item, sign, sight, ladder } = t;
t.data.sees = []; t.data.airs = [];
const r3 = (v) => Math.round(v * 1000) / 1000, EARTH = { look: 'earth', t: 1.6 };

// ───── The ground: a band along a line that bends, higher towards its sides: first a coarse net, which is also its border, then finer ones in it (map/mesh.mjs), round and close where it bends. x, z, half its width, height.
const WAY = [[9, -180, 11, -210], [-4, -208, 20, -210.6], [-36, -240, 26, -212], [-84, -256, 30, -214.5], [-124, -226, 31, -218], [-140, -172, 29, -221], [-126, -118, 28, -226], [-134, -66, 28, -228], [-112, -14, 26, -225], [-62, 10, 25, -221], [-4, 2, 27, -216], [16, -44, 21, -212], [0, -84, 20, -209], [-4, -112, 20, -207.4], [-4, -140, 16, -206.6], [2, -166, 12, -206.4], [8, -177.5, 10, -206.6]];
/** Knolls on it, so that one sees one mound at a time: x, z, how far, how high. */
const KNOLLS = [[-122, -34, 15, 3.4], [-96, 8, 14, 3], [-72, -8, 13, 2.8], [-44, 22, 13, 2.6], [-112, -176, 14, 1.6], [-150, -196, 13, 1.8], [-60, -238, 16, 1.6], [6, -96, 11, 1.4]];
/** Quite level round these: whoever is planted needs it, and so does a lamp. x, z, how far. */
const LEVEL = [[-112, -238, 9], [-118, -104, 9], [-142, -80, 9], [-118, -58, 9], [-4, -208, 11]];
/** Where the great pan comes to rest: map/areas/gate.mjs has the same number. */
const DOWN = -210.4;
const POOL = -228.15, STEP = 11, SIDES = 4;
/** The pools: x, z, how far. The ground goes down for them, and where they end the shore runs in and out. */
const WET = [[-124, -92, 14.5], [-134, -72, 13.5], [-121, -62, 10]];
/** One sheet of water under all of them: it is seen where the ground lies lower, and ends nowhere in the open. */
const LAKE = [-128, -79, 37];
const spline = (p, q, r, s, k) => p.map((_, i) => 0.5 * (2 * q[i] + (r[i] - p[i]) * k + (2 * p[i] - 5 * q[i] + 4 * r[i] - s[i]) * k * k + (3 * q[i] - p[i] - 3 * r[i] + s[i]) * k * k * k));
const line0 = [];
for (let i = 0; i + 1 < WAY.length; i++) { const n = Math.max(1, Math.round(Math.hypot(WAY[i + 1][0] - WAY[i][0], WAY[i + 1][1] - WAY[i][1]) / STEP)); for (let j = 0; j < n; j++) line0.push(spline(WAY[Math.max(0, i - 1)], WAY[i], WAY[i + 1], WAY[Math.min(WAY.length - 1, i + 2)], j / n)); }
line0.push(WAY.at(-1));
const middle = (x, z) => line0.reduce((a, q) => { const d = Math.hypot(q[0] - x, q[1] - z); return d < a[0] ? [d, q[3]] : a; }, [1e9, 0])[1];
/** How far from the water, in metres; below nought in it. */
const shore = (x, z) => { let sum = 0; for (const [a, b, r] of WET) sum += Math.exp((r * 1.12 - Math.hypot(x - a, z - b)) / 2.5); return -2.5 * Math.log(sum) + 2.9 * Math.sin(x * 0.34 + 1.4 * Math.sin(z * 0.19)) * Math.cos(z * 0.31 + 0.8) + 0.8 * Math.sin(x * 0.72 + z * 0.55) + 0.3 * Math.sin(z * 1.1 - x * 0.45); };
const ease = (k) => (k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k));
/** Hollows somebody has lain in: x, z, how much larger than one for a grown person, who lies there on the side (2.4 long, 1.5 wide), which way the head, how much deeper. They are the ground's own: the feet go down into them as well. */
const NEST = {
  first: [-34, -236, 1, 150], lamp: [-106.6, -232.6, 1.05, 125], pair1: [-127.2, -207.9, 0.86, 100, 1.4], pair2: [-124.8, -208.1, 0.86, 260],
  table1: [-154.05, -178.4, 0.5, 30], table2: [-153.15, -180.2, 0.5, 95], table3: [-154.4, -181.75, 0.5, 160], table4: [-156.3, -181.3, 0.5, 225],
  swept: [-150, -150, 0.93, 0], lone: [-126, -160, 0.95, 47], rest1: [-137, -186, 1.05, 300], rest2: [-92, -22, 0.92, 140], rest3: [-22, -16, 0.92, 20], rest4: [22, -24, 0.92, 250],
  'field-household': [-132, -28, 1.75, 20], 'pillar-straightener': [-104, -12, 1.35, 95], 'low-bearer': [-80, 6, 1.4, 330], 'high-gatherer': [-52, 4, 1.35, 250], 'gate-swallower': [-14, -106, 1.7, 15], yours: [-10.4, -104.2, 0.6, 15],
};
/** From the middle outwards: where, in shares of the way to its rim, and how high. A rim one hardly sees, a slope the grass lies down on, nearly level inside. */
const RINGS = [[1.42, 0], [1.08, 0.045], [0.86, -0.02], [0.56, -0.1]], FLOOR = -0.115;
/** The rim, wider at the head than at the feet and not drawn with a compass: how far out it is in the direction w (0 the head). */
const rimOf = (w) => { const x = 0.75 * Math.sin(w) * (1 + 0.13 * Math.cos(w)), z = 1.2 * Math.cos(w); return Math.hypot(x, z) * (1 + 0.035 * Math.sin(2 * w + 0.7) + 0.03 * Math.sin(3 * w + 2)); };
/** In the nest: to its side and towards its head, and in shares of the way to its rim. */
const inNest = ([a, b, size, yaw], x, z) => { const c = Math.cos(yaw / 57.29578), n = Math.sin(yaw / 57.29578), u = ((x - a) * c - (z - b) * n) / size, v = ((x - a) * n + (z - b) * c) / size, d = Math.hypot(u, v); return { u, v, k: d < 1e-6 ? 0 : d / rimOf(Math.atan2(u, v)) }; };
const press = (x, z) => {
  let h = 0; for (const q of Object.values(NEST)) {
    if (Math.hypot(q[0] - x, q[1] - z) > 2.2 * q[2]) continue; const { k } = inNest(q, x, z), l = [[0, FLOOR], ...[...RINGS].reverse()]; let y = 0;
    for (let i = 0; i + 1 < l.length; i++) if (k >= l[i][0] && k < l[i + 1][0]) y = l[i][1] + (l[i + 1][1] - l[i][1]) * ease((k - l[i][0]) / (l[i + 1][0] - l[i][0]));
    y *= Math.min(1.35, q[2] < 0.7 ? 0.52 : 0.35 + 0.65 * q[2]) * (y < 0 ? q[4] ?? 1 : 1); h = Math.abs(y) > Math.abs(h) ? y : h;
  }
  return h;
};
/** Where one stands and looks for a while the ground has more of a shape: round the lamp and at the near shore. 0 to 1. Not under the lamp itself and not under a hollow. */
const closeBy = (x, z) => Math.max(0, Math.min(1, ease((25 - Math.min(Math.hypot(x + 110, z + 236), Math.hypot(x + 113, z + 106))) / 7), ease((Math.hypot(x + 112, z + 238) - 2) / 2.5), ...Object.values(NEST).map((q) => ease((Math.hypot(q[0] - x, q[1] - z) - 1.4 * q[2]) / 2.2))));
/** The height of the ground at x, z, there where the way is at its point `i`, and `v` of the way to its side. */
const lie = (X, Z, i, v) => {
  // On the inner side of a bend the sections lie close together: there the height is that of all of them.
  let sum = 0, all = 0; for (let k = 0; k < line0.length; k++) { const far = Math.abs(k - i); if (far > 5) continue; const g = Math.exp(-((line0[k][0] - X) ** 2 + (line0[k][1] - Z) ** 2) / 260) * (far > 4 ? 5 - far : 1) + 1e-9; sum += line0[k][3] * g; all += g; }
  let h = sum / all + 0.35 * Math.sin(X * 0.13 + Z * 0.05) + 0.3 * Math.sin(Z * 0.17 - X * 0.07) + 1.9 * Math.abs(v) ** 3;
  for (const [kx, kz, r, up] of KNOLLS) h += up * Math.exp(-(((X - kx) ** 2 + (Z - kz) ** 2) / (r * r)) * 1.6);
  for (const [kx, kz, r] of LEVEL) { const d = Math.hypot(X - kx, Z - kz) / r; if (d < 1.6) { const k = Math.min(1, Math.max(0, (1.6 - d) / 0.7)); h += (middle(kx, kz) - h) * k; } }
  // Low swells between, as wind and sleepers leave them; none where somebody has to stand well.
  h += 0.13 * Math.sin(X * 0.41 + 1.7 * Math.sin(Z * 0.23)) * Math.sin(Z * 0.47 - 0.6) + 0.12 * closeBy(X, Z) * Math.sin(X * 0.55 - Z * 0.95 + 1.1 * Math.sin(X * 0.31 + Z * 0.2));
  const d = shore(X, Z); if (d < 0) h = POOL - 0.34 * ease(-d / 4) - 0.02 * Math.min(1, -d); else if (d < 11) h = POOL + 0.05 * Math.min(2, d) + Math.max(0.12, h - POOL) * ease(d / 11);
  return h;
};
const net = line0.map(([x, z, wide], i) => {
  const [px, pz] = line0[Math.max(0, i - 1)], [qx, qz] = line0[Math.min(line0.length - 1, i + 1)], l = Math.hypot(qx - px, qz - pz), ux = (qz - pz) / l, uz = -(qx - px) / l;
  return Array.from({ length: SIDES + 1 }, (_, j) => { const v = j / SIDES * 2 - 1, w = wide * (1 + 0.09 * Math.sin(i * 1.7 + j)), X = r3(x + ux * v * w), Z = r3(z + uz * v * w); return [X, Z, r3(lie(X, Z, i, v)), i, v]; });
});
const cross = ([ax, az], [bx, bz], x, z) => (bx - ax) * (z - az) - (bz - az) * (x - ax), N = SIDES + 1, coarse = [];
for (let i = 0; i + 1 < net.length; i++) for (let j = 0; j < SIDES; j++) { const a = i * N + j, b = a + 1, c = b + N, d = a + N; coarse.push(...((i + j) % 2 ? [[a, b, c], [a, c, d]] : [[a, b, d], [b, c, d]])); }
const corners = net.flat(), folded = Math.sign(cross(corners[coarse[0][0]], corners[coarse[0][1]], ...corners[coarse[0][2]]));
for (const [a, b, c] of coarse) if (Math.sign(cross(corners[a], corners[b], ...corners[c])) !== folded) throw new Error('the band folds over itself near ' + corners[a]);
/** The outermost line of the ground stays as it is: beyond it the banks begin. */
const EDGE = [0, SIDES].flatMap((j) => net.slice(1).map((l, i) => [net[i][j], l[j]])), fromEdge = (x, z) => Math.min(...EDGE.map(([a, b]) => { const dx = b[0] - a[0], dz = b[1] - a[1], k = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz))); return Math.hypot(a[0] + dx * k - x, a[1] + dz * k - z); }));
const inCoarse = (x, z) => coarse.find((q) => [0, 1, 2].every((i) => cross(corners[q[i]], corners[q[(i + 1) % 3]], x, z) * folded >= -1e-9));
const more = [], round0 = (v) => Math.round(v * 1000) / 1000;
/** Every point of the finer nets asks the coarse one where along the way it is. */
const point = (x, z) => { const q = inCoarse(x, z); if (!q) return; const [a, b, c] = q.map((i) => corners[i]), n = cross(a, b, ...c), u = cross(b, c, x, z) / n, v = cross(c, a, x, z) / n, w = 1 - u - v, h = lie(x, z, a[3] * u + b[3] * v + c[3] * w, a[4] * u + b[4] * v + c[4] * w); more.push([round0(x), round0(z), round0(h + press(x, z))]); };
// Round every hollow: its rings, no two corners of two rings in one line.
for (const q of Object.values(NEST)) {
  const [a, b, size, yaw] = q, c = Math.cos(yaw / 57.29578), n = Math.sin(yaw / 57.29578), many = size < 0.7 ? 10 : 14; point(a, b);
  [...RINGS].reverse().forEach(([k], r) => { for (let i = 0; i < many; i++) { const w = (i + (r % 2) / 2) / many * 2 * Math.PI, d = rimOf(w) * k * size, u = Math.sin(w) * d, v = Math.cos(w) * d; point(a + u * c + v * n, b - u * n + v * c); } });
}
// Along the shore three lines of points: on it, in the water, and on the land.
/** The shore itself, a point every metre and a tenth, each with the way that leads out of the water. */
const SHORE = (() => {
  const G = 0.8, at = new Map(), [cx, cz, r] = LAKE, n = Math.ceil(r / G) + 2, links = new Map();
  const cut = (x, z, X, Z) => { const k = `${Math.round((x + X) / G * 2)},${Math.round((z + Z) / G * 2)}`; if (!at.has(k)) { let a = 0, b = 1; const s0 = shore(x, z) < 0; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (shore(x + (X - x) * m, z + (Z - z) * m) < 0 === s0) a = m; else b = m; } at.set(k, [x + (X - x) * a, z + (Z - z) * a]); links.set(k, []); } return k; };
  for (let i = -n; i < n; i++) for (let j = -n; j < n; j++) {
    const p = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(([u, v]) => [cx + u * G, cz + v * G]), wet = p.map((q) => shore(...q) < 0), e = [0, 1, 2, 3].filter((k) => wet[k] !== wet[(k + 1) % 4]).map((k) => cut(...p[k], ...p[(k + 1) % 4])); for (let k = 0; k + 1 < e.length; k += 2) { links.get(e[k]).push(e[k + 1]); links.get(e[k + 1]).push(e[k]); }
  }
  const lines = [], done = new Set();
  for (const k0 of at.keys()) if (!done.has(k0)) {
    const l = []; let k = k0; while (k !== undefined) { done.add(k); l.push(at.get(k)); k = links.get(k).find((q) => !done.has(q)); }
    const out = []; let left = 0; for (let i = 0; i < l.length; i++) { const p = l[i], q = l[(i + 1) % l.length], d = Math.hypot(q[0] - p[0], q[1] - p[1]); while (left < d) { const x = p[0] + (q[0] - p[0]) * left / d, z = p[1] + (q[1] - p[1]) * left / d, gx = shore(x + 0.05, z) - shore(x - 0.05, z), gz = shore(x, z + 0.05) - shore(x, z - 0.05), g = Math.hypot(gx, gz); out.push([x, z, gx / g, gz / g]); left += 1.1; } left -= d; }
    if (out.length > 5) lines.push(out);
  }
  return lines;
})();
for (const l of SHORE) for (const [x, z, a, b] of l) { point(x, z); point(x - a * 0.9 + b * 0.5, z - b * 0.9 - a * 0.5); point(x + a * 1.1 + b * 0.5, z + b * 1.1 - a * 0.5); }
// And everywhere else a wide one, a little uneven, half as wide where it is closeBy.
for (const [step, fine] of [[1.35, false], [0.5, true]]) for (let i = 0; i < 60 / step; i++) for (let j = 0; j < 80 / step; j++) {
  const x = -190 + (i * 6.4 + (j % 2) * 3.2 + 1.1 * Math.sin(i * 5.3 + j * 2.9)) * step, z = -290 + (j * 5.5 + 1.1 * Math.sin(i * 3.1 - j * 4.7)) * step; if (closeBy(x, z) > 0 !== fine || !inCoarse(x, z) || fromEdge(x, z) < (fine ? 1.6 : 2.4) || Object.values(NEST).some((q) => Math.hypot(q[0] - x, q[1] - z) < 2.4 * q[2] + (fine ? 0 : 0.6)) || Math.abs(shore(x, z)) < 2.4) continue; point(x, z);
}
const LAND = refine(corners.map((c) => c.slice(0, 3)), coarse, more), tris = LAND.tris.map((q) => q.map((i) => LAND.points[i])), turn = 1;
// The feet need far fewer: of the points only those without which they would be more than so many metres off.
const OFF = (x, z) => (shore(x, z) < -0.5 ? 0.2 : Object.values(NEST).some((q) => Math.hypot(q[0] - x, q[1] - z) < 1.6 * q[2]) ? 0.05 : closeBy(x, z) > 0 ? 0.06 : 0.12);
const FEET = (() => {
  let net = { points: corners.map((c) => c.slice(0, 3)), tris: coarse }, left = LAND.points.slice(corners.length);
  for (let round = 0; round < 40; round++) {
    const worst = new Map(), box = net.tris.map((t) => { const p = t.map((i) => net.points[i]), x = p.map((c) => c[0]), z = p.map((c) => c[1]); return [Math.min(...x), Math.max(...x), Math.min(...z), Math.max(...z), p]; });
    for (const p of left) for (let n = 0; n < box.length; n++) {
      const [x0, x1, z0, z1, [a, b, c]] = box[n]; if (p[0] < x0 || p[0] > x1 || p[1] < z0 || p[1] > z1) continue; const all = cross(a, b, ...c), u = cross(b, c, p[0], p[1]) / all, v = cross(c, a, p[0], p[1]) / all, w = 1 - u - v; if (u < -1e-6 || v < -1e-6 || w < -1e-6) continue;
      const far = Math.abs(a[2] * u + b[2] * v + c[2] * w - p[2]); if (far > OFF(...p) && far > (worst.get(n)?.[0] ?? 0)) worst.set(n, [far, p]); break;
    }
    if (!worst.size) break; const now = [...worst.values()].map((q) => q[1]); net = refine(net.points, net.tris, now); const taken = new Set(now); left = left.filter((p) => !taken.has(p));
  }
  return net.tris.map((q) => q.map((i) => net.points[i].map((v, k) => (i < corners.length ? (k < 2 ? v : Math.round(v * 100) / 100) : k < 2 && !Object.values(NEST).some((q) => Math.hypot(q[0] - net.points[i][0], q[1] - net.points[i][1]) < 2.5) ? Math.round(v * 10) / 10 : Math.round(v * 100) / 100))));
})();
for (const q of FEET) { const x = (q[0][0] + q[1][0] + q[2][0]) / 3, z = (q[0][1] + q[1][1] + q[2][1]) / 3; t.floor(q, shore(x, z) < 1.2 ? 'mud' : 'grass', { felt: true }); }
for (const q of tris) { const x = (q[0][0] + q[1][0] + q[2][0]) / 3, z = (q[0][1] + q[1][1] + q[2][1]) / 3; if (shore(x, z) < -0.4 && Math.hypot(LAKE[0] - x, LAKE[1] - z) > LAKE[2]) throw new Error('water where no sheet lies: ' + [x, z]); }
const GRID = new Map(); for (const q of tris) for (let i = Math.floor(Math.min(...q.map((c) => c[0])) / 5); i <= Math.max(...q.map((c) => c[0])) / 5; i++) for (let j = Math.floor(Math.min(...q.map((c) => c[1])) / 5); j <= Math.max(...q.map((c) => c[1])) / 5; j++) { const k = i * 1000 + j; if (!GRID.has(k)) GRID.set(k, []); GRID.get(k).push(q); }
const under = (x, z) => GRID.get(Math.floor(x / 5) * 1000 + Math.floor(z / 5))?.find((q) => [0, 1, 2].every((i) => cross(q[i], q[(i + 1) % 3], x, z) * turn >= -1e-6));
const plane = (q, x, z) => { const [a, b, c] = q, n = cross(a, b, ...c), u = cross(b, c, x, z) / n, v = cross(c, a, x, z) / n; return a[2] * u + b[2] * v + c[2] * (1 - u - v); };
/** How high the ground is there, water and all. */
const top = (x, z) => { const q = under(x, z); if (!q) throw new Error(`no ground at ${x}, ${z}`); return r3(Math.max(plane(q, x, z), shore(x, z) < 1 ? POOL : -1e9)); };
const P = (x, z) => [x, top(x, z), z];
const round = (x, z, a, b, yaw, n = 14) => Array.from({ length: n }, (_, i) => { const k = (i + 0.5) / n * Math.PI * 2, r = yaw / 57.29578, p = Math.sin(k) * a, q = Math.cos(k) * b; return [r3(x + p * Math.cos(r) + q * Math.sin(r)), r3(z - p * Math.sin(r) + q * Math.cos(r))]; });
/** The middle of a hollow, for whoever lies or reads there. */
const nest = (n) => P(...NEST[n]);
t.data.lays = [];
const r2 = (v) => Math.round(v * 100) / 100;
/** One tuft; the list is short in the file, there are a thousand of them (Area.tufts). */
t.data.tufts = [];
const blade = (kind, x, z, yaw, size) => { if (under(x, z)) t.data.tufts.push([kind, r2(x), r2(top(x, z)), r2(z), ((Math.round(yaw) % 360) + 360) % 360, r2(size)]); };
/** Grass in a patch: a few tufts close together, no two alike. `lean`: where to it bends. One walks through it. */
const tuft = (x, z, size = 1.3, many = 4, wide = 0.55, lean = null) => { for (let i = 0; i < many; i++) { const a = i * 2.4 + x * 3, r = wide * Math.sqrt((i + 0.4) / many), X = r3(x + Math.sin(a) * r), Z = r3(z + Math.cos(a) * r); blade(i % 3 === 1 ? 'b' : 'a', X, Z, (lean ?? a * 57.3) + 26 * Math.sin(i * 4.1 + z), size * (0.82 + 0.36 * Math.abs(Math.sin(i * 2.7 + x)))); } };
/** The heading a tuft has to have to bend towards dx, dz. */
/** Metres from one drift of the open ground to the next. */
const WIDE = 15;
const WIND = 28, bends = (dx, dz) => Math.atan2(dz, -dx) * 57.29578;
/** The hollow of somebody who has been beaten: full, and grown over. Till then it lies there empty. */
const mound = (mark, high = 0.85, [lx, lz] = [0, 0]) => {
  const [x, z, size, yaw] = NEST[mark], a = 0.75 * size, b = 1.2 * size, y = top(x, z) + 0.1, ring = round(x, z, a * 1.2, b * 1.2, yaw).map(([X, Z]) => [X, Z, r3(top(X, Z) - 0.1)]), crest = round(x, z, a * 0.5, b * 0.5, yaw).map(([X, Z]) => [X, Z, r3(y + high + (X - x) * lx + (Z - z) * lz)]);
  // For the feet; what one sees is a part.
  for (let i = 0; i < 14; i++) { const j = (i + 1) % 14; t.floor([ring[i], ring[j], crest[j]], 'grass', { thick: 0.3, when: [mark], felt: true }); t.floor([ring[i], crest[j], crest[i]], 'grass', { thick: 0.3, when: [mark], felt: true }); }
  t.floor(crest, 'grass', { thick: 0.3, when: [mark], felt: true }); t.prop('p-mound', x, r3(y - 0.06), z, yaw, [r3(a * 1.28 / 0.8), r3((high + 0.06) / 0.52), r3(b * 1.28 / 1.1)]); t.data.props.at(-1).when = [mark]; return nest(mark);
};

// ───── The water: so shallow that it hides nothing, and it shows nobody.
t.floor(round(...LAKE, LAKE[2], 0, 24).map(([X, Z]) => [X, Z, POOL]), 'water', { thick: 0.1 });

// ───── Its sides: banks of earth that go up into the white. At the brow the bank is low: there one can look down, and let go.
for (const side of [0, SIDES]) for (let i = 0; i + 1 < net.length; i++) {
  const a = net[i][side], b = net[i + 1][side], y = Math.min(a[2], b[2]), l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = (b[0] - a[0]) / l * 0.3, v = (b[1] - a[1]) / l * 0.3;
  t.data.walls.push({ a: [r3(a[0] - u), r3(a[1] - v)], b: [r3(b[0] + u), r3(b[1] + v)], y0: r3(y - 4), y1: r3(Math.max(a[2], b[2]) + 5.5 + 1.8 * Math.sin(i * 1.3 + side)), t: 1.6, look: 'earth' });
}
{ const a = net[0][0], b = net[0][SIDES], c = net.at(-1)[0], d = net.at(-1)[SIDES]; wall(a[0], a[1], b[0], b[1], -214, 214 - 206.75, { ...EARTH, look: 'unseen' }); wall(c[0], c[1], d[0], d[1], -214, 214 - 206.75, { look: 'unseen', t: 0.8 });
  // Only its western part hangs over the first meadow. East of it lies nothing but the back of a bank: there the bank goes on, and ends in a low lip at the open part.
  const [p, q] = net.at(-1).slice(1), e = [r3(q[0] + (d[0] - q[0]) * 0.25), r3(q[1] + (d[1] - q[1]) * 0.25)]; for (const [u, v] of [[c, p], [p, q]]) { const l = Math.hypot(v[0] - u[0], v[1] - u[1]), dx = (v[0] - u[0]) / l * 0.5, dz = (v[1] - u[1]) / l * 0.5; wall(r3(u[0] - dx), r3(u[1] - dz), r3(v[0] + dx), r3(v[1] + dz), -207.5, 7.5, { ...EARTH, look: 'unseen' }); } wall(q[0], q[1], ...e, -207.5, 2.3, { look: 'unseen', t: 0.8 });
  // West of it the first meadow would reach in under the way: shut, from the end of the brow to the bank at its side.
  { const w = net[1][SIDES], dx = d[0] - c[0], dz = d[1] - c[1], ex = w[0] - b[0], ez = w[1] - b[1], k = ((b[0] - d[0]) * ez - (b[1] - d[1]) * ex) / (dx * ez - dz * ex); if (process.env.MUD) console.log('mud: the brow meets the bank', k.toFixed(2)); wall(d[0], d[1], r3(d[0] + dx * k), r3(d[1] + dz * k), -214, 12, { look: 'unseen', t: 0.8 }); }
}

// ───── 1. Out of the shaft under the great pan: brick, then clay, then roots, then nothing at all.
t.floor(round(-4, -208, 6.4, 6.4, 0).map(([x, z]) => [x, z, DOWN]), 'grass', { thick: 1.4 });
{
  const [x, z] = [-4, -208], R = 5.4; for (const [y0, y1, look] of [[-70, 0.9, 'shaft'], [-140, -70, 'earth'], [-201, -140, 'cliff']]) for (const [a, b, c, d] of [[-R, -R, R, -R], [-R, R, R, R], [-R, -R, -R, R], [R, -R, R, R]]) wall(x + a, z + b, x + c, z + d, y0, y1 - y0, { look, t: 0.8 });
  for (const [a, b, w, y] of [[-7, -4, 0.7, -206], [6.6, 5, 0.5, -207.4], [2, -8, 0.4, -205]]) block(x + a - w, z + b - w, x + a + w, z + b + w, y, 40, 'beam');
  // Where the clay ends its own thin roots hang down.
  for (const [a, b, yaw] of [[-5.3, -2.6, 20], [-5.4, 1.9, 200], [5.4, 0.4, 95], [5.3, -4, 310], [-1.7, 5.4, 150], [2.8, 5.3, 40], [0.6, -5.4, 260]]) t.prop('p-root-fine', x + a, -201, z + b, yaw);
}
sign('look-hollows', ...nest('first'), 220); t.prop('p-find-scrap', ...P(-32.6, -238.4), 20, 1, 6);
// ───── 2. The meadow, and the only lamp.
t.rest('meadow', ...P(-112, -238), 60, [...P(-113.4, -238.9), 40]); t.prop('p-lampfoot', ...P(-112, -238), 60); for (const [a, b, n, w] of [[-0.55, -0.5, 7, 0.55], [0.65, -0.45, 6, 0.5], [1.6, -1.15, 5, 0.5], [-1.5, 0.75, 4, 0.45], [0.3, 0.75, 3, 0.35]]) tuft(-112 + a, -238 + b, 1.35, n, w); item('crumbs-1', 'crumb', ...P(-98, -268), { count: 2 });
// Round the lamp it stands longest: nobody lies down there.
for (const [a, b, size, lean] of [[-1.35, -0.95, 1.5, 200], [-0.95, -1.6, 1.25, 170], [0.35, -1.75, 1.45, 140], [1.25, 0.35, 1.3, 60], [1.05, 1.2, 1.55, 30], [-0.5, 1.7, 1.4, 340], [-1.75, 0.2, 1.3, 260], [2.1, -0.35, 1.2, 80]]) blade(size > 1.35 ? 'a' : 'b', -112 + a, -238 + b, lean, size);

// ───── 3. Scattered, each lying its own way: whose they are one has to find out.
sign('look-pairbed', ...nest('pair1'), 180);
// One of the two lay deeper; and between them runs a narrow furrow.
t.floor([[-0.06, -0.85], [0.07, -0.8], [0.05, 0.9], [-0.08, 0.85]].map(([a, b]) => { const [X, Z] = [r3(-126 + a), r3(-208 + b)]; return [X, Z, r3(top(X, Z) + 0.03)]; }), 'mud', { thick: 0.03 });
// Round a table that is not there lie four; one place is left (NEST, table1 to 4).
sign('look-sweptbed', ...nest('swept'), 90);
foe('rest-1', 'unsettled', ...nest('rest1'), 300); item('green-leaf', 'green-leaf', ...P(-152, -148.4)); item('farewell', 'farewell', ...P(-116, -158));

// Three far corners. Things lie there as they were let go of, and nothing is written on them.
t.prop('p-sunklead-a', ...P(-161, -78.4), 30); sign('look-sunkcorner', ...P(-160, -78), 270); t.prop('p-sunklead-b', ...P(-101.6, -122), 200); sign('look-putdown', ...P(-101.4, -122.9), 0); sign('look-warmstone', ...P(16.4, 15.2), 20);
// ───── 4. The water. Three who went in as far as the waist. Before the last one the spade stands, just out of its use and within its reach.
foe('plant-1', 'planted', ...P(-118, -104), 200); foe('plant-2', 'planted', ...P(-142, -80), 110); foe('plant-3', 'planted', ...P(-118, -58), 230); item('spade', 'spade', ...P(-120.2, -59.8)); for (const [x, z, h] of [[-120.75, -59.5, 1.4], [-119.6, -60.3, 1.2]]) tuft(x, z, h);

// ───── 5. The knolls. Whom he has beaten lies here, one behind each.
mound('field-household', 1.1); mound('pillar-straightener'); mound('low-bearer', 1); mound('high-gatherer');
foe('rest-2', 'unsettled', ...nest('rest2'), 140); item('crumbs-2', 'crumb', ...P(-66, 26), { count: 3 });

// ───── 6. The foot of the pillar, stone, let into the mud. The door gives from this side; behind it a passage with two bends.
{
  const y = -217, H = 60, R = 14; t.walls(-R, -R, R, R, y - 3, H, { look: 'shaft', t: 1.4, gaps: { w: [[-11.5, -8.5, 6.8]] } });
  // The passage lies in its middle, two steps above the mud before the door: inside, the ground goes on rising, and it would come up through the boards.
  const Y = r3(top(-15.6, -10) + 0.52), dx = -13.3 - 14, dz = 2.5; berth(t, dx, Y + 60, dz, 'w'); t.data.joins = [{ id: 'mud-rootporch', to: 'low', at: 'low-rootporch', ...line(dx, Y + 60, dz) }]; t.data.seams = [{ to: 'low', ...line(dx, Y + 60, dz), y1: r3(Y + 3.4) }]; pad(-15.4, -11.9, -13.3, -8.1, Y, 'stone', { thick: 2 }); pad(-16.2, -11.6, -15.4, -8.4, r3(Y - 0.26), 'stone', { thick: 2 });
  for (const [a, b, w, d] of [[-15.2, -2, 0.7, 2.2], [-15.6, 7, 0.8, 1.4], [6, -15.4, 1.8, 0.8], [15.4, 4, 0.8, 2.4], [-3, 15.4, 2, 0.8]]) block(a - w, b - d, a + w, b + d, -222, 16, 'rock');
  // Round its foot lie the first stones, rough, half sunk, each turned a little otherwise, with room between them here and there.
  for (const [side, l] of [[270, [-5.2, -0.9, 3.8, 9.6, 13.7]], [0, [-12.4, -8.1, -2.6, 2.1, 9.3]], [90, [-13, -7.4, -3, 1.6, 8.8]], [180, [-13.6, -6.9, -2.2, 3.1, 12.2]]]) for (const [n, u] of l.entries()) {
    const a = side / 57.29578, d = 15.75 + 0.35 * Math.sin(u * 2.1 + side), x = r3(Math.sin(a) * d + Math.cos(a) * u), z = r3(Math.cos(a) * d - Math.sin(a) * u), g = [[1.6, 0], [-1.6, 0], [0, 1], [0, -1]].map(([p, q]) => (under(x + p, z + q) ? top(x + p, z + q) : null)); if (g.includes(null)) continue;
    const Y = r3(Math.min(...g) - 0.1 - 0.25 * (n % 3)), yaw = side + 11 * Math.sin(u * 3.7 + side); t.prop('p-footstone', x, Y, z, r3(yaw)); t.body(x, Y - 0.4, z, yaw, 3.9, -1.2, 1.2, 1.85);
  }
  sight([-34, top(-34, 0) + 1.7, 0], [-15.8, -195, 0], 'the foot of the pillar, from the knolls');
}
foe('rest-3', 'unsettled', ...nest('rest3'), 20); foe('rest-4', 'unsettled', ...nest('rest4'), 250);

// ───── 7. Under the pit. The broad one, and close beside it one that would not hold a cup of water.
{
  const wide = mound('gate-swallower', 0.9, /* higher towards the small one: it keeps the wind off */ [0.3, 0.14]); t.data.signs.push({ id: 'look-wide', at: wide, yaw: 60, when: ['!gate-swallower'] }, { id: 'look-widefull', at: wide, yaw: 60, when: ['gate-swallower'] });
  sign('look-yours', ...nest('yours'), 60); item('flask-better', 'flask-better', ...P(-16.6, -107));
}
{
  // The shaft: a chimney of clay, open below. Foot holes, a ledge half way, foot holes, and through its wall a passage that comes out in the pit.
  const x = 10.5, z = -114, y = top(x, z), L = r3(y + 12), T = r3(y + 24), W = 2.2, CLAY = { look: 'earth', t: 0.8 };
  wall(x - W, z - W, x + W, z - W, y - 2, 36, CLAY); wall(x - W, z + W, x + W, z + W, y - 2, 36, CLAY); wall(x - W, z - W, x - W, z + W, y, 34, { ...CLAY, gaps: [[1, 3.6, 3.6]] }); /* the ground falls away before it */ wall(x - W, z - W, x - W, z - W + 1, y - 2, 2, CLAY); wall(x - W, z - W + 3.6, x - W, z + W, y - 2, 2, CLAY);
  wall(x + W, z - W, x + W, z + W, y - 2, 26, CLAY); wall(x + W, z - W, x + W, z + W, T, 10, { ...CLAY, gaps: [[0.4, 2.2, 3.2]] });
  pad(x - W, z - W, x + W, z - 0.4, L, 'earth', { thick: 0.5 }); wall(x - W, z - 0.8, x + W, z - 0.8, y - 1, 12.6, CLAY); ladder('shaft-1', [x - 0.6, y, z + 0.1], [x - 0.6, L, z - 1.3], 180, { look: 'holes' }); /* a lip, so that nobody steps off it backwards; and trodden clay under the second row of holes */ wall(x - 0.05, z - 0.42, x + W, z - 0.42, L - 0.1, 0.52, { look: 'earth', t: 0.24 }); pad(x + W - 1.5, z - 1.65, x + W - 0.4, z - 0.6, L + 0.012, 'mud', { thick: 0.03 });
  item('flask-more', 'flask-more', x - 1.45, L, z - 1.5);
  const dx = x + W + 0.4 - 14, dz = z - 1.1 + 12.5; ladder('shaft-2', [x + W - 0.9, L, z - 1.1], [x + W + 0.5, T, z - 1.1], 90, { look: 'holes' });
  pad(x + W - 0.4, z - W, x + W + 0.4, z, T, 'earth', { thick: 1 }); berth(t, dx, T + 60, dz, 'w'); t.data.joins.push({ id: 'mud-pitporch', to: 'gate', at: 'gate-mudporch', ...line(dx, T + 60, dz) }); t.data.seams.push({ to: 'gate', ...line(dx, T + 60, dz), y1: r3(T + 3.4) });
  // Round the passage the clay goes on: from outside it is one lump.
  const a = x + W + 0.4, b = a + 17.4, c = dz - 15.4, d = dz + 0.6; for (const [p, q, u, v] of [[a, c, b, c], [a, d, b, d], [b, c, b, d]]) wall(p, q, u, v, y - 8, 40, CLAY); wall(a, z + W, a, d, y - 8, 40, CLAY);
}
// What they had carried this far, and put down before they lay down. Few, and each beside somebody's place.
for (const [k, a, b, yaw] of [['a', -128.6, -206.4, 35], ['b', -155.2, -180.3, 80], ['a', -146.9, -151.2, 160], ['b', -16.9, -103.2, 20], ['a', -113.2, -103.1, 300], ['b', -90.1, -23.8, 250]]) t.prop('p-sunklead-' + k, ...P(a, b), yaw);
// Two roots have found their way through the clay of the shaft.
{ const y = top(10.5, -114); t.prop('p-root-thick', 7.9, r3(y + 3.75), -113.8, 270); t.prop('p-root-thick', 11.2, r3(y - 0.2), -111.4, 0); }
// ───── 8. Grass that stands where nobody has lain for long: thin near the hollows, thicker at the foot of the banks, never in a row.
{
  const free = [...t.data.foes, ...t.data.rests, ...t.data.items, ...t.data.signs].map((q) => q.at), some = (n) => { const s = Math.sin(n * 12.9898) * 43758.5453; return s - Math.floor(s); };
  for (let i = 0; i < 34; i++) {
    const k = 3 + Math.floor(some(i) * (net.length - 6)), side = i % 3 ? (i % 2 ? 0.05 + some(i + 0.3) * 0.12 : 0.83 + some(i + 0.3) * 0.12) : 0.2 + some(i + 0.3) * 0.6, a = net[k][0], b = net[k][SIDES], x = r3(a[0] + (b[0] - a[0]) * side), z = r3(a[1] + (b[1] - a[1]) * side);
    if (!under(x, z) || free.some((q) => Math.hypot(q[0] - x, q[2] - z) < 3) || WET.some((w) => Math.hypot(w[0] - x, w[1] - z) < w[2] + 0.5) || Math.hypot(x, z) < 17 || Math.hypot(x - 10.5, z + 114) < 6) continue;
    const s = some(i + 0.7); tuft(x, z, 1.15 + s * 0.35, 3 + Math.round(s * 3), 0.45 + s * 0.4);
  }
  // Those who came too early dug for themselves. Beside each of their hollows lies what they took out, and nothing has grown on it.
  for (const [n, a, d] of [['rest-1', 1.1, 1.75], ['rest-2', 2.4, 1.7], ['rest-3', 4.3, 1.7], ['rest-4', 5.6, 1.7]]) {
    const at = t.data.foes.find((q) => q.id === 'mud-' + n).at, x = at[0] + Math.sin(a) * d, z = at[2] + Math.cos(a) * d, l = round(x, z, 0.5, 0.75, a * 57).map(([X, Z]) => [X, Z, r3(top(X, Z) + 0.01)]), c = [r3(x + 0.08), r3(z - 0.05), r3(top(x, z) + 0.24)];
    for (let i = 0; i < 14; i++) t.floor([l[i], l[(i + 1) % 14], c], 'mud', { thick: 0.04 });
  }
}
sight([6, top(6, -174) + 1.7, -174], [-6, -208.6, -206], 'where one came down, from the brow');
t.data.ways = [{ to: 'gate', at: [-4, -210.4, -208] }]; // Where one stands down here: from it the scale is brought, or it neither lies there nor ever rises again.
// The grass of a rim lies down into its hollow, thicker on one side than on the other: by that ring one finds it from afar.
{
  for (const [name, q] of Object.entries(NEST)) {
    const [a, b, size, yaw] = q, c = Math.cos(yaw / 57.29578), n = Math.sin(yaw / 57.29578), many = Math.round(30 * Math.max(0.5, Math.min(1.25, size))), turn = a * 0.7 + b * 0.3;
    for (let i = 0; i < many; i++) {
      const w = i / many * 2 * Math.PI + 0.12 * Math.sin(i * 5 + turn), far = 1.02 + 0.1 * Math.sin(i * 3.3 + turn); if (Math.sin(i * 1.9 + turn) < -0.72) continue; const d = rimOf(w) * far * size, u = Math.sin(w) * d, v = Math.cos(w) * d, x = a + u * c + v * n, z = b - u * n + v * c;
      // Between the two that lie head to head runs a furrow, and nothing stands in it.
      if (name.startsWith('pair') && Math.abs(x + 126) < 0.45 && Math.abs(z + 208) < 0.9) continue;
      blade(i % 4 ? 'b' : 'a', x, z, bends(a - x, b - z) + 22 * Math.sin(i * 2.3 + turn), (1.15 + 0.3 * Math.abs(Math.sin(i * 1.7 + turn))) * (size < 0.7 ? 0.8 : 1));
    }
  }
  // Along the shore it stands in drifts, all bent the way the wind went that no longer blows; between two of them the bare wet edge.
  for (const l of SHORE) l.forEach(([x, z, gx, gz], i) => { if (Math.sin(i * 0.42 + 1) + 0.5 * Math.sin(i * 1.13) < 0) return; const far = 0.55 + 0.5 * Math.abs(Math.sin(i * 2.2)), here = Math.hypot(x + 114, z + 104) < 19; tuft(x + gx * far, z + gz * far, here ? 1.75 : 2, here ? 4 : 2, 0.75, WIND); });
  /** One drift: long, thick in the middle. */
  const drift = (x, z, size, many) => { for (let k = -2; k <= 2; k++) tuft(x + k * 0.62, z + k * 0.35 + 0.2 * Math.sin(k * 4 + x), size - 0.16 * Math.abs(k), many, 0.42, WIND); };
  const keep = [...t.data.foes, ...t.data.rests, ...t.data.items, ...t.data.signs].map((q) => q.at), free = (x, z) => under(x, z) && shore(x, z) > 1.6 && fromEdge(x, z) > 1.5 && Math.hypot(x, z) > 17 && Math.hypot(x - 10.5, z + 114) > 6 && !keep.some((q) => Math.hypot(q[0] - x, q[2] - z) < 2.6) && !Object.values(NEST).some((o) => Math.hypot(o[0] - x, o[1] - z) < 2.9 * o[2]);
  for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 4 + i * 0.62, x = -110 + Math.sin(a) * r * 1.2, z = -108 + Math.cos(a) * r; if (free(x, z)) drift(x, z, 1.7, 3); }
  for (let i = 0; i < 13; i++) { const a = i * 2.4 + 0.7, r = 3.6 + i * 1.1, x = -111 + Math.sin(a) * r * 1.15, z = -236 + Math.cos(a) * r; if (free(x, z)) drift(x, z, 1.65, 3); }
  // And over all the open ground, wide apart, so that no large piece of it is only ground.
  for (let i = 0; i < 30; i++) for (let j = 0; j < 36; j++) { const x = -200 + i * WIDE + (j % 2) * WIDE / 2 + 3 * Math.sin(i * 5.3 + j * 2.9), z = -300 + j * WIDE * 0.87 + 3 * Math.sin(i * 3.1 - j * 4.7); if (Math.hypot(x + 111, z + 236) < 17 || Math.hypot(x + 110, z + 108) < 20 || !free(x, z)) continue; drift(x, z, 1.85 + 0.25 * Math.sin(i * 7 + j), 1); }
}
// Where the water ends the ground is wet: a line along every shore, darkest at its edge. Strokes of a brush that reach into each other, no two alike, and bend with it.
const SHORES = { rows: [], faces: [] };
for (const l of SHORE) for (let i = 0; i < l.length; i += 2) {
  const s = Math.sin(i * 2.3), wide = 0.8 + 0.16 * s, back = 0.15 + 0.05 * s, first = SHORES.rows.length;
  for (let k = 0; k <= 4; k++) for (let m = 0; m <= 2; m++) { const [x, z, a, b] = l[(i + k + l.length - 1) % l.length], d = m / 2 * wide - back, X = x + a * d, Z = z + b * d; if (Math.hypot(X - x, Z - z) > 2) continue; SHORES.rows.push([-X, Math.max(plane(under(X, Z), X, Z), POOL) + 0.016, Z, 0, 1, 0, k / 4, 0.99 - 0.98 * m / 2]); }
  for (let k = 0; k < 4; k++) for (let m = 0; m < 2; m++) { const o = first + k * 3 + m; SHORES.faces.push([o, o + 3, o + 4], [o, o + 4, o + 1]); }
}
// The ground as one sees it: the same net, its corners rounded by the light. In pieces, so that what lies behind him need not be drawn.
{
  const PARTS = new URL('../../assets/parts/', import.meta.url), up = LAND.points.map(() => [0, 0, 0]), CUT = 80, chunks = new Map(), skin = { rows: [], faces: [] };
  LAND.tris.forEach((q) => { const [a, b, c] = q.map((i) => LAND.points[i]), n = [(b[2] - a[2]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[2] - a[2]), (b[1] - a[1]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[1] - a[1]), (b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])], s = n[1] < 0 ? -1 : 1; for (const i of q) for (let k = 0; k < 3; k++) up[i][k] += n[k] * s; });
  /** As soft as painted: only half of what the slope would take from the light. The outermost line is as light as the banks (models.ts, bank-0), which have no light and shade: leaning that far away from the sun, every point of it is; or a straight edge shows where they meet. */
  const RIM = [0.08, 1, 0.03], lit = up.map(([x, y, z], i) => { const v = i < corners.length && (i % N === 0 || i % N === SIDES) ? RIM : [x / y * 0.55, 1, z / y * 0.55], l = Math.hypot(...v); return v.map((q) => q / l); });
  LAND.tris.forEach((q) => { const [x, z] = [0, 1].map((k) => (LAND.points[q[0]][k] + LAND.points[q[1]][k] + LAND.points[q[2]][k]) / 3), k = `${Math.floor(x / CUT)},${Math.floor(z / CUT)}`; if (!chunks.has(k)) chunks.set(k, []); chunks.get(k).push(q); });
  if (chunks.size !== 16) throw new Error('models.ts knows mudland-0 to 15, here are ' + chunks.size);
  let n = 0; for (const [k, list] of chunks) {
    const [x, z] = k.split(',').map((v) => (Number(v) + 0.5) * CUT), at = new Map(), rows = [], of = (i) => { if (!at.has(i)) { at.set(i, rows.length); const [X, Z, Y] = LAND.points[i], [a, b, c] = lit[i]; rows.push([-(X - x), Y + 220, Z - z, -a, b, c, 0, 0]); } return at.get(i); };
    writePart(new URL(`mudland-${n}.glb`, PARTS), rows, list.map((q) => q.map(of))); t.data.lays.push({ model: 'p-mudland-' + n, at: [x, -220, z], turn: [0, 0, 0], size: [1, 1, 1] }); n++;
  }
  // The pressed grass of every hollow lies on it, a finger higher: a picture 3.2 metres square, its middle in the middle, its top at the head.
  for (const q of Object.values(NEST)) {
    const near = LAND.tris.filter((o) => o.every((i) => Math.hypot(LAND.points[i][0] - q[0], LAND.points[i][1] - q[1]) < 2.3 * q[2])), at = new Map();
    const of = (i) => { if (!at.has(i)) { const [X, Z, Y] = LAND.points[i], { u, v } = inNest(q, X, Z); at.set(i, skin.rows.length); skin.rows.push([-X, Y + 220.012, Z, -lit[i][0], lit[i][1], lit[i][2], 0.5 + u / 3.2, 0.5 - v / 3.2]); } return at.get(i); };
    for (const o of near) if (o.every((i) => { const { u, v } = inNest(q, ...LAND.points[i]); return Math.abs(u) < 1.6 && Math.abs(v) < 1.6; })) skin.faces.push(o.map(of));
  }
  writePart(new URL('nestskins.glb', PARTS), skin.rows, skin.faces); writePart(new URL('mudshores.glb', PARTS), SHORES.rows.map((r) => r.map((v, i) => (i === 1 ? v + 220 : v))), SHORES.faces);
  for (const model of ['p-nestskins', 'p-mudshores']) t.data.lays.push({ model, at: [0, -220, 0], turn: [0, 0, 0], size: [1, 1, 1] });
  if (process.env.MUD) console.log(`mud: ${FEET.length} for the feet, ${LAND.tris.length} triangles of ground in ${n} pieces, ${skin.faces.length} of skins, ${SHORES.faces.length} of shore`);
}
// What stands upright here is clay, and clay has no edges: over the plain walls lies a skin, uneven, thicker at the foot.
{
  const PARTS = new URL('../../assets/parts/', import.meta.url), rough = (x, y, z, by) => by * (0.5 * Math.sin(x * 0.83 + y * 0.41 + 1.3) + 0.35 * Math.sin(z * 1.07 - y * 0.63) + 0.3 * Math.sin((x + z) * 0.47 + y * 1.13) + 0.2 * Math.sin(y * 1.9 + x * 1.6 - z * 1.3));
  /** Rows of points from below upwards, each running the same way; `round`: the last joins the first. Whoever stands to the right of a row sees it. `gone`: quads left out. */
  const skin = (n, [X, Y, Z], grid, closed, gone = () => false) => {
    const wide = grid[0].length, many = closed ? wide : wide - 1, up = grid.map((l) => l.map(() => [0, 0, 0])), faces = [];
    for (let j = 0; j + 1 < grid.length; j++) for (let i = 0; i < many; i++) { const k = (i + 1) % wide; if (gone(grid[j][i], grid[j][k], grid[j + 1][i])) continue; for (const q of [[[j, i], [j, k], [j + 1, k]], [[j, i], [j + 1, k], [j + 1, i]]]) {
      const [a, b, c] = q.map(([r, s]) => grid[r][s]), u = [0, 1, 2].map((m) => b[m] - a[m]), v = [0, 1, 2].map((m) => c[m] - a[m]), o = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; if (Math.hypot(...o) < 1e-4) continue; for (const [r, s] of q) for (let m = 0; m < 3; m++) up[r][s][m] += o[m]; faces.push([q, o.map(Math.abs)]); } }
    // The engine lays the picture on along the axis that a corner's normal is nearest to. The three corners of a face must agree on it, or the picture is drawn out into stripes: a corner between faces that lie differently is there once for each.
    const rows = [], known = new Map(), corner = (r, s, axis) => { const key = `${r},${s},${axis}`; if (!known.has(key)) {
      const [x, y, z] = grid[r][s], v = [...up[r][s]], most = Math.max(...v.map(Math.abs)); if (Math.abs(v[axis]) < most * 1.02) v[axis] = (v[axis] < 0 ? -1 : 1) * most * 1.02; const d = Math.hypot(...v) || 1; known.set(key, rows.length); rows.push([-(x - X), y - Y, z - Z, v[0] / d, -v[1] / d, -v[2] / d, 0, 0]); } return known.get(key); };
    const drawn = faces.map(([q, o]) => { const axis = o[1] >= o[0] && o[1] >= o[2] ? 1 : o[0] >= o[2] ? 0 : 2; return q.map(([r, s]) => corner(r, s, axis)); });
    writePart(new URL(`mudclay-${n}.glb`, PARTS), rows, drawn, true); t.data.lays.push({ model: 'p-mudclay-' + n, at: [X, Y, Z], turn: [0, 0, 0], size: [1, 1, 1] }); return faces.length;
  };
  /** Points along a closed line of corners, about `step` apart, with the way outwards. */
  const along = (p, step) => p.flatMap(([x, z], i) => { const [u, v] = p[(i + 1) % p.length], l = Math.hypot(u - x, v - z), m = Math.max(1, Math.round(l / step)); return Array.from({ length: m }, (_, k) => { const [a, b] = p[(i + p.length - 1) % p.length], n0 = [(v - z) / l, -(u - x) / l], l1 = Math.hypot(x - a, z - b), n1 = [(z - b) / l1, -(x - a) / l1], o = k ? n0 : [n0[0] + n1[0], n0[1] + n1[1]]; return [x + (u - x) * k / m, z + (v - z) * k / m, ...o]; }); });
  // The brick, the clay, the rock under the great pan, broken off below, each stretch at another height.
  const well = along([[-9.8, -213.8], [1.8, -213.8], [1.8, -202.2], [-9.8, -202.2]], 1.5), ys = [-201, -199.6, -197.5, -194.5, -190, -184, -177, -168, -156, -140];
  let n = skin(0, [-4, -200, -208], [well.map(([x, z]) => [x + (-4 - x) * 0.1, -200.6, z + (-208 - z) * 0.1]), ...ys.map((y, j) => well.map(([x, z, u, v], i) => { const d = Math.max(0.1, 0.35 + 0.45 * Math.sin(Math.min(1, j / 3) * 1.6) + rough(x, y, z, 0.55)), low = j === 0 ? -0.5 - 1.3 * Math.abs(Math.sin(i * 1.7 + 0.4) * Math.sin(i * 0.9)) : j === 1 ? -0.5 * Math.abs(Math.sin(i * 1.7 + 0.4)) : 0; return [x + u * d, y + low, z + v * d]; }))], true);
  // The shaft up to the pit and the passage beside it, one lump that goes up out of sight. Round the opening it lies close to the wall.
  const y = top(10.5, -114), x0 = 10.5 - 2.6, x1 = 10.5 + 2.6, foot = [[x0, -116.6], [x1 - 0.4, -116.6], [x1 - 0.4, -118.4], [x1 + 17.8, -118.4], [x1 + 17.8, -101.6], [x1 - 0.4, -101.6], [x1 - 0.4, -111.4], [x0, -111.4]], pit = along(foot, 1.4), hs = [-3, 0, 1.2, 2.6, 4.2, 6, 8.5, 12, 16.5, 22, 29, 38, 50, 66, 88, 116];
  const door = (x, z) => x < x0 + 0.1 && z > -115.8 && z < -111.6;
  n += skin(1, [18, y, -110], hs.map((h) => pit.map(([x, z, u, v]) => { const near = x < x0 + 0.2 && h < 6 ? 0.02 : x < x0 + 1.5 && h < 6 ? 0.04 : 1, d = near * Math.max(0.12, 0.55 + 1.1 * Math.exp(-(h + 1) / 2.2) + 0.012 * h + rough(x, h, z, 0.75 + h * 0.008)); return [x + u * d, y + h, z + v * d]; })), true, (a, b, c) => c[1] < y + 4.3 && (door(a[0] + 0.12, a[2]) || door(b[0] + 0.12, b[2])));
  // The brow: from the last of the way over a crest and down to the first meadow; east of that, where there is no ground, down to its edge.
  {
    const [a, b] = [net[0][0], net[0][SIDES]], end = net.at(-1), [c, d] = [end[0], end[SIDES]], mix = (p, q, k) => p.map((v, i) => v + (q[i] - v) * k), long = Math.hypot(d[0] - c[0], d[1] - c[1]), nx = -(d[1] - c[1]) / long, nz = (d[0] - c[0]) / long, side = nz > 0 ? 1 : -1;
    const den = (d[0] - c[0]) * (b[1] - a[1]) - (d[1] - c[1]) * (b[0] - a[0]), cut = ((a[0] - c[0]) * (b[1] - a[1]) - (a[1] - c[1]) * (b[0] - a[0])) / den, over = ((a[0] - c[0]) * (d[1] - c[1]) - (a[1] - c[1]) * (d[0] - c[0])) / den;
    /** How the banks on both sides of the way go up from its edge (models.ts, MUD). */ const bank = (m) => { const l = [[0, 0], [2.5, 1.1], [7, 4.2], [14, 7.4], [26, 9.4]], i = Math.max(0, Math.min(3, (m < 26 ? l.findIndex((q) => q[0] > m) : 4) - 1)); return l[i][1] + (l[i + 1][1] - l[i][1]) * (m - l[i][0]) / (l[i + 1][0] - l[i][0]); };
    const cols = [...[25, 14, 7, 2.5].map((m) => -m / long), ...Array.from({ length: 16 }, (_, i) => i / 15), ...[2.5, 7, 14, 25, 31, 38].map((m) => 1 + m / long)], lines = cols.map((u) => {
      const k = Math.min(SIDES - 1, Math.max(0, Math.floor(u * SIDES))), p = mix(end[k], end[k + 1], Math.min(1.2, u * SIDES - k)), out = bank(Math.max(0, -u, u - 1) * long), way = (u < 0 ? c[2] : u > 1 ? d[2] : p[2]) + out * (u > 1 ? 0.35 /* the bank before it stays low there: higher than that and one sees its back from the way */ : 0.8), [x, z] = u < 0 || u > 1 ? mix(c, d, u) : p, high = 0.05 + 5.2 * ease((0.62 - u) / 0.62) + (u > 0.42 && u < 0.62 ? 0.9 : 0) * ease((0.62 - u) / 0.06), at = (o, y) => [x + nx * side * o, y, z + nz * side * o];
      let foot; if (u > cut) { const q = at(-1.3, 0), g = under(q[0], q[2]) ? top(q[0], q[2]) : b[2] - 0.5; foot = [q[0], g - 0.3, q[2]]; } else { const m = over * (u / cut), q = mix(a, b, m), e = net[0], j = Math.min(SIDES - 1, Math.max(0, Math.floor(m * SIDES))); foot = [q[0], (m < 0 ? a[2] : mix(e[j], e[j + 1], m * SIDES - j)[2]) - 0.15 + out * 0.8, q[1]]; }
      const crest = at(0, way + high), first = at(-0.75, way + high - 0.35 - 0.12 * high), l = [at(0.75 + high * 0.12, way - 0.2), at(0.35, way + high * 0.75 - 0.05), crest, first];
      for (const m of [0.25, 0.5, 0.75]) { const q = mix(first, foot, m), w = rough(...q, 0.35); l.push([q[0] - nx * side * w, q[1] + 0.5 * w - 0.6 * Math.sin(m * Math.PI) * Math.min(1, (first[1] - foot[1]) / 8), q[2] - nz * side * w]); } l.push(foot); const down = Math.min(1, Math.max(0, ((u - 1) * long - 25) / 13)); /* its western end runs out into the ground */ if (down) for (const q of l) q[1] += (Math.min(q[1], foot[1]) - 1.5 - q[1]) * ease(down); return l;
    });
    n += skin(2, [8, -208, -178], lines[0].map((_, j) => lines.map((l) => l[j])), false);
  }
  // Below the edge of all the ground hangs a hem: from the low parts one looks across to the high ones, and would see the white under them.
  { const l = [...net.map((q) => q[0]), ...net.map((q) => q[SIDES]).reverse()], area = l.reduce((m, p, i) => { const q = l[(i + 1) % l.length]; return m + p[0] * q[1] - q[0] * p[1]; }, 0); if (area < 0) l.reverse(); n += skin(3, [-60, -220, -110], [l.map(([x, z, y]) => [x, y - 9, z]), l.map(([x, z, y]) => [x, y - 0.02, z])], true, (a, b) => [a, b].some((q) => q[0] > -16 && q[2] < -156)); /* not where both ends lie over each other */ }
  if (process.env.MUD) console.log(`mud: ${n} triangles of clay`);
}
t.soffits();
export default t.data;
