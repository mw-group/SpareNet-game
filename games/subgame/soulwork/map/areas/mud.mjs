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

const t = area('mud', ['gate', 'low']);
const { pad, wall, block, foe, item, sign, sight, ladder } = t;
t.data.sees = []; t.data.airs = [];
const r3 = (v) => Math.round(v * 1000) / 1000, EARTH = { look: 'earth', t: 1.6 };

// ───── The ground: a band along a line that bends, a net of three-cornered slabs, higher towards its sides. x, z, half its width, height.
const WAY = [[9, -180, 11, -210], [-4, -208, 20, -210.6], [-36, -240, 26, -212], [-84, -256, 30, -214.5], [-124, -226, 31, -218], [-140, -172, 29, -221], [-126, -118, 28, -226], [-134, -66, 28, -228], [-112, -14, 26, -225], [-62, 10, 25, -221], [-4, 2, 27, -216], [16, -44, 21, -212], [0, -84, 20, -209], [-4, -112, 20, -207.4], [-4, -140, 16, -206.6], [2, -166, 12, -206.4], [8, -177.5, 10, -206.6]];
/** Knolls on it, so that one sees one mound at a time: x, z, how far, how high. */
const KNOLLS = [[-122, -34, 15, 3.4], [-96, 8, 14, 3], [-72, -8, 13, 2.8], [-44, 22, 13, 2.6], [-112, -176, 14, 1.6], [-150, -196, 13, 1.8], [-60, -238, 16, 1.6], [6, -96, 11, 1.4]];
/** Quite level round these: whoever is planted needs it, and so does a lamp. x, z, how far. */
const LEVEL = [[-112, -238, 9], [-118, -104, 9], [-142, -80, 9], [-118, -58, 9], [-4, -208, 11]];
/** Where the great pan comes to rest: map/areas/gate.mjs has the same number. */
const DOWN = -210.4;
const POOL = -228.15, STEP = 11, SIDES = 4;
/** The pools: x, z, how far. The ground goes down for them, so that they have a shore. */
const WET = [[-124, -92, 15], [-134, -72, 14], [-121, -62, 10]];
/** One sheet of water under all of them: it is seen where the ground lies lower, and ends nowhere in the open. */
const LAKE = [-128, -79, 34];
const spline = (p, q, r, s, k) => p.map((_, i) => 0.5 * (2 * q[i] + (r[i] - p[i]) * k + (2 * p[i] - 5 * q[i] + 4 * r[i] - s[i]) * k * k + (3 * q[i] - p[i] - 3 * r[i] + s[i]) * k * k * k));
const line0 = [];
for (let i = 0; i + 1 < WAY.length; i++) { const n = Math.max(1, Math.round(Math.hypot(WAY[i + 1][0] - WAY[i][0], WAY[i + 1][1] - WAY[i][1]) / STEP)); for (let j = 0; j < n; j++) line0.push(spline(WAY[Math.max(0, i - 1)], WAY[i], WAY[i + 1], WAY[Math.min(WAY.length - 1, i + 2)], j / n)); }
line0.push(WAY.at(-1));
const middle = (x, z) => line0.reduce((a, q) => { const d = Math.hypot(q[0] - x, q[1] - z); return d < a[0] ? [d, q[3]] : a; }, [1e9, 0])[1];
const net = line0.map(([x, z, wide], i) => {
  const [px, pz] = line0[Math.max(0, i - 1)], [qx, qz] = line0[Math.min(line0.length - 1, i + 1)], l = Math.hypot(qx - px, qz - pz), ux = (qz - pz) / l, uz = -(qx - px) / l;
  return Array.from({ length: SIDES + 1 }, (_, j) => {
    const v = j / SIDES * 2 - 1, w = wide * (1 + 0.09 * Math.sin(i * 1.7 + j)), X = r3(x + ux * v * w), Z = r3(z + uz * v * w);
    // On the inner side of a bend the sections lie close together: there the height is that of all of them.
    let sum = 0, all = 0; for (let k = Math.max(0, i - 4); k <= Math.min(line0.length - 1, i + 4); k++) { const g = Math.exp(-((line0[k][0] - X) ** 2 + (line0[k][1] - Z) ** 2) / 260) + 1e-9; sum += line0[k][3] * g; all += g; }
    let h = sum / all + 0.35 * Math.sin(X * 0.13 + Z * 0.05) + 0.3 * Math.sin(Z * 0.17 - X * 0.07) + 1.9 * Math.abs(v) ** 3;
    for (const [kx, kz, r, up] of KNOLLS) h += up * Math.exp(-(((X - kx) ** 2 + (Z - kz) ** 2) / (r * r)) * 1.6);
    for (const [kx, kz, r] of LEVEL) { const d = Math.hypot(X - kx, Z - kz) / r; if (d < 1.6) { const k = Math.min(1, Math.max(0, (1.6 - d) / 0.7)); h += (middle(kx, kz) - h) * k; } }
    for (const [kx, kz, r] of WET) { const k = Math.min(1, Math.max(0, (1.65 - Math.hypot(X - kx, Z - kz) / r) / 0.7)); h += Math.min(0, POOL - 0.32 - h) * k; }
    return [X, Z, r3(h)];
  });
});
const tris = [];
for (let i = 0; i + 1 < net.length; i++) for (let j = 0; j < SIDES; j++) {
  const a = net[i][j], b = net[i][j + 1], c = net[i + 1][j + 1], d = net[i + 1][j]; tris.push(...((i + j) % 2 ? [[a, b, c], [a, c, d]] : [[a, b, d], [b, c, d]]));
}
const cross = ([ax, az], [bx, bz], x, z) => (bx - ax) * (z - az) - (bz - az) * (x - ax), turn = Math.sign(cross(tris[0][0], tris[0][1], ...tris[0][2]));
for (const q of tris) { if (Math.sign(cross(q[0], q[1], ...q[2])) !== turn) throw new Error('the band folds over itself near ' + q[0]); const y = (q[0][2] + q[1][2] + q[2][2]) / 3; t.floor(q, y < POOL + 1.2 ? 'mud' : 'grass', { thick: 1 }); }
const under = (x, z) => tris.find((q) => [0, 1, 2].every((i) => cross(q[i], q[(i + 1) % 3], x, z) * turn >= -1e-6));
const plane = (q, x, z) => { const [a, b, c] = q, n = cross(a, b, ...c), u = cross(b, c, x, z) / n, v = cross(c, a, x, z) / n; return a[2] * u + b[2] * v + c[2] * (1 - u - v); };
/** How high the ground is there, water and all. */
const top = (x, z) => { const q = under(x, z); if (!q) throw new Error(`no ground at ${x}, ${z}`); return r3(Math.max(plane(q, x, z), Math.hypot(LAKE[0] - x, LAKE[1] - z) < LAKE[2] ? POOL : -1e9)); };
const P = (x, z) => [x, top(x, z), z];
/** The middle of the largest round that lies in one slab, near x and z: a hollow is drawn on it and does not bend. */
const snug = (x, z) => {
  const of = (q) => { const l = [0, 1, 2].map((i) => Math.hypot(q[(i + 1) % 3][0] - q[(i + 2) % 3][0], q[(i + 1) % 3][1] - q[(i + 2) % 3][1])), s = l[0] + l[1] + l[2]; return [0, 1].map((k) => (q[0][k] * l[0] + q[1][k] * l[1] + q[2][k] * l[2]) / s); };
  return tris.map((q) => { const m = of(q); return { q, x: m[0], z: m[1], d: Math.hypot(m[0] - x, m[1] - z) }; }).reduce((a, b) => (b.d < a.d ? b : a));
};
const round = (x, z, a, b, yaw, n = 14) => Array.from({ length: n }, (_, i) => { const k = (i + 0.5) / n * Math.PI * 2, r = yaw / 57.29578, p = Math.sin(k) * a, q = Math.cos(k) * b; return [r3(x + p * Math.cos(r) + q * Math.sin(r)), r3(z - p * Math.sin(r) + q * Math.cos(r))]; });
/** Pressed into the grass: `a` half as wide, `b` half as long, lying towards `yaw`. A wreath of bent grass, and in it the paler ground. */
const hollow = (s, a, b, yaw, dx = 0, dz = 0, more = {}) => {
  const x = s.x + dx, z = s.z + dz; for (const [k, up, look] of [[1.35, 0.014, 'grass'], [1, 0.034, 'mud']]) /* its corners lie close together: the plane is taken from the first three, so the height is written finer than elsewhere */ t.data.floors.push({ p: round(x, z, a * k, b * k, yaw).map(([X, Z]) => [X, Z, Math.round((plane(s.q, X, Z) + up) * 1e6) / 1e6]), look, thick: 0.04, ...more });
  return [r3(x), r3(plane(s.q, x, z) + 0.034), r3(z)];
};
/** The rim of a deep one: bent grass that rises round it, so that it holds something. */
const rim = (s, a, b, yaw, dx, dz, high) => { const x = s.x + dx, z = s.z + dz, l = [[1.02, high], [1.42, 0.02]].map(([k, up]) => round(x, z, a * k, b * k, yaw).map(([X, Z]) => [X, Z, r3(plane(s.q, X, Z) + up)])); for (let i = 0; i < 14; i++) { const j = (i + 1) % 14; t.floor([l[1][i], l[1][j], l[0][j]], 'grass', { thick: 0.04 }); t.floor([l[1][i], l[0][j], l[0][i]], 'grass', { thick: 0.04 }); } };
/** A hollow the ground itself has: its rim swells up by three centimetres, inside it goes down by fifteen, and so do the feet. The slab it lies in gets a hole for it (`pierce`, at the end),
 *  and over it lies its skin, a finger higher: the wet line inside the rim and the pressed grass. What one sees of it is a rounder mesh of the same shape (art/hollow.py); the floors here are for the feet. `dx` and `dz` move it away from the middle of the slab. */
