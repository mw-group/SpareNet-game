// Walks all of content/areas.ts without a picture: node map/check-map.mjs [draw]
// From the start it floods every place a body can walk, climb, ride or safely drop to, by the same ground the game uses,
// opens each door and sets going each ladder and lift from the side it is reached, and repeats until nothing new opens.
// Then: everything placed must have been reached and stand well; from every place there must be a way to a lamp that asks
// for no weight; what is said to be seen must be seen. With "draw" it writes docs/map-gate.svg.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { Land } = await import('./ground.ts');
// AREAS=file looks at another file than the one of the game (map/make-areas.mjs with OUT).
const { default: WHOLE } = await import(process.env.AREAS ?? '../content/areas.ts'), { asOf } = await import('../borders.ts');
/** The world as it stands at one step of the scale (STEP), with these marks in the save (MARKS=shop-a-1,shop-a-2). */
const AREAS = WHOLE.filter((a) => !a.when || a.when.includes(Number(process.env.STEP ?? 1))).map((a) => asOf(a, { step: Number(process.env.STEP ?? 1), done: (process.env.MARKS ?? '').split(',').filter(Boolean) }));
/** Doors that are opened only from an area that is not made. */
const SHUT = AREAS.some((a) => a.id === 'foundry') ? [] : ['pillar-eastdoor'];
const { default: ITEMS } = await import('../content/items.ts').catch(() => ({ default: null }));
const { default: PLACES } = await import('../content/places.ts').catch(() => ({ default: null }));

const R = 0.35, G = 0.5, SAFE = 4, EVERY = Number(process.env.EYES ?? 3.5);
let bad = 0;
const fault = (s) => { bad++; console.log('BAD ', s); };
const all = (key) => AREAS.flatMap((a) => a[key] ?? []);
const land = new Land(AREAS), start = AREAS.find((a) => a.start)?.start.slice(0, 3);
/** An area whose way in is not built yet is entered at its first lamp. */
const WAITING = { field: 'pillar', high: 'field' }, starts = [...(start ? [start] : [[AREAS[0].rests[0].at[0], AREAS[0].rests[0].at[1], AREAS[0].rests[0].at[2] + 1]]), ...AREAS.filter((a) => start && WAITING[a.id] && !AREAS.some((b) => b.id === WAITING[a.id])).map((a) => [a.rests[0].at[0], a.rests[0].at[1], a.rests[0].at[2] + 1])];
const key = (i, j, y) => `${i},${j},${Math.round(y * 2)}`;

/** Everything reachable from the given points with the doors as they stand. Keeps from where each place can be left. */
function flood(from, ways) {
  const seen = new Map(), queue = [];
  const push = (i, j, y, by) => {
    const k = key(i, j, y), old = seen.get(k);
    if (old) { if (by) old.back.push(by); return; }
    seen.set(k, { i, j, y, back: by ? [by] : [], far: by ? seen.get(by).far + G : 0 }); queue.push(k);
  };
  const near = ([x, y, z]) => {
    // The free crossing of the grid nearest to a point that need not lie on it.
    let best = null, d = 9;
    for (let u = -2; u <= 2; u++) for (let v = -2; v <= 2; v++) {
      const i = Math.round(x / G) + u, j = Math.round(z / G) + v, g = land.floorAt(i * G, j * G, y + 0.2), q = Math.hypot(i * G - x, j * G - z);
      if (g !== null && Math.abs(g - y) < 0.7 && q < d && !land.blocked(i * G, j * G, g, R)) { d = q; best = [i, j, g]; }
    }
    return best;
  };
  for (const p of from) { const n = near(p); if (n) push(...n, null); }
  const jumps = new Map();
  for (const [a, b] of ways) { const p = near(a), q = near(b); if (p && q) { const k = key(...p); jumps.set(k, [...(jumps.get(k) ?? []), q]); } }
  for (let n = 0; n < queue.length; n++) {
    const k = queue[n], { i, j, y } = seen.get(k);
    for (const q of jumps.get(k) ?? []) push(...q, k);
    for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
      const x = (i + u) * G, z = (j + v) * G;
      const to = land.move(i * G, j * G, y, u * G, v * G, R);
      if (Math.hypot(to.x - x, to.z - z) > 0.02) continue;
      const g = land.floorAt(x, z, y);
      if (g === null || y - g > SAFE || land.blocked(x, z, g, R)) continue;
      push(i + u, j + v, g, k);
    }
  }
  return { seen, near };
}
const at = (f, [x, y, z], far = 1.2) => {
  let best = null;
  const n = Math.ceil(far / G);
  for (let u = -n; u <= n; u++) for (let v = -n; v <= n; v++) for (const d of [0, -0.5, 0.5]) { const s = f.seen.get(key(Math.round(x / G) + u, Math.round(z / G) + v, y + d)); if (s && (best === null || s.far < best)) best = s.far; }
  return best;
};

