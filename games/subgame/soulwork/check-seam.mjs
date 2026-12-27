// Where two areas meet: node games/subgame/soulwork/check-seam.mjs [an older content/areas.ts]
// Walks over every seam both ways, leaves the game at every step of it and comes back; leans on a seam whose other side is
// not there yet; with an older land, comes back from everywhere in it with an old save.
// The land is another one at every step of the great scale (borders.ts): all of them are walked side by side; STEP=1 walks only that one.
import { spawn } from 'node:child_process';
if (!process.env.STEP) { const runs = [0, 1, 2, 3].map((step) => new Promise((done) => { const p = spawn(process.execPath, process.argv.slice(1), { env: { ...process.env, STEP: String(step) }, stdio: ['ignore', 'pipe', 'inherit'] }); let out = ''; p.stdout.on('data', (d) => { out += d; }); p.on('close', (code) => { console.log(`step ${step}: ${out.trim()}`); done(code); }); })); process.exit((await Promise.all(runs)).some(Boolean) ? 1 : 0); }
import { registerHooks } from 'node:module'; import { pathToFileURL } from 'node:url';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { parts } = await import('./parts.ts'), { World, fresh, still } = await import('./world.ts'), gear = await import('./gear/gear.ts');
/** The areas that are there at this step, and no word of the others. */
const there = (l, step) => { const on = l.filter((a) => !a.when || a.when.includes(step)), is = (id) => on.some((a) => a.id === id); for (const a of on) { a.next = a.next.filter(is); for (const k of ['seams', 'joins', 'ways']) if (a[k]) a[k] = a[k].filter((s) => is(s.to)); a.links = a.links.filter((q) => !q.to || is(q.to)); } return on; };
const get = async (n) => (await import(`./content/${n}.ts`)).default, { asOf } = await import('./borders.ts'), now = { step: Number(process.env.STEP), done: [] }, all = await get('areas'), areas = there(all.map((a) => asOf(a, now)), now.step), tables = [await get('gear'), await get('blows'), await get('foes')];
let sent = 0, faults = 0, checks = 0; const ok = (v, what) => { checks++; if (!v) { faults++; if (faults < 40) console.log('FAULT', what); } };
const doors = areas.flatMap((a) => a.doors.map((d) => d.id)), n1 = (l) => l.map((v) => (+v).toFixed(1)).join(' ');
/** The same choice as in play.ts: the area he stands in and the one he would wake in. */
const open = (deeds) => { const need = new Set([deeds.at ? deeds.area : '', deeds.restArea].map((id) => Math.max(0, areas.findIndex((a) => a.id === id)))); return new World(parts({ gear: tables[0], blows: tables[1], foes: tables[2] }), [...need].map((i) => areas[i]), deeds); };
const run = (w, s, wish = () => ({})) => { for (let i = 0; i < s * 60; i++) { w.step({ ...still(), ...wish(w, i) }); w.take(); } };
const calm = (w) => { w.all = []; w.foes = []; return w; };
const base = (more) => ({ ...fresh(''), ...gear.freshGear(), done: [...doors], ...more });
parts({ gear: tables[0], blows: tables[1], foes: tables[2] });
/** Whether somebody who goes on from this save stands where he stood. */
const back = (deeds, at, what, lamp = false) => { const w = calm(open(JSON.parse(JSON.stringify(deeds)))), h = w.hero; run(w, 1.2); if (lamp && w.deeds.at === null) { ok(h.way === 'ground' && h.stance !== 'dead', what + ': does not wake'); sent++; return; } const d = Math.hypot(h.x - at[0], h.z - at[2]); ok(h.way === 'ground' && h.stance !== 'dead' && d < 2 && Math.abs(h.y - at[1]) < (lamp ? 4 : 1), `${what}: saved at ${n1(at)} in ${deeds.area}, found ${h.way} ${h.stance} at ${n1([h.x, h.y, h.z])}`); };

