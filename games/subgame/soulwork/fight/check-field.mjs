// The rules of the second piece of land, tried without a picture: boards, falls, what comes from above, the new arms.
// node --experimental-strip-types fight/check-field.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const F = await import('./index.ts'), { Yard, still } = await import('./yard.ts'), { Above, WARN } = await import('./above.ts'), { Walk } = await import('../walk.ts'), { Land } = await import('../map/ground.ts'), { World, fresh } = await import('../world.ts');
const blows = (await import('../content/blows.ts')).default; F.prepare(blows.common);
let bad = 0, all = 0; const ok = (name, is, more = '') => { all++; if (!is) { bad++; console.log('wrong:', name, more); } };
const DT = 1 / 60, LOADS = ['light', 'even', 'heavy', 'pressed'];
const hero = (arm = 'sword', load = 'even', shield = 'lid', more = {}) => ({ hp: 100, stamina: 400, back: 42, breath: 0.5, load, absorb: 0, moves: blows.arms[arm], shield: blows.shields[shield], drinks: 4, heal: 45, ...more });
const blow = (id, rest = {}) => ({ id, hit: 0.5, miss: 0.6, free: 1.4, reach: 2.4, arc: 60, damage: 20, push: 20, guard: 30, force: 2, parry: true, turn: 0, lock: 0, stop: 0.06, shove: 0.6, ...rest });
const SORTS = {
  post: { hp: 5000, radius: 0.4, poise: 1e6, firm: 3, mass: 0, wary: true, moves: {} },
  man: { hp: 100, radius: 0.4, poise: 40, firm: 1, moves: { cut: blow('cut'), crush: blow('crush', { force: 3, damage: 40, parry: false }), lob: blow('lob', { reach: 0, damage: 12, push: 10, guard: 12, force: 1, parry: false, lob: { what: 'junk', speed: 14, r: 0.25 } }), hug: blow('hug', { grab: true, wild: true, damage: 30, hold: 1 }) } },
  shut: { hp: 100, radius: 0.5, poise: 60, firm: 1, plate: { back: 0, front: 65, taken: 0.05 }, moves: { cut: blow('cut', { bare: [0.2, 1.2] }) } },
};
const floor = (x0, x1, z0, z1, y, more = {}) => ({ p: [[x0, z0, y], [x1, z0, y], [x1, z1, y], [x0, z1, y]], look: 'earth', thick: 0.2, ...more });
/** A land with ground at 0, a stage at 4 with two boards after it, and a tower of `tower` metres at x 20. */
const land = (tower = 10) => ({ id: 'try', next: [], start: [0, 4, 0, 0], floors: [floor(-60, 60, -60, 60, 0), floor(-2, 2, -3, 2, 4), floor(-1, 1, 2, 6.5, 4, { bears: 1 }), floor(-1, 1, 6.5, 11, 4, { bears: 0 }), floor(-2, 2, 11, 15, 4), floor(18, 22, -3, 2, tower), floor(19, 21, 3, 6, tower - 2, { bears: 1 })], walls: [], rests: [], foes: [], items: [], people: [], doors: [], links: [], rooms: [], props: [], lamps: [], sights: [] });
const world = (build, area = land()) => new World({ ground: (a) => new Land(a), hero: () => F.heroBody(build), refit: () => {}, foe: (s) => F.foeBody(s, SORTS[s]), moves: () => [], worth: () => 0, think: () => new Map(), forget: () => {}, awake: () => true, rouse: () => {}, phase: () => 0, shed: () => 0, heroStep: F.heroStep, foeStep: F.foeStep, heroFalls: F.heroFalls, land: F.land, yields: F.yields, fallen: F.fallen, fly: (f, dt) => F.fly(f, dt), flying: () => [], leave: (d) => ({ deeds: d, lost: 0 }), loud: () => 1, grade: () => LOADS.indexOf(build.load) }, [area], fresh('try'));
const go = (w, seconds, wish) => { const news = []; for (let i = 0; i < seconds * 60; i++) { w.step({ ...still(), ...wish(i, w) }); news.push(...w.take()); } return news; };
const walkTo = (z) => (i, w) => (w.hero.way === 'ground' && w.hero.stance === 'idle' && w.hero.z < z && w.hero.y > 3 ? { z: 1 } : {});

