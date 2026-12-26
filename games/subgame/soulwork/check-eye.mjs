// Whether the hero is in the picture wherever he stands, and whether the eye behind him stays calm:
// node games/subgame/soulwork/check-eye.mjs [area ...] [--spots 500] [--walks 60] [--worst 5] [--eye other-camera.ts]
// 1. Stands on spots spread over all the ground one can reach, half of them pressed against what is near, looks sixteen ways
//    round and in three slants, and waits until the eye has settled. He is seen when his hips, breast and head are inside the
//    picture with nothing large before them. Narrow things do not count: the scene leaves them out while they hide him.
// 2. Walks along walls, round narrow things, through narrow ways, and into corners where the hand turns the view about, and
//    says how fast the eye came nearer, went off and swung by itself, the turns of the hand taken off.  TRACE=1 tells every third frame.
// 3. Pushes against walls, corners, pillars and door posts for five seconds: once he stands, so must the eye.
// 4. Low walls, stairs, lifts, ladders, and a large foe locked on with a wall at his back. No hand touches the view: not locked on, its direction
//    must not change by a hair; locked on it may only turn to the foe. Says how often the distance changed its mind and how long he was hidden.
import { registerHooks } from 'node:module'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const args = process.argv.slice(2), flag = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : args.splice(i, 2)[1]; }, SPOTS = Number(flag('spots', 500)), WALKS = Number(flag('walks', 60)), WORST = Number(flag('worst', 5)), EYE = flag('eye', ''), at = flag('at', '');
const areas = args.length ? args : ['gate', 'field', 'pillar'];
if (areas.length > 1) { // Each area by itself, side by side.
  let bad = 0; await Promise.all(areas.map((id) => new Promise((done) => { const p = spawn(process.execPath, ['--no-warnings', fileURLToPath(import.meta.url), id, '--spots', SPOTS, '--walks', WALKS, '--worst', WORST, ...(EYE ? ['--eye', EYE] : [])]); let out = ''; p.stdout.on('data', (d) => out += d); p.stderr.on('data', (d) => out += d); p.on('close', (c) => { if (c) bad = 1; console.log(out.trimEnd()); done(); }); }))); process.exit(bad);
}
const { parts } = await import('./parts.ts'), { World, fresh } = await import('./world.ts'), { Eye } = await import(EYE ? 'file://' + EYE : './camera.ts');
const get = async (n) => (await import(`./content/${n}.ts`)).default, T = { gear: await get('gear'), blows: await get('blows'), foes: await get('foes') }, A = (await get('areas')).filter((a) => a.id === areas[0]);
const g = new World(parts(T), A, fresh(''), 1).ground, RAD = Math.PI / 180, HEAD = 1.55, body = { sort: 'hero', key: '', r: 0.35, tall: 1.8, stance: 'idle', t: 0, way: 'ground', wayT: 9, vx: 0, vy: 0, vz: 0, load: 0, lift: 0 };
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, shuffle = (l) => { for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };

/** Hips, breast and head inside the picture, nothing large before them. */
function seen(e, h) {
  const { eye: q, at: t, fov } = e.look; if (e.room <= 0.7) return false; const f = [t.x - q.x, t.y - q.y, t.z - q.z], n = Math.hypot(...f); for (let i = 0; i < 3; i++) f[i] /= n;
  const s = Math.hypot(f[0], f[2]) || 1, side = [f[2] / s, 0, -f[0] / s], up = [f[1] * side[2], f[2] * side[0] - f[0] * side[2], -f[1] * side[0]], wide = Math.tan(fov / 2 * RAD);
  return [1, 1.3, 1.6].every((y) => { const d = [h.x - q.x, h.y + y - q.y, h.z - q.z], dot = (v) => d[0] * v[0] + d[1] * v[1] + d[2] * v[2], z = dot(f); return z > 0.1 && Math.abs(dot(side)) < z * wide * 16 / 9 && Math.abs(dot(up)) < z * wide && g.ray(q, { x: h.x, y: h.y + y, z: h.z }, 0, true) >= 0.97; });
}
const far = (e, h) => Math.hypot(e.look.eye.x - h.x, e.look.eye.y - h.y - HEAD, e.look.eye.z - h.z);

