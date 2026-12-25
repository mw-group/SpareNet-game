// The rules of the fight, tried without a picture: node --experimental-strip-types fight/check-fight.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const F = await import('./index.ts'), { Yard, still } = await import('./yard.ts'), blows = (await import('../content/blows.ts')).default;
F.prepare(blows.common);
let bad = 0, all = 0; const ok = (name, is, more = '') => { all++; if (!is) { bad++; console.log('wrong:', name, more); } };
const DT = 1 / 60;
export const hero = (arm = 'sword', load = 'even', shield = 'lid', more = {}) => ({ hp: 100, stamina: 100, back: 42, breath: 0.5, load, absorb: 0, moves: blows.arms[arm], shield: blows.shields[shield], drinks: 4, heal: 45, ...more });
const blow = (id, rest = {}) => ({ id, hit: 0.5, miss: 0.6, free: 1.4, reach: 2.4, arc: 60, damage: 20, push: 20, guard: 30, force: 2, parry: true, turn: 0, lock: 0, stop: 0.06, shove: 0.6, ...rest });
const SORTS = {
  post: { hp: 500, radius: 0.4, poise: 1e6, firm: 3, mass: 0, wary: true, moves: {} },
  man: { hp: 100, radius: 0.4, poise: 40, firm: 1, moves: { cut: blow('cut'), slow: blow('slow', { hit: 1, miss: 1.1, free: 2 }), grab: blow('grab', { grab: true, hold: 1 }), carry: blow('carry', { grab: true, carry: true, damage: 5 }), tap: blow('tap', { force: 1, damage: 5 }), ring: blow('ring', { shape: 'burst', reach: 9, parry: false }), crush: blow('crush', { force: 3, damage: 40, parry: false }) } },
  soft: { hp: 100, radius: 0.4, poise: 1e6, firm: 0, moves: {} },
  lead: { hp: 100, radius: 0.5, poise: 60, firm: 2, wary: true, plate: { back: 80, taken: 0.1 }, moves: {} },
};
/** Runs a scene: `at` gives, by step number, what the hero wishes; `foe` what the foe begins. */
const scene = (build, sort, gap, { at = () => ({}), foe = () => null, steps = 120, face = 180, boxes = [], place = null } = {}) => {
  const y = new Yard(build, SORTS, boxes); y.place = () => place; const o = y.call(sort, { x: 0, y: 0, z: gap }, face); const news = []; const log = [];
  for (let i = 0; i < steps; i++) { const b = foe(i); y.step({ ...still(), ...at(i, y) }, new Map([[o.id, { vx: 0, vz: 0, face: o.face, turn: 0, ...(b ? { begin: b } : {}) }]])); for (const n of y.take()) { news.push(n); log.push([i * DT, n]); } }
  return { y, o, h: y.hero, news, log, has: (t, who) => news.some((n) => n.t === t && (!who || n.who === who)), when: (t) => log.find((l) => l[1].t === t)?.[0] };
};
const press = (n, what) => (i) => (i === n ? { [what]: true } : {});
const mash = (what) => (i) => (i % 6 === 0 ? { [what]: true } : {});