// Boards: who is light walks over both, who is steady breaks the second, who is laden the first. Nobody is hurt much by it.
for (const [load, z] of [['light', 11], ['even', 9], ['heavy', 4.5], ['pressed', 4.5]]) {
  const w = world(hero('sword', load)); w.walk.put(w.hero, 0, 4, 0, 0); const n = go(w, 12, walkTo(12.5)), h = w.hero, broke = n.filter((q) => q.t === 'broke').length;
  ok(`boards ${load}`, load === 'light' ? broke === 0 && h.y === 4 : broke === 1 && h.y === 0 && Math.abs(h.z - z) < 2, `${broke} ${h.y} ${h.z.toFixed(1)}`); ok(`unhurt through the boards ${load}`, h.hp === 100, h.hp);
}
// Down onto a board from above: one grade heavier, and at once.
for (const [load, breaks] of [['light', false], ['even', true]]) { const w = world(hero('sword', load), land(9)); w.walk.put(w.hero, 20, 9, 0, 0); const n = go(w, 4, (i, w) => (w.hero.y > 8.9 ? { z: 0.7 } : {})), h = w.hero; ok(`landing on a board ${load}`, n.some((q) => q.t === 'broke') === breaks && h.y === (breaks ? 0 : 7), `${h.y} ${h.z}`); }
// Knocked against a slope that rises, one lands on it and never sinks into it.
{ const hill = { id: 'hill', next: [], start: [0, 0, 0, 0], floors: [floor(-40, 0, -9, 9, 0), { p: [[0, -9, 0], [40, -9, 28], [40, 9, 28], [0, 9, 0]], look: 'earth', thick: 0.4 }], walls: [], rests: [], foes: [], items: [], people: [], doors: [], links: [], rooms: [], props: [] }, g = new Land([hill]); let lost = 0;
  for (let x = -4; x < 12; x += 0.37) for (const v of [3, 6, 11]) for (const up of [0.05, 0.3, 0.8, 1.6]) for (const dt of [DT, 0.05]) { const b = { x, y: g.floorAt(x, 0, 99) + up, z: 0, vx: v, vz: 0.4, vy: 0, r: 0.35, face: 0, way: 'fall', wayT: 0, from: up, stance: 'idle' }, k = new Walk({ ground: g, hero: b, tell() {} }); for (let t = 0; t < 2 && b.way === 'fall'; t += dt) k.step(b, dt); if (b.way !== 'ground') lost++; }
  ok('lands on a slope', lost === 0, lost); }
// And over an edge he falls: nothing draws him back up onto it again and again.
{ const s = { id: 's', next: [], start: [0, 0, 0, 0], floors: [floor(-9, 0, -9, 9, 5), floor(-30, 30, -30, 30, 0)], walls: [], rests: [], foes: [], items: [], people: [], doors: [], links: [], rooms: [], props: [] }, g = new Land([s]); let more = 0;
  for (let x = -1.5; x < 0; x += 0.11) for (const v of [1.8, 3.6, 5.6, 7.5, 11]) for (const a of [0, 0.8, 1.4]) { let fell = 0; const b = { x, y: 5, z: 0, vx: 0, vz: 0, vy: 0, r: 0.35, face: 0, way: 'ground', wayT: 0, from: 5, stance: 'idle' }, k = new Walk({ ground: g, hero: b, tell(n) { if (n.t === 'fell') fell++; } }); for (let t = 0; t < 4; t += DT) { if (b.way === 'ground') { b.vx = b.y ? v * Math.cos(a) : 0; b.vz = b.y ? v * Math.sin(a) : 0; } k.step(b, DT); } if (fell > 2) more++; }
  ok('falls over an edge without trembling', more === 0, more); }