// ───────── Every spot one can stand on ─────────
const found = new Map(), todo = [], add = (x, y, z) => { const i = Math.round(x), j = Math.round(z), f = g.floorAt(i, j, y + 0.45); if (f === null || Math.abs(f - y) > 1.1) return; const k = `${i},${j},${Math.round(f * 2)}`; if (!found.has(k)) { found.set(k, [i, f, j]); todo.push([i, f, j]); } };
for (const a of A) { for (const k of ['rests', 'foes', 'items', 'people', 'signs']) for (const o of a[k] ?? []) if (o.at) add(...o.at); for (const l of a.links) { add(...l.low); add(...l.high); } }
while (todo.length) { const [x, y, z] = todo.pop(); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) add(x + a, y, z + b); }
const spots = shuffle([...found.values()].filter(([x, y, z]) => !g.blocked(x, z, y, 0.35)));
function settle(x, y, z, yaw, pitch) { const h = { ...body, x, y, z, face: yaw }, e = new Eye(); e.behind(h); e.yaw = yaw; e.pitch = pitch; for (let k = 0; k < 36; k++) { e.update(1 / 24, h, g, null, { x: 0, y: 0 }, false); e.yaw = yaw; e.pitch = pitch; } return [e, h]; }
if (at) { const [x, y, z, yaw, pitch] = at.split(',').map(Number), [e, h] = settle(x, y, z, yaw, pitch); console.log('seen', seen(e, h), 'far', far(e, h).toFixed(2), 'room', e.room.toFixed(2), JSON.stringify(e.look)); process.exit(); }
let n = 0, good = 0, close = 0, shut = 0; const bad = new Map(), tight = spots.filter(([x, y, z]) => [0, 90, 180, 270].some((a) => { const m = g.move(x, z, y, Math.sin(a * RAD), Math.cos(a * RAD), 0.35); return Math.hypot(m.x - x, m.z - z) < 0.9; })), some = spots.slice(0, SPOTS / 2).flatMap((s, i) => (tight[i] ? [s, tight[i]] : [s]));
for (const [i, s] of some.entries()) {
  let [x, y, z] = s; if (i % 2) { const a = Math.floor(rnd() * 8) * 45 * RAD, m = g.move(x, z, y, Math.sin(a), Math.cos(a), 0.35, 0.6); x = m.x; z = m.z; y = g.floorAt(x, z, y + 0.3) ?? y; }
  for (let k = 0; k < 16; k++) for (const pitch of [-10, 12, 35]) { const [e, h] = settle(x, y, z, k * 22.5, pitch), ok = seen(e, h), d = far(e, h); n++; if (ok) good++; if (d < 1.6) close++; if (e.room <= 0.7) shut++; if (!ok || d < 1.3) { const key = [x, y, z].map((v) => v.toFixed(2)).join(','), b = bad.get(key) ?? { n: 0, at: '', least: 9 }; b.n++; if (d < b.least) { b.least = d; b.at = `${key},${k * 22.5},${pitch}`; } bad.set(key, b); } }
}
const pc = (v) => (100 * v / n).toFixed(2) + '%', id = areas[0];
console.log(`${id}: ${some.length} of ${spots.length} spots, ${n} looks. He is seen in ${pc(good)}; the eye nearer than 1.6 m in ${pc(close)}; he is not drawn in ${pc(shut)}.`);
for (const [, b] of [...bad].sort((p, q) => q[1].n - p[1].n || p[1].least - q[1].least).slice(0, WORST)) console.log(`   ${b.n} of 48 bad, ${b.least.toFixed(2)} m: --at ${b.at}`);

