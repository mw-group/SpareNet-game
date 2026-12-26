// The weapons of the high pan and the hanging chain: push-board, rope-spool, rust-knife, quilt, and what is sewn into the clothes there.
// node --experimental-strip-types fight/check-third.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const F = await import('./index.ts'), { Yard, still } = await import('./yard.ts'), blows = (await import('../content/blows.ts')).default; F.prepare(blows.common);
let bad = 0, all = 0; const ok = (name, is, more = '') => { all++; if (!is) { bad++; console.log('wrong:', name, JSON.stringify(more)); } };
const hero = (arm, more = {}, shield = 'lid') => ({ hp: 100, stamina: 400, back: 200, breath: 0.1, load: 'even', absorb: 0, moves: blows.arms[arm], shield: blows.shields[shield], drinks: 4, heal: 45, ...more });
const cut = (id, rest = {}) => ({ id, hit: 0.5, miss: 0.6, free: 1.1, reach: 2.4, arc: 60, damage: 20, push: 5, guard: 30, force: 2, parry: true, turn: 0, lock: 0, stop: 0, shove: 0, ...rest });
const M = { cut: cut('cut'), poke: cut('poke', { shape: 'thrust', wide: 0.4 }), grab: cut('grab', { grab: true, hold: 2 }), slow: cut('slow', { hit: 2, miss: 2.1, free: 3 }) };
const SORTS = { man: { hp: 3000, radius: 0.4, poise: 4000, firm: 0, mass: 1, moves: M }, big: { hp: 3000, radius: 1, poise: 4000, firm: 3, mass: 0, big: true, moves: M }, pinned: { hp: 3000, radius: 0.4, poise: 4000, firm: 0, mass: 0, moves: M } };
const yard = (build, sort, z = 1.8) => { const y = new Yard(build, SORTS); y.walk.put(y.hero, 0, 0, 0, 0); return [y, sort ? y.call(sort, { x: 0, y: 0, z }, 180) : null]; };
const go = (y, secs, wish = () => ({}), order = () => ({})) => { const news = []; for (let i = 0; i < Math.round(secs * 60); i++) { y.step({ ...still(), ...wish(i) }, new Map(y.foes.map((f) => [f.id, { vx: 0, vz: 0, face: f.face, turn: 0, ...order(i, f) }]))); news.push(...y.take()); } return news; };
const press = (y, button, secs = 1.6, order) => go(y, secs, (i) => ({ [button]: i === 0 }), order), count = (n, t) => n.filter((q) => q.t === t).length;
const begin = (id) => (i) => (i ? {} : { begin: id });

// ───────── The board ─────────
const B = { sends: { far: 4.5, wall: 1.6 } };
{ const [y, f] = yard(hero('push-board', B), 'man'), z = f.z, n = press(y, 'heavy', 2); ok('four and a half metres straight on', Math.abs(f.z - z - 4.5) < 0.25 && Math.abs(f.x) < 0.1, f.z - z); ok('free ground does not daze', count(n, 'dazed') === 0); }
{ const [y, f] = yard(hero('push-board', B), 'man'), z = f.z; press(y, 'light', 2); ok('the light one only shoves', f.z - z > 0.4 && f.z - z < 2, f.z - z); }
{ const [y, f] = yard(hero('push-board', B), 'man'); y.ground.move = (x, z, h, dx, dz, r) => ({ x: x + dx, z: Math.min(z + dz, 4 - r) }); let n = press(y, 'heavy', 1.4); ok('against a wall it is dazed', count(n, 'dazed') === 1 && f.stance === 'hurt', [f.stance, f.z]); n = go(y, 0.6); ok('for a while', f.stance === 'hurt', f.stance); go(y, 1.4); ok('then no more', f.stance === 'idle', f.stance); }
{ const [y, f] = yard(hero('push-board', B), 'big', 2.4), z = f.z, n = press(y, 'heavy', 2); ok('a large one stays', Math.abs(f.z - z) < 0.05 && f.hp < 3000 && count(n, 'dazed') === 0, f.z - z); const [q, g] = yard(hero('push-board', B), 'pinned'); press(q, 'heavy', 2); ok('one that sits stays', Math.abs(g.z - 1.8) < 0.05 && g.hp < 3000, g.z); }
{ const drop = (id) => { const [y, f] = yard(hero('push-board', B), 'man'); y.ground.floorAt = (x, z, h) => (z > 3 ? (h > -9 ? null : -10) : 0); y.ground.move = (x, z, h, dx, dz, r, e) => (e !== undefined && z + dz > 3 ? { x, z } : { x: x + dx, z: z + dz }); press(y, id, 1.8); return [f.z, f.y, f.way]; };
  const a = drop('heavy'), b = drop('light'); ok('over an edge it goes', a[1] < -0.5 || a[2] === 'fall', a); ok('not by a light blow', b[1] === 0, b); }

