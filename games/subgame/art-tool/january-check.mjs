// Looks at the files that the first ten runs of January bring, with numbers, before anybody looks with his eyes:
//   node games/subgame/art-tool/january-check.mjs <name ...>            files in art-tool/build/codex-model/<name>/out/
//   node games/subgame/art-tool/january-check.mjs <name> --file <x.glb>  the same questions to another file (to try this program itself)
// What is asked of each file stands in WANT below and says the same as art-tool/models/<name>.json.
// "NO" is a fault that must go before the motion comes into the game, "look" is something only eyes can decide. Exit code 1 when there is a NO.
// Nothing is written and nothing is started. Order and what comes afterwards: soulwork/docs/JANUARY.md.
import { existsSync, readFileSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), GAME = join(here, '../soulwork/assets/models/'), MODELS = join(here, 'models/');

// ---- What each run has to bring. `go` = [metres a second to its own left (+X), straight ahead (+Z)], the way the game moves it during the clip.
const side = (long, pace) => ({ 'walk-left': { long, go: [pace, 0], loop: 1, apart: 1 }, 'walk-right': { long, go: [-pace, 0], loop: 1, apart: 1 } });
const KINDS = ['', 'great-', 'axe-', 'maul-', 'pole-'], ARMS = { 'great-': 'rule', 'axe-': 'hook', 'maul-': 'maul', 'pole-': 'pole' };
const jogs = Object.fromEntries(KINDS.flatMap((k) => [['jogL', [4.7, 0]], ['jogR', [-4.7, 0]], ['jog-back', [0, -4.7]]].map(([n, go]) => [k + n, { long: 0.6, go, loop: 1, flight: 1, slip: 0.35, ahead: 0.54, legs: k ? n : undefined, holds: k ? ARMS[k] : undefined }])));
const sides = (name, long, pace) => Object.fromEntries(Object.entries(side(long, pace)).map(([k, v]) => [k.replace('walk', name), v])), loop = (long, more) => ({ long, loop: 1, ...more });
const roll = (holds) => ({ long: 0.62, holds, rolls: 1, ends: 1 });
export const WANT = {
  'sw-side-hookarm': { of: 'hookarm', clips: side(1, 1.8) },
  'sw-side-leadback': { of: 'leadback', clips: side(1.5, 0.85) },
  'sw-side-swallower': { of: 'swallower', clips: { ...side(2, 0.8), 'gulp-carry': { long: 0.9, go: [0, 3.4], loop: 1, flight: 1, near: ['gulp', 1.7] }, 'gulp-set': { long: 0.9, from: 'gulp-carry', to: 'idle' }, walk: { long: 2.2, go: [0, 1.2], loop: 1 } } },
  'sw-side-leaner': { of: 'leaner', clips: side(1.4, 0.6) },
  'sw-moves-caller2': { of: 'caller', clips: { idle: { long: 4, loop: 1, moves: { head: [0.12, 0.35], chest: [0.01, 0.08], hand: [0.1, 0.8] } }, turn: { long: 1.2, loop: 1, moves: { foot: [0.05, 0.4] } } } },
  'sw-moves-sidejog': { of: 'hero', clips: jogs },
  'sw-side-shutin': { of: 'shutin', clips: { ...side(1.3, 0.9), walk: { long: 1.3, go: [0, 1.2], loop: 1 } } },
  'sw-own-first': { of: 'hero', clips: { 'shears-heavy': { long: 1.2, hit: [0.46, 0.58], holds: 'shears', go: [0, 2.6 / 0.36], during: [0.24, 0.6], slip: 1e9, ends: 1 }, 'minute-hand-heavy': { long: 1.95, hit: [0.92, 1.04], holds: 'minute-hand', go: [0, 0.8 / 0.3], during: [0.64, 0.94], slip: 1.2, still: [0.44, 0.6], ends: 1 }, 'casting-spike-heavy': { long: 0.96, holds: 'casting-spike', hand: [0.42, [-0.25, 1.5, 0.55]], ends: 1 } } },
  'sw-own-roll': { of: 'hero', clips: { 'great-roll': roll('rule'), 'maul-roll': roll('maul'), 'pole-roll': roll('pole') } },
  'sw-side-striker': { of: 'striker', clips: sides('trudge', 1.2, 1) },
  'sw-side-ladler': { of: 'ladler', clips: { ...sides('shuffle', 1.6, 0.8), ...sides('hurries', 0.9, 1.8) } },
  'sw-side-trimmer': { of: 'trimmer', clips: sides('scurries', 0.44, 2) },
  'sw-side-miscast': { of: 'miscast', clips: { ...sides('creeps', 0.9, 1.6), ...sides('stalks', 1.6, 1), ...sides('sways', 1.3, 1.2) } },
  // New bodies: there is no older file to compare the bones with.
  'sw-hungout': { triangles: 1600, meshes: ['body'], clips: { hangs: loop(5) } },
  'sw-listener': { triangles: 2600, meshes: ['body'], clips: { listens: loop(4), uneasy: loop(2.4) } },
  'sw-linked': { triangles: 3200, meshes: ['upper', 'lower'], clips: { hangs: loop(5, { under: 1 }), reaches: loop(2, { under: 1 }) } },
  'sw-linkedone': { triangles: 1200, meshes: ['body'], clips: { lies: loop(3), crawls: loop(1.1, { go: [0, 1.3] }) } },
  'sw-scraper': { triangles: 3300, meshes: ['body', 'sack', 'flat'], clips: { scrapes: loop(2.2), stalks: loop(0.6, { go: [0, 3.3], flight: 1 }), steps: loop(1.2, { go: [0, 1.2] }) } },
  'sw-weigher': { triangles: 3200, meshes: ['body', 'beam'], clips: { waits: loop(4), rounds: loop(1.5, { go: [0, 2] }) } },
  'sw-underfloor': { triangles: 2200, meshes: ['body', 'boards'], clips: { listens: loop(4, { under: 1 }), drags: loop(1.2, { under: 1 }) } },
  'sw-flask': { things: {
    'sw-flask': { triangles: 700, size: [[0.06, 0.09], [0.14, 0.18], [0.06, 0.09]], meshes: ['flask', ...Array.from({ length: 10 }, (_, i) => 'knot' + (i + 1)), 'salt'], most: { knot: 34, salt: 60 } },
    'sw-flask-cord': { triangles: 220, size: [[0.02, 0.15], [0.003, 0.08], [0.02, 0.15]] },
    'sw-flask-salt': { triangles: 160, size: [[0.015, 0.045], [0.008, 0.045], [0.015, 0.045]] } } },
};

