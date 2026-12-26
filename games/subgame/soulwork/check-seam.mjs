// Where two areas meet: node games/subgame/soulwork/check-seam.mjs [an older content/areas.ts]
// Walks over every seam both ways, leaves the game at every step of it and comes back; leans on a seam whose other side is
// not there yet; with an older land, comes back from everywhere in it with an old save.
import { registerHooks } from 'node:module'; import { pathToFileURL } from 'node:url';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { parts } = await import('./parts.ts'), { World, fresh, still } = await import('./world.ts'), gear = await import('./gear/gear.ts');
const get = async (n) => (await import(`./content/${n}.ts`)).default, areas = await get('areas'), tables = [await get('gear'), await get('blows'), await get('foes')];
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
  const b = areas.find((q) => q.id === s.to), mid = [(s.a[0] + s.b[0]) / 2, (s.a[1] + s.b[1]) / 2], len = Math.hypot(s.b[0] - s.a[0], s.b[1] - s.a[1]), n = [-(s.b[1] - s.a[1]) / len, (s.b[0] - s.a[0]) / len], name = `${a.id} to ${b.id}`;
  // Which side of it is a.
  const alone = calm(open(base({ area: a.id, restArea: a.id, at: [mid[0], s.y0, mid[1], 0] }))), under = (g, k) => g.ground.floorAt(mid[0] + n[0] * k, mid[1] + n[1] * k, s.y0 + 0.6), here = (k) => Math.abs((under(alone, k) ?? -99) - s.y0) < 1, side = here(2) && !here(-2) ? 1 : -1;
  ok(here(side * 2), `${name}: no floor before the seam`);
  const go = { x: -side * n[0], z: -side * n[1] }, from = [mid[0] + side * n[0] * 3, s.y0, mid[1] + side * n[1] * 3];
  { // Nothing there yet: nobody gets through and nobody falls.
    for (const off of [0, 0.4, -0.4]) for (const more of [{ run: true }, { roll: true }, {}]) { const w = calm(open(base({ area: a.id, restArea: a.id, at: [from[0] - n[1] * off * len, from[1], from[2] + n[0] * off * len, 0] }))); w.areas.length && ok(!w.has(b.id), name + ': alone');
      run(w, 4, (_, i) => ({ ...go, ...more, roll: !!more.roll && i % 50 === 0 })); const past = ((w.hero.x - mid[0]) * n[0] + (w.hero.z - mid[1]) * n[1]) * side; ok(past > 0 && w.hero.way === 'ground', `${name}: went through a shut seam, ${past.toFixed(2)} ${w.hero.way} at ${n1([w.hero.x, w.hero.y, w.hero.z])}`);
      // It arrives while he leans on it.
      w.add([b]); calm(w); run(w, 1.2, () => go); const on = ((w.hero.x - mid[0]) * n[0] + (w.hero.z - mid[1]) * n[1]) * side; ok(on < -0.5 && w.hero.way === 'ground', `${name}: stuck when the other side arrived, ${on.toFixed(2)} ${w.hero.way} at ${n1([w.hero.x, w.hero.y, w.hero.z])}`); }
  }
  for (const restArea of ['', a.id, b.id, ...areas.map((q) => q.id).filter((q) => q !== a.id && q !== b.id)]) for (const pace of [{}, { run: true }]) {
    const w = calm(open(base({ area: a.id, restArea, at: [...from, 0] }))); w.add([b]); calm(w);
    for (let i = 0; i < 24; i++) { run(w, 0.1, () => ({ ...go, ...pace })); const d = w.keep(); back(d, d.at ?? [w.hero.x, w.hero.y, w.hero.z], `${name}, wakes in ${restArea || 'none'}`); }
  }
}
if (process.argv[2]) { // An older land.
  const old = (await import(pathToFileURL(process.argv[2]).href)).default; let spots = 0;
  for (const a of old) { const w = calm(new World(parts({ gear: tables[0], blows: tables[1], foes: tables[2] }), old, base({ area: a.id })));
    for (const f of a.floors) { const xs = f.p.map((q) => q[0]), zs = f.p.map((q) => q[1]); for (let i = 0; i < 6; i++) { const x = Math.min(...xs) + Math.random() * (Math.max(...xs) - Math.min(...xs)), z = Math.min(...zs) + Math.random() * (Math.max(...zs) - Math.min(...zs)), top = Math.max(...f.p.map((q) => q[2])); const y = w.ground.floorAt(x, z, top + 0.3); if (y === null) continue;
      w.walk.put(w.hero, x, y, z, 0); run(w, 0.5); if (w.hero.way !== 'ground' || w.hero.stance === 'dead') continue; spots++; const d = w.keep(); if (d.at) { d.done = []; back(d, d.at, 'old save', true); } } } }
  console.log(spots, 'places in the older land,', sent, 'no longer there: back to the lamp');
}
console.log(checks, 'checks,', faults, 'faults'); process.exit(faults ? 1 : 0);