const links = all('links'), doors = all('doors'), opened = new Set(), going = new Set(), log = [];
/** The ways that are not walked. `laden`: whether one weighs enough for the hoists that ask for it. */
const ways = (laden) => [...links.filter((l) => going.has(l.id)).flatMap((l) => [[l.low, l.high], ...(l.needs && !l.floats && !laden ? [] : [[l.high, l.low]])]), ...berths, ...sinks];
/** From the middle of a berth to the middle of the one it leads to, and down through floors that break under a great one. */
const middle = (j) => [(j.a[0] + j.b[0]) / 2, j.y0, (j.a[1] + j.b[1]) / 2], berths = all('joins').flatMap((j) => { const to = all('joins').find((q) => q.id === j.at); return to ? [[middle(j), middle(to)]] : []; });
const sinks = AREAS.some((a) => a.id === 'low') ? [[[300, -106, 6], [300, -111, 6]], [[300, -111, 6], [300, -116, 6]]] : [];
/** Where the thing that opens a door is had: it lies there, or who holds it stands there. */
const keys = (item) => [...all('items').filter((i) => i.item === item).map((i) => i.at), ...all('rooms').filter((r) => r.gives === item).flatMap((r) => all('foes').filter((q) => q.kind === r.boss).map((q) => q.at))];
let f = flood(starts, ways(true));
const first = f;
for (let round = 0; round < 40; round++) {
  let more = false;
  for (const d of doors) {
    if (opened.has(d.id) || (d.key && !keys(d.key).some((p) => at(f, p, 2) !== null))) continue;
    if (d.side ? at(f, d.side) !== null : at(f, d.at, 2) !== null) { opened.add(d.id); land.open(d.id); log.push('door ' + d.id); more = true; }
  }
  for (const l of links) {
    if (going.has(l.id)) continue;
    const a = at(f, l.low) !== null, b = at(f, l.high) !== null;
    if (l.first ? (l.first === 'low' ? a : b) : a || b) { going.add(l.id); log.push(l.kind + ' ' + l.id); more = true; }
  }
  if (!more) break;
  f = flood(starts, ways(true));
}
console.log('order in which the ways open:', log.join(', '));

const need = (what, p, far) => { if (at(f, p, far) === null) fault(`not reached: ${what} at ${p}`); };
/** A person with a body of their own stands in that, and in nothing else. */
const own = (o) => all('walls').some((w) => w.look === 'unseen' && Math.hypot((w.a[0] + w.b[0]) / 2 - o.at[0], (w.a[1] + w.b[1]) / 2 - o.at[2]) < 0.5);
for (const [what, far] of [['rests', 1.8], ['foes', 1], ['items', 1.2], ['people', 2], ['signs', 1.8]]) for (const o of all(what)) {
  need(`${what} ${o.id}`, o.at, far);
  const g = land.floorAt(o.at[0], o.at[2], o.at[1] + 0.2);
  if (g === null || Math.abs(g - o.at[1]) > 0.05) fault(`${o.id} does not stand on the ground (${g} there, ${o.at[1]} said)`);
  if (what !== 'signs' && what !== 'rests' && !(what === 'people' && own(o)) && land.blocked(o.at[0], o.at[2], o.at[1], what === 'foes' && o.kind !== 'listener' /* grown into the wall */ ? 0.4 : 0.09)) fault(`${o.id} stands in something`);
}
for (const p of all('foes').flatMap((o) => (o.patrol ?? []).map((q) => [o.id, q]))) need('round of ' + p[0], p[1]);
for (const l of links) if (!going.has(l.id)) fault('never set going: ' + l.id); else for (const p of [l.low, l.high]) need(l.id, p);
for (const d of doors) if (!opened.has(d.id) && (d.id !== 'gate-pitdoor' || AREAS.length > 1) && !SHUT.includes(d.id)) fault('never opened: ' + d.id);
const ids = AREAS.flatMap((a) => ['rests', 'foes', 'items', 'people', 'doors', 'links', 'rooms'].flatMap((k) => a[k].map((o) => o.id)));
for (const id of ids) if (ids.indexOf(id) !== ids.lastIndexOf(id)) fault('used twice: ' + id);
if (ITEMS) for (const i of all('items')) if (!(i.item in ITEMS)) fault('no text for the thing ' + i.item);
if (PLACES) for (const s of all('signs')) if (!(s.id in PLACES)) fault('no text for ' + s.id);