// ---- Reading a .glb and standing it in a pose.
const WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, FORM = { 5121: ['getUint8', 1, 255], 5123: ['getUint16', 2, 65535], 5125: ['getUint32', 4, 1], 5126: ['getFloat32', 4, 1] };
const turn = (q, v) => { const [x, y, z, w] = q, a = 2 * (y * v[2] - z * v[1]), b = 2 * (z * v[0] - x * v[2]), c = 2 * (x * v[1] - y * v[0]); return [v[0] + w * a + y * c - z * b, v[1] + w * b + z * a - x * c, v[2] + w * c + x * b - y * a]; };
const both = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
const far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), REST = { translation: [0, 0, 0], rotation: [0, 0, 0, 1], scale: [1, 1, 1] };
const base = (name) => name.replace(/\.\d+$/, '');

class Glb {
  constructor(path) {
    const b = readFileSync(path), n = b.readUInt32LE(12); this.path = path; this.bytes = b.length; this.d = JSON.parse(b.toString('utf8', 20, 20 + n)); this.bin = new DataView(b.buffer, b.byteOffset + 28 + n);
    this.nodes = this.d.nodes; this.up = new Map(this.nodes.flatMap((x, i) => (x.children ?? []).map((c) => [c, i]))); this.joints = [...new Set((this.d.skins ?? []).flatMap((s) => s.joints))];
    this.named = new Map(this.joints.map((i) => [base(this.nodes[i].name), i])); this.clips = new Map();
    for (const a of this.d.animations ?? []) {
      const tracks = a.channels.map((c) => { const s = a.samplers[c.sampler]; return { node: c.target.node, path: c.target.path, t: this.read(s.input).map((x) => x[0]), v: this.read(s.output), form: s.interpolation ?? 'LINEAR' }; });
      this.clips.set(a.name, { tracks, long: Math.max(...tracks.map((x) => x.t.at(-1))) });
    }
  }
  read(i) {
    const a = this.d.accessors[i], v = this.d.bufferViews[a.bufferView], [get, size, full] = FORM[a.componentType], w = WIDE[a.type], step = v.byteStride ?? w * size, at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0);
    return Array.from({ length: a.count }, (_, k) => Array.from({ length: w }, (_, j) => this.bin[get](at + k * step + j * size, true) / (a.normalized ? full : 1)));
  }
  /** Where every node stands and how it is turned, at a moment of a clip, or at rest. */
  pose(clip, t) {
    const now = new Map();
    for (const { node, path, t: k, v } of clip ? this.clips.get(clip).tracks : []) {
      let i = 0; while (i < k.length - 2 && k[i + 1] <= t) i++;
      const j = Math.min(i + 1, k.length - 1), f = j === i ? 0 : Math.min(1, Math.max(0, (t - k[i]) / (k[j] - k[i]))), a = v[i], b = v[j], s = path === 'rotation' && a.reduce((n, x, q) => n + x * b[q], 0) < 0 ? -1 : 1;
      let r = a.map((x, q) => x + (b[q] * s - x) * f); if (path === 'rotation') { const l = Math.hypot(...r); r = r.map((x) => x / l); }
      now.set(node + path, r);
    }
    const at = [], get = (i, p) => now.get(i + p) ?? this.nodes[i][p] ?? REST[p];
    const go = (i) => { if (at[i]) return at[i]; const p = get(i, 'translation'), q = get(i, 'rotation'), s = get(i, 'scale'), u = this.up.get(i); if (u === undefined) return at[i] = { p, q, s }; const o = go(u), m = turn(o.q, p.map((x, k) => x * o.s[k])); return at[i] = { p: m.map((x, k) => x + o.p[k]), q: both(o.q, q), s: s.map((x, k) => x * o.s[k]) }; };
    this.nodes.forEach((_, i) => go(i)); return at;
  }
  /** Points of the surface with the bones they hang on; `least` keeps their number small. */
  skin(most = 1600) {
    if (this.points) return this.points; this.points = [];
    this.nodes.forEach((n, i) => { if (n.mesh === undefined || /^Icosphere/.test(n.name)) return; for (const p of this.d.meshes[n.mesh].primitives) {
      const v = this.read(p.attributes.POSITION), step = Math.max(1, Math.floor(v.length / most)), J = n.skin !== undefined && p.attributes.JOINTS_0 !== undefined && this.read(p.attributes.JOINTS_0), W = J && this.read(p.attributes.WEIGHTS_0), s = this.d.skins?.[n.skin], I = J && this.read(s.inverseBindMatrices);
      for (let k = 0; k < v.length; k += step) {
        if (!J) { this.points.push({ mesh: n.name, on: [[i, 1, v[k]]] }); continue; }
        const on = [], sum = W[k].reduce((a, b) => a + b, 0) || 1;
        for (let q = 0; q < 4; q++) if (W[k][q] > 0.01) { const m = I[J[k][q]], [x, y, z] = v[k]; on.push([s.joints[J[k][q]], W[k][q] / sum, [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]]]); }
        this.points.push({ mesh: n.name, on });
      }
    } });
    return this.points;
  }
  stand(point, at) { const r = [0, 0, 0]; for (const [i, w, v] of point.on) { const b = at[i], m = turn(b.q, v.map((x, k) => x * b.s[k])); for (let k = 0; k < 3; k++) r[k] += w * (m[k] + b.p[k]); } return r; }
}