// What listens in its wall stays there, however near he comes.
{ const y = new Yard(hero(), { ear: { hp: 95, radius: 0.55, poise: 40, firm: 0, mass: 0, rings: { do: 'knock', quiet: 6 }, moves: {} } }), b = y.call('ear', { x: 0, y: 0, z: 0 }, 0); y.hero.z = 0.8; for (let i = 0; i < 180; i++) y.step({ ...still(), z: -1 }, new Map()); ok('nobody pushes it out', b.x === 0 && b.z === 0 && Math.hypot(y.hero.x, y.hero.z) > 0.8, `${b.x} ${b.z} ${y.hero.z}`); }
// An ordinary fall is as deep as it is.
{ const w = world(hero()), n = []; w.walk.put(w.hero, 20, 10, 0, 0); n.push(...go(w, 4, (i, w) => (w.hero.y > 9.9 ? { x: 1 } : {}))); const l = n.find((q) => q.t === 'landed'); ok('a fall keeps its depth', l && Math.abs(l.deep - 10) < 0.1 && w.hero.hp < 100, l?.deep); }
// The umbrella: only the light one, only held, only in time.
const jump = (build, wish, tower = 16) => { const w = world(build, land(tower)); w.walk.put(w.hero, 20, tower, 0, 0); let time = 0, off = false; const n = go(w, 9, (i, w) => { const h = w.hero; if (h.way === 'fall') { off = true; time += DT; } return off ? wish(h) : { x: 1 }; }); return { hp: w.hero.hp, time, x: w.hero.x, y: w.hero.y, news: n, h: w.hero }; };
{ const a = jump(hero('sword', 'light', 'umbrella'), () => ({ guard: true, x: 1 })), b = jump(hero('sword', 'even', 'umbrella'), () => ({ guard: true })), c = jump(hero('sword', 'light', 'lid'), () => ({ guard: true })), d = jump(hero('sword', 'light', 'umbrella'), (h) => ({ guard: h.y < 8 })), e = jump(hero('sword', 'light', 'umbrella'), (h) => ({ guard: h.y < 0.6 }));
  ok('floats down whole', a.hp === 100 && a.time > 4 && a.time < 7, `${a.hp} ${a.time}`); ok('and drifts', a.x > 28, a.x); ok('too heavy to float', b.hp < 40, b.hp); ok('a lid does not float', c.hp < 60, c.hp); ok('opened half way', d.hp === 100, d.hp); ok('opened too late', e.hp < 100, e.hp);
  ok('landing with it up is no deflect', a.h.stance === 'idle'); console.log(`  16 m: ${a.time.toFixed(1)} s with the umbrella, ${c.time.toFixed(1)} s without, ${(100 - c.hp)} of 100 lost`); }