const RINGS = [[1.7, 0], [1.08, 0.026], [0.95, 0.008], [0.72, -0.093], [0.5, -0.13]], AROUND = 12, holes = new Map(); t.data.lays = [];
const fine = (n) => Math.round(n * 1e6) / 1e6, laid = (p, more) => t.data.floors.push({ p: p.map((q) => q.map(fine)), look: 'grass', ...more }), slopes = (q, x, z) => [plane(q, x + 1, z) - plane(q, x, z), plane(q, x, z + 1) - plane(q, x, z)];
const bed = (s, a, b, yaw, dx = 0, dz = 0) => {
  const x = s.x + dx, z = s.z + dz, hole = round(x, z, a * 1.6, b * 1.6, yaw, 24).map(([X, Z]) => [X, Z, fine(plane(s.q, X, Z))]), rings = RINGS.map(([k, up]) => round(x, z, a * k, b * k, yaw, AROUND).map(([X, Z]) => [X, Z, fine(plane(s.q, X, Z) + up)])), [gx, gz] = slopes(s.q, x, z), c = Math.cos(yaw / 57.29578), n = Math.sin(yaw / 57.29578);
  for (const [X, Z] of rings[0]) if (under(X, Z) !== s.q) throw new Error(`the hollow at ${r3(x)}, ${r3(z)} reaches beyond its slab`);
  if (!holes.has(s.q)) holes.set(s.q, []); holes.get(s.q).push(hole);
  for (let k = 1; k < rings.length; k++) for (let i = 0; i < AROUND; i++) { const j = (i + 1) % AROUND; laid([rings[k - 1][i], rings[k - 1][j], rings[k][j], rings[k][i]], { thick: 0.05, felt: true }); } laid(rings.at(-1), { thick: 0.05, felt: true });
  // First tipped forward and to the side as the slab leans along and across it, then turned.
  for (const model of ['p-lair', 'p-pressed']) t.data.lays.push({ model, at: [x, plane(s.q, x, z), z].map(r3), turn: [r3(-Math.atan(gx * n + gz * c) * 57.29578), r3(yaw), r3(Math.atan(gx * c - gz * n) * 57.29578)], size: [a, 1, b] });
  return [r3(x), r3(plane(s.q, x, z) - 0.13), r3(z)];
};
/** Cuts the holes: each is joined to the outline by a slit, and what is left is cut off ear by ear. All pieces lie in the plane of the slab. */
const pierce = () => {
  const area2 = (l) => l.reduce((n, p, i) => { const q = l[(i + 1) % l.length]; return n + p[0] * q[1] - q[0] * p[1]; }, 0), side = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  const cuts = (a, b, c, d) => side(a, b, c) * side(a, b, d) < -1e-12 && side(c, d, a) * side(c, d, b) < -1e-12;
  for (const [q, list] of holes) {
    let l = area2(q) > 0 ? [...q] : [...q].reverse(); const left = list.map((h) => (area2(h) < 0 ? h : [...h].reverse()));
    while (left.length) {
      let best = null; for (const [n, h] of left.entries()) for (const [i, p] of h.entries()) for (const [j, o] of l.entries()) {
        const d = Math.hypot(p[0] - o[0], p[1] - o[1]); if (best && d >= best.d || [l, ...left].some((r) => r.some((u, k) => cuts(p, o, u, r[(k + 1) % r.length])))) continue; best = { d, n, i, j };
      }
      const h = left.splice(best.n, 1)[0]; l = [...l.slice(0, best.j + 1), ...h.slice(best.i), ...h.slice(0, best.i + 1), ...l.slice(best.j)];
    }
    const out = [], inside = (a, b, c, p) => side(a, b, p) >= 0 && side(b, c, p) >= 0 && side(c, a, p) >= 0, same = (a, b) => a[0] === b[0] && a[1] === b[1];
    while (l.length > 3) {
      // Of all ears the one that is least of a splinter.
      let best = null; for (let i = 0; i < l.length; i++) {
        const a = l[(i + l.length - 1) % l.length], b = l[i], c = l[(i + 1) % l.length], w = side(a, b, c); if (w < 1e-6 || l.some((p) => !same(p, a) && !same(p, b) && !same(p, c) && inside(a, b, c, p))) continue;
        const k = w / Math.max(Math.hypot(a[0] - b[0], a[1] - b[1]), Math.hypot(b[0] - c[0], b[1] - c[1]), Math.hypot(c[0] - a[0], c[1] - a[1])) ** 2; if (!best || k > best.k) best = { k, i, t: [a, b, c] };
      }
      if (!best) throw new Error('no ear left near ' + l[0]); out.push(best.t); l.splice(best.i, 1);
    }
    out.push(l); const sum = out.reduce((n, p) => n + Math.abs(area2(p)), 0), want = Math.abs(area2(q)) - list.reduce((n, h) => n + Math.abs(area2(h)), 0); if (Math.abs(sum - want) > 1e-3) throw new Error(`a slab was cut wrongly: ${sum} for ${want}`);
    const n = tris.indexOf(q), { look } = t.data.floors[n]; for (const [i, p] of out.entries()) { const f = { p: p.map((c) => c.map(fine)), look, thick: 1 }; if (i) t.data.floors.push(f); else t.data.floors[n] = f; }
  }
};
/** A tuft: a few blades that lean apart. One walks through it. */
const tuft = (x, z, high = 0.3) => { const y = top(x, z); for (let i = 0; i < 5; i++) { const a = i * 2.4 + x, r = 0.07 + (i % 3) * 0.05, X = x + Math.sin(a) * r, Z = z + Math.cos(a) * r; block(r3(X - 0.02), r3(Z - 0.03), r3(X + 0.02), r3(Z + 0.03), r3(y - 0.02), r3(high * (0.6 + (i % 3) * 0.2)), 'blade'); } };
/** The hollow of somebody who has been beaten: full, and grown over. Till then it lies there empty. */
const mound = (mark, x, z, a, b, yaw, high = 0.85, [lx, lz] = [0, 0]) => {
  const s = snug(x, z), at = hollow(s, a, b, yaw, 0, 0, { when: ['!' + mark] }), ring = round(s.x, s.z, a * 1.25, b * 1.25, yaw).map(([X, Z]) => [X, Z, r3(plane(s.q, X, Z) - 0.1)]), crest = round(s.x, s.z, a * 0.5, b * 0.5, yaw).map(([X, Z]) => [X, Z, r3(plane(s.q, s.x, s.z) + high + (X - s.x) * lx + (Z - s.z) * lz)]);
  // Its flanks: each is halved, so that every slab is even.
  for (let i = 0; i < 14; i++) { const j = (i + 1) % 14; t.floor([ring[i], ring[j], crest[j]], 'grass', { thick: 0.3, when: [mark] }); t.floor([ring[i], crest[j], crest[i]], 'grass', { thick: 0.3, when: [mark] }); }
  t.floor(crest, 'grass', { thick: 0.3, when: [mark] }); return at;
};