// ───────── The rope ─────────
const L = { binds: { long: 4, stays: 6, boss: 0.15 } }, flee = () => ({ vz: 3, vx: 0 });
{ const [y, f] = yard(hero('rope-spool', L), 'man', 4), n = press(y, 'heavy', 0.75), z = f.z; ok('the loop catches', count(n, 'bound') === 1 && F.ties(y).length === 1, n.map((q) => q.t)); ok('it hardly hurts', f.hp >= 2990, f.hp); go(y, 3, undefined, flee); ok('no farther than four metres', f.z - z > 3.4 && f.z - z < 4.1, f.z - z); const m = go(y, 3.2, undefined, flee); ok('after six seconds it is free', count(m, 'unbound') === 1 && f.z - z > 4.3, f.z - z); }
{ const [y, f] = yard(hero('rope-spool', L), 'man', 4); press(y, 'light', 0.6); ok('only the strong blow ties', !F.ties(y).length); f.z = 9; const n = press(y, 'heavy', 0.8); ok('too far, nothing', count(n, 'bound') === 0); }
{ const [y, f] = yard(hero('rope-spool', L), 'big', 4); press(y, 'heavy', 0.9); const z = f.z, was = F.ties(y); go(y, 2, undefined, flee); ok('a large one only goes slower', was.length === 1 && was[0].at === null && Math.abs(f.z - z - 5.1) < 0.2, f.z - z); }
{ const [y, f] = yard(hero('rope-spool', L), 'man', 4); y.rings = [{ x: 0, y: 0, z: 6 }]; press(y, 'heavy', 0.75); go(y, 3.5, undefined, flee); ok('a ring near by holds it instead', Math.abs(f.z - 10) < 0.15, f.z); }

// ───────── The scraper ─────────
const K = { deeper: { each: 0.15, most: 4, within: 3 } };
const cuts = (n, wait = 0, more = K) => { const [y, f] = yard(hero('rust-knife', more), 'pinned', 1.3), out = []; for (let i = 0; i < n; i++) { const h = f.hp; press(y, 'light', 0.9); y.walk.put(y.hero, 0, 0, 0, 0); out.push(h - f.hp); if (wait) go(y, wait); } return out; };
{ const a = cuts(6), b = cuts(3, 3), c = cuts(3, 0, {}); ok('each deeper than the last, five kinds', [1, 1.15, 1.3, 1.45, 1.6, 1.6].every((k, i) => Math.abs(a[i] / 14 - k) < 0.05), a); ok('a pause and it begins again', b[0] > 0 && b.every((q) => q === b[0]), b); ok('without the rule all are the same', c[0] === c[1], c); }
{ const [y, f] = yard(hero('rust-knife', K), 'pinned', 1.3), g = y.call('pinned', { x: 0, y: 0, z: -1.3 }, 0); press(y, 'light', 0.8); press(y, 'light', 0.8); const h = g.hp; y.walk.put(y.hero, 0, 0, 0, 180); y.hero.face = 180; press(y, 'light', 0.8); ok('another one: from the beginning', Math.abs(h - g.hp - 14) < 0.6 && f.hp < 2971, [h - g.hp, f.hp]); }

