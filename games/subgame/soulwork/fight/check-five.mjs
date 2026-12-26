// The five kinds: the great swords and the axes (docs/ARMS.md).
// node --experimental-strip-types fight/check-five.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const F = await import('./index.ts'), { Yard, still } = await import('./yard.ts'), blows = (await import('../content/blows.ts')).default; F.prepare(blows.common);
let bad = 0, all = 0; const ok = (name, is, more = '') => { all++; if (!is) { bad++; console.log('wrong:', name, JSON.stringify(more)); } };
const hero = (arm, more = {}, shield = 'lid') => ({ hp: 100, stamina: 400, back: 200, breath: 0.1, load: 'even', absorb: 0, moves: blows.arms[arm], shield: blows.shields[shield], drinks: 4, heal: 45, ...more });
const cut = (id, rest = {}) => ({ id, hit: 0.5, miss: 0.6, free: 1.1, reach: 2.4, arc: 60, damage: 20, push: 5, guard: 30, force: 2, parry: true, turn: 0, lock: 0, stop: 0, shove: 0, ...rest });
const M = { cut: cut('cut'), poke: cut('poke', { shape: 'thrust', wide: 0.4 }), grab: cut('grab', { grab: true, hold: 2 }), slow: cut('slow', { hit: 2, miss: 2.1, free: 3 }) };
const SORTS = { man: { hp: 3000, radius: 0.4, poise: 4000, firm: 0, mass: 1, moves: M }, big: { hp: 3000, radius: 1, poise: 4000, firm: 3, mass: 0, big: true, moves: M }, shell: { hp: 3000, radius: 0.4, poise: 4000, firm: 0, mass: 1, plate: { back: 0, front: 130, taken: 0.08 }, moves: M }, pinned: { hp: 3000, radius: 0.4, poise: 4000, firm: 0, mass: 0, moves: M } };
const yard = (build, sort, z = 1.8) => { const y = new Yard(build, SORTS); y.walk.put(y.hero, 0, 0, 0, 0); return [y, sort ? y.call(sort, { x: 0, y: 0, z }, 180) : null]; };
const go = (y, secs, wish = () => ({}), order = () => ({})) => { const news = []; for (let i = 0; i < Math.round(secs * 60); i++) { y.step({ ...still(), ...wish(i) }, new Map(y.foes.map((f) => [f.id, { vx: 0, vz: 0, face: f.face, turn: 0, ...order(i, f) }]))); news.push(...y.take()); } return news; };
const press = (y, button, secs = 1.6, order) => go(y, secs, (i) => ({ [button]: i === 0 }), order), count = (n, t) => n.filter((q) => q.t === t).length;
const begin = (id) => (i) => (i ? {} : { begin: id });

const A = blows.arms;
// The animations are made to these numbers: they stay.
const TIMES = { great: { light1: [.56, .76, 1.5, 1.08], light2: [.52, .72, 1.52, 1.1], light3: [.64, .76, 1.62, 1.18], heavy: [.92, 1.04, 1.95], 'run-hit': [.5, .7, 1.48], 'roll-hit': [.4, .58, 1.26, .94], 'fall-hit': [.02, .12, 1.25], kill: [.6, .6, 1.6], backstab: [.55, .55, 1.5] },
  axe: { light1: [.38, .5, 1.02, .68], light2: [.36, .48, 1.04, .7], light3: [.52, .62, 1.28, .9], heavy: [.66, .76, 1.46, 1.08], 'run-hit': [.36, .48, 1.1], 'roll-hit': [.26, .38, .9, .58], 'fall-hit': [.02, .1, 1], kill: [.6, .6, 1.6], backstab: [.55, .55, 1.5] } };
for (const [arm, moves] of Object.entries(TIMES)) for (const [id, t] of Object.entries(moves)) { const q = A[arm][id]; ok(arm + ' ' + id + ' as drawn', q.hit === t[0] && q.miss === t[1] && q.free === t[2] && (t[3] === undefined || q.next === t[3]), q); }
ok('the hand of the clock goes a little less far', Math.abs(A.great.light1.reach - A['minute-hand'].light1.reach - .2) < 1e-6 && A['minute-hand'].light1.hit === .56);

// ───────── The great sword ─────────
{ const y = new Yard(hero('great'), SORTS), all = [-70, 0, 70].map((a) => y.call('man', { x: Math.sin(a * Math.PI / 180) * 2.2, y: 0, z: Math.cos(a * Math.PI / 180) * 2.2 }, 180)); y.walk.put(y.hero, 0, 0, 0, 0); press(y, 'light', 1.6); ok('one swing for three of them', all.every((f) => f.hp < 3000), all.map((f) => f.hp)); }
{ const hit = (arm, z) => { const [y, f] = yard(hero(arm), 'man', z); press(y, 'light', 1); return 3000 - f.hp; }; ok('farther than the straight sword', hit('great', 4.1) > 0 && hit('sword', 4.1) === 0, [hit('great', 4.1), hit('sword', 4.1)]); }
{ const kept = (hold) => { const [y, f] = yard(hero('great'), 'man', 2.4); go(y, 3.2, (i) => ({ heavy: i === 0, heavyHold: i < hold * 60 })); return 3000 - f.hp; }; ok('kept back it falls harder', kept(2) > kept(0) * 1.3, [kept(0), kept(2)]); }

// ───────── The axe ─────────
{ const hit = (arm, id, sort) => { const [y, f] = yard(hero(arm), sort, 1.7); press(y, id, 1.6); return 3000 - f.hp; };
  const a = hit('axe', 'light', 'shell') / hit('axe', 'light', 'man'), b = hit('sword', 'light', 'shell') / hit('sword', 'light', 'man'); ok('a third of it goes through a shell', Math.abs(a - .35) < .03 && b < .12, [a, b]); }
{ const [y, f] = yard(hero('axe'), 'man', 2.2); press(y, 'heavy', .78); const z = f.z - y.hero.z, h = f.hp; ok('it bites first', h < 3000 && z > 1.2, [h, z]); go(y, .5); ok('then he comes along', f.z - y.hero.z < 1.15 && f.hp === h, f.z - y.hero.z); }
{ const [y, f] = yard(hero('axe'), 'man', 5.5), z = f.z; press(y, 'heavy', 1.6); ok('through the air it drags nobody', f.z === z); }
{ const [y, f] = yard(hero('axe'), 'pinned', 2.2), z = f.z; press(y, 'heavy', 1.6); ok('one that sits stays', Math.abs(f.z - z) < .06 && f.hp < 3000, f.z); }
{ const [y, f] = yard(hero('axe'), 'man', 2.2); press(y, 'heavy', .74); f.stance = 'dead'; const z = f.z; go(y, .5); ok('nor a dead one', Math.abs(f.z - z) < .3, f.z - z); }

console.log(bad ? `${bad} of ${all} checks WRONG` : `${all} checks fine`); process.exit(bad ? 1 : 0);