// ───── The water: so shallow that it hides nothing, and it shows nobody.
t.floor(round(...LAKE, LAKE[2], 0, 24).map(([X, Z]) => [X, Z, POOL]), 'water', { thick: 0.1 });

// ───── Its sides: banks of earth that go up into the white. At the brow the bank is low: there one can look down, and let go.
for (const side of [0, SIDES]) for (let i = 0; i + 1 < net.length; i++) {
  const a = net[i][side], b = net[i + 1][side], y = Math.min(a[2], b[2]), l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = (b[0] - a[0]) / l * 0.3, v = (b[1] - a[1]) / l * 0.3;
  t.data.walls.push({ a: [r3(a[0] - u), r3(a[1] - v)], b: [r3(b[0] + u), r3(b[1] + v)], y0: r3(y - 4), y1: r3(Math.max(a[2], b[2]) + 5.5 + 1.8 * Math.sin(i * 1.3 + side)), t: 1.6, look: 'earth' });
}
{ const a = net[0][0], b = net[0][SIDES], c = net.at(-1)[0], d = net.at(-1)[SIDES]; wall(a[0], a[1], b[0], b[1], -214, 214 - 206.75, EARTH); wall(c[0], c[1], d[0], d[1], -214, 214 - 206.75, { look: 'earth', t: 0.8 }); }

