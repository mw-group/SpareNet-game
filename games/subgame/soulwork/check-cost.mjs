// How heavy the picture is: node games/subgame/soulwork/check-cost.mjs [area ...] [--step 8] [--all] [--scale 3]
// Builds each area and its neighbours, never more than three together as in the game, with the real scene code on a stage that only counts, stands everywhere one can stand, looks eight
// ways round, and fails where a picture has more triangles or more draws than it may. Then it says what they go to.
// The land is another one at every step of the great scale and after some deeds (borders.ts): each that differs is measured on its own, --scale 3 only that step.
// The numbers agree with the running game to within a few hundredths; foes stand where they wait, and nobody fights.
import { registerHooks } from 'node:module'; import fs from 'node:fs';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
/** The most a picture may have. SCREEN: what the bars, words and buttons on the screen draw, counted in the game. FIGHT: kept free for foes that have come together, blows, sparks and dust. MEMORY: megabytes of pictures on the graphics card, among them PAGES for the interface and LEFT for files that go only some seconds after he has left. */
const PAGES = 15, LEFT = 6, TRIS = { gate: 100000, field: 95000, pillar: 95000, street: 95000, foundry: 95000, low: 95000, high: 95000, chain: 95000, mud: 95000, beam: 95000 }, DRAWS = 150, MEMORY = 150, SCREEN = 22, FIGHT = { tris: 4000, draws: 7 };
const args = process.argv.slice(2), flag = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : args.splice(i, 2)[1]; }, SCALE = flag('scale', ''), all = args.includes('--all'); if (all) args.splice(args.indexOf('--all'), 1); const STEP = Number(flag('step', 8));
const { parts } = await import('./parts.ts'), { World, fresh } = await import('./world.ts'), gear = await import('./gear/gear.ts'), { Scene } = await import('./scene.ts'), { Eye } = await import('./camera.ts'), { MODELS, IMAGES, ALWAYS } = await import('./models.ts'), { needs } = await import('./scene.ts'), { filesOf, folkOf, wearOf, wanted, seen: sent } = await import('./near.ts');
const get = async (n) => (await import(`./content/${n}.ts`)).default, { asOf } = await import('./borders.ts'), whole = process.env.AREAS ? (await import(process.env.AREAS)).default : await get('areas'), tables = { gear: await get('gear'), blows: await get('blows'), foes: await get('foes') };
const RAD = Math.PI / 180;

