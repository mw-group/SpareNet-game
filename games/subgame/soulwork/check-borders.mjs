// The steps of the great scale and the porches between areas: node games/subgame/soulwork/check-borders.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { stepOf, asOf, differs, renew, crossed, through } = await import('./borders.ts'), areas = (await import('./content/areas.ts')).default, at = (step, ...done) => ({ step, done });
let faults = 0, checks = 0; const ok = (v, what) => { checks++; if (!v) { faults++; console.log('FAULT', what); } }, near = (a, b) => Math.abs(a - b) < 1e-6;
const deeds = (...done) => ({ done });
ok(stepOf(deeds()) === 0 && stepOf(deeds('gate-swallower')) === 1 && stepOf(deeds('gate-swallower', 'low-bearer')) === 2, 'steps');

// A porch in one area and the same one in others, turned by every quarter.
const plain = (id, more) => ({ id, next: [], floors: [], walls: [], rests: [], foes: [], items: [], people: [], doors: [], links: [], rooms: [], props: [], lamps: [], sights: [], ...more });
for (const deg of [0, 90, 180, 270]) {
  const c = Math.round(Math.cos(deg * Math.PI / 180)), s = Math.round(Math.sin(deg * Math.PI / 180)), put = (x, z) => [500 + x * c - z * s, -300 + x * s + z * c];
  const one = plain('one', { joins: [{ id: 'p', to: 'two', at: 'q', a: [10, 0], b: [10, 4], y0: 5, when: [1] }] }), two = plain('two', { joins: [{ id: 'q', to: 'one', at: 'p', a: put(10, 0), b: put(10, 4), y0: -115 }] }), all = [one, two];
  const p = { x: 9.9, y: 5, z: 1 }, q = { x: 10.1, y: 5, z: 1.1 }, go = through(all, 'one', p, q); ok(go?.to === 'two', `${deg}: does not lead on`); if (!go) continue;
  const out = go.at(q), want = put(10.1, 1.1); ok(near(out.x, want[0]) && near(out.y, -115) && near(out.z, want[1]), `${deg}: comes out at ${JSON.stringify(out)}`);
  // Whoever looks along his way still does: 0 looks along z, 90 along x.
  const [vx, vz] = go.way(1, 0), face = (90 + go.turn) * Math.PI / 180; ok(near(Math.sin(face), vx) && near(Math.cos(face), vz), `${deg}: looks another way than he goes`);
  const back = through(all, 'two', out, go.at(p)); ok(back?.to === 'one', `${deg}: no way back`); if (back) { const e = back.at(go.at(p)); ok(near(e.x, p.x) && near(e.y, p.y) && near(e.z, p.z) && near(((go.turn + back.turn) % 360 + 360) % 360 % 360, 0), `${deg}: not back where he was`); }
  ok(!through(all, 'two', out, go.at({ x: 11, y: 5, z: 1 })), `${deg}: goes over twice`); ok(!through(all, 'one', { ...p, z: 5 }, { ...q, z: 5 }), `${deg}: beside the porch`); ok(!through(all, 'one', { ...p, y: 15 }, { ...q, y: 15 }), `${deg}: on another storey`); ok(!through([one], 'one', p, q), `${deg}: into an area that is not there`); ok(crossed([one], 'one', p, q)?.to === 'two' && !crossed([one], 'one', p, p), `${deg}: does not wait at the line`);
  ok(asOf(one, at(2)).joins.length === 0 && asOf(one, at(1)).joins.length === 1 && !differs(one, at(1), at(2)), `${deg}: a porch at another step`);
  // It is not built anew for a porch, so what is in the world gets the porch by itself, and what was fetched stays whole.
  const in0 = asOf(one, at(0)); renew(in0, one, at(1)); const on = in0.joins.length; renew(in0, one, at(2)); ok(on === 1 && in0.joins.length === 0 && one.joins.length === 1, `${deg}: a porch that opens while the area is there`);
}
const lamp = { at: [0, 0, 0], radius: 1 }, a = plain('a', { lamps: [lamp, { ...lamp, when: [1] }, { ...lamp, when: [2, 3] }] }); ok(asOf(a, at(1)).lamps.length === 2 && asOf(a, at(0)).lamps.length === 1 && a.lamps.length === 3 && differs(a, at(1), at(2)) && !differs(a, at(2), at(3)), 'things of one step');

const b = plain('b', { lamps: [{ ...lamp, when: ['sunk'] }, { ...lamp, when: ['!sunk'] }, { ...lamp, when: [1, 2, 'sunk'] }] }), n = (q) => asOf(b, q).lamps.length; ok(n(at(0)) === 1 && n(at(0, 'sunk')) === 1 && n(at(2, 'sunk')) === 2 && differs(b, at(0), at(0, 'sunk')) && !differs(b, at(0), at(0, 'other')), 'things of one mark');

// The real land: every way into a neighbour can be found, every porch has its other half of the same width, and no step leaves an area without ground.
const byId = new Map(areas.map((q) => [q.id, q])), long = (j) => Math.hypot(j.b[0] - j.a[0], j.b[1] - j.a[1]);
for (const q of areas) {
  for (const id of q.next) if (byId.has(id)) ok([q.seams, q.doors, q.links, q.joins, q.ways].some((l) => l?.some((o) => o.to === id)), `${q.id}: no way to ${id} is written down`);
  for (const j of q.joins ?? []) { const o = byId.get(j.to)?.joins?.find((k) => k.id === j.at); ok(o && o.to === q.id, `${j.id}: the other half does not lead back`); if (o) ok(Math.abs(long(o) - long(j)) < 0.01, `${j.id}: the two halves are not alike`); ok(j.to === q.id || q.next.includes(j.to), `${q.id}: ${j.to} is not next`); }
  for (const step of [0, 1, 2]) ok(asOf(q, at(step)).floors.length > 0, `${q.id}: no ground at step ${step}`);
}
console.log(`${checks} checks, ${faults} faults`); process.exit(faults ? 1 : 0);