// Night clothes: the same fall, less harm; the deadly height stays deadly.
{ const f = (d, fall) => { const y = new Yard(hero('sword', 'light', 'lid', { falls: fall }), SORTS); F.fallen(y, y.hero, d); return y.hero.hp; }; ok('night clothes', f(15, 0.4) > f(15) + 20 && f(19, 0.4) === 0, `${f(15)} ${f(15, 0.4)}`); }
// A pillow thrown over the edge, then after it.
for (const tower of [8, 12, 18]) for (const run of [false, true]) {
  const w = world(hero(), land(tower)); w.walk.put(w.hero, 21.2, tower, 0, 90); let off = false; const n = go(w, 7, (i, w) => { const h = w.hero; if (h.way === 'fall') off = true; return i === 5 ? { toss: 'pillow' } : i > 130 && !off ? { x: 1, run } : {}; }), h = w.hero;
  ok(`pillow ${tower} m ${run ? 'running' : 'walking'}`, n.some((q) => q.t === 'burst') && h.hp === 100 && F.pads(h).length === 0, `${h.hp} at ${h.x.toFixed(1)}, pillow ${JSON.stringify(F.pads(h))}`);
}
// From above: a shadow first, then harm; the small things stop at the umbrella; foes are struck as well.
{ const y = new Yard(hero(), SORTS), o = y.call('man', { x: 1, y: 0, z: 0.5 }, 0), up = new Above(), falls = [{ at: [0, 0, 0], r: 1.3, first: true }]; let t = 0, seen = 0, at = 0; while (!at && t < 9) { t += DT; if (up.step(y, falls, DT).length) at = t; else if (up.soon(t).length) seen += DT; }
  ok('shadow, then harm', Math.abs(seen - WARN) < 0.1 && y.hero.hp < 60 && y.hero.stance === 'down', `${seen} ${y.hero.hp}`); ok('foes too', o.hp < 60, o.hp); }
{ const y = new Yard(hero('sword', 'light', 'umbrella'), SORTS); for (let i = 0; i < 20; i++) y.step({ ...still(), guard: true }, new Map()); F.crush(y, { x: 0, y: 0, z: 0 }, { r: 1, damage: 20, push: 20, small: true }); ok('the umbrella keeps small things off', y.hero.hp === 100); F.crush(y, { x: 0, y: 0, z: 0 }, { r: 1, damage: 40, push: 20 }); ok('not a wardrobe', y.hero.hp === 60, y.hero.hp); }
{ const y = new Yard(hero('sword', 'even', 'lid', { pads: 0.3 }), SORTS); F.crush(y, { x: 0, y: 0, z: 0 }, { r: 1, damage: 40, push: 20 }); ok('felt coat', y.hero.hp === 88, y.hero.hp); }

// ── against somebody ──
const duel = (build, sort, gap, at, move, steps = 100, more = {}) => { const y = new Yard(build, SORTS), o = y.call(sort, { x: 0, y: 0, z: gap }, more.face ?? 180), news = []; for (let i = 0; i < steps; i++) { y.step({ ...still(), target: more.free ? null : o, ...at(i, y) }, new Map([[o.id, { vx: 0, vz: 0, face: o.face, turn: 0, ...(i === 0 && move ? { begin: move } : {}) }]])); F.fly(y, DT); news.push(...y.take()); } return { y, o, h: y.hero, news, n: (t, who) => news.filter((q) => q.t === t && (!who || q.who === who)).length }; };
// Thrown at him: it strikes, a guard keeps it off, he can walk out of it.
{ const a = duel(hero(), 'man', 7, () => ({}), 'lob'), b = duel(hero(), 'man', 7, () => ({ guard: true }), 'lob'), c = duel(hero(), 'man', 7, (i) => (i > 28 ? { x: 1 } : {}), 'lob'), d = duel(hero(), 'man', 7, (i) => (i === 45 ? { roll: true, x: 0, z: 1 } : {}), 'lob');
  ok('thrown at him', a.h.hp === 88, a.h.hp); ok('kept off', b.h.hp === 100 && b.n('guarded') === 1); ok('walked out of', c.h.hp === 100, c.h.hp); ok('rolled through', d.h.hp === 100, d.h.hp); }