for (const a of areas) for (const s of a.seams ?? []) {
  if (s.one === false) { ok(areas.find((q) => q.id === s.to)?.seams?.some((q) => q.to === a.id && q.one), `${a.id} to ${s.to}: nobody comes down there`); continue; }
  const b = areas.find((q) => q.id === s.to), mid = [(s.a[0] + s.b[0]) / 2, (s.a[1] + s.b[1]) / 2], len = Math.hypot(s.b[0] - s.a[0], s.b[1] - s.a[1]), n = [-(s.b[1] - s.a[1]) / len, (s.b[0] - s.a[0]) / len], name = `${a.id} to ${b.id}`;
  // Which side of it is a.
  const alone = calm(open(base({ area: a.id, restArea: a.id, at: [mid[0], s.y0, mid[1], 0] }))), under = (g, k) => g.ground.floorAt(mid[0] + n[0] * k, mid[1] + n[1] * k, s.y0 + (s.one ? 4 : 0.6)), here = (k) => Math.abs((under(alone, k) ?? -99) - s.y0) < (s.one ? 4 : 1), side = here(2) && !here(-2) ? 1 : -1;
  // Where a ladder comes up at the line, its own side is only a shaft: nobody walks there, and it carries nobody while the other side is not there. From the other side one may step off into it.
  const ladder = (l) => l.some((q) => q.kind === 'ladder' && q.to && Math.hypot(q.high[0] - mid[0], q.high[1] - s.y0, q.high[2] - mid[1]) < 2); if (ladder(a.links)) continue;
  ok(here(side * 2), `${name}: no floor before the seam`);
  const go = { x: -side * n[0], z: -side * n[1] }, from = [mid[0] + side * n[0] * 3, s.one ? under(alone, side * 3) ?? s.y0 : s.y0, mid[1] + side * n[1] * 3];
  const joined = (a.joins ?? []).some((j) => j.to === b.id); // Then he goes on elsewhere.
  { // Nothing there yet: nobody gets through and nobody falls.
    for (const off of [0, 0.4, -0.4]) for (const more of [{ run: true }, { roll: true }, {}]) { const w = calm(open(base({ area: a.id, restArea: a.id, at: [from[0] - n[1] * off * len, from[1], from[2] + n[0] * off * len, 0] }))); w.areas.length && ok(!w.has(b.id), name + ': alone');
      run(w, 4, (_, i) => ({ ...go, ...more, roll: !!more.roll && i % 50 === 0 })); const past = ((w.hero.x - mid[0]) * n[0] + (w.hero.z - mid[1]) * n[1]) * side; ok(past > 0 && w.hero.way === 'ground', `${name}: went through a shut seam, ${past.toFixed(2)} ${w.hero.way} at ${n1([w.hero.x, w.hero.y, w.hero.z])}`);
      // It arrives while he leans on it.
      w.add([b]); calm(w); run(w, 1.2, () => go); const on = ((w.hero.x - mid[0]) * n[0] + (w.hero.z - mid[1]) * n[1]) * side; ok((joined ? w.here === b.id : on < -0.5) && (w.hero.way === 'ground' || ladder(b.links)), `${name}: stuck when the other side arrived, ${on.toFixed(2)} ${w.hero.way} at ${n1([w.hero.x, w.hero.y, w.hero.z])}`); }
  }
  for (const restArea of ['', a.id, b.id, ...areas.map((q) => q.id).filter((q) => q !== a.id && q !== b.id)]) for (const pace of [{}, { run: true }]) {
    const w = calm(open(base({ area: a.id, restArea, at: [...from, 0] }))); w.add([b]); calm(w);
    for (let i = 0; i < 24; i++) { run(w, 0.1, () => ({ ...go, ...pace })); const d = w.keep(); back(d, d.at ?? [w.hero.x, w.hero.y, w.hero.z], `${name}, wakes in ${restArea || 'none'}`); }
  }
}
// Which areas are there: never more than three, always the one behind the way he is nearest to, and no two ways so close together that the wrong one stays.
const ways = (a, id) => [...(a.seams ?? []).filter((s) => s.to === id).map((s) => [(s.a[0] + s.b[0]) / 2, s.y0, (s.a[1] + s.b[1]) / 2]), ...(a.joins ?? []).filter((j) => j.to === id).map((j) => [(j.a[0] + j.b[0]) / 2, j.y0, (j.a[1] + j.b[1]) / 2]), ...a.doors.filter((d) => d.to === id).map((d) => d.at), ...a.links.filter((l) => l.to === id).flatMap((l) => [l.low, l.high]), ...(a.ways ?? []).filter((v) => v.to === id).map((v) => v.at)];
for (const a of areas) { const other = a.sees ? a.next.filter((id) => !a.sees.includes(id)) : []; for (const id of a.next) ok(ways(a, id).length || ways(all.find((q) => q.id === a.id), id).some(Boolean), `${a.id}: nothing says where the way to ${id} is`); for (const id of a.sees ?? []) ok(a.next.includes(id), `${a.id} sees ${id}, which is not next to it`);
  for (const p of other) for (const q of other) if (p < q) for (const u of ways(a, p)) for (const v of ways(a, q)) ok(Math.hypot(u[0] - v[0], u[1] - v[1], u[2] - v[2]) > 30, `${a.id}: the ways to ${p} and ${q} are too close together at ${n1(u)}`); }

