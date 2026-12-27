// Holes in what is seen: node --experimental-transform-types check-holes.mjs [area ...]
// Builds every area as the game does (Scene.raise with a stage that only writes down), stands an eye wherever one can go, one every
// few metres and at two heights, and looks round it in all directions. Two things must not be seen:
//   back   the back of a face the game does not draw (a model that is two-sided has none): one looks into the thing
//   fight  two drawn faces in one place, either of which may win: it flickers when one moves
//   gap    past something solid: the land has a wall or a floor there and the picture has nothing
// The land is as it is at the first step of the great scale; the high pan and the chain are there only from the second on: STEP=2 check-holes.mjs high chain. MARKS=a,b: with these things done.
// GRID=metres between eyes (4), TURN=degrees between rays (4), ALL=1 lists every place, OUT=file writes them all as JSON.
// VIEW=file, a list of [name, x, y, z, yaw, pitch, zoom], draws what is seen from there into VIEW.png instead: backs are red, gaps blue; WHO=1 names the red ones, WHO=2 all that lies one above the other in the middle.
import { registerHooks } from 'node:module'; import { readFileSync, writeFileSync } from 'node:fs'; import { execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { tmpdir } from 'node:os'; import { deflateSync, crc32 } from 'node:zlib';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const HERE = fileURLToPath(new URL('.', import.meta.url)), RAD = Math.PI / 180, GRID = Number(process.env.GRID ?? 4), TURN = Number(process.env.TURN ?? 4);
const { Scene } = await import('./scene.ts'), { MODELS } = await import('./models.ts'), { Land } = await import('./map/ground.ts'), { asOf } = await import('./borders.ts'), now = { step: Number(process.env.STEP ?? 1), done: (process.env.MARKS ?? '').split(',').filter(Boolean) }, areas = (await import(process.env.AREAS ?? './content/areas.ts')).default.filter((a) => !a.when || a.when.includes(now.step)).map((a) => asOf(a, now));

// ───── What the game draws, as triangles.
const files = new Map();
/** The corners and triangles of a file as they stand in the game: x changes its sign. */
function file(name) {
  let f = files.get(name); if (f) return f;
  const b = readFileSync(HERE + 'assets/' + MODELS[name]), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n), v = [], ix = [];
  const read = (i) => { const a = j.accessors[i], w = j.bufferViews[a.bufferView], c = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[a.type], size = { 5121: 1, 5123: 2, 5125: 4, 5126: 4 }[a.componentType], step = w.byteStride ?? c * size, out = []; for (let k = 0; k < a.count; k++) for (let m = 0; m < c; m++) { const at = (w.byteOffset ?? 0) + (a.byteOffset ?? 0) + k * step + m * size; out.push(a.componentType === 5126 ? bin.readFloatLE(at) : size === 1 ? bin[at] : size === 2 ? bin.readUInt16LE(at) : bin.readUInt32LE(at)); } return out; };
  for (const node of j.nodes) if (node.mesh !== undefined) for (const p of j.meshes[node.mesh].primitives) {
    if (node.rotation || node.scale || node.matrix || node.translation) throw new Error(name + ': a node that is turned or moved');
    const base = v.length / 3, ps = read(p.attributes.POSITION); for (let i = 0; i < ps.length; i += 3) v.push(-ps[i], ps[i + 1], ps[i + 2]); for (const i of p.indices === undefined ? ps.map((_, i) => i).slice(0, ps.length / 3) : read(p.indices)) ix.push(base + i);
  }
  files.set(name, f = { v, ix }); return f;
}
const turner = (t = [0, 0, 0]) => { const [sx, sy, sz] = t.map((a) => Math.sin(a * RAD)), [cx, cy, cz] = t.map((a) => Math.cos(a * RAD)); return ([x, y, z]) => { [y, z] = [y * cx - z * sx, y * sx + z * cx]; [x, y] = [x * cz - y * sz, x * sz + y * cz]; return [x * cy + z * sy, y, z * cy - x * sy]; }; };
class Soup {
  tri = []; of = []; names = [];
  /** `out`: which way the face looks. */
  face(a, b, c, out, id) { const n = [(b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])]; if (Math.hypot(...n) < 1e-9) return; if (n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0) this.tri.push(...a, ...c, ...b); else this.tri.push(...a, ...b, ...c); this.of.push(id); }
  part(p, group, two) {
    const t = turner(p.turn), at = p.at ?? [0, 0, 0], put = (q) => { const r = t(q); return [r[0] + at[0], r[1] + at[1], r[2] + at[2]]; }, id = this.names.length; this.names.push({ name: p.kind === 'glb' ? p.name : 'block', at, size: p.size, group, two });
    if (p.kind === 'glb') {
      const f = file(p.name), s = typeof p.scale === 'number' ? [p.scale, p.scale, p.scale] : p.scale ?? [1, 1, 1], q = []; for (let i = 0; i < f.v.length; i += 3) q.push(put([f.v[i] * s[0], f.v[i + 1] * s[1], f.v[i + 2] * s[2]]));
      // In the file the corners run against the clock seen from outside; with x turned over they run with it.
      for (let i = 0; i < f.ix.length; i += 3) { this.tri.push(...q[f.ix[i]], ...q[f.ix[i + 2]], ...q[f.ix[i + 1]]); this.of.push(id); }
    } else if (p.kind === 'box') {
      const [x, y, z] = p.size.map((v) => v / 2);
      for (const s of [-1, 1]) for (const [a, b, c, d, n] of [[[s * x, -y, -z], [s * x, y, -z], [s * x, y, z], [s * x, -y, z], [s, 0, 0]], [[-x, s * y, -z], [x, s * y, -z], [x, s * y, z], [-x, s * y, z], [0, s, 0]], [[-x, -y, s * z], [x, -y, s * z], [x, y, s * z], [-x, y, s * z], [0, 0, s]]]) { const [A, B, C, D] = [a, b, c, d].map(put), N = t(n); this.face(A, B, C, N, id); this.face(A, C, D, N, id); }
    } else if (p.kind === 'cylinder') {
      const n = p.sides ?? 12, h = p.height / 2, r = p.radius, r1 = p.top ?? r, at2 = (i, k, y) => { const a = i / n * 2 * Math.PI; return [Math.cos(a) * k, y, Math.sin(a) * k]; };
      for (let i = 0; i < n; i++) { const a = put(at2(i, r, -h)), b = put(at2(i + 1, r, -h)), c = put(at2(i + 1, r1, h)), d = put(at2(i, r1, h)), N = t(at2(i + 0.5, 1, (r - r1) / p.height)); this.face(a, b, c, N, id); this.face(a, c, d, N, id); this.face(put([0, -h, 0]), a, b, t([0, -1, 0]), id); this.face(put([0, h, 0]), c, d, t([0, 1, 0]), id); }
    } else if (p.kind === 'plate') {
      const z = p.depth / 2, q = p.points, way = turning(q);
      for (const s of [-1, 1]) for (const c of ears(way < 0 ? [...q].reverse() : q)) this.face(...c.map((v) => put([...v, s * z])), t([0, 0, s]), id);
      q.forEach((a, i) => { const b = q[(i + 1) % q.length], n = [b[1] - a[1], a[0] - b[0]], k = way < 0 ? -1 : 1, N = t([k * n[0], k * n[1], 0]), [A, B, C, D] = [put([...a, -z]), put([...b, -z]), put([...b, z]), put([...a, z])]; this.face(A, B, C, N, id); this.face(A, C, D, N, id); });
    }
  }
}
/** The two pictures of an area: what is drawn near by, and the simple forms farther off. */
function drawn(a) {
  const models = new Map(), near = new Soup(), far = new Soup(), thing = (name, def = {}) => { const t = { name, ...def, visible: def.visible ?? true, scale() {}, remove() {} }; if (name && models.has(name)) shown.push(t); return t; }, shown = [];
  const stage = { add: thing, model: (name, parts, look) => models.set(name, { parts, two: !!look?.twoSided }), card() {}, drop() {} };
  const me = Object.assign(Object.create(Scene.prototype), { stage, built: new Map(), world: { did: () => false, areas: [a] }, boards: [], doors: [], hung: [], items: [], lamps: [], mists: [], lifts: [], cables: [], pools: [], swaps: [], topples: [], people: [], ropes: [], loose: [], going: [], let: [], warmths: [], pan: null });
  for (const _ of me.raise(a)) void _;
  const swaps = new Map([...me.swaps.flatMap((s) => [[s.near, 'near'], [s.far, 'far']]), ...me.loose.map((l) => [l.it, 'near'])]), wide = new Set(me.swaps.map((s) => s.wide?.it));
  for (const t of shown) {
    if (wide.has(t) || t.parent === me.built.get(a.id).shell || t.name === 'pan' || t.parent?.parent || (!t.visible && !swaps.has(t))) continue;
    const { parts, two } = models.get(t.name); for (const p of parts) { const q = t.x || t.y || t.z || t.ry ? { ...p, turn: [p.turn?.[0] ?? 0, (p.turn?.[1] ?? 0) + (t.ry ?? 0), p.turn?.[2] ?? 0], at: ((v, w) => [w[0] + (t.x ?? 0), w[1] + (t.y ?? 0), w[2] + (t.z ?? 0)])(0, turner([0, t.ry ?? 0, 0])(p.at ?? [0, 0, 0])) } : p, s = swaps.get(t); if (s !== 'far') near.part(q, t.name.startsWith('d-') ? 'door' : a.id, two); if (s !== 'near') far.part(q, a.id, two); }
  }
  return { near, far };
}

