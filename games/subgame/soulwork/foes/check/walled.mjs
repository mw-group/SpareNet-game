// Whether what a boss is about to do stays in the picture while he is driven to a wall, into a corner, or under a low roof:
//   node foes/check/walled.mjs [boss ...] [--fights 10] [--secs 90] [--worst 4] [--up 0]
// --up 1: as if the eye looked six degrees higher, to see what that would give.
// The real land, the real foe, the real eye, locked on. The hero is a player who knows the fight, but he is kept within a step or two of
// his spot and never dies, and the boss goes through all its phases by the clock. For every blow: all that is drawn back for it (arms and what
// they hold) and the breast, in the last 1.2 seconds before it is let loose. It is out when two thirds of it are not to be seen: outside the picture,
// behind land, or behind him.
import { registerHooks } from 'node:module'; import { existsSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
registerHooks({ resolve(spec, ctx, next) { if (!spec.startsWith('.') || /\.(ts|mjs|json|mts)$/.test(spec)) return next(spec, ctx); const at = fileURLToPath(new URL(spec, ctx.parentURL)); return next(existsSync(at + '.ts') ? spec + '.ts' : spec + '/index.ts', ctx); } });
const args = process.argv.slice(2), flag = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : Number(args.splice(i, 2)[1]); }, FIGHTS = flag('fights', 10), SECS = flag('secs', 90), WORST = flag('worst', 4), UP = flag('up', 0);
const MAIN = /walled\.mjs$/.test(process.argv[1]);
const { parts } = await import('../../parts.ts'), { World, fresh, within } = await import('../../world.ts'), { Eye } = await import('../../camera.ts'), { BOXES, putAt } = await import('../boxes.ts');
const { deeds, fighter } = await import('../../gear/check-play.mjs'), get = async (n) => (await import(`../../content/${n}.ts`)).default, T = { gear: await get('gear'), blows: await get('blows'), foes: await get('foes') }, ALL = await get('areas');
const RAD = Math.PI / 180, DT = 1 / 60, rnd = (s) => () => (s = (s * 48271) % 2147483647) / 2147483647;
const mul = (a, b) => [0, 1, 2].map((i) => [0, 1, 2].map((j) => a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j])), app = (a, v) => a.map((q) => q[0] * v[0] + q[1] * v[1] + q[2] * v[2]), add = (a, b) => a.map((x, i) => x + b[i]);
const rot = ([x, y, z]) => { const [a, b, c] = [x * RAD, y * RAD, z * RAD]; return mul([[Math.cos(b), 0, Math.sin(b)], [0, 1, 0], [-Math.sin(b), 0, Math.cos(b)]], mul([[1, 0, 0], [0, Math.cos(a), -Math.sin(a)], [0, Math.sin(a), Math.cos(a)]], [[Math.cos(c), -Math.sin(c), 0], [Math.sin(c), Math.cos(c), 0], [0, 0, 1]])); };
/** Middle and far end of every part, as the foe stands at the origin and looks along +z. */
function ends(f, pose, t) { const put = putAt(f, pose, t), w = {}, out = {}; for (const p of f.parts) { const u = p.on ? w[p.on] : { r: rot([0, 0, 0]), o: [0, 0, 0] }, q = put[p.id], R = mul(u.r, rot(q.r)), o = add(u.o, app(u.r, add(p.at, q.m))); w[p.id] = { r: R, o }; if (p.size && q.s[0] > 0.01) { const c = p.mid ?? [0, 0, 0], l = p.size.indexOf(Math.max(...p.size)), far = c.map((v, i) => v + (i === l ? (v < 0 ? -1 : 1) * p.size[i] * 0.45 : 0)); out[p.id] = add(o, app(R, c)); out[p.id + '+'] = add(o, app(R, far)); } } return out; }
/** The accepted model where there is one: its meshes and what its clips are called in this phase; else the block figure. */
const { skin } = await import('./skin.mjs'), { MODELS, FIGURES } = await import('../../models.ts'), SKINS = new Map();
function form(sort, phase) {
  const k = sort + phase; if (SKINS.has(k)) return SKINS.get(k); const at = fileURLToPath(new URL(`../../assets/${MODELS[sort] ?? 'none'}`, import.meta.url)); let q = null;
  if (existsSync(at)) { const m = SKINS.get(sort) ?? skin(at), own = FIGURES[sort]?.foe?.phases?.[phase] ?? { show: '', prefix: '' }, show = own.show ? [own.show] : Object.keys(m.meshes).filter((n) => !/^stub/.test(n)); SKINS.set(sort, m); const name = (id) => (m.clips[own.prefix + id] ? own.prefix + id : id), idle = own.idle ?? 'idle'; q = { has: (id) => !!m.clips[name(id)], at: (id, t) => m.at(id ? name(id) : idle, t, show) }; }
  SKINS.set(k, q); return q;
}
/** All points of it at a moment, and which of them say what comes: those drawn at least half as far from how it stands as the one drawn farthest. */
const TELL = new Map(), POSE = new Map(); export function pose(sort, phase, mv, t) {
  const f = form(sort, phase), solid = f?.has(mv.id), box = BOXES[sort], at = (id, u) => (solid ? f.at(id, u) : Object.values(ends(box, id ?? box.stand[0], u))), k = [sort, phase, mv.id].join(), u = Math.round(t * 15) / 15, all = POSE.get(k + u) ?? at(mv.id, u); POSE.set(k + u, all);
  if (!TELL.has(k)) { const a = at(null, 0), far = at(mv.id, mv.hit - 0.05).map((q, i) => Math.hypot(...q.map((v, n) => v - (a[i]?.[n] ?? v)))), most = far.reduce((x, y) => Math.max(x, y), 0); TELL.set(k, far.map((d) => d >= most / 2)); }
  return [all, TELL.get(k), solid];
}