// ───── 1. Out of the shaft under the great pan: brick, then clay, then roots, then nothing at all.
t.floor(round(-4, -208, 6.4, 6.4, 0).map(([x, z]) => [x, z, DOWN]), 'grass', { thick: 1.4 });
{
  const [x, z] = [-4, -208], R = 5.4; for (const [y0, y1, look] of [[-70, 0.9, 'shaft'], [-140, -70, 'earth'], [-201, -140, 'cliff']]) for (const [a, b, c, d] of [[-R, -R, R, -R], [-R, R, R, R], [-R, -R, -R, R], [R, -R, R, R]]) wall(x + a, z + b, x + c, z + d, y0, y1 - y0, { look, t: 0.8 });
  for (const [a, b, w, y] of [[-7, -4, 0.7, -206], [6.6, 5, 0.5, -207.4], [2, -8, 0.4, -205]]) block(x + a - w, z + b - w, x + a + w, z + b + w, y, 40, 'beam');
  // Where the clay ends its own thin roots hang down.
  for (const [a, b, yaw] of [[-5.3, -2.6, 20], [-5.4, 1.9, 200], [5.4, 0.4, 95], [5.3, -4, 310], [-1.7, 5.4, 150], [2.8, 5.3, 40], [0.6, -5.4, 260]]) t.prop('p-root-fine', x + a, -201, z + b, yaw);
}
const first = snug(-34, -236); sign('look-hollows', ...bed(first, 0.8, 1.2, 40), 220); for (const [a, b, yaw, lean] of [[0.3, -2.1, 20, 6]]) { const [x, y, z] = P(first.x + a, first.z + b); t.prop('p-find-scrap', x, y, z, yaw, 1, lean); }
// Grass has come up at the edge of it, as it does where nobody steps.
for (const [k, a, b, yaw, size] of [['a', -0.7, 1.75, 70, 1.5], ['a', -0.42, 1.95, 110, 1.3], ['b', -0.95, 1.5, 40, 1.4], ['a', -1.02, 1.92, 85, 1.2], ['b', 1.45, -0.7, 200, 1.5], ['a', 1.62, -0.42, 165, 1.4], ['b', 1.75, -0.95, 230, 1.3]]) { const [x, y, z] = P(r3(first.x + a), r3(first.z + b)); t.prop('p-tuft-' + k, x, y, z, yaw, size); }