// Every table is in order and every follow-up exists.
for (const [arm, moves] of Object.entries(blows.arms)) for (const [id, m] of Object.entries(moves)) {
  ok(`${arm}/${id} name`, m.id === id); ok(`${arm}/${id} times`, m.hit <= m.miss && m.miss <= m.free && (m.next ?? m.free) <= m.free && (m.roll ?? m.free) >= m.miss * 0.99 && m.lock <= m.hit);
  for (const t of Object.values(m.then ?? {})) ok(`${arm}/${id} then ${t}`, moves[t]);
}
// Every blow touches a post in front, when it says so; and not one that stands beyond its reach.
for (const arm of ['sword', 'maul', 'pole']) for (const [id, key] of [['light1', 'light'], ['heavy', 'heavy']]) {
  const m = blows.arms[arm][id], a = scene(hero(arm), 'post', 2, { at: press(2, key), steps: 160 }), t = a.when('hit');
  ok(`${arm} ${id} touches`, t !== undefined && t > m.hit && t < m.miss + 0.2, t); ok(`${arm} ${id} stops both`, a.has('hit'));
  ok(`${arm} ${id} cost`, a.h.stamina >= 0);
  const far = scene(hero(arm), 'post', 6.5, { at: press(2, key), steps: 160 }); ok(`${arm} ${id} not that far`, !far.has('hit'));
}
// Combos: three swings in a row with the sword, and stamina that ends.
{ const a = scene(hero(), 'post', 1.6, { at: mash('light'), steps: 140 }); const moves = a.news.filter((n) => n.t === 'windup').map((n) => n.move); ok('sword 1 2 3', moves.slice(0, 4).join() === 'light1,light2,light3,light1', moves.join()); }
{ const a = scene(hero('maul'), 'post', 1.8, { at: mash('light'), steps: 400 }); ok('maul runs out of breath', a.has('tired')); }
// The charge of the maul.
{ const hit = (hold) => scene(hero('maul'), 'post', 2, { at: (i) => ({ heavy: i === 2, heavyHold: i >= 2 && i < hold }), steps: 220 }).news.find((n) => n.t === 'hit').damage; ok('maul charged is stronger', hit(200) > hit(3) * 1.4, `${hit(3)} ${hit(200)}`); }
// The pole pokes behind the shield and is weak too near.
{ const a = scene(hero('pole'), 'post', 2.6, { at: (i) => ({ guard: true, light: i === 20 }), steps: 70 }); ok('poke', a.news.some((n) => n.t === 'windup' && n.move === 'poke')); }
{ const d = (g) => scene(hero('pole'), 'post', g, { at: press(2, 'light') }).news.find((n) => n.t === 'hit')?.damage; ok('pole weak near', d(1.1) < d(2.6), `${d(1.1)} ${d(2.6)}`); }
// Wide blows end in a wall, thrusts and the maul's fall do not.
{ const boxes = [{ x: 1, z: 0.6, w: 0.4, d: 3 }]; ok('clang', scene(hero(), 'post', 1.6, { at: press(2, 'light'), boxes }).has('clang')); ok('thrust in a narrow place', scene(hero(), 'post', 2, { at: press(2, 'heavy'), boxes }).has('hit')); }
{ const a = scene(hero(), 'man', 2, { at: press(2, 'light'), boxes: [{ x: 0, z: 1, w: 6, d: 0.3 }] }); ok('nothing through a wall', !a.has('hit')); }
// Rolling: the safe time and the metres go by the load.
for (const [load, metres] of [['light', 4.2], ['even', 3.6], ['heavy', 2.6], ['pressed', 1.2]]) {
  const a = scene(hero('sword', load), 'post', 9, { at: (i) => (i === 0 ? { roll: true, x: 1 } : {}), steps: 60 }); ok(`roll ${load}`, Math.abs(a.h.x - metres) < 0.5, a.h.x);
  let early = null, late = null;
  for (let s = 0; s < 40; s++) { const b = scene(hero('sword', load), 'man', 1.2, { at: (i) => (i === s ? { roll: true, x: 0.3, z: 1 } : {}), foe: (i) => (i === 0 ? 'ring' : null), steps: 60 }); if (!b.has('hit', b.h)) { early ??= s; late = s; } }
  ok(`safe time ${load}`, early === null ? load === 'pressed' : Math.abs((late - early + 1) * DT - (blows.common.grades[load].safe - 0.1)) < 0.04, `${early} ${late}`);
  console.log(`  ${load}: a blow at 0.50 s is dodged when rolling from ${early === null ? 'never' : (early * DT).toFixed(2)} to ${late === null ? '' : (late * DT).toFixed(2)}`);
}
// Guard, deflect, and what they cost.
const against = (n, move = 'cut', b = hero(), hold = 60) => scene(b, 'man', 1.6, { at: (i) => ({ guardPress: i === n, guard: i >= n && i < n + hold }), foe: (i) => (i === 0 ? move : null), steps: 100 });
{ const g = against(0); ok('guarded', g.has('guarded') && !g.has('parried')); ok('guard costs breath', g.h.hp < 100 && g.h.hp > 90, g.h.hp); }
{ let from = null, to = null; for (let n = 0; n < 40; n++) if (against(n).has('parried')) { from ??= n; to = n; } ok('deflect window', to - from >= 8 && to - from <= 13, `${from}..${to}`); console.log(`  deflect: button from ${(from * DT).toFixed(2)} to ${(to * DT).toFixed(2)} for a blow at 0.50`); }
{ const p = against(24); ok('deflect opens', p.has('opened-up') && p.h.hp === 100, p.o.stance); ok('door never deflects', !against(24, 'cut', hero('sword', 'even', 'door')).has('parried')); ok('crush is only guarded', !against(24, 'crush').has('parried') && against(24, 'crush').has('guarded')); }
ok('mashing the guard is not a deflect', !scene(hero(), 'man', 1.6, { at: (i) => ({ guardPress: i % 8 === 0, guard: i % 8 < 5 }), foe: (i) => (i === 0 ? 'cut' : null) }).has('parried'));
ok('a grab passes the guard', against(0, 'grab').has('caught'));
{ const a = scene(hero('sword', 'even', 'lid', { stamina: 15 }), 'man', 1.6, { at: () => ({ guard: true }), foe: (i) => (i % 90 === 0 ? 'cut' : null), steps: 200 }); ok('guard breaks', a.has('guard-broken')); }
// Deflect, then the finish.
{ const a = scene(hero(), 'man', 1.6, { at: (i) => ({ guardPress: i === 24, guard: i >= 24 && i < 40, light: i === 60 }), foe: (i) => (i === 0 ? 'cut' : null), steps: 260 }); ok('execution', a.has('riposte') && a.o.hp <= 30, a.o.hp); ok('and gets up again', a.o.stance === 'idle' || a.o.stance === 'down', a.o.stance); }
// A stab in the back, and not into lead.
{ const a = scene(hero(), 'man', 1.3, { at: press(2, 'light'), face: 0 }); ok('backstab', a.has('backstab')); const b = scene(hero(), 'lead', 1.3, { at: press(2, 'light'), face: 0 }); ok('lead throws the blade back', b.has('bounced') && !b.has('backstab')); const c = scene(hero('maul'), 'lead', 1.5, { at: press(2, 'light'), face: 0 }); ok('not the maul', !c.has('bounced') && c.has('hit')); }
// Who is interrupted by what.
{ const a = scene(hero(), 'soft', 1.6, { at: press(2, 'light') }); ok('light interrupts the soft', a.has('staggered')); const b = scene(hero(), 'man', 1.6, { at: press(2, 'light'), steps: 40 }); ok('light does not interrupt the firm', b.has('hit') && !b.has('staggered')); const c = scene(hero(), 'man', 2, { at: press(2, 'heavy'), steps: 50 }); ok('heavy does', c.has('staggered')); }
{ const a = scene(hero('maul'), 'man', 1.8, { at: press(4, 'light'), foe: (i) => (i === 0 ? 'cut' : null), steps: 100 }); ok('the maul is not stopped by a real blow', a.has('hit', a.h) && a.has('hit', a.o) === true || a.has('staggered', a.h), 'armour'); }
// Carried to the place the land gives for it, or set down where he is.
{ const go = (place) => scene(hero(), 'man', 1.6, { foe: (i) => (i === 0 ? 'carry' : null), steps: 500, place }), a = go({ carry: [6, 0, -6] }), b = go(null); ok('carried', a.has('caught') && Math.hypot(a.h.x - 6, a.h.z + 6) < 1.5 && a.h.stance === 'idle', `${a.h.x} ${a.h.z} ${a.h.stance}`); ok('set down', Math.hypot(b.h.x, b.h.z) < 1.5 && b.h.stance === 'idle', `${b.h.x} ${b.h.z}`); }
// Drinking counts at the gulp, and is spilled before it.
{ const a = scene(hero(), 'man', 9, { at: (i, y) => { if (i === 0) y.hero.hp = 40; return { drink: i === 1 }; }, steps: 90 }); ok('drink', a.h.hp === 85 && a.h.drinks === 3); }
{ const a = scene(hero(), 'man', 1.6, { at: press(12, 'drink'), foe: (i) => (i === 0 ? 'cut' : null), steps: 60 }); ok('spilled', a.has('spilled') && a.h.drinks === 4 && !a.has('drank')); }
// Throwing: at whom he keeps in view, ahead of him, against a wall; not when he is struck first; without waking anybody by the arm alone.
{ const toss = (gap, w, o = {}) => { const y = new Yard(hero(), SORTS, o.boxes ?? []), b = y.call('man', { x: o.x ?? 0, y: 0, z: gap }, 180), got = [], news = []; let top = 0; for (let i = 0; i < 160; i++) { y.step({ ...still(), ...(i === 2 ? { toss: 'crumb' } : {}), ...w(b) }, new Map([[b.id, { vx: 0, vz: 0, face: 180, turn: 0, ...(o.foe && i === 0 ? { begin: o.foe } : {}) }]])); got.push(...F.fly(y, DT)); news.push(...y.take().map((n) => n.t)); for (const s of F.flying(y.hero)) top = Math.max(top, s.y); } return { got, news, b, y, top }; };
  for (const g of [1.5, 5, 9, 13]) { const a = toss(g, (b) => ({ target: b })); ok(`thrown at him from ${g}`, a.got.length === 1 && a.got[0].who === a.b && a.b.hp < a.b.hpMax && a.news.includes('thrown'), JSON.stringify(a.got.map((q) => q.at))); }
  const a = toss(6, () => ({}), { x: 8 }); ok('thrown ahead', a.got.length === 1 && !a.got[0].who && a.got[0].at.y === 0 && Math.abs(a.got[0].at.z - 11.3) < 1.2 && a.top < 4, JSON.stringify([a.got[0]?.at, a.top]));
  const s = toss(6, () => ({ aim: { x: 4, y: 0, z: 4 } }), { x: -8 }); ok('thrown at a spot', Math.hypot(s.got[0].at.x - 4, s.got[0].at.z - 4) < 0.5, JSON.stringify(s.got[0].at));
  const w = toss(6, (b) => ({ target: b }), { boxes: [{ x: 0, z: 3, w: 4, d: 0.4 }] }); ok('thrown against a wall', w.got.length === 1 && !w.got[0].who && w.got[0].at.z < 3, JSON.stringify(w.got[0]?.at));
  const h = toss(1.6, (b) => ({ target: b }), { foe: 'tap' }); ok('thrown while struck', h.news.includes('staggered') ? h.got.length <= 1 : true); ok('and he is free again', a.y.hero.stance === 'idle' && !F.flying(a.y.hero).length); }