// ───── Rays. A tree of boxes over the triangles.
/** Above nought when the outline runs against the clock. */
const turning = (q) => q.reduce((o, a, i) => { const b = q[(i + 1) % q.length]; return o + a[0] * b[1] - b[0] * a[1]; }, 0);
/** An outline that runs against the clock, cut into triangles as the engine does it: a hollow side stays hollow. */
function ears(outline) {
  const q = [...outline], out = [], side = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  while (q.length > 3) { const n = q.length, i = q.findIndex((b, k) => { const a = q[(k + n - 1) % n], c = q[(k + 1) % n]; return side(a, b, c) > 1e-9 && !q.some((p) => p !== a && p !== b && p !== c && side(a, b, p) >= 0 && side(b, c, p) >= 0 && side(c, a, p) >= 0); }); if (i < 0) break; out.push([q[(i + n - 1) % n], q[i], q[(i + 1) % n]]); q.splice(i, 1); }
  if (q.length === 3) out.push([q[0], q[1], q[2]]); return out;
}
class Tree {
  constructor(soups) {
    this.names = []; let n = 0; for (const s of soups) n += s.of.length; const T = this.T = new Float32Array(n * 9), of = this.of = new Int32Array(n), two = this.two = new Uint8Array(n); let k = 0;
    for (const s of soups) { const base = this.names.length; for (const q of s.names) this.names.push(q); for (let i = 0; i < s.tri.length; i++) T[k * 9 + i] = s.tri[i]; for (let i = 0; i < s.of.length; i++) { of[k + i] = base + s.of[i]; two[k + i] = s.names[s.of[i]].two ? 1 : 0; } k += s.of.length; }
    const order = this.order = new Int32Array(n).map((_, i) => i), mid = new Float32Array(n * 3); for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) mid[i * 3 + c] = (T[i * 9 + c] + T[i * 9 + 3 + c] + T[i * 9 + 6 + c]) / 3;
    const box = this.box = [], kid = this.kid = [];
    const build = (lo, hi) => {
      const me = kid.length / 2, b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9], m = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; kid.push(0, 0);
      for (let i = lo; i < hi; i++) { const t = order[i]; for (let c = 0; c < 3; c++) { for (let v = 0; v < 9; v += 3) { const q = T[t * 9 + v + c]; if (q < b[c]) b[c] = q; if (q > b[c + 3]) b[c + 3] = q; } const q = mid[t * 3 + c]; if (q < m[c]) m[c] = q; if (q > m[c + 3]) m[c + 3] = q; } }
      box.push(...b); const c = [0, 1, 2].reduce((x, y) => (m[y + 3] - m[y] > m[x + 3] - m[x] ? y : x));
      if (hi - lo <= 6 || m[c + 3] - m[c] < 1e-6) { kid[me * 2] = -lo - 1; kid[me * 2 + 1] = hi; return me; }
      let i = lo, j = hi - 1; const cut = (m[c] + m[c + 3]) / 2; while (i <= j) if (mid[order[i] * 3 + c] < cut) i++; else { const q = order[i]; order[i] = order[j]; order[j--] = q; }
      if (i === lo || i === hi) i = (lo + hi) >> 1; const l = build(lo, i); kid[me * 2] = l; const r = build(i, hi); kid[me * 2 + 1] = r; return me;
    };
    build(0, n); this.box = Float64Array.from(box); this.kid = Int32Array.from(kid); this.stack = new Int32Array(200);
  }
  all = [];
  /** How two faces look at each other: 1 the same way, -1 opposite ways. */
  turn(a, b) { const n = [a, b].map((t) => { const T = this.T, p = t * 9, e = [0, 1, 2].map((k) => T[p + 3 + k] - T[p + k]), g = [0, 1, 2].map((k) => T[p + 6 + k] - T[p + k]), m = [e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0]], l = Math.hypot(...m) || 1; return m.map((q) => q / l); }); return n[0][0] * n[1][0] + n[0][1] * n[1][1] + n[0][2] * n[1][2]; }
  /** The first face that looks this way, and the first one before it that looks away: [t, triangle, t, triangle], then the drawn face that lies in the same place as the first. */
  ray(ox, oy, oz, dx, dy, dz, from, to, out) {
    const { T, two, box, kid, order, stack } = this, ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12); let front = to, back = to, f = -1, b = -1, n = 0; const all = this.all; all.length = 0; stack[n++] = 0;
    while (n) {
      const k = stack[--n], o = k * 6; let a = (box[o] - ox) * ix, c = (box[o + 3] - ox) * ix, lo = Math.min(a, c), hi = Math.max(a, c); a = (box[o + 1] - oy) * iy; c = (box[o + 4] - oy) * iy; lo = Math.max(lo, Math.min(a, c)); hi = Math.min(hi, Math.max(a, c)); a = (box[o + 2] - oz) * iz; c = (box[o + 5] - oz) * iz; lo = Math.max(lo, Math.min(a, c)); hi = Math.min(hi, Math.max(a, c));
      if (hi < Math.max(lo, from) - 1e-6 || lo > front + 0.002) continue;
      if (kid[k * 2] >= 0) { stack[n++] = kid[k * 2 + 1]; stack[n++] = kid[k * 2]; continue; }
      for (let i = -kid[k * 2] - 1; i < kid[k * 2 + 1]; i++) {
        const t = order[i], p = t * 9, ax = T[p], ay = T[p + 1], az = T[p + 2], e1 = T[p + 3] - ax, e2 = T[p + 4] - ay, e3 = T[p + 5] - az, g1 = T[p + 6] - ax, g2 = T[p + 7] - ay, g3 = T[p + 8] - az;
        const h1 = dy * g3 - dz * g2, h2 = dz * g1 - dx * g3, h3 = dx * g2 - dy * g1, det = e1 * h1 + e2 * h2 + e3 * h3; if (det > -1e-10 && det < 1e-10) continue;
        const w = 1 / det, s1 = ox - ax, s2 = oy - ay, s3 = oz - az, u = (s1 * h1 + s2 * h2 + s3 * h3) * w; if (u < -1e-5 || u > 1.00001) continue; const q1 = s2 * e3 - s3 * e2, q2 = s3 * e1 - s1 * e3, q3 = s1 * e2 - s2 * e1, v = (dx * q1 + dy * q2 + dz * q3) * w; if (v < -1e-5 || u + v > 1.00001) continue;
        const d = (g1 * q1 + g2 * q2 + g3 * q3) * w; if (d < from) continue; if (det > 0 || two[t]) { if (d < front + 0.002) all.push(d, t); if (d < front) { front = d; f = t; } } else if (d < back && d > 0.7) { back = d; b = t; }
      }
    }
    out[0] = front; out[1] = f; out[2] = back; out[3] = b; out[4] = -1; if (f < 0 || all.length < 4) return;
    // What the picture can tell apart grows with the square of the way.
    const same = 0.0002 + front * front * 1e-6; for (let i = 0; i < all.length; i += 2) { const t = all[i + 1]; if (t === f || all[i] - front > same) continue; const k = this.turn(f, t); if (this.of[t] === this.of[f] ? k < -0.95 : Math.abs(k) > 0.95) out[4] = t; }
  }
}