// ───── 2. The meadow, and the only lamp.
t.rest('meadow', ...P(-112, -238), 60, [...P(-113.4, -238.9), 40]); t.prop('p-lampfoot', ...P(-112, -238), 60); item('crumbs-1', 'crumb', ...P(-98, -268), { count: 6 });

// ───── 3. Scattered, each lying its own way: whose they are one has to find out.
sign('look-pairbed', ...hollow(snug(-126, -208), 0.62, 1.05, 100, -1.15, 0.1), 180); hollow(snug(-126, -208), 0.62, 1.05, 80, 1.15, -0.1);
// One of the two lay deeper; and between them runs a narrow furrow.
{ const s = snug(-126, -208); rim(s, 0.62, 1.05, 100, -1.15, 0.1, 0.13); t.floor([[-0.06, -0.85], [0.07, -0.8], [0.05, 0.9], [-0.08, 0.85]].map(([a, b]) => [r3(s.x + a), r3(s.z + b), r3(plane(s.q, s.x + a, s.z + b) + 0.035)]), 'mud', { thick: 0.03 }); }
{ const s = snug(-155, -180); for (const k of [30, 95, 160, 225]) hollow(s, 0.4, 0.55, k, Math.sin(k / 57.3) * 1.75, Math.cos(k / 57.3) * 1.75); /* round a table that is not there; one place is left */ }
sign('look-sweptbed', ...hollow(snug(-150, -150), 0.7, 1.1, 0), 90); hollow(snug(-126, -160), 0.6, 1.3, 47);
{ const s = snug(-137, -186), at = hollow(s, 0.8, 1.25, 300); foe('rest-1', 'unsettled', ...at, 300); } item('green-leaf', 'green-leaf', ...P(-152, -148.4)); item('farewell', 'farewell', ...P(-116, -158));