// No crack between two floors: ground, then nothing, then ground of the same height again within a step, and no wall in it.
{
  const cracks = new Set();
  for (const { i, j, y } of f.seen.values()) for (const [u, v] of [[1, 0], [0, 1]]) {
    let gone = false, from = 0;
    for (let d = 0; d <= 1.2; d += 0.05) {
      const x = i * G + u * d, z = j * G + v * d, g = land.floorAt(x, z, y);
      if (land.blocked(x, z, y, 0.05)) break;
      if (g === null || y - g > SAFE) { if (!gone) from = d; gone = true; } else if (gone) { if (Math.abs(g - y) < 0.7) cracks.add(`${(i * G + u * from).toFixed(1)}, ${y.toFixed(1)}, ${(j * G + v * from).toFixed(1)}`); break; }
    }
  }
  if (cracks.size) fault(`cracks in the ground, ${cracks.size} places, such as ${[...cracks].slice(0, 6).join(' | ')}`);
}

// A ladder leans on something as high as it is, half a metre behind it at most, and ends on ground.
/** Whether a wall stands within r of x, z at the height y. `more`: so much higher do walls of rock reach under a slope. */
const wallAt = (x, z, y, r, more = 0) => all('walls').some((w) => {
  if (w.door || w.look === 'unseen' || w.look === 'rail' || w.y0 > y || w.y1 + (w.look === 'cliff' ? more : 0) < y) return false;
  const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz), u = ((x - w.a[0]) * dx + (z - w.a[1]) * dz) / l, v = ((z - w.a[1]) * dx - (x - w.a[0]) * dz) / l;
  return Math.hypot(Math.max(0, -u, u - l), Math.max(0, Math.abs(v) - w.t / 2)) <= r;
});
for (const l of links.filter((q) => q.kind === 'ladder')) {
  const s = Math.sin(l.yaw / 57.29578), c = Math.cos(l.yaw / 57.29578), bare = [];
  for (let y = l.low[1] + 0.3; y < l.high[1] - 1.2; y += 0.5) if (!wallAt(l.low[0] + s * 0.3, l.low[2] + c * 0.3, y, 0.3)) bare.push(y.toFixed(1));
  if (bare.length) fault(`${l.id} hangs in the air at ${bare[0]} to ${bare[bare.length - 1]}`);
  // From the edge it leans on to where one steps off there is ground all the way.
  let gap = 0; const far = Math.hypot(l.high[0] - l.low[0], l.high[2] - l.low[2]);
  for (let d = 0; d <= far; d += 0.1) { const g = land.floorAt(l.low[0] + (l.high[0] - l.low[0]) * d / far, l.low[2] + (l.high[2] - l.low[2]) * d / far, l.high[1] + 0.2); if (g === null || Math.abs(g - l.high[1]) > 0.2) gap = d; else break; }
  if (gap > 1.2) fault(`${l.id} ends ${gap.toFixed(1)} m before the edge`);
}

/** Whether a slab is let into the wall of a shaft along one of its sides: it hangs there, and one may see it from below. */
const hung = (q) => q.p.some(([ax, az, ay], e) => { const [bx, bz, by] = q.p[(e + 1) % q.p.length]; return [0.2, 0.5, 0.8].every((u) => all('walls').some((w) => { if (w.look !== 'shaft') return false; const x = ax + (bx - ax) * u, z = az + (bz - az) * u, y = ay + (by - ay) * u - 0.4, dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz), a = ((x - w.a[0]) * dx + (z - w.a[1]) * dz) / l, c = ((z - w.a[1]) * dx - (x - w.a[0]) * dz) / l; return w.y0 < y && w.y1 > y && a > 0 && a < l && Math.abs(c) < w.t / 2 + 0.1; })); });