// Hard in front, soft behind, open while it strikes.
{ const a = duel(hero(), 'shut', 1.7, (i) => ({ light: i === 2 }), null, 60), b = duel(hero(), 'shut', 1.7, (i) => ({ light: i === 2 }), null, 60, { face: 90 }), c = duel(hero(), 'shut', 1.7, (i) => ({ light: i === 20 }), 'cut', 45);
  ok('its doors are shut', a.n('bounced') === 1 && a.o.hp >= 98, a.o.hp); ok('its side is not', b.o.hp <= 80 && !b.n('bounced'), b.o.hp); ok('open while it strikes', c.o.hp <= 80 || c.n('hit', c.o) === 0 && c.n('hit', c.h) > 0, c.o.hp); }
{ const c = duel(hero('sword'), 'shut', 1.7, (i) => ({ light: i === 6 }), 'cut', 45); ok('a cut between its doors', c.o.hp <= 80 && !c.n('bounced'), c.o.hp); }
// One that embraces its own kind.
{ const y = new Yard(hero(), SORTS), a = y.call('man', { x: 5, y: 0, z: 5 }, 0), b = y.call('man', { x: 5, y: 0, z: 6.5 }, 180); for (let i = 0; i < 60; i++) y.step(still(), new Map([[a.id, { vx: 0, vz: 0, face: 0, aim: 0, turn: 0, ...(i ? {} : { begin: 'hug' }) }]])); ok('embraces the wrong one', b.hp === 70 && b.stance === 'down' && a.hp === 100, `${b.hp} ${b.stance}`); }
// The coat stand wrings a blow away and strikes on.
{ const a = duel(hero('coat-stand'), 'man', 2, (i) => ({ heavy: i === 14 }), 'cut', 90), b = duel(hero('coat-stand'), 'man', 2, (i) => ({ heavy: i === 14 }), 'crush', 60), c = duel(hero('coat-stand'), 'man', 2, (i) => ({ heavy: i === 28 }), 'cut', 90);
  ok('caught in the hooks', a.n('parried') === 1 && a.h.hp === 100 && a.n('hit', a.o) === 1, `${a.n('parried')} ${a.h.hp} ${a.o.hp}`); ok('not a crushing one', b.n('parried') === 0 && b.h.hp < 100); ok('not when it comes too late', c.n('parried') === 0 && c.h.hp < 100, c.h.hp); }
// The window: the first blow breaks it.
{ const y = new Yard(hero('sword', 'even', 'casement'), SORTS), o = y.call('man', { x: 0, y: 0, z: 1.6 }, 180), news = []; for (let i = 0; i < 400; i++) { y.step({ ...still(), guard: true, target: o }, new Map([[o.id, { vx: 0, vz: 0, face: 180, turn: 0, ...(i === 30 || i === 230 ? { begin: 'cut' } : {}) }]])); for (const n of y.take()) news.push([i, n, y.hero.hp]); }
  const first = news.filter(([i, n]) => i < 200 && n.t === 'hit'), then = news.filter(([i, n]) => i >= 200 && n.t === 'hit'); ok('glass', news.filter(([, n]) => n.t === 'shattered').length === 1 && first.some(([, n]) => n.who === o) && then.length === 1 && then[0][1].who === y.hero, JSON.stringify(news.map(([i, n]) => [i, n.t]))); F.refresh(y.hero); }
// The thimble: the next blow only.
{ const y = new Yard(hero('sword', 'even', 'lid', { sting: 1.5 }), SORTS), o = y.call('post', { x: 0, y: 0, z: 1.6 }, 180), hits = []; y.hero.fight.keen = 3; for (let i = 0; i < 140; i++) { y.step({ ...still(), light: i === 2 || i === 80, target: o }, new Map()); for (const n of y.take()) if (n.t === 'hit') hits.push(n.damage); } ok('thimble', hits[0] === 30 && hits[1] === 20, hits.join()); }