// ---- The questions.
const mm = (x) => Math.round(x * 1000) + ' mm', TICK = 1 / 60;
const cache = new Map(), open = (p) => { if (!cache.has(p)) cache.set(p, new Glb(p)); return cache.get(p); };
/** The outer points of a weapon, in the axes of the hand that holds it. */
const place = (name) => name && [GAME + name + '.glb', MODELS + `sw-arms/out/sw-${name}.glb`, MODELS + `sw-five/out/sw-${name}.glb`].find((p) => existsSync(p));
function tool(name) {
  const path = place(name); if (!path) return null;
  const g = open(path), at = g.pose(); return g.skin(300).map((p) => g.stand(p, at));
}

function motions(name, want, path, say) {
  const g = open(path), game = want.body ? open(want.body) : want.of ? open(GAME + want.of + '.glb') : g;
  if (want.triangles) { const n = g.nodes.filter((x) => x.mesh !== undefined && !/^Icosphere/.test(x.name)), all = n.reduce((s, x) => s + g.d.meshes[x.mesh].primitives.reduce((q, p) => q + g.d.accessors[p.indices ?? p.attributes.POSITION].count / 3, 0), 0), no = want.meshes.filter((m) => !n.some((x) => base(x.name) === m)); say(all <= want.triangles, `at most ${want.triangles} triangles`, String(all)); say(!no.length, 'all its meshes by name', no.length ? 'missing: ' + no.join(' ') : n.map((x) => x.name).join(' ')); }
  // The same body: every bone of the game's file rests in the same place, or clips.mjs will refuse and the figure would be bent.
  const lost = [...game.named.keys()].filter((b) => !g.named.has(b)), moved = [...game.named].filter(([b, i]) => { const j = g.named.get(b); if (j === undefined) return false; const a = game.nodes[i], c = g.nodes[j], p = a.translation ?? REST.translation, q = c.translation ?? REST.translation, r = a.rotation ?? REST.rotation, s = c.rotation ?? REST.rotation; return far(p, q) > 0.002 || Math.abs(r.reduce((n, x, k) => n + x * s[k], 0)) < 0.99999; }).map(([b]) => b);
  const strange = [...g.named.keys()].filter((b) => !game.named.has(b));
  say(!moved.length && !strange.length, 'bones as in the game', [moved.length && 'rest elsewhere: ' + moved, strange.length && 'not in the game: ' + strange].filter(Boolean).join('; '));
  if (lost.length) say(null, 'bones that only the game has', lost.join(' '));
  const extra = [...g.clips.keys()].filter((c) => !want.clips[c]); if (extra.length) say(null, 'clips nobody asked for (leave them out)', extra.join(' '));
  const skin = g.skin(), feet = ['L', 'R'].map((s) => [...g.named].filter(([b]) => b === 'foot' + s || b === 'toe' + s).map(([, i]) => i));
  const soles = feet.map((f) => skin.filter((p) => p.on.reduce((n, [i, w]) => n + (f.includes(i) ? w : 0), 0) > 0.6));
  for (const [clip, w] of Object.entries(want.clips)) {
    const c = g.clips.get(clip), ask = (ok, what, got = '') => say(ok, `${clip}: ${what}`, got); if (!c) { ask(false, 'is there'); continue; }
    ask(Math.abs(c.long - w.long) < 0.02, `lasts ${w.long} s`, c.long.toFixed(2) + ' s');
    if (c.tracks.some((t) => t.form !== 'LINEAR')) ask(false, 'linear keys');
    const bare = [...g.named].filter(([, i]) => !c.tracks.some((t) => t.node === i)).map(([b]) => b); if (bare.length) ask(null, 'bones without keys (they stay as at rest)', bare.join(' '));
    const n = Math.round(c.long / TICK), T = Array.from({ length: n + 1 }, (_, i) => (i / n) * c.long), P = T.map((t) => g.pose(clip, t)), root = g.named.get('root'), dt = c.long / n;
    if (root !== undefined) { const off = Math.max(...P.map((p) => far(p[root].p, P[0][root].p))); ask(off < 0.003, 'the root stays', mm(off)); }
    const bones = g.joints, worst = (a, b) => bones.reduce((m, i) => { const d = far(a[i].p, b[i].p); return d > m[0] ? [d, g.nodes[i].name] : m; }, [0, '']);
    if (w.loop) {
      const [gap, who] = worst(P[0], P[n]); ask(gap < 0.01, 'closes', `${mm(gap)} ${who}`);
      // Speed over the seam against the greatest change of speed that this clip has anywhere else.
      const change = (a, b, d) => Math.max(...bones.map((i) => Math.hypot(...[0, 1, 2].map((k) => a[i].p[k] - 2 * b[i].p[k] + d[i].p[k]))) ) / dt, inside = P.slice(2).map((_, i) => change(P[i], P[i + 1], P[i + 2])), seam = change(P[n - 1], P[0], P[1]);
      ask(seam < Math.max(0.6, 1.5 * Math.max(...inside)), 'goes on at the same speed over the seam', seam.toFixed(2) + ' m/s');
    }
    // Nothing leaps from one picture to the next.
    let leap = [0, '', 0]; for (let i = 1; i <= n; i++) for (const b of bones) { const q = Math.abs(P[i][b].q.reduce((s, x, k) => s + x * P[i - 1][b].q[k], 0)), a = (Math.acos(Math.min(1, q)) * 360) / Math.PI / dt / 30; if (a > leap[0]) leap = [a, g.nodes[b].name, T[i]]; }
    ask(leap[0] < 60 || (w.loop ? false : null), 'no bone turns 60 degrees in a thirtieth of a second', `${Math.round(leap[0])} ${leap[1]} at ${leap[2].toFixed(2)} s`);
    // The mannequin's own sword does not count where another weapon is held: that one is asked about below.
    const S = P.map((p) => skin.map((q) => g.stand(q, p))), low = S.reduce((m, s, i) => { let k = 0; s.forEach((v, j) => { if (v[1] < s[k][1] && !(w.holds && skin[j].mesh === 'sword')) k = j; }); return s[k][1] < m[0] ? [s[k][1], T[i], skin[k].mesh] : m; }, [9, 0, '']);
    if (!w.under) ask(low[0] > -0.016, 'nothing under the floor', `${mm(low[0])} (${low[2]}) at ${low[1].toFixed(2)} s`);
    if (w.go && w.slip !== 1e9) {
      // A place of the sole that lies on the floor in two pictures running must go against the way as fast as the game moves the body.
      const may = w.slip ?? Math.max(0.12, 0.12 * Math.hypot(...w.go)), [from, to] = w.during ?? [0, c.long], slide = []; let held = 0, asked = 0, drags = 0; const ids = soles.map((s) => s.map((p) => skin.indexOf(p)));
      for (let i = 1; i <= n; i++) { if (T[i] <= from || T[i] > to) continue; asked++; const now = [];
        for (const f of ids) { const on = f.filter((k) => S[i][k][1] < 0.018 && S[i - 1][k][1] < 0.018); if (on.length < 2) continue; const v = [0, 2].map((k) => on.reduce((s, j) => s + S[i][j][k] - S[i - 1][j][k], 0) / on.length / dt); now.push(Math.hypot(v[0] + w.go[0], v[1] + w.go[1])); }
        // One foot carries him; the other may already be leaving, but must not be drawn over the floor for long.
        if (!now.length) continue; held++; slide.push(Math.min(...now)); if (Math.max(...now) > Math.max(0.4, 2 * may)) drags++; }
      slide.sort((a, b) => a - b); const mid = slide[slide.length >> 1] ?? 9, most = slide[Math.floor(slide.length * 0.9)] ?? 9;
      ask(mid < may && most < 3 * may, `the standing foot keeps its place (under ${may.toFixed(2)} m/s)`, `half of the time ${mid.toFixed(2)}, nine tenths ${most.toFixed(2)} m/s`);
      if (!w.during) ask(drags / asked < 0.2 ? true : drags / asked < 0.35 ? null : false, 'no foot is drawn over the floor', `${Math.round((drags / asked) * 100)} % of the time`);
      if (!w.during) ask(held / asked > (w.flight ? 0.35 : 0.9), w.flight ? 'a foot on the floor for more than a third of the time' : 'one foot always stands', Math.round((held / asked) * 100) + ' %');
    }
    const ankle = feet.map((f) => f.find((i) => /^foot/.test(base(g.nodes[i].name))));
    if (w.apart) { const gap = Math.min(...P.map((p) => p[ankle[0]].p[0] - p[ankle[1]].p[0])); ask(gap > 0.02, 'the feet never cross', `nearest ${mm(gap)}`); }
    if (w.ahead) { const l = Math.hypot(...w.go), lead = P.map((p) => (p[ankle[0]].p[0] * w.go[0] + p[ankle[0]].p[2] * w.go[1]) / l), k = lead.indexOf(Math.max(...lead)), d = Math.abs(T[k] - w.ahead); ask(Math.min(d, c.long - d) < 0.05, `left foot furthest ahead at ${w.ahead} s`, T[k].toFixed(2) + ' s'); }
    if (w.legs && g.clips.has(w.legs)) { const ids = [...g.named].filter(([b]) => /^(hips|leg|shin|foot|toe)/.test(b)).map(([, i]) => i), d = Math.max(...T.map((t, i) => { const q = g.pose(w.legs, t); return Math.max(...ids.map((b) => far(q[b].p, P[i][b].p))); })); ask(d < 0.005, `legs the same as in ${w.legs}`, mm(d)); }
    const meet = (p, file, clip2, t) => { const o = file.pose(clip2, t); return [...g.named].filter(([b]) => file.named.has(b)).reduce((m, [b, i]) => { const d = far(p[i].p, o[file.named.get(b)].p); return d > m[0] ? [d, b] : m; }, [0, '']); };
    const show = ([d, b]) => `${mm(d)} ${b}`;
    if (w.from && g.clips.has(w.from)) { const d = meet(P[0], g, w.from, 0); ask(d[0] < 0.02, `begins as ${w.from}`, show(d)); }
    if (w.to && game.clips.has(w.to)) { const d = meet(P[n], game, w.to, 0); ask(d[0] < 0.03, `ends as ${w.to} begins`, show(d)); }
    if (w.near && game.clips.has(w.near[0])) { const d = meet(P[0], game, ...w.near); ask(d[0] < 0.45 ? true : null, `begins near ${w.near[0]} at ${w.near[1]} s`, show(d)); }
    if (w.apart && game.clips.has('idle')) { const d = meet(P[0], game, 'idle', 0); ask(d[0] < 0.45 ? true : null, 'begins near idle', show(d)); }
    for (const [part, [least, most]] of Object.entries(w.moves ?? {})) for (const [b, i] of g.named) if (b === part || (part !== 'head' && b.startsWith(part))) { const way = Math.max(...P.map((p) => Math.max(...P.map((q) => far(p[i].p, q[i].p))))); ask(way > most ? false : way >= least ? true : part === 'hand' ? null : false, `${b} moves ${least * 1000} to ${most * 1000} mm`, mm(way)); }
    if (w.still) { const d = Math.max(...P.filter((_, i) => T[i] >= w.still[0] && T[i] <= w.still[1]).map((p, _, l) => worst(p, l[0])[0])); ask(d < 0.015, `stands still from ${w.still.join(' to ')} s`, mm(d)); }
    // The weapon: the file only has the hand, the game puts the weapon into it. The same is done here.
    const edge = w.holds && tool(w.holds), hand = g.named.get('gripR'); if (w.holds && !edge) ask(null, 'no file of the weapon', w.holds);
    if (edge && hand !== undefined) {
      const E = P.map((p) => edge.map((v) => turn(p[hand].q, v).map((x, k) => x + p[hand].p[k]))), under = E.reduce((m, e, i) => { const y = Math.min(...e.map((v) => v[1])); return y < m[0] ? [y, T[i]] : m; }, [9, 0]);
      const gone = w.hand && under[1] > w.hand[0]; ask(gone ? null : under[0] > -0.03, `${w.holds} never in the ground`, `${mm(under[0])} at ${under[1].toFixed(2)} s`);
      const out = edge.reduce((m, v, i) => (Math.hypot(...v) > Math.hypot(...edge[m]) ? i : m), 0), fast = E.slice(1).map((e, i) => far(e[out], E[i][out]) / dt), k = fast.indexOf(Math.max(...fast)), when = T[k + 1];
      if (w.hit) ask(when >= w.hit[0] - 0.05 && when <= w.hit[1] + 0.05, `point fastest during the hit, ${w.hit.join(' to ')} s`, `${fast[k].toFixed(1)} m/s at ${when.toFixed(2)} s`);
    }
    if (w.hand && hand !== undefined) { const p = g.pose(clip, w.hand[0])[hand].p; ask(far(p, w.hand[1]) < 0.12, `right hand at ${w.hand[0]} s where the weapon leaves it`, p.map((x) => x.toFixed(2)).join(' ')); }
    if (w.ends) { const kind = Object.keys(ARMS).find((k) => clip.startsWith(k)) ?? (clip.startsWith('minute') ? 'great-' : ''), r = kind + 'ready'; if (game.clips.has(r)) { const d = meet(P[n], game, r, 0); ask(d[0] < 0.12 ? true : null, `ends as ${r} begins`, show(d)); } }
  }
}