// ───────── What a file holds ─────────
const files = new Map();
/** Where the parts of a file stand in its rest pose, how many triangles each has, and the box around it. */
function file(name) {
  let f = files.get(name); if (f) return f; const path = MODELS[name]; if (!path) throw new Error('no model ' + name);
  const d = fs.readFileSync(new URL('assets/' + path, import.meta.url)), j = JSON.parse(d.subarray(20, 20 + d.readUInt32LE(12))), mul = (a, b) => Array.from({ length: 16 }, (_, i) => [0, 1, 2, 3].reduce((s, k) => s + a[k * 4 + i % 4] * b[(i >> 2) * 4 + k], 0));
  const own = (n) => { if (n.matrix) return n.matrix; const [x, y, z, w] = n.rotation ?? [0, 0, 0, 1], s = n.scale ?? [1, 1, 1], t = n.translation ?? [0, 0, 0]; return [(1 - 2 * (y * y + z * z)) * s[0], 2 * (x * y + z * w) * s[0], 2 * (x * z - y * w) * s[0], 0, 2 * (x * y - z * w) * s[1], (1 - 2 * (x * x + z * z)) * s[1], 2 * (y * z + x * w) * s[1], 0, 2 * (x * z + y * w) * s[2], 2 * (y * z - x * w) * s[2], (1 - 2 * (x * x + y * y)) * s[2], 0, ...t, 1]; };
  f = { meshes: [], clips: (j.animations ?? []).map((a) => a.name), tris: 0, box: null }; const walk = (i, m) => { const n = j.nodes[i], w = mul(m, own(n)); if (n.mesh !== undefined) for (const p of j.meshes[n.mesh].primitives) {
    const q = j.accessors[p.attributes.POSITION], tris = j.accessors[p.indices].count / 3, box = new Box(); for (let c = 0; c < 8; c++) { const v = [0, 1, 2].map((k) => (c >> k & 1 ? q.max : q.min)[k]); box.add(-(w[0] * v[0] + w[4] * v[1] + w[8] * v[2] + w[12]), w[1] * v[0] + w[5] * v[1] + w[9] * v[2] + w[13], w[2] * v[0] + w[6] * v[1] + w[10] * v[2] + w[14]); }
    f.meshes.push({ name: n.name, tris, box }); f.tris += tris; } for (const c of n.children ?? []) walk(c, w); };
  for (const i of j.scenes[j.scene ?? 0].nodes) walk(i, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); f.box = new Box(); for (const m of f.meshes) f.box.join(m.box); files.set(name, f); return f;
}
class Box {
  a = [Infinity, Infinity, Infinity]; b = [-Infinity, -Infinity, -Infinity];
  add(...v) { for (let k = 0; k < 3; k++) { if (v[k] < this.a[k]) this.a[k] = v[k]; if (v[k] > this.b[k]) this.b[k] = v[k]; } }
  join(o) { if (o.a[0] <= o.b[0]) { this.add(...o.a); this.add(...o.b); } }
  corners() { return Array.from({ length: 8 }, (_, c) => [0, 1, 2].map((k) => (c >> k & 1 ? this.b : this.a)[k])); }
}
/** The same order of turns as the stage: x, then z, then y. */
const turner = (t) => { if (!t || !(t[0] || t[1] || t[2])) return (p) => p; const [sx, sy, sz] = t.map((a) => Math.sin(a * RAD)), [cx, cy, cz] = t.map((a) => Math.cos(a * RAD)); return ([x, y, z]) => { [y, z] = [y * cx - z * sx, y * sx + z * cx]; [x, y] = [x * cz - y * sz, x * sz + y * cz]; return [x * cy + z * sy, y, z * cy - x * sy]; }; };