// Porches: both ends know each other and have just the same ground, a shut seam waits in the middle, and whoever steps through goes on in the other one, there and back.
for (const a of areas) for (const j of a.joins ?? []) { const b = areas.find((q) => q.id === j.to), o = b?.joins?.find((q) => q.id === j.at), name = `porch ${j.id}`; ok(!b || o, `${name}: ${j.at} is not in ${j.to}`); if (!o) continue;
  const len = (q) => Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1]), L = len(j); ok(o.to === a.id && o.at === j.id && Math.abs(len(o) - L) < 0.01, `${name}: its other end does not fit`); ok(a === b || (a.seams ?? []).some((s) => s.to === j.to && Math.hypot(s.a[0] + s.b[0] - j.a[0] - j.b[0], s.a[1] + s.b[1] - j.a[1] - j.b[1]) < 0.4), `${name}: no seam in the middle holds him while ${j.to} is not there`);
  const spot = (q, along, off) => { const u = [(q.b[0] - q.a[0]) / L, (q.b[1] - q.a[1]) / L]; return [q.a[0] + u[0] * along - u[1] * off, q.a[1] + u[1] * along + u[0] * off]; }, w = calm(open(base({ area: a.id, restArea: a.id, at: [j.a[0], j.y0, j.a[1], 0] }))); w.add([b]); calm(w);
  for (let off = -4; off <= 4; off += 0.5) for (let k = 0.25; k < L; k += 0.5) { const p = spot(j, k, off), q = spot(o, k, off), h = w.ground.floorAt(p[0], p[1], j.y0 + 0.6), g = w.ground.floorAt(q[0], q[1], o.y0 + 0.6), at = `${n1(p)} against ${n1(q)}`; ok((h === null) === (g === null) && (h === null || Math.abs(h - j.y0 - g + o.y0) < 0.02), `${name}: other ground at ${at}`); ok(w.ground.blocked(p[0], p[1], j.y0, 0.35) === w.ground.blocked(q[0], q[1], o.y0, 0.35), `${name}: other walls at ${at}`); }
  for (const way of [1, -1]) for (const more of [{}, { run: true }, { roll: true }]) { const s = spot(j, L / 2, -2 * way), e = spot(j, L / 2, 2 * way), t = spot(o, L / 2, 0); w.walk.put(w.hero, s[0], j.y0, s[1], 0); w.look(); if (w.here !== a.id) continue; let passed = 0, dir = { x: (e[0] - s[0]) / 4, z: (e[1] - s[1]) / 4 };
    for (let i = 0; i < 180 && !passed; i++) { w.step({ ...still(), ...dir, ...more, roll: !!more.roll && i % 40 === 0 }); passed = w.take().filter((n) => n.t === 'passed').length; } ok(passed === 1 && Math.hypot(w.hero.x - t[0], w.hero.z - t[1]) < 1 && Math.abs(w.hero.y - o.y0) < 0.1 && w.here === b.id, `${name}: stepped through and is in ${w.here} at ${n1([w.hero.x, w.hero.y, w.hero.z])}`);
    run(w, 0.5); ok(w.here === b.id && w.hero.way === 'ground', `${name}: does not stay there`); const d = w.keep(); ok(d.area === b.id && d.at, `${name}: saved in ${d.area}`); } }

if (process.argv[2]) { // An older land.
  const old = (await import(pathToFileURL(process.argv[2]).href)).default; let spots = 0;
  for (const a of old) { const w = calm(new World(parts({ gear: tables[0], blows: tables[1], foes: tables[2] }), old, base({ area: a.id })));
    for (const f of a.floors) { const xs = f.p.map((q) => q[0]), zs = f.p.map((q) => q[1]); for (let i = 0; i < 6; i++) { const x = Math.min(...xs) + Math.random() * (Math.max(...xs) - Math.min(...xs)), z = Math.min(...zs) + Math.random() * (Math.max(...zs) - Math.min(...zs)), top = Math.max(...f.p.map((q) => q[2])); const y = w.ground.floorAt(x, z, top + 0.3); if (y === null) continue;
      w.walk.put(w.hero, x, y, z, 0); run(w, 0.5); if (w.hero.way !== 'ground' || w.hero.stance === 'dead') continue; spots++; const d = w.keep(); if (d.at) { d.done = []; back(d, d.at, 'old save', true); } } } }
  console.log(spots, 'places in the older land,', sent, 'no longer there: back to the lamp');
}
console.log(checks, 'checks,', faults, 'faults'); process.exit(faults ? 1 : 0);
