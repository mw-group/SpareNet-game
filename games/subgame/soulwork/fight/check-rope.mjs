// A noose round him: four metres and no farther, cut only while it is taut; and one that draws him near. node --experimental-strip-types fight/check-rope.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const F = await import('./index.ts'), { Yard, still } = await import('./yard.ts'), blows = (await import('../content/blows.ts')).default; F.prepare(blows.common);
let bad = 0, all = 0; const ok = (name, is, more = '') => { all++; if (!is) { bad++; console.log('wrong:', name, more); } };
const hero = (arm = 'sword', more = {}) => ({ hp: 100, stamina: 400, back: 200, breath: 0.1, load: 'even', absorb: 0, moves: blows.arms[arm], shield: blows.shields.lid, drinks: 4, heal: 45, ...more });
const cast = (ropes) => ({ id: 'noose', hit: 0.5, miss: 0.6, free: 1.1, reach: 0, damage: 0, push: 0, guard: 0, force: 1, parry: false, turn: 0, lock: 0, stop: 0, shove: 0, lob: { what: 'noose', speed: 12, r: 0.3 }, ropes });
const shove = { id: 'shove', hit: 0.3, miss: 0.5, free: 1, reach: 4, shape: 'thrust', wide: 1, damage: 5, push: 5, guard: 5, force: 3, parry: false, turn: 0, lock: 0, stop: 0, shove: 6 };
const RING = { long: 4, stays: 8 }, HAUL = { long: 14, stays: 8, hauls: { after: 0.5, speed: 9 } };
const SORTS = { knotter: { hp: 60, radius: 0.4, poise: 40, firm: 1, moves: { noose: cast(RING) } }, boss: { hp: 900, radius: 1.2, poise: 400, firm: 3, mass: 0, moves: { noose: cast(HAUL) } }, other: { hp: 300, radius: 0.4, poise: 400, firm: 3, moves: { shove } } };
/** Caught: he stands at 0, 0, the ring a metre before him, whoever threw it six metres on. */
const yard = (build = hero(), sort = 'knotter', z = 6) => {
  const y = new Yard(build, SORTS); y.rings = [{ x: 0, y: 0, z: 1 }]; y.walk.put(y.hero, 0, 0, 0, 0); const f = y.call(sort, { x: 0, y: 0, z }, 180), news = [];
  for (let i = 0; i < 120 && !y.rope; i++) { y.step(still(), new Map([[f.id, { vx: 0, vz: 0, face: 180, turn: 0, ...(i ? {} : { begin: 'noose' }) }]])); F.fly(y, 1 / 60); news.push(...y.take()); }
  return [y, f, news];
};
const go = (y, secs, wish = () => ({}), order = () => ({}), each = () => {}) => { const news = []; for (let i = 0; i < Math.round(secs * 60); i++) { y.step({ ...still(), ...wish(i) }, new Map(y.foes.map((f) => [f.id, { vx: 0, vz: 0, face: f.face, turn: 0, ...order(i, f) }]))); F.fly(y, 1 / 60); news.push(...y.take()); each(i); } return news; };
const count = (n, t) => n.filter((q) => q.t === t).length, press = (y, button, secs = 1.4, more = {}) => go(y, secs, (i) => ({ ...more, ...(i === 0 ? { [button]: true } : {}) })), far = (y) => Math.hypot(y.hero.x - y.rope.x, y.hero.z - y.rope.z);
const out = { z: -1, x: 0 };