// ───────── What pictures weigh ─────────
const measure = (d) => { if (d.readUInt32BE(0) === 0x89504e47) return [d.readUInt32BE(16), d.readUInt32BE(20)]; for (let i = 2; i < d.length; i += 2 + d.readUInt16BE(i + 2)) if (d[i + 1] >= 0xc0 && d[i + 1] <= 0xc3) return [d.readUInt16BE(i + 7), d.readUInt16BE(i + 5)]; throw new Error('no size'); };
const weights = new Map(), asset = (path) => fs.readFileSync(new URL('assets/' + path, import.meta.url));
/** Megabytes of a file on the card: four bytes a pixel, and a third more for the small versions, which only sides that are powers of two get. */
function weigh(name) {
  let n = weights.get(name); if (n !== undefined) return n; n = 0; const add = ([w, h], small) => { n += w * h * 4 * (small ? 4 / 3 : 1) / 1e6; }, two = (v) => Math.log2(v) % 1 === 0;
  if (IMAGES[name]) { const q = measure(asset(IMAGES[name])), card = /^(far-|lit$|halo$)/.test(name); add(card ? q : q.map((v) => Math.min(1024, 2 ** Math.round(Math.log2(v)))), !card); }
  if (MODELS[name]) { const d = asset(MODELS[name]), size = d.readUInt32LE(12), j = JSON.parse(d.subarray(20, 20 + size)); for (const q of j.images ?? []) { const v = j.bufferViews[q.bufferView], at = 28 + size + (v.byteOffset ?? 0), s = measure(d.subarray(at, at + v.byteLength)); add(s, s.every(two)); } }
  weights.set(name, n); return n;
}
/** What he wears is the first there is, or WORN=plate-head,plate-body,... */
const WORN = Object.fromEntries((process.env.WORN ?? '').split(',').filter(Boolean).map((n) => [n.slice(n.lastIndexOf('-') + 1), n]));
/** What stays, what the areas need, and whoever may be met or seen from here. */
const landOf = (l) => [...new Set([...ALWAYS, ...l.flatMap((q) => needs(q))])];
const whoIn = (l) => l.flatMap((a) => { const at = (q) => ({ x: q.at[0], y: q.at[1], z: q.at[2] }); return [...a.foes.map((f) => ({ files: filesOf(f.kind), at: at(f) })), ...a.people.map((p) => ({ files: folkOf(p.who), at: at(p), folk: true }))]; });
/** The land as it may be: before anything is done, with every mark that changes it, and with that of the end too. */
const marks = [...new Set(JSON.stringify(whole).matchAll(/"when":(\[[^\]]*\])/g).flatMap((m) => JSON.parse(m[1])).filter((w) => typeof w === 'string').map((w) => w.replace('!', '')))].filter((w) => !w.startsWith('sold-')), LATE = marks.filter((w) => w.startsWith('end-'));
const nows = (SCALE ? [Number(SCALE)] : [0, 1, 2, 3]).flatMap((step) => [[], marks.filter((w) => !LATE.includes(w)), ...(step === 3 ? [marks] : [])].map((done) => ({ step, done }))); let areas = whole;
/** Who can be there together with this one: its neighbours that are always there, and one of the others at a time (World.about). */
const mates = (a) => { const by = (l) => l.map((id) => areas.find((q) => q.id === id)).filter(Boolean); if (!a.sees) { const [p, q, ...more] = a.next; return [by([p, q].filter(Boolean)), ...more.flatMap((m) => [[p, m], [q, m]].map(by))].filter((l, i) => !i || l.length === 2); } const more = by(a.next.filter((id) => !a.sees.includes(id))); return more.length ? more.map((q) => [...by(a.sees), q]) : [by(a.sees)]; };
const card = (hero, ground, land, who) => { const l = [...new Set([...land, 'held-maul', 'held-lid', 'held-pillow', ...wearOf(WORN), ...who.filter((q) => wanted(q, hero) && sent(q, hero, ground)).flatMap((q) => q.files)])]; return { mb: l.reduce((n, q) => n + weigh(q), PAGES + LEFT), l }; };