// ───── What is solid.
/** The solid things a little smaller than they are: painted edges are ragged. */
const lean = (w) => { const l = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), k = Math.min(0.35, l / 4) / l, d = [0, 1].map((i) => (w.b[i] - w.a[i]) * k); return { ...w, a: [w.a[0] + d[0], w.a[1] + d[1]], b: [w.b[0] - d[0], w.b[1] - d[1]], y1: w.y1 - (/^(heap|earth)/.test(w.look) ? 1.1 : 0.6), t: Math.max(0.1, w.t - 0.5) }; };
const within = (f) => { const m = [0, 1].map((i) => f.p.reduce((n, p) => n + p[i], 0) / f.p.length), h = f.p.reduce((n, p) => n + p[2], 0) / f.p.length; return { ...f, thick: Math.max(0.05, (f.thick ?? 0.4) - 0.3), p: f.p.map((p) => { const l = Math.hypot(p[0] - m[0], p[1] - m[1]), k = Math.max(0.5, 1 - 0.5 / l); return [m[0] + (p[0] - m[0]) * k, m[1] + (p[1] - m[1]) * k, h + (p[2] - h) * k - Math.min(0.15, (f.thick ?? 0.4) / 3) - (f.look === 'steps' ? 0.45 : 0)]; }) }; }; // Painted steps are open at the side: between two of them one looks past.
/** What is solid from end to end. Crates, furniture and rails let one look past. */
const CLOSED = new Set(['wall', 'cliff', 'earth', 'rock', 'heap', 'shaft', 'pillar', 'counter', 'plaster', 'roof']), DEEP = 0.6;