// ───── 4. The water. Three who went in as far as the waist. Before the last one the spade stands, just out of its use and within its reach.
foe('plant-1', 'planted', ...P(-118, -104), 200); foe('plant-2', 'planted', ...P(-142, -80), 110); foe('plant-3', 'planted', ...P(-118, -58), 230); item('spade', 'spade', ...P(-120.2, -59.8)); for (const [x, z, h] of [[-120.75, -59.5, 0.34], [-119.7, -59.3, 0.3], [-120.5, -60.4, 0.32], [-119.6, -60.2, 0.36], [-121.2, -60.1, 0.28]]) tuft(x, z, h);

// ───── 5. The knolls. Whom he has beaten lies here, one behind each.
mound('field-household', -132, -28, 1.7, 1.9, 20, 1.1); mound('pillar-straightener', -104, -12, 0.8, 2.1, 95); mound('low-bearer', -80, 6, 1.3, 1.6, 330, 1); mound('high-gatherer', -52, 4, 1.0, 1.7, 250);
foe('rest-2', 'unsettled', ...hollow(snug(-92, -22), 0.7, 1.1, 140), 140); item('crumbs-2', 'crumb', ...P(-66, 26), { count: 8 });

// ───── 6. The foot of the pillar, stone, let into the mud. The door gives from this side; behind it a passage with two bends.
{
  const y = -217, H = 60, R = 14; t.walls(-R, -R, R, R, y - 3, H, { look: 'shaft', t: 1.4, gaps: { w: [[-11.5, -8.5, 6.4]] } });
  // The passage lies in its middle: floor at the height of the mud before the door.
  const Y = r3(top(-15.6, -10) + 0.12), dx = -13.3 - 14, dz = 2.5; berth(t, dx, Y + 60, dz, 'w'); t.data.joins = [{ id: 'mud-rootporch', to: 'low', at: 'low-rootporch', ...line(dx, Y + 60, dz) }]; pad(-15.4, -11.9, -13.3, -8.1, Y, 'stone', { thick: 2 });
  for (const [a, b, w, d] of [[-15.2, -2, 0.7, 2.2], [-15.6, 7, 0.8, 1.4], [6, -15.4, 1.8, 0.8], [15.4, 4, 0.8, 2.4], [-3, 15.4, 2, 0.8]]) block(a - w, b - d, a + w, b + d, -222, 16, 'rock');
  // Round its foot lie the first stones, rough, half sunk, each turned a little otherwise, with room between them here and there.
  for (const [side, l] of [[270, [-5.2, -0.9, 3.8, 9.6, 13.7]], [0, [-12.4, -8.1, -2.6, 2.1, 9.3]], [90, [-13, -7.4, -3, 1.6, 8.8]], [180, [-13.6, -6.9, -2.2, 3.1, 12.2]]]) for (const [n, u] of l.entries()) {
    const a = side / 57.29578, d = 15.75 + 0.35 * Math.sin(u * 2.1 + side), x = r3(Math.sin(a) * d + Math.cos(a) * u), z = r3(Math.cos(a) * d - Math.sin(a) * u), g = [[1.6, 0], [-1.6, 0], [0, 1], [0, -1]].map(([p, q]) => (under(x + p, z + q) ? top(x + p, z + q) : null)); if (g.includes(null)) continue;
    const Y = r3(Math.min(...g) - 0.1 - 0.25 * (n % 3)), yaw = side + 11 * Math.sin(u * 3.7 + side); t.prop('p-footstone', x, Y, z, r3(yaw)); t.body(x, Y - 0.4, z, yaw, 3.9, -1.2, 1.2, 1.85);
  }
  sight([-34, top(-34, 0) + 1.7, 0], [-15.8, -195, 0], 'the foot of the pillar, from the knolls');
}
foe('rest-3', 'unsettled', ...hollow(snug(-22, -16), 0.7, 1.1, 20), 20); foe('rest-4', 'unsettled', ...hollow(snug(22, -24), 0.7, 1.1, 250), 250);