// ───────── What a built model holds ─────────
/** How many pieces a triangle is cut into, by the rule of the stage: the longest side is halved until it is short enough. */
function cutUp(a, b, c, most, depth = 0) {
  const far = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]), mid = (p, q) => p.map((v, i) => (v + q[i]) / 2), ab = far(a, b), bc = far(b, c), ca = far(c, a), l = Math.max(ab, bc, ca); if (l <= most || depth >= 7) return 1;
  if (l === ab) { const m = mid(a, b); return cutUp(a, m, c, most, depth + 1) + cutUp(m, b, c, most, depth + 1); } if (l === bc) { const m = mid(b, c); return cutUp(a, b, m, most, depth + 1) + cutUp(a, m, c, most, depth + 1); } const m = mid(c, a); return cutUp(a, b, m, most, depth + 1) + cutUp(m, b, c, most, depth + 1);
}
const fan = (l, cut) => { let n = 0; for (let i = 1; i + 1 < l.length; i++) n += cut ? cutUp(l[0], l[i], l[i + 1], cut) : 1; return n; };
const drawn = new Set();
function built(list, look) {
  const cut = typeof look === 'object' ? look.cut ?? 0 : 0, box = new Box(); let tris = 0;
  for (const p of list) {
    const t = turner(p.turn), at = p.at ?? [0, 0, 0], put = (v) => { const q = t(v); box.add(q[0] + at[0], q[1] + at[1], q[2] + at[2]); };
    if (p.kind === 'glb') { drawn.add(p.name); const f = file(p.name), s = typeof p.scale === 'number' ? [p.scale, p.scale, p.scale] : p.scale ?? [1, 1, 1]; tris += f.tris; for (const v of f.box.corners()) put(v.map((q, k) => q * s[k])); continue; }
    if (p.kind === 'box') { const [x, y, z] = p.size.map((v) => v / 2); for (let c = 0; c < 8; c++) put([c & 1 ? x : -x, c & 2 ? y : -y, c & 4 ? z : -z]); const side = (u, v) => [[-u, -v, 0], [u, -v, 0], [u, v, 0], [-u, v, 0]]; tris += p.bevel ? 44 : 2 * (fan(side(x, y), cut) + fan(side(y, z), cut) + fan(side(x, z), cut)); }
    else if (p.kind === 'plate') { const n = p.points.length, z = p.depth / 2; for (const [x, y] of p.points) for (const s of [-z, z]) put([x, y, s]); tris += 2 * fan(p.points.map(([x, y]) => [x, y, 0]), cut); for (let i = 0; i < n; i++) { const a = p.points[i], b = p.points[(i + 1) % n]; tris += fan([[a[0], a[1], -z], [b[0], b[1], -z], [b[0], b[1], z], [a[0], a[1], z]], cut); } }
    else { const r = p.radius + (p.thick ?? 0), h = p.kind === 'cylinder' ? p.height / 2 : r, n = p.sides ?? (p.kind === 'ring' ? 24 : 12), d = p.detail ?? 8; for (let c = 0; c < 8; c++) put([c & 1 ? r : -r, c & 2 ? h : -h, c & 4 ? r : -r]); tris += p.kind === 'cylinder' ? 2 * n + (n - 2) * (p.top === 0 ? 1 : 2) : p.kind === 'ring' ? n * 12 : (d + d % 2 + 2) * (2 * d - 2); }
  }
  return { name: '', tris, box };
}

// ───────── The stage that counts ─────────
class Thing {
  x = 0; y = 0; z = 0; rx = 0; ry = 0; rz = 0; visible = true; clip = ''; playing = false; time = 0; speed = 1; size = [1, 1, 1]; kids = new Set(); hidden = new Set(); clips = [];
  constructor(stage, name, def = {}) { this.stage = stage; for (const k of ['x', 'y', 'z', 'rx', 'ry', 'rz']) if (def[k] !== undefined) this[k] = def[k]; if (def.scale !== undefined) this.scale(def.scale); if (def.visible === false) this.visible = false; this.held = !!def.held; this.up = def.on ?? def.parent ?? stage.root; this.up?.kids.add(this); if (name) this.model(name); }
  model(name) { this.name = name; const m = this.stage.models.get(name); if (m) this.meshes = [m]; else { const f = file(name); this.meshes = f.meshes; this.clips = f.clips; } }
  scale(x, y = x, z = x) { this.size = [x, y, z]; } remove() { this.up?.kids.delete(this); } play(clip) { this.clip = clip; } show(part, on) { if (on) this.hidden.delete(part); else this.hidden.add(part); }
  joint() { return new Thing(this.stage, null, { parent: this }); } feet() {}
}
const stage = { models: new Map(), root: null, view: { fov: 60, roll: 0, shake() {}, look(e, a) { this.eye = e; this.at = a; } }, views: [], split() {}, mood() {}, toScreen: () => null, drop(n) { this.models.delete(n); },
  model(n, l, look) { if (!this.models.has(n)) { const m = built(l, look); m.name = n; this.models.set(n, m); } }, card(n, d) { const w = (d.width ?? d.height) / 2, m = { name: n, tris: 2, box: new Box() }; m.box.add(-w, d.origin === 'middle' ? -d.height / 2 : 0, 0); m.box.add(w, d.origin === 'middle' ? d.height / 2 : d.height, 0); this.models.set(n, m); }, add(n, d) { return new Thing(this, n, d); } };