// ───────── Walks ─────────
const DT = 1 / 60, SPEED = 3.6, open = (x, y, z, a, l) => g.ray({ x, y: y + 1.1, z }, { x: x + Math.sin(a * RAD) * l, y: y + 1.1, z: z + Math.cos(a * RAD) * l }) * l;
/** `plan(k, h)`: where he goes in this frame (degrees, null: he stands) and how far the hand turns the view. */
let name = ''; const TRACE = process.env.TRACE;
function walk(x, y, z, yaw, frames, plan) {
  const h = { ...body, x, y, z, face: yaw }, e = new Eye(); e.behind(h); for (let k = 0; k < 90; k++) { e.update(DT, h, g, null, { x: 0, y: 0 }, false); e.yaw = yaw; }
  const out = { t: 0, unseen: 0, move: 0, swing: 0, jumps: 0, flips: 0, where: '' }; let was = null, sign = 0, moved = 0;
  for (let k = 0; k < frames; k++) {
    const [to, turn] = plan(k, h); let vx = 0, vz = 0; if (to !== null) { const m = g.move(h.x, h.z, h.y, Math.sin(to * RAD) * SPEED * DT, Math.cos(to * RAD) * SPEED * DT, 0.35, 0.6); vx = (m.x - h.x) / DT; vz = (m.z - h.z) / DT; h.x = m.x; h.z = m.z; h.y = g.floorAt(h.x, h.z, h.y + 0.1) ?? h.y; h.face = to; }
    h.vx = vx; h.vz = vz; moved += Math.hypot(vx, vz) * DT; const y0 = e.yaw; e.update(DT, h, g, null, { x: turn, y: 0 }, false);
    const q = e.look, d = far(e, h), n = [q.at.x - q.eye.x, q.at.y - q.eye.y, q.at.z - q.eye.z], l = Math.hypot(...n), a = (e.yaw - y0) * RAD, now = { d, n: n.map((v) => v / l) }; out.t += DT; if (!seen(e, h)) out.unseen++;
    if (TRACE && (k % 3 === 0 || Math.abs(d - was.d) > 0.25)) console.log(name, k, h.x.toFixed(2), h.z.toFixed(2), 'yaw', e.yaw.toFixed(0), 'far', d.toFixed(2), 'room', e.room.toFixed(2), seen(e, h) ? '' : 'UNSEEN');
    if (was) {
      const [wx, wy, wz] = was.n, c = Math.cos(a), s = Math.sin(a), tx = wx * c + wz * s, tz = wz * c - wx * s, swing = Math.acos(Math.min(1, tx * now.n[0] + wy * now.n[1] + tz * now.n[2])) / RAD / DT, go = Math.abs(d - was.d) / DT;
      if (go > out.move) { out.move = go; out.where = `${h.x.toFixed(1)},${h.y.toFixed(1)},${h.z.toFixed(1)} yaw ${e.yaw.toFixed(0)}`; } out.swing = Math.max(out.swing, swing); if (Math.abs(d - was.d) > 0.25 || swing * DT > 6) out.jumps++;
      const g1 = Math.sign(d - was.d); if (Math.abs(d - was.d) > 0.02) { if (sign && g1 !== sign) out.flips++; sign = g1; }
    } was = now;
  }
  return moved > 1.2 ? out : null;
}
const narrow = A.flatMap((a) => a.walls).filter((w) => !w.door && w.y1 - w.y0 > 1.3 && Math.hypot(w.a[0] - w.b[0], w.a[1] - w.b[1]) <= 1.3 && w.t <= 1.3);
const KINDS = {
  'along a wall': function* () { for (const [x, y, z] of spots) for (const a of [0, 90, 180, 270]) if (open(x, y, z, a, 2) < 1.2 && open(x, y, z, a + 90, 6) > 5) { yield () => walk(x, y, z, a + 90 + [0, 60, 180, -90][Math.floor(rnd() * 4)], 150, () => [a + 90, 0]); break; } },
  'round a narrow thing': function* () { for (const w of shuffle([...narrow])) { const x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2, r = Math.max(w.t, Math.hypot(w.a[0] - w.b[0], w.a[1] - w.b[1])) / 2 + 0.75, y = g.floorAt(x + r, z, w.y0 + 0.4); if (y === null || g.blocked(x + r, z, y, 0.35)) continue; yield () => walk(x + r, y, z, 180, 240, (k, h) => { const b = Math.atan2(h.x - x, h.z - z) + SPEED * DT / r; return [Math.atan2(x + Math.sin(b) * r - h.x, z + Math.cos(b) * r - h.z) / RAD, 0]; }); } },
  'through a narrow way': function* () { for (const [x, y, z] of spots) for (const a of [0, 90]) if (open(x, y, z, a, 2) + open(x, y, z, a + 180, 2) < 3 && open(x, y, z, a + 90, 5) > 4.5 && open(x, y, z, a - 90, 5) > 4) { const m = g.move(x, z, y, -Math.sin((a + 90) * RAD) * 3, -Math.cos((a + 90) * RAD) * 3, 0.35, 0.6), f = g.floorAt(m.x, m.z, y + 0.3); if (f === null) continue; yield () => walk(m.x, f, m.z, a + 90, 130, () => [a + 90, 0]); break; } },
  'about in a corner': function* () { for (const [x, y, z] of spots) for (const a of [0, 90, 180, 270]) if (open(x, y, z, a, 3) < 2 && open(x, y, z, a + 90, 3) < 2) { yield () => walk(x, y, z, a + 45, 200, (k) => [k < 40 ? a + 45 : k < 100 ? null : a + 225, k >= 40 && k < 100 ? 3 : 0]); break; } },
};
for (const [what, list] of Object.entries(KINDS)) { name = what;
  const l = []; for (const go of list()) { const r = go(); if (r) l.push(r); if (l.length >= WALKS) break; } if (!l.length) { console.log(`   ${name}: nowhere`); continue; }
  const top = (k, p) => l.map((r) => r[k]).sort((a, b) => a - b)[Math.min(l.length - 1, Math.floor(l.length * p))], sum = (k) => l.reduce((s, r) => s + r[k], 0), min = sum('t') / 60, w = l.reduce((a, b) => (b.move > a.move ? b : a));
  console.log(`   ${name}: ${l.length} walks, unseen ${(100 * sum('unseen') / (sum('t') * 60)).toFixed(1)}%, fastest nearer or off ${top('move', 0.5).toFixed(1)} m/s (half of them), ${top('move', 1).toFixed(1)} (worst, ${w.where}), swing ${top('swing', 0.5).toFixed(0)} and ${top('swing', 1).toFixed(0)} degrees/s, jumps ${(sum('jumps') / min).toFixed(1)} and changes of mind ${(sum('flips') / min).toFixed(1)} a minute`);
}