// ── the third piece: the Pillar ──
// The rule is a great sword now: it strikes what is far ahead, and what stands beside that.
{ const at = (x, z, arm = 'rule') => { const y = new Yard(hero(arm), SORTS), o = y.call('man', { x, y: 0, z }, 180), far = y.call('post', { x: 0, y: 0, z: 9 }, 180); for (let i = 0; i < 60; i++) y.step({ ...still(), light: i === 2, target: far }, new Map()); return o.hp < 100; }; ok('the rule reaches', at(0, 4) && !at(0, 4, 'maul')); ok('and beside it', at(1.4, 2.4)); }
// The bob goes round a front that is shut; the sword does not.
{ const a = duel(hero('plumb'), 'shut', 2.3, (i) => ({ light: i === 2 }), null, 60), b = duel(hero('sword'), 'shut', 1.7, (i) => ({ light: i === 2 }), null, 60), c = duel(hero('plumb'), 'man', 1, (i) => ({ light: i === 2 }), null, 60), d = duel(hero('plumb'), 'man', 2.3, (i) => ({ light: i === 2 }), null, 60);
  ok('round the shield', a.o.hp <= 84 && !a.n('bounced') && b.n('bounced') === 1, a.o.hp); ok('too near for it', c.o.hp > d.o.hp && d.o.hp === 84, `${c.o.hp} ${d.o.hp}`); }
// The dial: a longer moment, a weak guard.
{ const turns = (shield) => { let n = 0; for (let k = 0; k < 40; k++) { const q = duel(hero('sword', 'even', shield), 'man', 1.6, (i) => ({ guard: i >= k, guardPress: i === k }), 'cut', 60); n += q.n('parried'); } return n; }; const a = turns('dial'), b = turns('lid'); ok('longer with the dial', a >= b + 3, `${a} ${b}`); console.log(`  turned aside when pressed within ${a} steps (dial), ${b} (lid)`);
  const q = duel(hero('sword', 'even', 'dial'), 'man', 1.6, () => ({ guard: true }), 'cut', 60); ok('but keeps little', q.h.hp === 88, q.h.hp); }
// What cannot stop: over the edge it goes, and what it carried stays above. Behind the shield the laden stand.
{ SORTS.leaner = { hp: 100, radius: 0.4, poise: 60, firm: 2, moves: { lean: blow('lean', { hit: 1, miss: 2.6, free: 3, step: 9, from: 1, to: 2.6, reach: 1.2, heedless: [1, 2.7], lock: 0, turn: 0, heft: true, shove: 3 }) } };
  const run = (heedless) => { const w = world(hero('sword', 'even'), land(22)), h = w.hero; w.walk.put(h, 18.4, 22, -2, 0); let begun = false; SORTS.leaner.moves.lean.heedless = heedless ? [1, 2.7] : undefined; const o = w.call('leaner', { x: 20, y: 22, z: 0 }, 0); o.face = 90; w.parts.think = () => new Map([[o.id, { vx: 0, vz: 0, face: 90, aim: 90, turn: 0, ...(!begun && w.foes.includes(o) ? (begun = true, { begin: 'lean' }) : {}) }]]); w.deeds.drop = { weight: 9, at: [5, 0, 5] }; w.bearer = o; const n = go(w, 6, () => ({})); return { o, w, n }; };
  const a = run(true), b = run(false); ok('over the edge', a.o.stance === 'dead' && a.o.y === 0, `${a.o.stance} ${a.o.y}`); ok('its load stays above', a.w.deeds.drop?.at[1] === 22 && a.w.deeds.drop.at[0] > 20.5 && a.w.deeds.drop.at[0] <= 22 && !a.w.bearer, JSON.stringify(a.w.deeds.drop)); ok('the others mind the edge', b.o.y === 22 && b.o.stance !== 'dead', b.o.y);
  const back = (load) => { SORTS.leaner.moves.lean.heedless = undefined; const q = duel(hero('sword', load, 'lid'), 'leaner', 2, () => ({ guard: true }), 'lean', 150); return -q.h.z; }; const [l, , , p] = LOADS.map(back); ok('the laden stand', l > p * 2 && p < 0.6, `${l} ${p}`); console.log(`  the rush drives him back ${LOADS.map((q) => back(q).toFixed(1)).join(', ')} m (light to pressed)`); }