/** Whether 1.8 m of a line it draws on the ground can be seen (lines.ts lays them where the block figure has them). */
function lined(sort, id, t, sees) { const f = BOXES[sort], l = f.parts.filter((p) => p.id.startsWith('line')); if (!l.length) return false; const put = putAt(f, id, t); return l.some((p) => { const { r, s } = put[p.id], long = p.size[2] * s[2], q = r[1] * RAD; if (long < 1.8 || p.size[0] * s[0] < 0.02) return false; let n = 0; for (let d = 0.15; d < long; d += 0.3) if (sees([p.at[0] + Math.sin(q) * d, 0.05, Math.cos(q) * d])) n++; return n >= 6; }); }
/** 0 seen, 1 outside the picture, 2 behind land, 3 behind the hero. */
export function shows(eye, h, g, p) {
  const { eye: q, at: t, fov } = eye.look, f = [t.x - q.x, t.y - q.y, t.z - q.z], n = Math.hypot(...f); for (let i = 0; i < 3; i++) f[i] /= n;
  const s = Math.hypot(f[0], f[2]) || 1, side = [f[2] / s, 0, -f[0] / s], up = [f[1] * side[2], f[2] * side[0] - f[0] * side[2], -f[1] * side[0]], wide = Math.tan(fov / 2 * RAD), d = [p[0] - q.x, p[1] - q.y, p[2] - q.z], dot = (v) => d[0] * v[0] + d[1] * v[1] + d[2] * v[2], z = dot(f);
  if (z < 0.1 || Math.abs(dot(side)) > z * wide * 16 / 9 || Math.abs(dot(up)) > z * wide) return 1;
  if (g.ray(q, { x: p[0], y: p[1], z: p[2] }, 0, true) < 0.97) return 2;
  // Near a wall he is drawn as a faint shadow only (art/faint.mjs): then he hides nothing.
  if (eye.room > 1.6) for (const y of [0.9, 1.2, 1.5]) { const c = [h.x - q.x, h.y + y - q.y, h.z - q.z], l = Math.hypot(...d), k = Math.max(0, Math.min(l, (c[0] * d[0] + c[1] * d[1] + c[2] * d[2]) / l)); if (k < l - 0.3 && Math.hypot(...c.map((v, i) => v - d[i] / l * k)) < 0.17) return 3; }
  return 0;
}
const NAME = { open: 'in the open', wall: 'at a wall', corner: 'in a corner', roof: 'under a low roof' };
const bosses = !MAIN ? [] : args.length ? args : ['swallower', 'household', 'straightener'];
for (const sort of bosses) {
  const A = ALL.filter((a) => (a.rooms ?? []).some((r) => r.boss === sort)), room = A[0].rooms.find((r) => r.boss === sort), G = await import('../../gear/gear.ts'), base = { ...fresh(''), ...deeds('sword', { up: 3, stats: {} }), weight: 10 };
  const home = A.flatMap((a) => a.foes).find((f) => (f.kind ?? f.sort) === sort)?.at[1] ?? room.y0;
  const g = new World(parts(T), A, structuredClone(base), 1).ground, build = G.build(base), spots = { open: [], wall: [], corner: [], roof: [] }, X = room.p.map((p) => p[0]), Z = room.p.map((p) => p[1]);
  // Only a wall that stands higher than the eye counts: over a lower one it looks out freely.
  for (let x = Math.min(...X) + 0.6; x < Math.max(...X); x += 0.5) for (let z = Math.min(...Z) + 0.6; z < Math.max(...Z); z += 0.5) {
    if (!within(room.p, x, z)) continue; const y = g.floorAt(x, z, home + 1.2); if (y === null || Math.abs(y - home) > 1.2 || g.blocked(x, z, y, 0.4)) continue;
    const near = [0, 45, 90, 135, 180, 225, 270, 315].map((a) => { const l = (e) => 6 * g.ray({ x, y: y + e, z }, { x: x + Math.sin(a * RAD) * 6, y: y + e, z: z + Math.cos(a * RAD) * 6 }, 0, true); return Math.max(l(1.2), l(2.6)); }), up = 6 * g.ray({ x, y: y + 1, z }, { x, y: y + 7, z }, 0, true) + 1, shut = [0, 2, 4, 6].filter((i) => near[i] < 1.3), wide = near.filter((l) => l > 5).length;
    if (wide >= 2 && up < 4.6) spots.roof.push([x, y, z, up]);
    else if (shut.length >= 2 && shut.some((i) => shut.includes((i + 2) % 8)) && wide >= 2) spots.corner.push([x, y, z]); else if (shut.length === 1 && wide >= 3) spots.wall.push([x, y, z]); else if (wide === 8) spots.open.push([x, y, z]);
  }
  for (const [where, list] of Object.entries(spots)) {
    if (!list.length) { console.log(`${sort}, ${NAME[where]}: there is no such place in its room`); continue; }
    const r = rnd(77), blows = {}; let fights = 0;
    for (let n = 0; n < FIGHTS; n++) {
      const [x, y, z] = list[Math.floor(r() * list.length)], w = new World(parts(T), A, structuredClone(base), 100 + n), b = w.all.find((f) => (f.kind ?? f.sort) === sort), h = w.hero, eye = new Eye(), mind = fighter('skilled', 'roll', rnd(500 + n)); if (!b) { console.log('no', sort); break; }
      w.walk.put(h, x, y, z, Math.atan2(b.x - x, b.z - z) / RAD); w.boss = b; w.room = room; eye.behind(h); w.parts.rouse(b); const full = b.hpMax; fights++; let id = '', log = null;
      for (let k = 0; k < SECS * 60; k++) {
        h.hp = h.hpMax; h.drinks = 0; if (b.stance !== 'dead') b.hp = Math.max(full * 0.06, full * (1 - k / (SECS * 60))); if (b.stance === 'dead') break;
        const v = w.foes.includes(b) ? mind({ field: w, h, up: [b], build: build, lumps: [] }) : { x: 0, z: 0 };
        // Driven to his spot: whatever would take him away from it leads along it at the most.
        const away = Math.hypot(h.x - x, h.z - z); if (away > 1.4) { const a = Math.atan2(x - h.x, z - h.z); v.x = (v.x ?? 0) * 0.3 + Math.sin(a); v.z = (v.z ?? 0) * 0.3 + Math.cos(a); }
        v.target = b; w.step({ ...{ run: false, light: false, heavy: false, heavyHold: false, guardPress: false, guard: false, roll: false, drink: false, use: false }, ...v }); w.take?.();
        if (h.stance === 'dead') { h.stance = 'idle'; h.t = 0; }
        eye.update(DT, h, w.ground, b, { x: 0, y: 0 }, false, (b.lift ?? 0) + UP, 1);
        const mv = b.stance === 'act' ? T.foes[sort].moves[b.move] : null; if (!mv || !mv.damage && !mv.grab || !BOXES[sort].poses[mv.id]) { log = null; id = ''; continue; }
        const key = b.move + Math.round((w.now - b.t / (b.pace || 1)) * 5); if (key !== id) { id = key; log = { n: 0, out: [0, 0, 0, 0], both: 0, done: false }; }
        if (b.t < mv.hit && b.t > Math.max(0.1, mv.hit - 1.2)) {
          const c = Math.cos(b.face * RAD), s = Math.sin(b.face * RAD), put = (p) => [b.x + p[0] * c + p[2] * s, b.y + (b.lift ?? 0) + p[1], b.z + p[2] * c - p[0] * s], [all, says] = pose(sort, w.parts.phase(b) || 0, mv, b.t), why = [0, 0, 0, 0]; let n = 0, body = 0, a = 0;
          if (k % 3) continue; all.forEach((q, i) => { const v = shows(eye, h, w.ground, put(q)); if (!v) body++; if (says[i]) { n++; why[v]++; } });
          // Two thirds of it out of sight: then it tells him little. Why, says the greatest part of what is missing.
          if (why[0] < n / 3) a = why.indexOf(Math.max(...why.slice(1)), 1); const m = body < all.length / 3;
          // A line on the ground says it as well, if a piece as long as a man lies in the picture.
          if (a && lined(sort, mv.id, b.t, (p) => !shows(eye, h, w.ground, put(p)))) { log.line = (log.line ?? 0) + 1; a = 0; }
          log.n++; log.out[a]++; if (a && m) log.both++;
        } else if (b.t >= mv.hit && !log.done && log.n) { log.done = true; const q = (blows[mv.id] ??= { n: 0, half: 0, all: 0, why: [0, 0, 0, 0], both: 0 }); q.n++; q.near = (q.near ?? 0) + (eye.room < 2.5 ? 1 : 0); const out = 1 - log.out[0] / log.n; if (out > 0.5) q.half++; if (out > 0.85) q.all++; if (log.both / log.n > 0.5) q.both++; log.out.forEach((v, i) => (q.why[i] += v)); }
      }
    }
    const sum = (k) => Object.values(blows).reduce((s, q) => s + q[k], 0), name = NAME[where];
    console.log(`${sort}, ${name} (${list.length} spots): ${fights} fights, ${sum('n')} blows, the eye nearer than 2.5 m in ${sum('near')}; what says it is out for more than half of the time in ${sum('half')}, nearly all the time in ${sum('all')}, and the breast with it in ${sum('both')}`);
    for (const [id, q] of Object.entries(blows).sort((a, b) => b[1].half / b[1].n - a[1].half / a[1].n).slice(0, WORST)) { const all = q.why.reduce((a, b) => a + b, 0); console.log(`   ${id.padEnd(12)} ${q.half} of ${q.n}; of the time: outside ${Math.round(100 * q.why[1] / all)} %, behind land ${Math.round(100 * q.why[2] / all)} %, behind him ${Math.round(100 * q.why[3] / all)} %`); }
  }
}