// Ground of stone or rock is no board: wherever one can see its side, there is a wall from its lower edge down to the next ground.
{
  const HEAVY = ['stone', 'rock', 'steps', 'tiles', 'mud', 'earth'], DEEP = 14, eyes = [], took = new Set(), open = new Map();
  for (const { i, j, y } of f.seen.values()) { const k = `${Math.round(i * G / EVERY)},${Math.round(j * G / EVERY)},${Math.round(y / 2)}`; if (!took.has(k)) { took.add(k); eyes.push({ x: i * G, y: y + 1.9, z: j * G }); } }
  // SPOTS=file keeps the eyes for whoever wants to look through them.
  if (process.env.SPOTS) writeFileSync(process.env.SPOTS, JSON.stringify(eyes));
  // WAYS=1: only the ways are asked for, not what the land looks like from below.
  if (process.env.WAYS) eyes.length = 0;
  /** Other areas are drawn only where `sees` names them. */
  const home = new Map(AREAS.flatMap((a) => a.floors.map((f) => [f, a]))), sees = (o, q) => { const a = home.get(land.under(o.x, o.z, o.y - 1.8)?.floor), b = home.get(q); return !a || a === b || !(a.sees ?? b.sees) || !!a.sees?.includes(b.id); };
  for (const q of all('floors')) {
    if (!HEAVY.includes(q.look) || q.bears !== undefined || q.door || hung(q)) continue;
    const thick = q.thick ?? 0.4, mx = q.p.reduce((n, p) => n + p[0], 0) / q.p.length, mz = q.p.reduce((n, p) => n + p[1], 0) / q.p.length;
    q.p.forEach(([ax, az, ay], e) => {
      const [bx, bz, by] = q.p[(e + 1) % q.p.length], l = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.floor(l / 1.5)); let nx = (bz - az) / l, nz = (ax - bx) / l; if (nx * (mx - ax) + nz * (mz - az) > 0) { nx = -nx; nz = -nz; }
      for (let i = 0; i < n; i++) {
        const u = (i + 0.5) / n, x = ax + (bx - ax) * u, z = az + (bz - az) * u, y = ay + (by - ay) * u, more = y - Math.min(ay, by), g = land.floorAt(x + nx * 0.7, z + nz * 0.7, y + 0.1);
        if (g !== null && g > y - thick - 0.3) continue;
        const near = eyes.filter((o) => sees(o, q) && Math.hypot(o.x - x, o.z - z) < 50 && (o.x - x) * nx + (o.z - z) * nz > -1); let tries = 0;
        for (let h = y - thick - 0.3; h > (g ?? y - DEEP) + 0.3 && tries < 5; h -= 1) {
          if (wallAt(x, z, h, 2.2, more)) continue;
          tries++; const spot = { x: x + nx * 0.25, y: h, z: z + nz * 0.25 };
          const from = near.find((o) => (1 - land.ray(o, spot)) * Math.hypot(o.x - x, o.y - h, o.z - z) < 0.1); if (!from) continue;
          const k = `${q.look} ${q.p[0].join('/')} side ${ax},${az} > ${bx},${bz} (y ${ay} > ${by})`, o = open.get(k) ?? [Infinity, -Infinity, 0]; open.set(k, [Math.min(o[0], h), Math.max(o[1], h), o[2] + 1, from]); break;
        }
      }
    });
  }
  for (const [k, [lo, hi, n, e]] of open) fault(`hollow under ${k}: seen from ${lo.toFixed(1)} to ${hi.toFixed(1)}, ${(n * 1.5).toFixed(0)} m of it, by an eye at ${e.x} ${e.y.toFixed(1)} ${e.z}`);
}