// Falls.
for (const [load, dies] of [['light', 19], ['even', 17], ['heavy', 14], ['pressed', 11]]) { const f = (d) => { const y = new Yard(hero('sword', load), SORTS); F.fallen(y, y.hero, d); return y.hero.hp; }; ok(`fall ${load}`, f(2.7) === 100 && f(dies) === 0 && f(dies - 2) > 0, `${f(2.7)} ${f(dies)} ${f(dies - 2)}`); }
// Nobody stands in anybody, nobody becomes nothing.
{ const a = scene(hero(), 'post', 1.2, { at: () => ({ z: 1, run: true }), steps: 120 }); ok('no walking through', a.h.z < 0.6 && a.o.z < 1.3, a.h.z); }
{ const y = new Yard(hero(), SORTS, [], 5); const o = [y.call('man', { x: 1, y: 0, z: 2 }, 180), y.call('soft', { x: -1, y: 0, z: 2 }, 180)]; let fine = true;
  for (let i = 0; i < 60 * 300; i++) { const r = () => y.rnd(), w = { ...still(), x: r() * 2 - 1, z: r() * 2 - 1, run: r() < 0.3, light: r() < 0.05, heavy: r() < 0.03, heavyHold: r() < 0.5, roll: r() < 0.03, drink: r() < 0.01, guard: r() < 0.5, guardPress: r() < 0.04, target: r() < 0.5 ? o[0] : null };
    y.step(w, new Map(o.map((b) => [b.id, { vx: r() - 0.5, vz: r() - 0.5, face: F.bearing(b, y.hero), turn: 200, ...(r() < 0.03 && b.sort === 'man' ? { begin: ['cut', 'slow', 'grab', 'tap', 'crush'][Math.floor(r() * 5)] } : {}) }])));
    y.take(); for (const b of [y.hero, ...o]) { if (![b.x, b.z, b.face, b.hp, b.poise, b.t, b.vx].every(Number.isFinite)) fine = false; if (b.stance === 'dead') F.refresh(b); } if (y.hero.stamina < 0 || (y.hero.stance !== 'idle' && y.hero.t > 5)) fine = false; }
  ok('five minutes of nonsense', fine, `${y.hero.stance} ${y.hero.move} ${y.hero.t}`); }
console.log(bad ? `${bad} of ${all} wrong` : `${all} checks fine`); process.exit(bad ? 1 : 0);
