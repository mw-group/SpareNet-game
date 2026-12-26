// Cold lead: who stands in it is heavier, it sets on the legs, a roll takes it off. node --experimental-strip-types fight/check-lead.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const F = await import('./index.ts'), { Yard, still } = await import('./yard.ts'), blows = (await import('../content/blows.ts')).default; F.prepare(blows.common);
let bad = 0, all = 0; const ok = (name, is, more = '') => { all++; if (!is) { bad++; console.log('wrong:', name, more); } };
const hero = (load = 'even', more = {}) => ({ hp: 100, stamina: 400, back: 42, breath: 0.5, load, absorb: 0, moves: blows.arms.sword, shield: blows.shields.lid, drinks: 4, heal: 45, ...more });
const move = (id, rest) => ({ id, hit: 0.5, miss: 0.6, free: 1, reach: 6, arc: 10, damage: 0, push: 0, guard: 14, force: 1, parry: false, turn: 0, lock: 0, stop: 0, shove: 0, ...rest });
const SORTS = { ladler: { hp: 100, radius: 0.4, poise: 40, firm: 1, wary: true, moves: { pour: move('pour', { shape: 'thrust', wide: 0.6, pours: { long: 6, wide: 1.2, secs: 8 } }), clip: move('clip', { reach: 3, arc: 60, damage: 5, trims: true }) } }, man: { hp: 100, radius: 0.4, poise: 40, firm: 1, moves: {} } };
const yard = (build, at = 3, boxes = []) => { const y = new Yard(build, SORTS, boxes), f = y.call('ladler', { x: 0, y: 0, z: 5 }, 180); y.walk.put(y.hero, 0, 0, 5 - at, 0); return [y, f]; };
const none = (f) => ({ vx: 0, vz: 0, face: f.face, turn: 0 });
const go = (y, secs, wish = () => ({}), order = () => ({})) => { const news = []; for (let i = 0; i < Math.round(secs * 60); i++) { y.step({ ...still(), ...wish(i) }, new Map(y.foes.map((f) => [f.id, { ...none(f), ...order(i, f) }]))); news.push(...y.take()); } return news; };
const pour = (y) => go(y, 1.1, undefined, (i, f) => (i === 0 && f.sort === 'ladler' ? { begin: 'pour' } : {}));
const across = (y) => { const h = y.hero, z = h.z; go(y, 0.3, () => ({ z: -1, x: 0 })); const a = h.z; go(y, 0.3, () => ({ z: -1 })); return (a - h.z) / 0.3; };
const rolled = (y) => { const h = y.hero, x = h.x; const n = go(y, 1, (i) => (i === 0 ? { x: 1, roll: true } : {})); return [Math.abs(h.x - x), n]; };

{ const [y] = yard(hero()); const n = pour(y), h = y.hero, p = y.pools[0]; ok('one strip', y.pools.length === 1 && Math.abs(p.long - 6) < 0.3 && !p.own, JSON.stringify(y.pools)); ok('says so', n.some((q) => q.t === 'poured') && n.some((q) => q.t === 'mired' && q.who === h)); ok('he stands in it', h.mired === 2); ok('it does not hurt', h.hp === 100, h.hp); go(y, 7.6); ok('it is gone after eight seconds', y.pools.length === 0); ok('and is still on his legs', h.mired === 1); const c = go(y, 6.2); ok('until it cracks', h.mired === 0 && c.some((q) => q.t === 'cracked')); }
{ // The same roll in lead and out of it.
  const far = {}; for (const load of ['light', 'even', 'heavy', 'pressed']) { const [a] = yard(hero(load)); far[load] = rolled(a)[0]; } const next = { light: 'even', even: 'heavy', heavy: 'pressed' };
  for (const load of ['light', 'even', 'heavy']) { const [y] = yard(hero(load)); pour(y); const [m, n] = rolled(y); ok(`${load} rolls like ${next[load]} in it`, Math.abs(m - far[next[load]]) < 0.25, `${m.toFixed(2)} against ${far[next[load]].toFixed(2)}`); }
  { const [y] = yard(hero('pressed')); pour(y); ok('pressed nobody rolls in it', rolled(y)[0] < 0.05); const v = across(y); ok('but walks', v > 0.5, v); }
  { const [y] = yard(hero('light')); pour(y); const n = rolled(y)[1], h = y.hero; ok('out by a roll it is on his legs', h.mired === 1, h.mired); const [m, k] = rolled(y); ok('the next roll takes it off', h.mired === 0 && k.some((q) => q.t === 'cracked') && Math.abs(m - far.even) < 0.25, `${h.mired} ${m.toFixed(2)}`); const [w] = rolled(y); ok('then he rolls like before', Math.abs(w - far.light) < 0.25, w); }
  { const [y] = yard(hero('heavy')); pour(y); rolled(y); go(y, 0.2, () => ({ x: 1 })); y.hero.stamina = 400; const h = y.hero; if (h.mired === 1) { const [m] = rolled(y); ok('on the legs it never presses him down', Math.abs(m - far.heavy) < 0.25, m); } else ok('he got out of it', false, h.mired); }
}
{ const [y] = yard(hero('even', { oiled: true })); pour(y); ok('oiled it does not take to him', !y.hero.mired && y.pools.length === 1); }
{ const [y] = yard(hero()); pour(y); for (let i = 0; i < 3; i++) { y.foes[0].face = 180 + 40 * i; pour(y); } ok('never more than three', y.pools.length === 3, y.pools.length); }
{ const [y] = yard(hero(), 3, [{ x: 0, z: 2, w: 4, d: 0.4 }]); y.walk.put(y.hero, 5, 0, -5, 0); pour(y); ok('it ends at a wall', y.pools.length === 1 && y.pools[0].long < 3, JSON.stringify(y.pools)); }
{ // A foe goes slower in it.
  const [y] = yard(hero(), 9), walks = (x) => { const f = y.call('man', { x, y: 0, z: 1 }, 180), z = f.z; go(y, 1, undefined, (i, q) => (q === f ? { vz: -1 } : {})); return z - f.z; }; pour(y); const dry = walks(6), wet = walks(0); ok('foes are slower in it', wet < dry * 0.75 && wet > dry * 0.5, `${wet.toFixed(2)} ${dry.toFixed(2)}`); }
{ const [y, f] = yard(hero('light')); pour(y); rolled(y); y.walk.put(y.hero, 0, 0, 7, 0); f.face = Math.atan2(y.hero.x - f.x, y.hero.z - f.z) * 180 / Math.PI; const n = go(y, 0.8, undefined, (i, q) => (i === 0 ? { begin: 'clip' } : {})); ok('the shears cut it off', y.hero.mired === 0 && n.some((q) => q.t === 'cracked'), y.hero.mired); }
console.log(bad ? `${bad} of ${all} wrong` : `${all} checks fine`); process.exit(bad ? 1 : 0);