// Every slope is walked from below to above and back, from a step before it to a step behind it, as slowly as the most laden
// go: 2.6 m in a second, 60 pictures. A fast foot steps over what stands out of a slope by a hand, a slow one is held by it.
for (const q of all('floors')) {
  const n = q.p.length, high = (e) => (q.p[e][2] + q.p[(e + 1) % n][2]) / 2, es = q.p.map((_, e) => e).sort((a, b) => high(a) - high(b)), lo = es[0], hi = es[n - 1];
  const mx = q.p.reduce((s, p) => s + p[0], 0) / n, mz = q.p.reduce((s, p) => s + p[1], 0) / n;
  // A floor that merely leans is no slope: it may end at a wall. A slide ends in the air.
  if (n !== 4 || high(hi) - high(lo) < 0.8 || (high(hi) - high(lo)) / Math.hypot(...[0, 1].map((k) => q.p[hi][k] + q.p[(hi + 1) % 4][k] - q.p[lo][k] - q.p[(lo + 1) % 4][k])) * 2 < 0.09 || q.look === 'roof' || q.look === 'slide') continue;
  /** A point at u along an edge, 0.7 m out of the slab. */
  const spot = (e, u) => { const a = q.p[e], b = q.p[(e + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]); let nx = (b[1] - a[1]) / l, nz = (a[0] - b[0]) / l; if (nx * (mx - a[0]) + nz * (mz - a[1]) > 0) { nx = -nx; nz = -nz; } return [a[0] + (b[0] - a[0]) * u + nx * 0.7, a[1] + (b[1] - a[1]) * u + nz * 0.7, a[2] + (b[2] - a[2]) * u]; };
  const walk = (from, to) => { let x = from[0], z = from[1], y = land.floorAt(x, z, from[2] + 0.1); if (y === null || Math.abs(y - from[2]) > 0.45 || land.blocked(x, z, y, R)) return false; const l = Math.hypot(to[0] - x, to[1] - z), dx = (to[0] - x) / l * 0.043, dz = (to[1] - z) / l * 0.043; for (let d = 0; d < l; d += 0.043) { ({ x, z } = land.move(x, z, y, dx, dz, R, 0.6)); y = land.floorAt(x, z, y) ?? y; } return Math.hypot(x - to[0], z - to[1]) < 0.4 && Math.abs(y - to[2]) < 0.45; };
  const us = [0.15, 0.3, 0.5, 0.7, 0.85];
  for (const [a, b, way] of [[lo, hi, 'up'], [hi, lo, 'down']]) if (!us.some((u) => walk(spot(a, u), spot(b, 1 - u)))) fault(`a slope one cannot walk ${way}: ${q.look} ${q.p.map((p) => p.join('/')).join(' ')}`);
}

// Slopes: nothing steeper than 40 degrees, every corner in one plane.
for (const q of all('floors')) {
  const [p0, p1, p2] = q.p, ux = p1[0] - p0[0], uz = p1[1] - p0[1], uy = p1[2] - p0[2], vx = p2[0] - p0[0], vz = p2[1] - p0[1], vy = p2[2] - p0[2];
  const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, steep = Math.atan2(Math.hypot(nx, nz), Math.abs(ny)) * 57.3;
  if (steep > 40) fault(`too steep: ${steep.toFixed(0)} degrees at ${p0}`);
  for (const p of q.p) if (Math.abs((p[0] - p0[0]) * nx + (p[2] - p0[2]) * ny + (p[1] - p0[1]) * nz) / Math.hypot(nx, ny, nz) > 0.01) fault('bent floor at ' + p0);
}

// Nobody is ever shut in: with the doors as they were first found and with all open, light, from every place back to a lamp.
// The bridges that can break are broken in the third round, and the far side is looked at too.
const weak = all('floors').filter((q) => q.bears !== undefined);
for (const q of weak) land.fall(q);
const broken = flood([...starts, ...all('people').map((p) => p.at), ...all('items').map((p) => p.at)], ways(true));
land.load(AREAS);
for (const [name, g] of [['at first', first], ['with everything open', f], ['with the bridges broken', broken]]) {
  const light = ways(false), home = new Set(), queue = [];
  const jumps = new Map();
  for (const [a, b] of light) { const p = g.near(a), q = g.near(b); if (p && q) { const k = key(...q); jumps.set(k, [...(jumps.get(k) ?? []), key(...p)]); } }
  const heavy = new Set(links.filter((l) => l.needs && !l.floats).map((l) => { const p = g.near(l.high), q = g.near(l.low); return p && q ? key(...p) + '>' + key(...q) : ''; }));
  for (const r of all('rests')) { const n = g.near([r.at[0], r.at[1], r.at[2] + 0.8]) ?? g.near(r.at); if (n && g.seen.has(key(...n))) { home.add(key(...n)); queue.push(key(...n)); } }
  while (queue.length) { const k = queue.pop(); for (const b of g.seen.get(k)?.back ?? []) if (!home.has(b) && !heavy.has(b + '>' + k)) { home.add(b); queue.push(b); } }
  const lost = [...g.seen.entries()].filter(([k]) => !home.has(k));
  console.log(`${name}: ${g.seen.size} places, ${lost.length} without a way to a lamp`);
  if (name !== 'at first' && lost.length) fault('shut in at ' + lost.slice(0, 4).map(([, s]) => [s.i * G, s.y.toFixed(1), s.j * G]).join('  '));
}