// ───── The eyes: every place one can go to (map/check-map.mjs writes them down).
const spots = `${tmpdir()}/soulwork-eyes-${process.pid}.json`; if (!process.env.VIEW) try { execFileSync(process.execPath, [HERE + 'map/check-map.mjs'], { env: { ...process.env, SPOTS: spots, EYES: String(GRID) }, stdio: 'ignore' }); } catch { /* It says itself what is wrong with the map. */ }
const eyes = process.env.VIEW ? [] : JSON.parse(readFileSync(spots, 'utf8')), only = process.argv.slice(2), land = new Land(areas), solid = new Land(areas.map((a) => ({ ...a, seams: [], rooms: [], floors: a.floors.filter((f) => f.bears === undefined && f.look !== 'beam').map(within), walls: a.walls.filter((w) => CLOSED.has(w.look.split('-')[0]) && w.y1 - w.y0 > 1.2 && w.t > 0.2).map(lean) })));
const made = areas.map(drawn), near = new Tree(made.map((m) => m.near)), far = new Tree(made.map((m) => m.far));
const at = (x, y, z) => areas.find((a) => a.floors.some((f) => { const xs = f.p.map((p) => p[0]), zs = f.p.map((p) => p[1]); return x >= Math.min(...xs) && x <= Math.max(...xs) && z >= Math.min(...zs) && z <= Math.max(...zs) && Math.abs(f.p[0][2] - y) < 12; }))?.id ?? '';
const hit = [0, 0, 0, 0, 0];
if (process.env.VIEW) {
  const W = 400, H = 260, cols = 3, list = JSON.parse(readFileSync(process.env.VIEW, 'utf8')), rows = Math.ceil(list.length / cols), px = Buffer.alloc((W * cols * 3 + 1) * H * rows, 255), F = Math.tan(29 * RAD) / (H / 2);
  for (let y = 0; y < H * rows; y++) px[y * (W * cols * 3 + 1)] = 0;
  list.forEach(([title, x, y, z, yaw, pitch, zoom = 1], n) => { let last = ''; const reds = new Map(), a = yaw * RAD, b = pitch * RAD; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const u = (i - W / 2) * F / zoom, v = (H / 2 - j) * F / zoom, up = Math.sin(b) + v * Math.cos(b), on = Math.cos(b) - v * Math.sin(b), l = Math.hypot(1, u, v), d = [(Math.sin(a) * on + Math.cos(a) * u) / l, up / l, (Math.cos(a) * on - Math.sin(a) * u) / l]; near.ray(x, y, z, ...d, 0.05, 200, hit);
    if (process.env.WHO === '2' && i === W / 2 && hit[1] >= 0) { const q = near.names[near.of[hit[1]]], k = q.name + ' ' + (q.at ?? []).map((m) => m.toFixed(1)).join(' '); if (k !== last) console.log(title, j, k, 'height', (y + d[1] * hit[0]).toFixed(2), 'away', hit[0].toFixed(1)); last = k; }
    const [f, t, bk, bt] = hit, wall = solid.ray({ x, y, z }, { x: x + d[0] * 60, y: y + d[1] * 60, z: z + d[2] * 60 }) * 60; let c = [235, 235, 230];
    if (t >= 0) { const T = near.T, p = t * 9, e = [0, 1, 2].map((k) => T[p + 3 + k] - T[p + k]), g = [0, 1, 2].map((k) => T[p + 6 + k] - T[p + k]), m = [e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0]], s = Math.hypot(...m), k = 0.55 + 0.25 * m[1] / s + 0.15 * m[0] / s + 0.1 * m[2] / s, h = near.names[near.of[t]].name.length * 37 % 50, fog = Math.min(0.75, f / 110); c = [170 + h, 175, 205 - h].map((q) => q * k * (1 - fog) + 235 * fog); }
    if (bt >= 0 && bk > 0.7 && bk < f - DEEP) { c = [c[0] * 0.4 + 150, c[1] * 0.4, c[2] * 0.4]; const g = [x + d[0] * bk, y + d[1] * bk, z + d[2] * bk], k = near.names[near.of[bt]].name + ' ' + g.map((m) => Math.round(m)).join(' '); reds.set(k, (reds.get(k) ?? 0) + 1); } else if (wall < 59.9 && wall < f - 1) c = [c[0] * 0.4, c[1] * 0.4, c[2] * 0.4 + 150];
    const o = (Math.floor(n / cols) * H + j) * (W * cols * 3 + 1) + 1 + ((n % cols) * W + i) * 3; for (let k = 0; k < 3; k++) px[o + k] = i === 0 || j === 0 ? 0 : c[k];
  } if (process.env.WHO) for (const [k, m] of [...reds].sort((p, q) => q[1] - p[1]).slice(0, 5)) console.log(title, k, m); });
  const chunk = (n, d) => { const b = Buffer.concat([Buffer.from(n), d]), l = Buffer.alloc(4), c = Buffer.alloc(4); l.writeUInt32BE(d.length); c.writeUInt32BE(crc32(b)); return Buffer.concat([l, b, c]); }, head = Buffer.alloc(13); head.writeUInt32BE(W * cols, 0); head.writeUInt32BE(H * rows, 4); head[8] = 8; head[9] = 2;
  writeFileSync(process.env.VIEW + '.png', Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', deflateSync(px)), chunk('IEND', Buffer.alloc(0))])); process.exit(0);
}
/** Looked at aslant, one goes a long way through a body that is painted thinner than it is, and yet meets its own other side. */
const own = ([x, y, z]) => land.blocked(x, z, y - 0.05, 0.3, 0.1);
const doors = areas.flatMap((a) => a.walls.filter((w) => w.door)), inDoor = ([x, , z]) => doors.some((w) => { const l = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), u = (w.b[0] - w.a[0]) / l, v = (w.b[1] - w.a[1]) / l, s = (x - w.a[0]) * u + (z - w.a[1]) * v; return s > 0 && s < l && Math.abs((z - w.a[1]) * u - (x - w.a[0]) * v) < 0.8; });
// ENDS=1: only the ends and the corners of the walls, each looked at from where one stands. Kinds, the first two seen in the picture, the others in the map:
//   open     one looks into the wall: its end or its corner is not shut      through  the map has a wall there and the picture shows what is behind it
//   notch    round the outside of a corner neither of the two walls reaches  crack    a wall ends a little before the next one
//   inside   a wall of another look stands within a wall
if (process.env.ENDS) {
  const SOLID = /^(wall|cliff|earth|rock|heap|shaft|plaster|low|house|stone|brick|iron)/, round = (v) => Math.round(v * 10) / 10, out = [];
  for (const a of areas) {
    if (only.length && !only.includes(a.id)) continue;
    const walls = a.walls.filter((w) => !w.door && SOLID.test(w.look) && w.look !== 'unseen' && w.y1 - w.y0 > 0.6 && Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) > 0.05).map((w) => { const l = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); return { w, l, u: [(w.b[0] - w.a[0]) / l, (w.b[1] - w.a[1]) / l] }; });
    /** How far the point lies outside the wall as one looks down on it; 0: within. */
    const away = ({ w, l, u }, x, z) => { const s = (x - w.a[0]) * u[0] + (z - w.a[1]) * u[1], v = Math.abs((x - w.a[0]) * u[1] - (z - w.a[1]) * u[0]); return Math.hypot(Math.max(-s, 0, s - l), Math.max(0, v - w.t / 2)); };
    const lies = (q, x, z, y) => q.w.y0 < y && q.w.y1 > y && away(q, x, z) < 0.015, covered = (x, y, z) => walls.some((q) => lies(q, x, z, y)) || a.walls.some((w) => w.look !== 'unseen' && w.look !== 'rail' && !w.door && !SOLID.test(w.look) && w.y0 < y && w.y1 > y && (() => { const l = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; return away({ w, l, u: [(w.b[0] - w.a[0]) / l, (w.b[1] - w.a[1]) / l] }, x, z) < 0.015; })()) || a.floors.some((f) => { const xs = f.p.map((q) => q[0]), zs = f.p.map((q) => q[1]), h = f.p.reduce((n, q) => n + q[2], 0) / f.p.length; return x > Math.min(...xs) && x < Math.max(...xs) && z > Math.min(...zs) && z < Math.max(...zs) && y < h && y > h - (f.thick ?? 0.4); });
    const mine = eyes.filter((e) => { const k = at(e.x, e.y - 1.9, e.z); return k === a.id || a.next.includes(k); });
    /** From where the point is seen, near ones first, no two from nearly the same side. */
    const from = (x, y, z, far = 45, many = 5) => { const l = mine.map((e) => ({ e, d: Math.hypot(e.x - x, e.y - y, e.z - z) })).filter((q) => q.d < far && q.d > 1.2).sort((p, q) => p.d - q.d), r = []; let tried = 0; for (const { e, d } of l) { if (r.length >= many || tried++ > 160) break; const k = Math.atan2(e.x - x, e.z - z); if (r.some((q) => Math.abs(Math.atan2(Math.sin(q.k - k), Math.cos(q.k - k))) < 0.5)) continue; if (land.ray({ x: e.x, y: e.y - 0.2, z: e.z }, { x, y, z }) > 1 - 0.12 / d) r.push({ e, d, k }); } return r; };
    const add = (kind, w, x, y, z, more, by) => { const o = out.find((q) => q.kind === kind && q.area === a.id && Math.hypot(q.x - x, q.z - z) < 1 && (kind === 'open' || kind === 'through' || Math.abs(q.y - y) < 2)); if (o) { o.n++; o.d = Math.min(o.d, by?.d ?? 999); o.y1 = Math.max(o.y1, y); o.y = Math.min(o.y, y); return; } out.push({ kind, area: a.id, x, y, y1: y, z, look: w.look, more, d: by?.d ?? 999, e: by?.e, n: 1 }); };
    for (const q of walls) {
      const { w, u } = q, n = [-u[1], u[0]];
      for (const s of [-1, 1]) {
        const p = s < 0 ? w.a : w.b, o = [u[0] * s, u[1] * s], heights = [w.y1 - 0.12, w.y1 - 0.7, w.y0 + (w.y1 - w.y0) * 0.66, w.y0 + (w.y1 - w.y0) * 0.33, w.y0 + 1.4].filter((y, i, l) => y > w.y0 + 0.2 && l.indexOf(y) === i);
        // In the picture.
        for (const side of [-1, 0, 1]) for (const y of heights) {
          const x = p[0] + n[0] * side * (w.t / 2 + 0.05) + o[0] * (side ? -0.05 : 0.05), z = p[1] + n[1] * side * (w.t / 2 + 0.05) + o[1] * (side ? -0.05 : 0.05); if (covered(x, y, z)) continue;
          for (const v of from(x, y, z, 45, 2)) for (const k of [-0.5, -0.3, -0.15, -0.05, 0.05, 0.15, 0.3]) for (const j of [0, -0.35]) {
            const e = [v.e.x, v.e.y - 0.2, v.e.z], c = Math.cos(v.k), i = Math.sin(v.k), g = [x + c * k - e[0], y + j - e[1], z - i * k - e[2]], l = Math.hypot(...g), d = g.map((m) => m / l); near.ray(...e, ...d, 0.05, 120, hit); const [f, , b] = hit;
            if (b > 0.7 && b < f - 0.06 && Math.abs(b - l) < 2.5) add('open', w, p[0], y, p[1], '', v);
            else { const m = land.ray({ x: e[0], y: e[1], z: e[2] }, { x: e[0] + d[0] * 120, y: e[1] + d[1] * 120, z: e[2] + d[2] * 120 }) * 120; if (m > 1 && Math.abs(m - l) < 1.2 && f > m + 2.5 && !/^(heap|earth|low)/.test(w.look) && walls.some((r) => [0.12, 0.3].every((g) => away(r, e[0] + d[0] * (m + g), e[2] + d[2] * (m + g)) < 0.001 && r.w.y1 > e[1] + d[1] * (m + g) + 0.1 && r.w.y0 < e[1] + d[1] * (m + g)))) add('through', w, p[0], y, p[1], '', v); }
          }
        }
        // In the map: its two outer edges, against each wall that comes to the same corner.
        for (const r of walls) if (r !== q && Math.min(w.y1, r.w.y1) - Math.max(w.y0, r.w.y0) > 0.5) {
          const y = Math.min(w.y1, r.w.y1) - 0.2, gap = away(r, p[0], p[1]);
          const near2 = [r.w.a, r.w.b].map((c, i) => [Math.hypot(c[0] - p[0], c[1] - p[1]), i]).sort((m, k) => m[0] - k[0])[0];
          if (near2[0] < (w.t + r.w.t) / 2 + 0.05 && walls.indexOf(r) > walls.indexOf(q)) {
            const t = near2[1] ? r.w.b : r.w.a, ro = near2[1] ? r.u : r.u.map((m) => -m), rn = [-r.u[1], r.u[0]], turn = Math.abs(u[0] * r.u[1] - u[1] * r.u[0]); if (turn < 0.05) continue;
            // The outer edges are those that look away from the other wall.
            const ce = [p[0] - n[0] * Math.sign(n[0] * -ro[0] + n[1] * -ro[1]) * w.t / 2, p[1] - n[1] * Math.sign(n[0] * -ro[0] + n[1] * -ro[1]) * w.t / 2], cr = [t[0] - rn[0] * Math.sign(rn[0] * -o[0] + rn[1] * -o[1]) * r.w.t / 2, t[1] - rn[1] * Math.sign(rn[0] * -o[0] + rn[1] * -o[1]) * r.w.t / 2];
            const m = [(ce[0] + cr[0]) / 2, (ce[1] + cr[1]) / 2], wide = Math.hypot(ce[0] - cr[0], ce[1] - cr[1]); if (wide < 0.06 || covered(m[0], y, m[1])) continue;
            const dir = [m[0] - (p[0] + t[0]) / 2, m[1] - (p[1] + t[1]) / 2], dl = Math.hypot(...dir) || 1, v = from(m[0] + dir[0] / dl * 0.15, y, m[1] + dir[1] / dl * 0.15, 60, 1)[0]; add('notch', w, m[0], y, m[1], `缺口宽 ${wide.toFixed(2)}，${w.look}+${r.w.look}`, v);
          } else if (gap > 0.03 && gap < 0.7) {
            const m = [p[0] + o[0] * gap / 2, p[1] + o[1] * gap / 2]; if (away(r, p[0] + o[0] * (gap + 0.05), p[1] + o[1] * (gap + 0.05)) > 0.02 || covered(m[0], y, m[1])) continue;
            const v = from(m[0] + n[0] * (w.t / 2 + 0.1), y, m[1] + n[1] * (w.t / 2 + 0.1), 60, 1)[0] ?? from(m[0] - n[0] * (w.t / 2 + 0.1), y, m[1] - n[1] * (w.t / 2 + 0.1), 60, 1)[0]; add('crack', w, m[0], y, m[1], `缝宽 ${gap.toFixed(2)}，${w.look}+${r.w.look}`, v);
          }
        }
      }
      // A wall that runs within another one, and of another look.
      for (const r of walls) if (r !== q && r.w.look !== w.look && r.w.t >= w.t && Math.abs(u[0] * r.u[1] - u[1] * r.u[0]) < 0.35 && Math.min(w.y1, r.w.y1) - Math.max(w.y0, r.w.y0) > 0.8) {
        let k = 0; for (let i = 1; i < 10; i++) if (away(r, w.a[0] + (w.b[0] - w.a[0]) * i / 10, w.a[1] + (w.b[1] - w.a[1]) * i / 10) < 0.01) k++; if (k * q.l / 9 < 0.5) continue;
        const x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2, y = Math.min(w.y1, r.w.y1) - 0.3, v = [1, -1].map((g) => from(x + n[0] * g * (r.w.t + 0.2), y, z + n[1] * g * (r.w.t + 0.2), 60, 1)[0]).find(Boolean); add('inside', w, x, y, z, `${w.look} 在 ${r.w.look} 里面，长 ${q.l.toFixed(1)}`, v);
      }
    }
  }
  const order = ['open', 'through', 'notch', 'crack', 'inside']; out.sort((p, q) => order.indexOf(p.kind) - order.indexOf(q.kind) || p.area.localeCompare(q.area) || p.d - q.d);
  for (const kind of order) { const l = out.filter((o) => o.kind === kind), by = {}; for (const o of l) { by[o.area] ??= [0, 0]; by[o.area][o.d < 999 ? 0 : 1]++; } console.log(`${kind}: ${Object.entries(by).map(([k, [m, h]]) => `${k} ${m} seen, ${h} hidden`).join('; ') || 'none'}`); for (const o of l) if (o.d < 999 || process.env.ALL) console.log(`  ${o.area}\t${round(o.x)}, ${round(o.y)}${o.y1 - o.y > 0.3 ? '..' + round(o.y1) : ''}, ${round(o.z)}\t${o.look}\t${o.more}\t${o.d < 999 ? `${o.d.toFixed(0)} m from ${round(o.e.x)} ${round(o.e.y)} ${round(o.e.z)}` : 'not seen'}`); }
  if (process.env.OUT) writeFileSync(process.env.OUT, JSON.stringify(out)); process.exit(out.some((o) => o.d < 999 && order.indexOf(o.kind) < 2) ? 1 : 0);
}
const found = new Map(); let rays = 0, looked = 0;
const note = (kind, name, p, size, e, dir, d) => { const k = `${kind} ${name} ${Math.round(p[0] / 4)},${Math.round(p[1] / 4)},${Math.round(p[2] / 4)}`; const o = found.get(k); if (o) { o.n++; if (d < o.d) Object.assign(o, { d, e, dir, p }); } else found.set(k, { kind, name, p, n: 1, d, e, dir }); };
for (const spot of eyes) {
  const area = at(spot.x, spot.y - 1.9, spot.z); if (only.length && !only.includes(area)) continue;
  for (const up of [-0.3, 1.1]) {
    const e = [spot.x, spot.y + up, spot.z]; if (up > 0 && land.ray({ x: spot.x, y: spot.y - 0.3, z: spot.z }, { x: e[0], y: e[1] + 0.3, z: e[2] }) < 1) continue; looked++;
    for (let pitch = -60; pitch <= 60; pitch += TURN) { const c = Math.cos(pitch * RAD), dy = Math.sin(pitch * RAD), step = TURN / c;
      for (let yaw = (pitch * 7) % step; yaw < 360; yaw += step) {
        const dx = Math.sin(yaw * RAD) * c, dz = Math.cos(yaw * RAD) * c; rays++; const dir = [Math.round(yaw), pitch], wall = solid.ray({ x: e[0], y: e[1], z: e[2] }, { x: e[0] + dx * 90, y: e[1] + dy * 90, z: e[2] + dz * 90 }) * 90;
        for (const [tree, lo, hi] of [[near, 0.05, 34], [far, 24, 90]]) {
          tree.ray(...e, dx, dy, dz, 0.05, hi === 34 ? 60 : 200, hit); const [f, fi, b, bi, twin] = hit; const p = (t) => [e[0] + dx * t, e[1] + dy * t, e[2] + dz * t];
          // Where two slabs only touch, their edges share a line: a real one is still there a little to the side, three points of the picture at least.
          if (twin >= 0 && f > lo && f < hi && [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([u, v]) => { const m = Math.max(0.002, 0.03 / f); tree.ray(...e, dx + dz * u * m, dy + v * m, dz - dx * u * m, 0.05, f + 1, hit); return hit[4] >= 0; })) note('fight', [fi, twin].map((t) => tree.names[tree.of[t]].name).sort().join('+'), p(f), null, e, dir, f);
          if (bi >= 0 && b > Math.max(lo, 0.7) && b < hi && b < f - DEEP) { const q = tree.names[tree.of[bi]]; if (q.group === 'door' && inDoor(e)) break; /* The eye stands in a door that is open for it and shut in the picture. */ note('back', q.name, p(b), q.size, e, dir, b); break; }
          if (wall > lo && wall < hi && wall < f - 1 && !(f < wall + 9 && own(p(f)))) { note('gap', '', p(wall + 0.01), null, e, dir, wall); break; }
        }
      }
    }
  }
}
const list = [...found.values()].sort((a, b) => b.n / Math.max(1, b.d) - a.n / Math.max(1, a.d)), f1 = (l) => l.map((v) => v.toFixed(1)).join(' ');
console.log(`${looked} eyes, ${rays} rays, ${near.of.length} triangles near, ${far.of.length} far`);
for (const kind of ['back', 'fight', 'gap']) { const l = list.filter((o) => o.kind === kind), by = {}; for (const o of l) by[o.name] = (by[o.name] ?? 0) + 1; console.log(`${kind}: ${l.length} places ${JSON.stringify(by)}`); for (const o of l.slice(0, process.env.ALL ? Infinity : 40)) console.log(`  ${o.name || '-'} at ${f1(o.p)}  seen ${o.n} times, nearest ${o.d.toFixed(1)} m, eye ${f1(o.e)} looking ${o.dir.join(' ')}`); }
if (process.env.OUT) writeFileSync(process.env.OUT, JSON.stringify(list));
process.exit(list.length ? 1 : 0);