{ const [y, , n] = yard(); ok('caught at the ring', y.rope && count(n, 'roped') === 1 && y.rope.z === 1 && !y.rope.held); }
{ const [y] = yard(hero('sword'), 'knotter'); y.walk.put(y.hero, 0, 0, 0, 0); ok('a guard does not help', (() => { const q = new Yard(hero(), SORTS); q.rings = [{ x: 0, y: 0, z: 1 }]; const f = q.call('knotter', { x: 0, y: 0, z: 6 }, 180); go(q, 1.5, () => ({ guard: true }), (i) => (i ? {} : { begin: 'noose' })); return !!q.rope && f; })()); }
{ const q = new Yard(hero(), SORTS); q.rings = [{ x: 0, y: 0, z: 1 }]; q.call('knotter', { x: 0, y: 0, z: 6 }, 180); go(q, 1.6, (i) => ({ x: 1, roll: i === 48 }), (i) => (i ? {} : { begin: 'noose' })); ok('who goes aside is not caught', !q.rope); }
for (const [name, wish] of [['walking', () => out], ['running', () => ({ ...out, run: true })], ['rolling', (i) => ({ ...out, roll: i % 50 === 0 })]]) for (const load of ['light', 'even', 'heavy']) {
  const [y] = yard(hero('sword', { load })); let most = 0, back = 0, was = 0; const n = go(y, 5, wish, undefined, () => { const d = far(y); most = Math.max(most, d); if (was > 3.99) back = Math.max(back, was - d); was = d; });
  ok(`${name}, ${load}: four metres`, most > 3.95 && most < 4.03, most); ok(`${name}, ${load}: no trembling at the end`, back < 0.004, back); ok(`${name}, ${load}: tight, told once`, y.rope.taut && count(n, 'taut') === 1, count(n, 'taut'));
}
{ const [y] = yard(); go(y, 2, () => out); const a = Math.atan2(y.hero.x - y.rope.x, y.hero.z - y.rope.z); go(y, 1.5, () => ({ x: 1, z: 0 })); const b = Math.atan2(y.hero.x - y.rope.x, y.hero.z - y.rope.z); ok('he still walks round the ring', Math.abs(((b - a + 9.4248) % 6.2832) - 3.1416) > 0.5 && far(y) < 4.03, `${a} ${b} ${far(y)}`); }
{ const [y] = yard(); go(y, 2, () => out); const o = y.call('other', { x: y.hero.x, y: 0, z: y.hero.z + 1 }, 180); let most = 0; go(y, 1.5, undefined, (i, f) => (f === o && !i ? { begin: 'shove' } : {}), () => { if (y.rope) most = Math.max(most, far(y)); }); ok('nor does a blow drive him farther', y.rope && most < 4.05, most); }
const SHEARS = (arm) => arm === 'shears' || arm === 'knife';
for (const arm of Object.keys(blows.arms)) {
  const S = arm === 'prop-post' ? { stands: { stays: 20, blows: 3 } } : {}, B = (m = {}) => hero(arm, { ...S, ...m });
  { const [y] = yard(B()); y.weight = 20; const n = press(y, 'heavy', 1.4, { x: 0, z: 0 }); ok(`${arm}: slack, a heavy blow ${SHEARS(arm) ? 'cuts' : 'slides off'}`, SHEARS(arm) ? !y.rope && count(n, 'rope-cut') === 1 : y.rope && count(n, 'rope-slid') === 1); }
  for (const [how, more] of [['outwards', out], ['towards the ring', { x: 0, z: 1 }]]) { const [y] = yard(B()); y.weight = 20; go(y, 2, () => out); const n = press(y, 'heavy', 1.4, more); ok(`${arm}: taut, a heavy blow ${how} cuts`, !y.rope && count(n, 'rope-cut') === 1, JSON.stringify(n.map((q) => q.t))); }
  { const [y] = yard(B()); go(y, 2, () => out); press(y, 'light', 1.2, out); ok(`${arm}: taut, a light one ${SHEARS(arm) ? 'too' : 'does not'}`, !y.rope === (SHEARS(arm))); }
}
{ const [y] = yard(); const n = go(y, 8.2); ok('after eight seconds it is loose', !y.rope && count(n, 'rope-loose') === 1); const [q, f] = yard(); f.stance = 'dead'; go(q, 0.1); ok('and when the knotter falls', !q.rope); }
{ const [y] = yard(); y.ground.floorAt = (x, z, h) => (z < -1.5 ? -6 : 0); go(y, 2.5, () => out); ok('over an edge it slips off', !y.rope && y.hero.y < -5, y.hero.y); }

// Whoever draws him near.
const share = { light: 1, even: 2 / 3, heavy: 1 / 2 };
for (const load of ['light', 'even', 'heavy', 'pressed']) {
  const [y] = yard(hero('sword', { load }), 'boss', 9), z0 = y.hero.z, way = 9 - 1.2 - 1.1; let early = 0, back = 0, fast = 0, was = z0, t = 0;
  const n = go(y, 3, undefined, undefined, (i) => { const v = (y.hero.z - was) * 60; if (i < 28) early = Math.max(early, Math.abs(v)); back = Math.min(back, v); fast = Math.max(fast, v); was = y.hero.z; if (y.rope) t = (i + 1) / 60; }), went = y.hero.z - z0, want = load === 'pressed' ? 0.7 : way * share[load];
  ok(`${load}: half a second held, then drawn ${want.toFixed(1)}`, early < 0.01 && Math.abs(went - want) < 0.1, `${early} ${went}`); ok(`${load}: level, never back`, back > -0.001 && y.hero.y === 0 && fast <= 9.01, `${back} ${fast}`);
  ok(`${load}: then he is free`, !y.rope && y.hero.stance === 'idle' && t < 2, `${t} ${y.hero.stance}`); ok(`${load}: told`, count(n, 'taut') === 1 && count(n, 'rope-loose') === 1); if (process.argv[2]) console.log(load, 'drawn', went.toFixed(2), 'free after', t.toFixed(2));
}
for (const arm of Object.keys(blows.arms)) { // How late may he press, counted from the moment it is round him?
  let last = -1; for (let k = 0; k < 40; k += 1) { const [y] = yard(hero(arm, arm === 'prop-post' ? { stands: { stays: 20, blows: 3 } } : {}), 'boss', 9); y.weight = 20; const n = go(y, 2, (i) => ({ heavy: i === k })); if (count(n, 'rope-cut')) last = k; }
  ok(`${arm}: time enough to cut`, last >= 19, last); if (process.argv[2]) console.log(arm, 'pressed as late as', (last / 60).toFixed(2));
}
{ const [y] = yard(hero(), 'boss', 9); let z = 0; const n = go(y, 2, (i) => ({ z: 1, run: true }), undefined, () => { z = y.hero.z; }); ok('he may run at it himself', z > 5, z); }
console.log(bad ? `${bad} of ${all} wrong` : `${all} checks fine`); process.exit(bad ? 1 : 0);
