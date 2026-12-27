// node --experimental-transform-types foes/check/star.mjs [area,..] [part of an id]: with the beam star on him he lays weight down near every foe and goes away. Do they come to look, stand a while, and go home again?
// Without the star nobody may come; a boss and one who is fighting never do. Then the lead tongue: one more draught for weight, none without it.
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, n) { return n(s.startsWith('.') && !/\.(ts|mjs|json)$/.test(s) ? (/fight$/.test(s) ? s + '/index.ts' : s + '.ts') : s, c); } });
const S = process.env.S ?? new URL('../..', import.meta.url).pathname, { deeds: mk } = await import(S + '/gear/check-play.mjs'), { parts } = await import(S + '/parts.ts'), { World, fresh, still } = await import(S + '/world.ts'), { asOf } = await import(S + '/borders.ts');
const get = async (n) => (await import(S + `/content/${n}.ts`)).default, T = { gear: await get('gear'), blows: await get('blows'), foes: await get('foes') }, D = 180 / Math.PI;
const ALL = (await get('areas')).map((a) => asOf(a, { step: 3, done: ['gate-swallower', 'field-household', 'pillar-straightener'] })), only = process.argv[3] ?? '';
let bad = 0; const fault = (t) => { bad++; console.log('  NO  ' + t); }, n1 = (v) => v.toFixed(1);
const make = (A, star) => { const d = { ...fresh(''), ...mk('sword') }; d.weight = 30; d.worn = { ...d.worn, ...(star ? { ring1: 'beam-star' } : {}) }; return new World(parts(T), [A], d, 7); };
for (const id of (process.argv[2] ?? ALL.map((a) => a.id).join(',')).split(',')) {
  const A = ALL.find((a) => a.id === id), sum = { foes: 0, came: 0, near: 0, held: 0, home: 0, none: 0 };
  for (const p of A.foes) {
    if (only && !p.id.includes(only)) continue; const sort = T.foes[p.kind]; if (!sort) continue;
    // Somewhere 9 to 12 m off, on the same storey.
    const spot = (w, b) => { for (const r of [10, 11, 9, 12, 8]) for (let a = 0; a < 360; a += 20) { const x = b.x + Math.sin((a + b.face + 180) / D) * r, z = b.z + Math.cos((a + b.face + 180) / D) * r, y = w.ground.floorAt(x, z, b.y + 0.6); if (y !== null && Math.abs(y - b.y) < 1.5 && !w.ground.blocked(x, z, y, 0.4)) return { x, y, z }; } return null; };
    for (const star of [true, false]) {
      const w = make(A, star), b = w.all.find((q) => w.place(q)?.id === p.id); if (!b) continue; const at = spot(w, b); if (!at) { if (star) sum.none++; continue; }
      const h = w.hero, put = (q) => { w.walk.put(h, q.x, q.y + 0.02, q.z, 0); h.vx = h.vz = h.vy = 0; }; put(at); for (let i = 0; i < 20; i++) w.step(still()); w.take(); if (w.parts.awake(b)) continue;
      const home = { x: b.x, z: b.z }, start = Math.hypot(b.x - at.x, b.z - at.z); w.layDown(0.5); if (!w.heap) { if (star) sum.none++; continue; }
      const heap = { ...w.heap }; const ds = []; let least = start, stood = 0, on = 0, walks = 0, was = { x: b.x, z: b.z }, woke = 0, off = 0;
      // He is gone at once: the check asks only what the noise does.
      const out = () => { h.x = heap.x; h.z = heap.z; h.y = heap.y + 4; h.vx = h.vz = h.vy = 0; h.hp = h.hpMax; };
      const old = w.parts.think.bind(w.parts); let ord = null; w.parts.think = (...a) => { const m = old(...a); ord = m.get(b.id); return m; };
      for (let t = 0; t < 60 * 75; t++) { out(); w.step(still()); for (const n of w.take()) if (n.t === 'notice' && n.who === b) woke = 1; const d = Math.hypot(b.x - heap.x, b.z - heap.z); least = Math.min(least, d); ds.push(d); const v = ord ? Math.hypot(ord.vx ?? 0, ord.vz ?? 0) : 0, mv = Math.hypot(b.x - was.x, b.z - was.z) * 60; was = { x: b.x, z: b.z }; if (b.stance === 'idle' && v > 0.4 && mv < v * 0.25) { if (++on === 90) walks++; } else on = 0; off = Math.hypot(b.x - home.x, b.z - home.z); }
      stood = ds.filter((d) => d < least + 0.25).length;
      // The blind ones run after every noise, as they always did, in the first areas too: only whether they come is asked.
      if (!star) { if (!sort.blind && !w.place(b)?.patrol && least < start - 1.5) fault(`${p.id} comes without the star`); continue; }
      sum.foes++; if (sort.boss) { if (least < start - 1.5) fault(`${p.id}: a boss comes`); sum.foes--; continue; }
      if (least < 2.2) sum.near++; if (least < start - 1.5) sum.came++; else sum.held++;
      if (walks && !sort.blind) fault(`${p.id} ${p.kind} walks on the spot x${walks}, heap ${[heap.x, heap.y, heap.z].map(n1)}`);
      // One who has seen him after all (he hangs four metres over the heap) has other things to do.
      if (!sort.blind && !woke && !w.place(b)?.patrol && off > 1.2 && b.stance !== 'dead') fault(`${p.id} ${p.kind} is not home again: ${n1(off)} m, least ${n1(least)}`); else sum.home++;
      if (process.env.LONG) console.log(`  ${p.id} ${p.kind} from ${n1(start)} to ${n1(least)}, stood ${n1(stood / 60)} s${woke ? ', awake' : ''}`);
    }
  }
  console.log(`${id}: ${sum.foes} foes asked, ${sum.near} stand over it, ${sum.came - sum.near} come part of the way, ${sum.held} stay where they are; no free place for ${sum.none}`);
}
{ // One who is fighting does not turn away.
  const A = ALL.find((a) => a.id === 'gate'), run = (star) => { const w = make(A, star), b = w.all.find((q) => q.sort === 'tethered'), h = w.hero; w.walk.put(h, b.x + 2, b.y, b.z, 0); w.parts.rouse(b); let s = ''; for (let t = 0; t < 240; t++) { h.hp = h.hpMax; if (t === 60) { h.stance = 'idle'; w.layDown(0.5); } w.step(still()); w.take(); s += n1(b.x) + n1(b.z) + b.move; } return s; };
  if (run(true) !== run(false)) fault('one who fights heeds the star'); else console.log('ok  one who fights goes on fighting'); }
{ // The tongue.
  const A = ALL.find((a) => a.id === 'gate'), run = (worn, weight, drinks) => { const d = { ...fresh(''), ...mk('sword') }; d.weight = weight; if (worn) d.worn = { ...d.worn, ring2: 'lead-tongue' }; const w = new World(parts(T), [A], d, 3), h = w.hero; h.hp = 20; h.drinks = drinks; const said = []; for (let t = 0; t < 200; t++) { const s = still(); s.drink = t === 20; w.step(s); for (const n of w.take()) if (n.t === 'drank' || n.t === 'empty') said.push(n.t); } return [Math.round(h.hp), w.weight, h.drinks, said.join()].join(' '); };
  for (const [name, a] of [['tongue, 25 pounds, flask empty', [1, 25, 0]], ['tongue, 25 pounds, one draught left', [1, 25, 1]], ['tongue, 9 pounds, flask empty', [1, 9, 0]], ['no tongue, 25 pounds, flask empty', [0, 25, 0]]]) console.log(`  ${name}: life 20 -> ${run(...a)}`); }
{ // Twice as dear every time; a saved game remembers; a lamp forgives.
  const A = ALL.find((a) => a.id === 'gate'), d = { ...fresh(''), ...mk('sword'), weight: 200 }; d.worn = { ...d.worn, ring2: 'lead-tongue' }; let w = new World(parts(T), [A], d, 3); w.hero.drinks = 0; const seen = [w.weight], gulp = (n) => { for (let k = 0; k < n; k++) { for (let t = 0; t < 150; t++) { const s = still(); s.drink = t === 5; w.hero.hp = 20; w.step(s); w.take(); } seen.push(w.weight); } };
  gulp(2); w = new World(parts(T), [A], JSON.parse(JSON.stringify(w.keep())), 3); gulp(4); if (seen.join() !== '200,190,170,130,50,50,50') fault('the price of lead: ' + seen); else console.log('ok  10, 20, 40, 80, then too poor, also after loading');
  w.parts.refit(w, w.deeds, true); w.hero.drinks = 0; seen.length = 0; gulp(1); if (seen[0] !== 40) fault('a lamp does not forgive: ' + seen); else console.log('ok  after a rest 10 again'); }
console.log(bad ? `${bad} faults` : 'all right'); process.exit(bad ? 1 : 0);