// What is said to be seen.
for (const s of all('sights')) {
  if (s.when && !s.when.includes(Number(process.env.STEP ?? 1))) continue;
  // A picture of what hangs there afar gives way once the thing itself does.
  if (AREAS.some((a) => a.when) && land.ray({ x: s.from[0], y: s.from[1], z: s.from[2] }, { x: s.to[0], y: s.to[1], z: s.to[2] }) > 0.7 && /high city/.test(s.what)) continue;
  const k = land.ray({ x: s.from[0], y: s.from[1], z: s.from[2] }, { x: s.to[0], y: s.to[1], z: s.to[2] });
  if (k < 0.97) fault(`not seen (${(k * 100).toFixed(0)} % of the way): ${s.what}`);
}

// How long the way is, on foot and without a fight; how far the last lamp lies behind the great one.
const metres = (g, p) => Math.round(at(g, p, 2) ?? -1), boss = all('foes').find((q) => q.kind === 'swallower');
console.log('from the pit, metres:', ['gate-lamp', 'gate-lamp2'].map((id) => `${id} ${metres(f, all('rests').find((r) => r.id === id)?.at ?? starts[0])}`).join(', '));
const long = (() => { const l = new Set(going); going.delete('gate-basket'); going.delete('gate-footholes'); const g = flood(starts, ways(true)); for (const x of l) going.add(x); return boss ? metres(g, boss.at) : 0; })();
const lamp = all('rests')[0].at, back = flood([[lamp[0], lamp[1], lamp[2] + 1]], ways(true));
console.log(`to the swallower ${long} m the long way; from the first lamp by the basket ${boss ? metres(back, boss.at) : 0} m (climbing and riding not counted)`);
const kinds = {}; for (const q of all('foes')) kinds[q.kind] = (kinds[q.kind] ?? 0) + 1;
console.log('foes', JSON.stringify(kinds), ' weight lying about', all('items').filter((i) => i.item === 'crumb').reduce((n, i) => n + (i.count ?? 1), 0));

if (process.argv[2] === 'draw') draw();
if (process.argv[2] === 'ends') ends();
console.log(bad ? `BAD  ${bad} faults` : 'ok   everything can be reached, nobody is shut in');
process.exit(bad ? 1 : 0);