stage.root = new Thing(stage, null); stage.root.up = null;
/** Everything the viewer can see: name, triangles. The screen is 16 to 9 on every device. */
function seen() {
  const { eye, at, fov } = stage.view, f = [at.x - eye.x, at.y - eye.y, at.z - eye.z], l = Math.hypot(...f), F = f.map((v) => v / l), h = Math.hypot(F[0], F[2]), R = [F[2] / h, 0, -F[0] / h], U = [F[1] * R[2], F[2] * R[0] - F[0] * R[2], -F[1] * R[0]], T = Math.tan(fov * RAD / 2), W = T * 16 / 9, out = [];
  const visit = (t, place) => {
    if (!t.visible) return; const turn = turner([t.rx, t.ry, t.rz]), [a, b, c] = t.size, here = (v) => { const q = turn([v[0] * a, v[1] * b, v[2] * c]); return place([q[0] + t.x, q[1] + t.y, q[2] + t.z]); };
    for (const m of t.meshes ?? []) { if (t.hidden.has(m.name)) continue; const wide = new Box(); for (const v of m.box.corners()) wide.add(...here(v)); const side = [0, 0, 0, 0, 0]; for (const v of wide.corners()) { const d = [v[0] - eye.x, v[1] - eye.y, v[2] - eye.z], x = d[0] * R[0] + d[1] * R[1] + d[2] * R[2], y = d[0] * U[0] + d[1] * U[1] + d[2] * U[2], z = d[0] * F[0] + d[1] * F[1] + d[2] * F[2]; if (z < 0) side[0]++; if (x > z * W) side[1]++; if (x < -z * W) side[2]++; if (y > z * T) side[3]++; if (y < -z * T) side[4]++; } if (side.every((n) => n < 8)) out.push([t.name === m.name ? t.name : `${t.name}/${m.name}`, m.tris]); }
    for (const k of t.kids) visit(k, here);
  };
  visit(stage.root, (v) => v); return out;
}

