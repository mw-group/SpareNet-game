// The great scale and a journey that is gone on with: node games/subgame/soulwork/check-scale.mjs
// WALKED=file keeps the walks, or takes them from there if it exists. At each of its four steps the world is walked from the beginning (map/check-map.mjs, only the ways). Then a journey is saved wherever one can stand, in
// every area at every step, and gone on with at that step and at the next one, for the great one may have fallen between his last rest and the save: he has
// to stand where he stood, or at his lamp, never in the air, in a wall or in a place without a way back. The same for the weight he has left lying, for
// every lamp, and for every porch, which has to lead somewhere at every step at which it is there.
import { registerHooks } from 'node:module'; import { execFile } from 'node:child_process'; import { existsSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { parts } = await import('./parts.ts'), { World, fresh, still } = await import('./world.ts'), gear = await import('./gear/gear.ts'), { asOf, through, stepOf } = await import('./borders.ts');
const get = async (n) => (await import(`./content/${n}.ts`)).default, AREAS = process.env.AREAS ? (await import(process.env.AREAS)).default : await get('areas'), tables = { gear: await get('gear'), blows: await get('blows'), foes: await get('foes') };
let faults = 0, checks = 0; const ok = (v, what) => { checks++; if (!v) { faults++; if (faults < 60) console.log('FAULT', what); } return v; };
/** What is done at each step. The last one is made one day; its step is there already. */
const STEPS = [[], ['gate-swallower'], ['gate-swallower', 'low-bearer'], ['gate-swallower', 'low-bearer']];
for (const [i, done] of STEPS.entries()) if (i < 3) ok(stepOf({ done }) === i, `step ${i} after ${done.join(' and ') || 'nothing'}`);
parts(tables); const now = STEPS.map((done, step) => ({ step, done })), land = now.map((n) => AREAS.map((a) => asOf(a, n))), of = (t, id) => land[t].find((a) => a.id === id);

// ───────── From the beginning, at every step ─────────
const HERE = new URL('.', import.meta.url).pathname;
const walk = (step) => new Promise((done) => { const file = `${tmpdir()}/soulwork-scale-${process.pid}-${step}.json`; execFile(process.execPath, [HERE + 'map/check-map.mjs'], { env: { ...process.env, STEP: String(step), EYES: '2', SPOTS: file, WAYS: '1' }, maxBuffer: 1e8 }, (_, out) => { const bad = out.split('\n').filter((l) => l.startsWith('BAD ') && !/^BAD\s+\d+ faults/.test(l)); done({ bad, eyes: JSON.parse(readFileSync(file, 'utf8')).map((q) => [q.x, q.y - 1.9, q.z]), ways: /everything open: (\d+) places, (\d+) without/.exec(out) }); rmSync(file); }); });
const keep = process.env.WALKED, walked = keep && existsSync(keep) ? JSON.parse(readFileSync(keep, 'utf8')) : []; if (!walked.length) { for (const i of [0, 2]) walked.push(...await Promise.all([walk(i), walk(i + 1)])); if (keep) writeFileSync(keep, JSON.stringify(walked)); }
/** Before the first great one has fallen the low pan hangs out of reach: only the foot of the pillar can be entered (docs/SCALE.md). What lies on it is not to be reached then, and it is a fault if it is. */
const PAN = 200, away = new Set(['rests', 'foes', 'items', 'people', 'signs', 'doors', 'links'].flatMap((k) => (AREAS.find((a) => a.id === 'low')?.[k] ?? []).filter((q) => (q.at ?? q.low)[0] > PAN).map((q) => q.id))), hidden = (step, x) => !step && x > PAN;
const meant = (step, b) => !step && ([...away].some((id) => b.split(/[ :]+/).includes(id)) || /shut in at/.test(b) && b.split(/shut in at /)[1].split(/\s{2,}/).every((q) => hidden(0, Number(q.split(',')[0]))));
ok(!walked[0].eyes.some((q) => q[0] > PAN && q[1] < -70), 'step 0: the low pan cannot be reached');
for (const [i, w] of walked.entries()) { for (const b of w.bad) if (!meant(i, b)) ok(false, `step ${i}: ${b.slice(5)}`); ok(w.ways && Number(w.ways[2]) === 0, `step ${i}: every place has a way to a lamp`); console.log(`step ${i}: ${w.ways?.[1]} places, ${w.ways?.[2]} without a way to a lamp`); }
/** Where one can stand at a step and get away from. */
const key = (x, z) => `${Math.floor(x / 3)},${Math.floor(z / 3)}`, grids = walked.map((w) => { const g = new Map(); for (const q of w.eyes) { const k = key(q[0], q[2]); (g.get(k) ?? g.set(k, []).get(k)).push(q); } return g; });
const free = (t, [x, y, z], far = 2.6) => { for (const i of [-3, 0, 3]) for (const j of [-3, 0, 3]) for (const q of grids[t].get(key(x + i, z + j)) ?? []) if (Math.hypot(q[0] - x, q[2] - z) < far && Math.abs(q[1] - y) < 1.4) return true; return false; };

// ───────── Lamps and porches ─────────
/** The areas there are at a step. */
const there = (t) => land[t].filter((a) => !a.when || a.when.includes(t));
for (let t = 0; t < 4; t++) for (const a of there(t)) {
  for (const r of a.rests) { ok(hidden(t, r.at[0]) || free(t, r.at), `step ${t}: the lamp ${r.id} can be reached`); if (t < 3) ok(of(t + 1, a.id).rests.some((q) => q.id === r.id), `the lamp ${r.id} is still there at step ${t + 1}`); }
  for (const j of a.joins ?? []) {
    const x = (j.a[0] + j.b[0]) / 2, z = (j.a[1] + j.b[1]) / 2, dx = j.b[1] - j.a[1], dz = j.a[0] - j.b[0], l = Math.hypot(dx, dz), side = (k) => ({ x: x + dx / l * k, y: j.y0, z: z + dz / l * k }), to = of(t, j.to), p = [-1, 1].map((k) => through(land[t], a.id, side(-0.3 * k), side(0.3 * k))).find(Boolean);
    if (!ok(!!p && p.to === j.to, `step ${t}: the porch ${j.id} of ${a.id} leads into ${j.to}`)) continue; const at = p.at({ x, y: j.y0, z });
    ok(a.next.includes(j.to) || a.id === j.to, `${a.id} has ${j.to} beside it, where ${j.id} leads`); ok(hidden(t, at.x) || free(t, [at.x, at.y, at.z]), `step ${t}: behind ${j.id} one stands on ${to.id}`); ok(hidden(t, x) || free(t, [x, j.y0, z]), `step ${t}: ${j.id} can be reached`);
  }
}

// ───────── A journey gone on with ─────────
/** Every way is open, as it may be for whoever has been everywhere: the narrowest case is walked above. */
const opens = AREAS.flatMap((a) => [...a.doors, ...a.links].map((q) => q.id)), lampOf = (a) => (a.rests[0] ? [a.rests[0].id, a.id] : ['', '']);
const world = (t, id, at, more = {}) => {
  const a = of(t, id), [rest, restArea] = lampOf(a), deeds = { ...fresh(rest), ...gear.freshGear(), area: id, restArea: restArea || id, lit: rest ? [rest] : [], done: [...new Set([...STEPS[t], ...opens])], at: [...at, 0], hp: 50, ...more };
  return new World(parts(tables), [a], deeds);
};
const run = (w, s) => { for (let i = 0; i < s * 60; i++) { w.all = []; w.foes = []; w.step(still()); w.take(); } };
const flat = (p, q) => Math.hypot(p[0] - q[0], p[2] - q[2]);
/** Goes on at step `t` with a journey saved at `at`; says what became of it. */
const goOn = (t, id, at) => {
  const w = world(t, id, at), h = w.hero, kept = !!w.deeds.at; run(w, 1.5); const p = [h.x, h.y, h.z], r = of(t, id).rests[0]?.at;
  if (h.stance === 'dead' || w.dead) return 'dies'; if (h.way !== 'ground') return 'hangs in the air: ' + h.way;
  if (!free(t, p)) return `stands without a way back at ${p.map((v) => v.toFixed(1))}`; if (kept) return flat(p, at) < 1.5 && Math.abs(p[1] - at[1]) < 0.7 ? 'stays' : `is somewhere else: ${p.map((v) => v.toFixed(1))}`;
  return r && flat(p, r) < 3 && Math.abs(p[1] - r[1]) < 1 ? 'lamp' : `wakes nowhere: ${p.map((v) => v.toFixed(1))}`;
};
const FEW = Number(process.env.FEW ?? 24), told = new Set(); let stays = 0, lamps = 0, gone = 0;
for (let s = 0; s < 4; s++) for (const a of there(s)) {
  // Where he stands is this area's: the uppermost floor under his feet. The floors of a boss's room are not a place to save on while they still can go.
  const inside = (f, x, z) => { let n = 0; for (let i = 0; i < f.p.length; i++) { const p = f.p[i], q = f.p[(i + 1) % f.p.length], v = (q[0] - p[0]) * (z - p[1]) - (q[1] - p[1]) * (x - p[0]); if (v && n && v > 0 !== n > 0) return false; if (v) n = v; } return true; };
  const on = (q) => a.floors.find((f) => inside(f, q[0], q[2]) && Math.abs(q[1] - Math.max(...f.p.map((c) => c[2]))) < 0.6 + Math.max(...f.p.map((c) => c[2])) - Math.min(...f.p.map((c) => c[2])));
  const mine = walked[s].eyes.filter((q) => { const f = on(q); return f && !f.layer && !f.door && f.bears === undefined; }); if (!ok(mine.length > 20, `step ${s}: ${a.id} has places`)) continue;
  for (const t of s < 3 ? [s, s + 1] : [s]) {
    const lost = mine.filter((q) => !free(t, q)), even = mine.filter((_, i) => i % Math.max(1, Math.floor(mine.length / FEW)) === 0);
    for (const q of [...lost, ...even]) { const how = goOn(t, a.id, q); if (how === 'stays') stays++; else if (how === 'lamp') lamps++; if (!ok((how === 'stays' && free(t, q)) || how === 'lamp', `saved in ${a.id} at step ${s}, gone on with at step ${t}, ${q.map((v) => v.toFixed(1))}: ${how}`)) told.add(a.id); }
    // What he has left lying where nothing is any more has to come to where he can fetch it.
    for (const q of lost) { gone++; const w = world(t, a.id, q, { at: null, drop: { area: a.id, at: [...q], weight: 30 } }); run(w, 0.5); ok(w.deeds.drop && free(t, w.deeds.drop.at), `weight left in ${a.id} at step ${s} cannot be fetched at step ${t}: ${q.map((v) => v.toFixed(1))}`); }
  }
}
console.log(`${stays} times he stands where he stood, ${lamps} times at his lamp, because the place is gone; ${gone} such places`);
console.log(`${checks} checks, ${faults} faults`); process.exit(faults ? 1 : 0);