/** Every end of a way (node map/check-map.mjs ends): where one can only turn back, and what is to be had, read or seen there. */
function ends() {
  const SHOWN = new Set(['chair', 'chairs', 'wardrobe', 'clock', 'mirror', 'leaf', 'counter', 'shelf', 'lead', 'crate', 'pigs', 'sheet', 'wood']);
  const cells = f.seen, next = new Map([...cells.keys()].map((k) => [k, new Set()]));
  for (const [k, c] of cells) for (const b of c.back) { const q = cells.get(b); if (q && Math.hypot(q.i - c.i, q.j - c.j) < 1.6 && Math.abs(q.y - c.y) < 0.8) { next.get(k).add(b); next.get(b).add(k); } }
  const ball = (k, r) => { const far = new Map([[k, 0]]), l = [k]; for (let n = 0; n < l.length; n++) { const c = cells.get(l[n]), d = far.get(l[n]); if (d >= r) continue; for (const q of next.get(l[n])) if (!far.has(q)) { const e = cells.get(q); far.set(q, d + Math.hypot(e.i - c.i, e.j - c.j) * G); l.push(q); } } return far; };
  const out = links.flatMap((l) => [l.low, l.high]).concat(all('seams').map((s) => s.at ?? [(s.a[0] + s.b[0]) / 2, s.y0 ?? s.y ?? 0, (s.a[1] + s.b[1]) / 2]), all('joins').map(middle), doors.map((d) => d.at), all('rests').map((r) => r.at)).filter(Boolean);
  // The ways one has to go anyhow: from the start to every lamp, door, link and way out. How far an end lies off them is how much of a walk it is for nothing.
  const down = (k) => { const c = cells.get(k); let best = null, far = c.far; for (const q of c.back) { const e = cells.get(q); if (e && e.far < far) { far = e.far; best = q; } } return best; }, main = new Set();
  for (const o of out) { let k = null, d = 2.5; for (const [q, c] of cells) { const e = Math.hypot(c.i * G - o[0], c.j * G - o[2]) + Math.abs(c.y - o[1]); if (e < d) { d = e; k = q; } } while (k && !main.has(k)) { main.add(k); k = down(k); } }
  const off = (k) => { let n = 0, q = k; while (q && !main.has(q)) { const p = down(q); if (p) { const a = cells.get(q), b = cells.get(p); n += Math.hypot((a.i - b.i) * G, (a.j - b.j) * G, a.y - b.y); } q = p; } return n; };
  const list = [];
  for (const [k, c] of cells) {
    if ([...next.get(k)].some((q) => cells.get(q).far > c.far)) continue;
    const at = [c.i * G, c.y, c.j * G], b = ball(k, 9); if ([...b.keys()].some((q) => cells.get(q).far > c.far || (cells.get(q).far === c.far && q < k))) continue;
    const ring = [...b].filter(([, d]) => d >= 8).map(([q]) => q), left = new Set(ring); let parts = 0, wide = 0;
    while (left.size) { const l = [left.values().next().value]; left.delete(l[0]); for (let n = 0; n < l.length; n++) for (const q of next.get(l[n])) if (left.delete(q)) l.push(q); if (l.length > 2) { parts++; wide = Math.max(wide, l.length); } }
    if (parts > 1) continue;
    const by = (o, r = 6) => Math.hypot(o[0] - at[0], o[2] - at[2]) < r && Math.abs(o[1] - at[1]) < 2.5 && [...ball(k, r + 3).keys()].some((q) => { const e = cells.get(q); return Math.hypot(e.i * G - o[0], e.j * G - o[2]) < 1.3 && Math.abs(e.y - o[1]) < 1.6; });
    if (out.some((o) => by(o, 7))) continue;
    const area = AREAS.find((a) => a.floors.some((q) => { const h = land.floorAt(at[0], at[2], at[1] + 0.2); if (h === null) return false; const xs = q.p.map((n) => n[0]), zs = q.p.map((n) => n[1]), ys = q.p.map((n) => n[2]); return at[0] >= Math.min(...xs) && at[0] <= Math.max(...xs) && at[2] >= Math.min(...zs) && at[2] <= Math.max(...zs) && at[1] >= Math.min(...ys) - 0.3 && at[1] <= Math.max(...ys) + 0.3; }))?.id;
    const has = ['items', 'signs', 'people', 'foes'].flatMap((n) => all(n).filter((o) => by(o.at)).map((o) => (n === 'foes' ? 'foe ' : '') + o.id)), props = [...all('props').map((o) => [o.at, o.model]), ...all('walls').filter((w) => SHOWN.has(w.look)).map((w) => [[(w.a[0] + w.b[0]) / 2, w.y0, (w.a[1] + w.b[1]) / 2], w.look])].filter(([o]) => Math.hypot(o[0] - at[0], o[2] - at[2]) < 5.5 && Math.abs(o[1] - at[1]) < 1.5 && land.ray({ x: at[0], y: at[1] + 1.6, z: at[2] }, { x: o[0], y: o[1] + 1.6, z: o[2] }) > 0.85).map(([, n]) => n);
    list.push({ area, at, size: b.size, wide, has, props, way: off(k) });
  }
  for (const e of list.sort((a, b) => String(a.area).localeCompare(b.area) || a.has.length - b.has.length)) console.log(`END ${e.area} ${e.at.map((n) => n.toFixed(1)).join(',')} way ${e.way.toFixed(0)} cells ${e.size} mouth ${e.wide} | ${e.has.join(' ') || 'NOTHING'} | ${[...new Set(e.props)].join(' ')}`);
}