// ───── 7. Under the pit. The broad one, and close beside it one that would not hold a cup of water.
{
  const s = snug(-14, -106), wide = mound('gate-swallower', -14, -106, 1.5, 1.5, 15, 0.9, /* higher towards the small one: it keeps the wind off */ [0.3, 0.14]); t.data.signs.push({ id: 'look-wide', at: wide, yaw: 60, when: ['!gate-swallower'] }, { id: 'look-widefull', at: wide, yaw: 60, when: ['gate-swallower'] });
  const n = snug(s.x + 3.4, s.z + 1.6); sign('look-yours', ...hollow(n, 0.35, 0.8, 15), 60); item('flask-better', 'flask-better', ...P(s.x - 2.6, s.z - 1));
}
{
  // The shaft: a chimney of clay, open below. Foot holes, a ledge half way, foot holes, and through its wall a passage that comes out in the pit.
  const x = 10.5, z = -114, y = top(x, z), L = r3(y + 12), T = r3(y + 24), W = 2.2, CLAY = { look: 'earth', t: 0.8 };
  wall(x - W, z - W, x + W, z - W, y - 2, 36, CLAY); wall(x - W, z + W, x + W, z + W, y - 2, 36, CLAY); wall(x - W, z - W, x - W, z + W, y, 34, { ...CLAY, gaps: [[1, 3.6, 3.6]] }); /* the ground falls away before it */ wall(x - W, z - W, x - W, z - W + 1, y - 2, 2, CLAY); wall(x - W, z - W + 3.6, x - W, z + W, y - 2, 2, CLAY);
  wall(x + W, z - W, x + W, z + W, y - 2, 26, CLAY); wall(x + W, z - W, x + W, z + W, T, 10, { ...CLAY, gaps: [[0.4, 2.2, 3.2]] });
  pad(x - W, z - W, x + W, z - 0.4, L, 'earth', { thick: 0.5 }); wall(x - W, z - 0.8, x + W, z - 0.8, y - 1, 12.6, CLAY); ladder('shaft-1', [x - 0.6, y, z + 0.1], [x - 0.6, L, z - 1.3], 180, { look: 'holes' }); /* a lip, so that nobody steps off it backwards; and trodden clay under the second row of holes */ wall(x - 0.05, z - 0.42, x + W, z - 0.42, L - 0.1, 0.52, { look: 'earth', t: 0.24 }); pad(x + W - 1.5, z - 1.65, x + W - 0.4, z - 0.6, L + 0.012, 'mud', { thick: 0.03 });
  item('flask-more', 'flask-more', x - 1.45, L, z - 1.5);
  const dx = x + W + 0.4 - 14, dz = z - 1.1 + 12.5; ladder('shaft-2', [x + W - 0.9, L, z - 1.1], [x + W + 0.5, T, z - 1.1], 90, { look: 'holes' });
  pad(x + W - 0.4, z - W, x + W + 0.4, z, T, 'earth', { thick: 1 }); berth(t, dx, T + 60, dz, 'w'); t.data.joins.push({ id: 'mud-pitporch', to: 'gate', at: 'gate-mudporch', ...line(dx, T + 60, dz) });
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
    const s = some(i + 0.7); tuft(x, z, 0.24 + s * 0.2); if (s > 0.4) tuft(r3(x + 0.45), r3(z + 0.3 - s), 0.2 + s * 0.12);
  }
  // Those who came too early dug for themselves. Beside each of their hollows lies what they took out, and nothing has grown on it.
  for (const [n, a, d] of [['rest-1', 1.1, 1.75], ['rest-2', 2.4, 1.7], ['rest-3', 4.3, 1.7], ['rest-4', 5.6, 1.7]]) {
    const at = t.data.foes.find((q) => q.id === 'mud-' + n).at, x = at[0] + Math.sin(a) * d, z = at[2] + Math.cos(a) * d, l = round(x, z, 0.5, 0.75, a * 57).map(([X, Z]) => [X, Z, r3(top(X, Z) + 0.01)]), c = [r3(x + 0.08), r3(z - 0.05), r3(top(x, z) + 0.24)];
    for (let i = 0; i < 14; i++) t.floor([l[i], l[(i + 1) % 14], c], 'mud', { thick: 0.04 });
  }
}
sight([6, top(6, -174) + 1.7, -174], [-6, -208.6, -206], 'where one came down, from the brow');
t.data.ways = [{ to: 'gate', at: [-4, -210.4, -208] }]; // Where one stands down here: from it the scale is brought, or it neither lies there nor ever rises again.
// Where the water ends the ground is wet: a line along every shore, darkest at its edge.
for (const q of tris) if (q.some((c) => c[2] < POOL) && q.some((c) => c[2] >= POOL) && Math.hypot(q[0][0] - LAKE[0], q[0][1] - LAKE[1]) < LAKE[2] * 1.4) {
  let [a, b] = [0, 1, 2].flatMap((k) => { const p = q[k], o = q[(k + 1) % 3], m = (POOL - p[2]) / (o[2] - p[2]); return (p[2] < POOL) === (o[2] < POOL) ? [] : [[p[0] + (o[0] - p[0]) * m, p[1] + (o[1] - p[1]) * m]]; });
  const [gx, gz] = slopes(q, a[0], a[1]), g = Math.hypot(gx, gz), long = Math.hypot(b[0] - a[0], b[1] - a[1]); if (long < 0.3) continue; if ((b[0] - a[0]) * gz - (b[1] - a[1]) * gx < 0) [a, b] = [b, a];
  // Strokes of a brush that reach into each other, no two alike: x along the shore, z up out of the water; `yaw` is the way z looks.
  const ux = gx / g, uz = gz / g, n = Math.max(1, Math.round(long / 2)), dx = (b[0] - a[0]) / long, dz = (b[1] - a[1]) / long; for (let k = 0; k < n; k++) { const s = Math.sin(a[0] * 7 + k * 2.3), d = long * k / n - 0.4, o = 0.14 + 0.06 * s, p = [a[0] + dx * d - ux * o, a[1] + dz * d - uz * o]; t.data.lays.push({ model: 'p-shore', at: [p[0], Math.max(plane(q, ...p), POOL) + 0.012, p[1]].map(r3), turn: [r3(-Math.atan(g) * 57.29578), r3(Math.atan2(ux, uz) * 57.29578), 0], size: [r3(long / n + 0.8), 1, r3(0.75 + 0.15 * s)] }); }
}
pierce();
t.soffits();
export default t.data;