// ───────── The quilt ─────────
const held = (id, shield) => { const [y] = yard(hero('sword', {}, shield), 'man', 1.6); go(y, 1.4, () => ({ guard: true }), begin(id)); return [100 - y.hero.hp, y.hero.stamina]; };
{ const a = held('cut', 'quilt'), b = held('poke', 'quilt'), c = held('poke', 'lid'); ok('a sweep sinks into it', a[0] < 4, a); ok('a point goes through', b[0] >= 19, b); ok('through a lid it does not', c[0] < 6, c); }
{ const [y] = yard(hero('sword', {}, 'quilt')); ok('at his side he is heard', !F.muffled(y.hero)); go(y, 0.4, () => ({ guard: true })); ok('held up he is not', F.muffled(y.hero)); const [q] = yard(hero('sword')); go(q, 0.4, () => ({ guard: true })); ok('with a lid he is', !F.muffled(q.hero)); }

// ───────── What is sewn in ─────────
{ const back = (more, wish = () => ({})) => { const [y] = yard(hero('sword', { back: 20, ...more })); y.hero.stamina = 10; go(y, 2, wish); return y.hero.stamina - 10; }, a = back({}), b = back({ still: 1.6 }), c = back({}, () => ({ z: 0.5 })), d = back({ still: 1.6 }, () => ({ z: 0.5 })); ok('at rest breath comes back faster', Math.abs(b / a - 1.6) < 0.05, [a, b]); ok('walking it does not', Math.abs(c - d) < 0.01, [c, d]); }
{ const free = (more) => { const [y] = yard(hero('sword', more), 'man', 1.6); let t = 0; go(y, 5, (i) => (y.hero.stance === 'hurt' && y.hero.move === 'caught' ? (t++, {}) : {}), begin('grab')); return t / 60; }, a = free({}), b = free({ wrings: 0.5 }); ok('out of the arms in half the time', a > 1.5 && b < a * 0.75, [a, b]); }

// ───────── Past the other one ─────────
for (const z of [0.8, 1.2, 1.6, 2.2]) { const [y, f] = yard(hero('shears'), 'man', z), h = y.hero; press(y, 'heavy', 1.3); ok(`from ${z}: it is struck`, f.hp < 3000, f.hp); ok(`from ${z}: he stands farther on than it, on its right`, h.z > f.z + 0.1 && h.x < -0.5, [h.x, h.z]);
  ok(`from ${z}: and looks at it`, Math.abs(h.face - Math.atan2(f.x - h.x, f.z - h.z) * 180 / Math.PI) < 3, h.face); ok(`from ${z}: it has not moved`, Math.abs(f.x) < 0.05 && Math.abs(f.z - z) < 0.05, [f.x, f.z]); }
{ const [y, f] = yard(hero('shears'), 'man', 1.6), n = go(y, 2.6, (i) => ({ heavy: i === 0, light: i === 50 })); ok('no stab in the back for nothing', y.hero.move !== 'backstab' && !n.some((q) => q.move === 'backstab') && f.hp > 2900, f.hp); }
{ const [y] = yard(hero('shears'), 'big', 2.4); press(y, 'heavy', 1.3); ok('a large one is not passed', y.hero.z < 1.2 && Math.abs(y.hero.x) < 0.05, [y.hero.x, y.hero.z]); }
{ const [y] = yard(hero('shears')); press(y, 'heavy', 1.3); ok('with nobody there straight on', Math.abs(y.hero.z - 2.6) < 0.1 && y.hero.x === 0, y.hero.z); }
{ const [y, f] = yard(hero('kindling-axe'), 'man', 1.6); press(y, 'heavy', 0.7); const a = f.hp; go(y, 0.4); ok('the palm drives it on', a < 3000 && f.hp < a, [a, f.hp]); }

for (const id of ['push-board', 'rope-spool', 'rust-knife']) for (const [n, m] of Object.entries(blows.arms[id])) ok(`${id} ${n} in order`, m.hit < m.miss + 1e-9 && m.miss <= m.free && (!m.next || (m.next > m.miss && m.next < m.free)) && (!m.roll || m.roll > m.miss) && (!m.then || Object.values(m.then).every((k) => blows.arms[id][k])));
console.log(bad ? `${bad} of ${all} wrong` : `${all} checks fine`); process.exit(bad ? 1 : 0);