function draw() {
  const k = 6.4, x0 = -68, z1 = -40, w = Math.round(118 * k), h = Math.round(192 * k), X = (x) => ((x - x0) * k).toFixed(1), Y = (z) => ((z1 - z) * k).toFixed(1);
  const shade = (y) => { const t = Math.max(0, Math.min(1, (y + 12) / 38)); return `hsl(202 ${(9 + 5 * (1 - t)).toFixed(0)}% ${(17 + t * 45).toFixed(0)}%)`; };
  const out = [`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" font-family="Hiragino Sans, PingFang SC, Noto Sans CJK SC, sans-serif"><rect width="${w}" height="${h}" fill="#101315"/>`];
  for (const q of all('floors').filter((o) => o.look !== 'roof').sort((a, b) => a.p[0][2] - b.p[0][2])) out.push(`<polygon points="${q.p.map((p) => X(p[0]) + ',' + Y(p[1])).join(' ')}" fill="${shade(q.p.reduce((n, p) => n + p[2], 0) / q.p.length)}" ${q.look === 'steps' ? 'stroke="#0008" stroke-dasharray="2 3"' : q.look === 'planks' ? 'stroke="#c9a26a"' : ''}/>`);
  for (const q of all('walls')) out.push(`<line x1="${X(q.a[0])}" y1="${Y(q.a[1])}" x2="${X(q.b[0])}" y2="${Y(q.b[1])}" stroke="${q.door ? '#c9a26a' : q.look === 'low' || q.look === 'rail' ? '#8fa0a8' : '#07090a'}" stroke-width="${Math.max(1.5, q.t * k).toFixed(1)}" ${q.look === 'cliff' && q.y0 < -40 ? 'opacity="0"' : ''}/>`);
  const dot = (p, r, fill, label, c = '#e8ecee') => out.push(`<circle cx="${X(p[0])}" cy="${Y(p[2])}" r="${r}" fill="${fill}" stroke="#0a0c0d"/>`, label ? `<text x="${Number(X(p[0])) + r + 2}" y="${Number(Y(p[2])) + 4}" font-size="10" fill="${c}" paint-order="stroke" stroke="#0a0c0d" stroke-width="3">${label}</text>` : '');
  const FOE = { tethered: '#9fb6c2', leadback: '#5c6a86', hookarm: '#a77f9c', swallower: '#d0564a' };
  for (const l of links) for (const p of [l.low, l.high]) dot(p, 4, '#69b0a0', p === l.high ? l.id.replace('gate-', '') : '', '#8fd0c0');
  for (const s of all('signs')) dot(s.at, 2.5, '#d8d3c4', s.id, '#bdb8a8');
  for (const i of all('items')) dot(i.at, 3.5, '#d9c65a', i.item, '#e6d98a');
  for (const p of all('people')) dot(p.at, 5, '#7fc07f', p.who, '#a8dca8');
  for (const q of all('foes')) dot(q.at, q.kind === 'swallower' ? 11 : 5, FOE[q.kind]);
  for (const r of all('rests')) dot(r.at, 7, '#e0a458', '秤灯', '#f0c080');
  const say = (x, z, s) => out.push(`<text x="${X(x)}" y="${Y(z)}" font-size="15" fill="#fff" text-anchor="middle" paint-order="stroke" stroke="#0a0c0d" stroke-width="4">${s}</text>`);
  for (const [x, z, s] of [[-4, -118, '一 弃物坑 -10'], [-10, -99.5, '坑沿 0'], [2, -130, '二 第一盏灯 0'], [-9, -178, '三 关前空场 2'], [-46, -178.6, '岔路甲 地窖 -4'], [-4, -200.6, '四 称重厅 2'], [6, -189, '五 二层 8'], [25, -205, '六 悬崖 8'], [28, -176, '16'], [26, -149.6, '吊货架 16'], [38, -160.6, '岔路乙 9'], [26, -108, '七 门前 24'], [-6, -80, '八 吞砝码的 24'], [-4, -56, '九 进城 24'], [-58, -186, '-12']]) say(x, z, s);
  for (const [i, [c, s]] of [['#9fb6c2', '拴脚的'], ['#5c6a86', '背铅的'], ['#a77f9c', '钩秤的'], ['#d9c65a', '东西'], ['#d8d3c4', '牌子和能看的'], ['#7fc07f', '人'], ['#69b0a0', '梯子、升降台'], ['#c9a26a', '门、吊桥']].entries()) out.push(`<circle cx="20" cy="${24 + i * 20}" r="5" fill="${c}"/><text x="32" y="${28 + i * 20}" font-size="12" fill="#c8d0d4">${s}</text>`);
  out.push('</svg>\n');
  writeFileSync(new URL('../docs/map-gate.svg', import.meta.url), out.join('\n'));
}