function things(want, dir, say) {
  const shared = new Set();
  for (const [name, w] of Object.entries(want.things)) {
    const path = join(dir, name + '.glb'), ask = (ok, what, got = '') => say(ok, `${name}: ${what}`, got); if (!existsSync(path)) { ask(false, 'is there'); continue; }
    const g = open(path), at = g.pose(), count = new Map(); let size = [[9, -9], [9, -9], [9, -9]];
    g.nodes.forEach((n, i) => { if (n.mesh === undefined) return; for (const p of g.d.meshes[n.mesh].primitives) { count.set(base(n.name), (count.get(base(n.name)) ?? 0) + g.d.accessors[p.indices ?? p.attributes.POSITION].count / 3); if (p.attributes.COLOR_0 !== undefined) ask(false, 'no vertex colours'); for (const v of g.read(p.attributes.POSITION)) { const q = turn(at[i].q, v.map((x, k) => x * at[i].s[k])).map((x, k) => x + at[i].p[k]); size = size.map(([a, b], k) => [Math.min(a, q[k]), Math.max(b, q[k])]); } } });
    const all = [...count.values()].reduce((a, b) => a + b, 0), box = size.map(([a, b]) => b - a);
    ask(all <= w.triangles, `at most ${w.triangles} triangles`, String(all));
    ask(w.size.every(([a, b], k) => box[k] >= a && box[k] <= b), 'as large as ordered', box.map(mm).join(' x '));
    ask(size.every(([a, b]) => a < 0 && b > 0) ? true : null, 'the origin lies inside', size.map((s) => s.map(mm).join('..')).join(' | '));
    if (w.meshes) { const no = w.meshes.filter((m) => !count.has(m)); ask(!no.length, 'all its parts by name', no.length ? 'missing: ' + no.join(' ') : w.meshes.length + ' parts'); }
    for (const [part, most] of Object.entries(w.most ?? {})) { const over = [...count].filter(([m, c]) => m.startsWith(part) && c > most); ask(!over.length, `each ${part} at most ${most} triangles`, over.map((x) => x.join(' ')).join(', ')); }
    if (g.d.skins?.length || g.d.animations?.length) ask(false, 'no skeleton, no motion');
    if ((g.d.materials ?? []).some((m) => m.alphaMode === 'BLEND')) ask(false, 'painted, not transparent');
    for (const image of g.d.images ?? []) { const v = g.d.bufferViews[image.bufferView], b = Buffer.from(g.bin.buffer, g.bin.byteOffset + (v.byteOffset ?? 0), v.byteLength), px = sizeOf(b); ask(px[0] <= 512 && px[1] <= 512, 'a picture of at most 512 x 512', px.join(' x ')); shared.add(b.toString('base64')); }
  }
}
/** Width and height of a jpeg or png. */
function sizeOf(b) { if (b[0] === 0x89) return [b.readUInt32BE(16), b.readUInt32BE(20)]; for (let i = 2; i < b.length; ) { const m = b[i + 1]; if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)]; i += 2 + b.readUInt16BE(i + 2); } return [0, 0]; }