// ───────── He pushes against something and does not get on ─────────
// As in the game: `vx` and `vz` are what he wants, not what he gets, and "ahead" is where the eye looks. Five seconds of pushing, straight and aslant.
// Once he stands, the eye may finish what it began (a second at most); after that it stands as well.
const PUSH = {
  'a wall': function* () { for (const [x, y, z] of spots) for (const a of [0, 90, 180, 270]) if (open(x, y, z, a, 3) < 1.6 && open(x, y, z, a + 180, 3) > 1.5) { yield [x, y, z, a]; break; } },
  'a corner': function* () { for (const [x, y, z] of spots) for (const a of [0, 90, 180, 270]) if (open(x, y, z, a, 3) < 2 && open(x, y, z, a + 90, 3) < 2) { yield [x, y, z, a + 45]; break; } },
  'a pillar': function* () { for (const w of shuffle([...narrow])) { const x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2; for (const a of [0, 90, 180, 270]) { const px = x - Math.sin(a * RAD) * 2, pz = z - Math.cos(a * RAD) * 2, y = g.floorAt(px, pz, w.y0 + 0.4); if (y !== null && !g.blocked(px, pz, y, 0.35)) { yield [px, y, pz, a]; break; } } } },
  'a door post': function* () { for (const [x, y, z] of spots) for (const a of [0, 90, 180, 270]) { const c = Math.cos(a * RAD), s = Math.sin(a * RAD), way = (o) => g.ray({ x: x + c * o, y: y + 1.1, z: z - s * o }, { x: x + c * o + s * 3, y: y + 1.1, z: z - s * o + c * 3 }) * 3; if (way(0) < 1.8 && (way(0.8) > 2.9 || way(-0.8) > 2.9)) { yield [x, y, z, a]; break; } } },
};
function push(x, y, z, yaw, slant, touch) {
  const h = { ...body, x, y, z, face: yaw }, e = new Eye(); e.behind(h); for (let k = 0; k < 60; k++) e.update(DT, h, g, null, { x: 0, y: 0 }, touch);
  const r = { stood: 0, path: 0, turned: 0, late: 0, lateTurn: 0, slid: 0, slidTurn: 0, unseen: 0, n: 0 }; let was = null, still = 0;
  for (let k = 0; k < 300; k++) {
    const to = e.yaw + slant; h.vx = Math.sin(to * RAD) * SPEED; h.vz = Math.cos(to * RAD) * SPEED; h.face = to;
    const m = g.move(h.x, h.z, h.y, h.vx * DT, h.vz * DT, 0.35, 0.6), d = Math.hypot(m.x - h.x, m.z - h.z); h.x = m.x; h.z = m.z; h.y = g.floorAt(h.x, h.z, h.y + 0.1) ?? h.y; still = d < 0.0003 ? still + DT : 0;
    const y0 = e.yaw; e.update(DT, h, g, null, { x: 0, y: 0 }, touch); const q = e.look, n = [q.at.x - q.eye.x, q.at.y - q.eye.y, q.at.z - q.eye.z], l = Math.hypot(...n), now = { eye: { ...q.eye }, n: n.map((v) => v / l) };
    if (was) {
      const go = Math.hypot(now.eye.x - was.eye.x, now.eye.y - was.eye.y, now.eye.z - was.eye.z), v = Math.hypot(...now.n.map((c, i) => c - was.n[i])) / RAD;
      if (still) { r.stood += DT; r.path += go; r.turned += v; if (still > 1) { r.late += go; r.lateTurn += v; } } else { r.slid += DT; if (d < SPEED * DT * 0.75) r.slidTurn += Math.abs(e.yaw - y0); }
    } was = now; r.n++; if (!seen(e, h)) r.unseen++;
  }
  return r;
}
for (const touch of [false, true]) for (const [what, list] of Object.entries(PUSH)) {
  const l = []; let c = 0; for (const [x, y, z, a] of list()) { for (const slant of [0, 25, -50]) l.push({ ...push(x, y, z, a, slant, touch), at: [x, y, z].map((v) => v.toFixed(1)).join() + ` yaw ${a} slant ${slant}` }); if (++c >= WALKS / 2) break; } if (!l.length) { console.log(`   pushes against ${what}: nowhere`); continue; }
  const stood = l.filter((r) => r.stood > 1.5), sum = (q, k) => q.reduce((s, r) => s + r[k], 0), per = (k) => (stood.length ? sum(stood, k) / stood.length : 0), w = stood.reduce((a, b) => (b.late + b.lateTurn / 10 > a.late + a.lateTurn / 10 ? b : a), stood[0] ?? {});
  console.log(`   ${touch ? 'by touch, ' : ''}pushes against ${what}: ${l.length}, he stands in ${stood.length}. There the eye goes ${per('path').toFixed(2)} m and turns ${per('turned').toFixed(1)} degrees, ${per('late').toFixed(3)} m and ${per('lateTurn').toFixed(2)} of it later than a second (worst ${(w.late ?? 0).toFixed(2)} m, ${(w.lateTurn ?? 0).toFixed(1)}: ${w.at ?? ''}). Sliding it turns by itself ${(sum(l, 'slidTurn') / l.length).toFixed(1)}. Unseen ${(100 * sum(l, 'unseen') / sum(l, 'n')).toFixed(1)}%`);
}