// Thrown over an edge nobody flies across the land: a light one goes a little farther.
{ const v = [40, 30, 16, 6].map((vx) => { const w = world(hero('sword', 'even'), land(22)), h = w.hero; w.walk.put(h, 24, 22, -2, 0); for (let i = 0; i < 900 && h.way !== 'fall'; i++) { h.vx = vx; h.vz = 0; w.walk.step(h, 1 / 60, 0); } return Math.hypot(h.vx, h.vz); });
  ok('speed over an edge', v[0] < 13.5 && v[0] > v[1] && v[1] > v[2] && v[1] < 12.6 && Math.abs(v[3] - 4.5) < 0.01, v.map((q) => q.toFixed(1)).join(' ')); }

// The robe: with the weight set down one step back, for nothing.
for (const yields of [false, true]) { const w = world(hero('sword', 'even', 'lid', { yields })), h = w.hero; w.walk.put(h, -20, 0, -20, 0); go(w, 0.2, () => ({})); w.weight = 10; const was = h.stamina; w.parts.leave = (d, n, at) => ({ deeds: { ...d, weight: d.weight - n, drop: { weight: n, at } }, lost: 0 }); w.layDown(1); const free = h.stamina; go(w, 0.8, () => ({}));
  ok(`laying down ${yields ? 'with' : 'without'} the robe`, w.deeds.drop?.at[2] === -20 && free === was && (yields ? h.z < -21 : Math.abs(h.z + 20) < 0.01) && h.stance === 'idle', `${h.z} ${free} ${was} ${h.stance}`); }

// ── the beat of the pendulum: a hand that hammers, one that waits, one that keeps time as well as people do ──
const beat = (press, seconds = 30, seed = 3, arm = 'pendulum') => { const y = new Yard(hero(arm, 'even', 'lid', { stamina: 1e6 }), SORTS, [], seed), o = y.call('post', { x: 0, y: 0, z: 1.8 }, 180); let sum = 0, on = 0, n = 0, was = null; for (let i = 0; i < seconds * 60; i++) { const h = y.hero; y.step({ ...still(), target: o, light: press(i, h, y) }, new Map()); for (const q of y.take()) { if (q.t === 'hit') sum += q.damage; if (q.t === 'beat') on++; if (q.t === 'windup') n++; } void was; } return { dps: sum / seconds, on: on / Math.max(1, n - 1), n }; };
const gauss = (y) => Math.sqrt(-2 * Math.log(Math.max(1e-6, y.rnd()))) * Math.cos(6.283 * y.rnd());
const keeps = (sd) => { let due = 0, last = ''; let k = 0; return (i, h, y) => { if (h.stance === 'idle') return i % 10 === 0; if (h.t < 0.3 && last !== 'on') { last = 'on'; due = 0.98 + gauss(y) * sd; k = 0; } if (h.t > 0.62) last = ''; if (!k && h.t >= Math.max(0.3, due)) { k = 1; return true; } return false; }; };
const hammer = beat((i) => i % 6 === 0), waits = beat((i, h) => h.stance === 'idle' && i % 6 === 0), rows = [0.02, 0.05, 0.08, 0.12].map((sd) => [sd, beat(keeps(sd))]);
console.log('  hammering with the others: ' + ['sword', 'maul', 'pole', 'hook', 'coat-stand'].map((a) => a + ' ' + beat((i) => i % 6 === 0, 30, 3, a).dps.toFixed(1)).join(', '));
console.log(`  pendulum: hammering ${hammer.dps.toFixed(1)} a second, waiting ${waits.dps.toFixed(1)}; keeping time ${rows.map(([sd, r]) => `±${sd * 1000} ms ${r.dps.toFixed(1)} (${Math.round(r.on * 100)}% on the beat)`).join(', ')}`);
ok('hammering is the worst', hammer.on === 0 && hammer.dps < waits.dps && hammer.dps < rows[2][1].dps * 0.75, `${hammer.on}`); ok('keeping time pays', rows[1][1].dps > waits.dps * 1.4);
console.log(bad ? `${bad} of ${all} wrong` : `${all} checks fine`); process.exit(bad ? 1 : 0);