/** What a brief of blows says itself: the numbered motions with their lengths, and the body they are made for. */
function read(name) {
  const path = MODELS + name + '.json'; if (!existsSync(path)) return null; const b = JSON.parse(readFileSync(path, 'utf8')), body = (b.refs ?? []).find((r) => r.endsWith('.glb')), clips = {};
  for (const m of (b.keep ?? '').matchAll(/^ {2}\d+ ([\w-]+), ([\d.]+) s\b(, loop)?/gm)) clips[m[1]] = { long: +m[2], loop: m[3] ? 1 : 0 };
  return body && Object.keys(clips).length ? { body: join(here, '..', body), clips } : null;
}

/** Asks everything about one run. Returns the number of faults. */
export function check(name, file) {
  const want = WANT[name] ?? read(name); if (!want) { console.log(`${name}: nothing is written here about it`); return 1; }
  const dir = join(here, 'build/codex-model', name, 'out'), rows = [], say = (ok, what, got = '') => rows.push([ok === null ? 'look' : ok ? 'ok' : 'NO', what, got]);
  const path = file ?? join(dir, name + '.glb');
  if (want.things) things(want, file ?? dir, say); else if (!existsSync(path)) say(false, 'the file is there', path); else motions(name, want, path, say);
  if (!file) for (const f of ['sheet.png', 'notes.md']) say(existsSync(join(dir, f)), f + ' is there');
  const bad = rows.filter((r) => r[0] === 'NO').length;
  console.log(`\n${name}${existsSync(path) && !statSync(path).isDirectory() ? `  ${Math.round(statSync(path).size / 1024)} KB` : ''}  ${bad ? bad + ' x NO' : 'no fault in the numbers'}`);
  for (const [a, b, c] of rows) if (a !== 'ok' || process.argv.includes('--all')) console.log(`  ${a.padEnd(4)} ${b}${c ? '   ' + c : ''}`);
  return bad;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2).filter((x) => x !== '--all'), k = a.indexOf('--file'), file = k >= 0 ? a.splice(k, 2)[1] : undefined;
  if (a[0] === '--clips') { console.log(JSON.stringify(Object.entries((WANT[a[1]] ?? read(a[1])).clips).map(([clip, w]) => [clip, w.long, place(w.holds) ?? null]))); process.exit(0); }
  if (!a.length) { console.error('Usage: node january-check.mjs <name ...> [--file <x.glb>] [--all]\n' + Object.keys(WANT).join('\n')); process.exit(2); }
  process.exit(a.map((n) => check(n, file)).some(Boolean) ? 1 : 0);
}