// ───────── Where the eye used to have a will of its own ─────────
const floorTo = (h, x, z) => { const m = g.move(h.x, h.z, h.y, x, z, 0.35, 0.6); h.vx = (m.x - h.x) / DT; h.vz = (m.z - h.z) / DT; h.x = m.x; h.z = m.z; h.y = g.floorAt(h.x, h.z, h.y + 0.1) ?? h.y; };
/** `go(k, h)` moves him in frame k, and gives false when it is over; `foe`: whom he is locked on. */
function ride(x, y, z, yaw, go, foe = null) {
  const h = { ...body, x, y, z, face: yaw }, e = new Eye(), r = { t: 0, turned: 0, off: 0, minds: 0, hidden: 0, unseen: 0, not: 0, least: 9 }; e.behind(h); for (let k = 0; k < 90; k++) e.update(DT, h, g, foe, { x: 0, y: 0 }, false);
  let was = null, sign = 0, hid = 0;
  for (let k = 0; k < 900 && go(k, h) !== false; k++) {
    e.update(DT, h, g, foe, { x: 0, y: 0 }, false); const q = e.look, l = Math.hypot(q.at.x - q.eye.x, q.at.y - q.eye.y, q.at.z - q.eye.z), n = [(q.at.x - q.eye.x) / l, (q.at.y - q.eye.y) / l, (q.at.z - q.eye.z) / l]; r.t += DT; r.least = Math.min(r.least, e.room);
    if (was) { r.turned += Math.hypot(...n.map((v, i) => v - was.n[i])) / RAD; const d = e.room - was.d; if (Math.abs(d) > 0.02) { if (sign && Math.sign(d) !== sign) r.minds++; sign = Math.sign(d); } }
    if (foe) { const o = Math.abs(((Math.atan2(foe.x - h.x, foe.z - h.z) / RAD - Math.atan2(n[0], n[2]) / RAD) % 360 + 540) % 360 - 180); r.off = Math.max(r.off, o); }
    if (e.room <= 0.7) r.not++; if (seen(e, h)) hid = 0; else { r.unseen++; hid += DT; r.hidden = Math.max(r.hidden, hid); } was = { n, d: e.room };
  }
  return r;
}
const links = A.flatMap((a) => a.links), low = A.flatMap((a) => a.walls).filter((w) => !w.door && w.y1 - w.y0 > 0.5 && w.y1 - w.y0 < 1.4 && Math.hypot(w.a[0] - w.b[0], w.a[1] - w.b[1]) > 3);
const RIDES = {
  'along a low wall': function* () { for (const w of low) { const l = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), u = [(w.b[0] - w.a[0]) / l, (w.b[1] - w.a[1]) / l], a = Math.atan2(u[0], u[1]) / RAD; for (const s of [1, -1]) { const x = w.a[0] + u[0] * 0.5 + u[1] * s * (w.t / 2 + 0.45), z = w.a[1] + u[1] * 0.5 - u[0] * s * (w.t / 2 + 0.45), y = g.floorAt(x, z, w.y0 + 0.4); if (y === null || g.blocked(x, z, y, 0.35)) continue; for (const o of [0, 90 * s, -90 * s]) yield ride(x, y, z, a + o, (k, h) => (k < 200 ? floorTo(h, u[0] * SPEED * DT, u[1] * SPEED * DT) : false)); break; } } },
  'on stairs': function* () { for (const [x, y, z] of spots) for (const a of [0, 90, 180, 270]) { const s = Math.sin(a * RAD), c = Math.cos(a * RAD); let f = y; for (let d = 0.3; d < 4 && f !== null; d += 0.3) { const q = g.floorAt(x + s * d, z + c * d, f + 0.45); f = q !== null && q >= f - 0.01 ? q : null; } if (f === null || f - y < 1.4) continue; for (const o of [0, 180]) yield ride(x, y, z, a + o, (k, h) => (k < 160 ? floorTo(h, s * SPEED * DT, c * SPEED * DT) : k < 320 ? floorTo(h, -s * SPEED * DT, -c * SPEED * DT) : false)); break; } },
  'on a lift': function* () { for (const q of links) if (q.kind === 'lift') for (const o of [0, 90, 180, 270]) { const [x, y, z] = q.low, up = q.high[1] - y; yield ride(x, y, z, q.yaw + o, (k, h) => { h.way = 'lift'; h.y = Math.min(y + up, y + k * DT * 3); return h.y < y + up; }); } },
  'on a ladder': function* () { for (const q of links) if (q.kind === 'ladder') { const [x, y, z] = q.low, up = q.high[1] - y; yield ride(x, y, z, q.yaw, (k, h) => { h.way = 'climb'; h.y = y + k * DT * 1.6; return h.y < q.high[1]; }); } },
};
const back = function* (tall, r) { for (const [x, y, z] of spots) for (const a of [0, 90, 180, 270]) if (open(x, y, z, a + 180, 3) < 1 && open(x, y, z, a, 9) > 7 && open(x, y, z, a + 90, 5) > 3 && open(x, y, z, a - 90, 5) > 3) { const s = Math.sin(a * RAD), c = Math.cos(a * RAD), foe = { ...body, sort: 'boss', x: x + s * (r + 2), y, z: z + c * (r + 2), r, tall }; yield ride(x, y, z, a, (k, h) => (k < 420 ? floorTo(h, c * SPEED * DT * 0.6 * (k % 240 < 120 ? 1 : -1), -s * SPEED * DT * 0.6 * (k % 240 < 120 ? 1 : -1)) : false), foe); break; } };
RIDES['locked on a large one, a wall at his back'] = () => back(3.4, 1.3); RIDES['locked on one like himself, a wall at his back'] = () => back(1.8, 0.4);
for (const [what, list] of Object.entries(RIDES)) {
  const l = []; for (const r of list()) { l.push(r); if (l.length >= WALKS) break; } if (!l.length) { console.log(`   ${what}: nowhere`); continue; } const sum = (k) => l.reduce((n, r) => n + r[k], 0), top = (k) => Math.max(...l.map((r) => r[k])), t = sum('t'), far = what.startsWith('locked');
  console.log(`   ${what}: ${l.length}, ${far ? `off the foe by ${top('off').toFixed(0)} degrees at most` : `turned by itself ${top('turned').toFixed(3)} degrees at most`}; the distance changed its mind ${(sum('minds') / t * 60).toFixed(1)} times a minute; hidden ${(100 * sum('unseen') / t * DT).toFixed(1)}%, ${top('hidden').toFixed(2)} s at a stretch; not drawn ${(100 * sum('not') / t * DT).toFixed(1)}%`);
}