// ───────── Standing everywhere ─────────
const ctx = { use: () => stage, time: { wait: async () => {} }, load: async () => {}, release() {}, save: { get: (_, d) => d, set() {} } };
const doors = areas.flatMap((a) => a.doors.map((d) => d.id)); let faults = 0;
const measured = new Set(), tops = new Map();
for (const now of nows) for (const area of (areas = whole.filter((a) => !a.when || a.when.includes(now.step)).map((a) => asOf(a, now)))) if (!args.length || args.includes(area.id)) for (const with_ of mates(area)) {
  const same = JSON.stringify([area, ...with_]); if (measured.has(same)) continue; measured.add(same);
  const here = [area, ...with_], land = landOf(here), who = whoIn(here), name = `${here.map((a) => a.id).join(' + ')}, step ${now.step}${now.done.length ? now.done.length === marks.length ? ' at the end' : ' with all done' : ''}`;
  const world = new World(parts(tables), here, { ...fresh(''), ...gear.freshGear(), done: doors, lit: areas.flatMap((a) => a.rests.map((r) => r.id)), area: area.id, restArea: area.id, bag: { sword: 1, lid: 1, 'rags-body': 1 }, worn: { right: 'sword', left: 'lid', body: 'rags-body', ...WORN } }), hero = world.hero;
  stage.root.kids.clear(); stage.models.clear(); const scene = new Scene(ctx, world, () => null), /* Nothing is fetched here: whoever would be sent for is there. */ _ = Object.assign(scene.near, { has: () => true, update() {} }), eye = new Eye(), spots = [], had = new Set();
  const put = (x, z, top) => { const y = world.ground.floorAt(x, z, top + 0.3); if (y === null || y === undefined || y < top - 3) return; const k = [x, y, z].map((v) => Math.round(v / 2)).join(); if (!had.has(k)) { had.add(k); spots.push([x, y, z]); } };
  for (const f of area.floors) { const xs = f.p.map((q) => q[0]), zs = f.p.map((q) => q[1]), top = Math.max(...f.p.map((q) => q[2])), x0 = Math.min(...xs), z0 = Math.min(...zs), x1 = Math.max(...xs), z1 = Math.max(...zs); for (let x = Math.ceil(x0 / STEP) * STEP; x <= x1; x += STEP) for (let z = Math.ceil(z0 / STEP) * STEP; z <= z1; z += STEP) put(x, z, top); put((x0 + x1) / 2, (z0 + z1) / 2, top); }
  /** What the scene draws has to be among the files that are fetched for these areas, or the game stops where one enters. */
  const missing = () => { const l = [...drawn].filter((n) => !land.includes(n) && !ALWAYS.includes(n) && !who.some((q) => q.files.includes(n)) && !/^(held|wear)-/.test(n)); if (l.length) { faults += l.length; console.log(`FAULT ${name}: drawn but never fetched: ${l.join(' ')}`); } drawn.clear(); };
  const rows = []; let full = { mb: 0 };
  for (const s of spots) { world.walk.put(hero, ...s, 0); world.look(); world.take(); if (world.here !== area.id || (!area.sees && area.next.length > 2 && !with_.every((q) => world.about(area).includes(q.id)))) continue; /* not all of these are there together at this place */ const c = card(hero, world.ground, land, who); if (c.mb > full.mb) full = { ...c, s };
    for (let k = 0; k < 8; k++) { hero.face = k * 45; eye.behind(hero); eye.yaw = k * 45; for (let i = 0; i < 4; i++) { eye.update(1 / 60, hero, world.ground, null, { x: 0, y: 0 }, false); scene.update(0.05, eye.look, eye.room, null, world.deeds.worn, 0.05); } const l = seen(); rows.push({ s, way: k * 45, tris: l.reduce((n, q) => n + q[1], 0) + FIGHT.tris, draws: l.length + SCREEN + FIGHT.draws, l }); } }
  missing(); if (!rows.length) continue;
  const bad = rows.filter((r) => r.tris > TRIS[area.id] || r.draws > DRAWS), most = (k) => rows.reduce((a, b) => (b[k] > a[k] ? b : a)), at = (r) => `${r.s.map((v) => v.toFixed(1)).join(' ')} looking ${r.way}`, a = most('tris'), b = most('draws'); faults += bad.length;
  { const t = tops.get(area.id) ?? { tris: 0, draws: 0 }; tops.set(area.id, { tris: Math.max(a.tris, t.tris), where: a.tris > t.tris ? `${name}, ${at(a)}` : t.where, draws: Math.max(b.draws, t.draws) }); }
  console.log(`${name}: ${rows.length} pictures from ${rows.length / 8} places; most triangles ${a.tris} of ${TRIS[area.id]} at ${at(a)}; most draws ${b.draws} of ${DRAWS} at ${at(b)}; too heavy: ${bad.length}`);
  if (full.mb > MEMORY) faults++;
  console.log(`${full.mb > MEMORY ? 'FAULT ' : ''}${name}: pictures on the card ${full.mb.toFixed(0)} MB of ${MEMORY} at ${full.s.map((v) => v.toFixed(1)).join(' ')}${full.mb > MEMORY || all ? ': ' + full.l.sort((p, q) => weigh(q) - weigh(p)).slice(0, 24).map((n) => `${n} ${weigh(n).toFixed(1)}`).join(', ') : ''}`);
  for (const r of bad.sort((p, q) => q.tris - p.tris).filter((r, i, l) => l.findIndex((o) => Math.hypot(o.s[0] - r.s[0], o.s[2] - r.s[2]) < 16 && o.way === r.way) === i).slice(0, all ? 99 : 6)) console.log(`FAULT ${r.tris} triangles, ${r.draws} draws at ${at(r)}: ${r.l.sort((p, q) => q[1] - p[1]).slice(0, 6).map((q) => q.join(' ')).join(', ')}`);
}
for (const [id, t] of tops) console.log(`${id}: at most ${t.tris} triangles (${t.where}), ${t.draws} draws`);
console.log(faults, 'pictures too heavy'); process.exit(faults ? 1 : 0);
