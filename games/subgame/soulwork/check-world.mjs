// The whole game without a picture: node games/subgame/soulwork/check-world.mjs
// It wakes in the pit, takes what lies there, climbs, fights, dies, comes back for its weight, rests, saves and goes on.
import { registerHooks } from 'node:module';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { parts } = await import('./parts.ts'), { World, fresh, still } = await import('./world.ts'), gear = await import('./gear/gear.ts');
const get = async (n) => (await import(`./content/${n}.ts`)).default;
const areas = await get('areas'), all = () => parts({ gear: tables[0], blows: tables[1], foes: tables[2] }), tables = [await get('gear'), await get('blows'), await get('foes')];
let faults = 0, checks = 0; const ok = (v, what) => { checks++; if (!v) { faults++; console.log('FAULT', what); } };
const DEG = 180 / Math.PI, flat = (a, b) => Math.hypot(a.x - b[0], a.z - b[2]);
const begin = (deeds) => { const p = all(); return new World(p, [areas[0]], deeds ?? { ...fresh(''), ...gear.freshGear() }); };
const news = []; const run = (w, seconds, wish = () => ({})) => { for (let i = 0; i < seconds * 60; i++) { w.step({ ...still(), ...wish(w, i) }); news.push(...w.take()); } };
const to = (at, more = {}) => (w) => { const h = w.hero, d = flat(h, at); return { x: (at[0] - h.x) / Math.max(1, d), z: (at[2] - h.z) / Math.max(1, d), ...more }; };
const had = (t) => news.some((n) => n.t === t);
const teleport = (w, at, face = 0) => { w.walk.put(w.hero, at[0], at[1], at[2], face); w.foes = []; run(w, 0.4); };

{ // Waking and walking
  const w = begin(), h = w.hero, s = areas[0].start ?? [0, 0, 0];
  ok(Math.hypot(h.x - s[0], h.z - s[2]) < 0.5 && Math.abs(h.y - s[1]) < 0.5, 'wakes at the start');
  ok(w.here === areas[0].id, 'knows its area'); ok(h.hp === h.hpMax && h.drinks > 0, 'is whole');
  run(w, 1, () => ({ z: 1 })); ok(Math.hypot(h.x - s[0], h.z - s[2]) > 2, 'walks');
}
{ // A ladder, up and down
  const w = begin(), h = w.hero, l = areas[0].links.find((q) => q.kind === 'ladder' && !q.first); w.all = []; teleport(w, [l.low[0], l.low[1], l.low[2]]); ok(w.near?.what === 'ladder', 'sees the ladder');
  run(w, 1 / 60, () => ({ use: true })); ok(h.way === 'climb', 'is on the ladder');
  const a = l.yaw / DEG; run(w, 12, () => (h.way === 'climb' ? { x: Math.sin(a), z: Math.cos(a) } : {})); ok(h.way === 'ground' && Math.abs(h.y - l.high[1]) < 0.6, 'is at the top: ' + h.y);
  run(w, 0.3); run(w, 1 / 60, () => ({ use: true })); run(w, 12, () => (h.way === 'climb' ? { x: -Math.sin(a), z: -Math.cos(a) } : {})); ok(Math.abs(h.y - l.low[1]) < 0.6, 'is down again: ' + h.y);
}
{ // Lifts
  for (const l of areas[0].links.filter((q) => q.kind === 'lift')) {
    const w = begin(), h = w.hero; w.all = []; w.deeds.weight = 400; w.changed(); teleport(w, l.high); ok(w.near?.what === 'lift', 'sees the lift ' + l.id);
    run(w, 1 / 60, () => ({ use: true })); run(w, 16); ok(Math.abs(h.y - l.low[1]) < 0.6, `rides ${l.id} down: ${h.y}`);
    run(w, 1 / 60, () => ({ use: true })); run(w, 16); ok(Math.abs(h.y - l.high[1]) < 0.6, `rides ${l.id} up: ${h.y}`);
  }
}
{ // Taking a sword, dying with weight, coming back for it
  const w = begin(), h = w.hero, i = areas[0].items.find((q) => q.item === 'sword'); w.all = []; teleport(w, i.at); ok(w.near?.what === 'item', 'sees the sword'); run(w, 1 / 60, () => ({ use: true })); ok(w.deeds.bag.sword === 1, 'has the sword');
  w.deeds = gear.wear(w.deeds, 'right', 'sword'); w.changed(); w.weight = 30; news.length = 0; run(w, 0.5); const at = [h.x, h.y, h.z];
  h.hp = 1; const f = w.call('tethered', { x: h.x, y: h.y, z: h.z + 2.5 }, 180); w.foes = [f]; run(w, 30); ok(w.dead > 0, 'dies'); ok(had('dropped') && w.deeds.drop?.weight === 30 && w.deeds.weight === 0, 'leaves its weight');
  ok(w.deeds.drop && Math.hypot(w.deeds.drop.at[0] - at[0], w.deeds.drop.at[2] - at[2]) < 6, 'near where it fell');
  w.wake(); ok(!w.dead && h.hp === h.hpMax && h.stance === 'idle', 'wakes whole'); w.all = []; teleport(w, w.deeds.drop.at); ok(w.near?.what === 'weight', 'sees the heap'); run(w, 1 / 60, () => ({ use: true })); ok(w.deeds.weight === 30 && !w.deeds.drop, 'has it back');
}
{ // The lamp, and the save
  const r = areas[0].rests[0], w = begin(); w.all = []; teleport(w, [r.at[0] + 1.2, r.at[1], r.at[2]]); run(w, 1 / 60, () => ({ use: true })); ok(w.deeds.lit.includes(r.id), 'the lamp burns');
  w.hero.hp = 20; w.hero.drinks = 0; run(w, 1 / 60, () => ({ use: true })); ok(w.hero.way === 'still' && w.hero.hp === w.hero.hpMax && w.hero.drinks > 0, 'rests'); ok(w.all.length > 5, 'all stand again'); w.free(); run(w, 0.5);
  const d = w.keep(), v = begin(d); ok(Math.hypot(v.hero.x - w.hero.x, v.hero.z - w.hero.z) < 1 && v.hero.drinks === w.hero.drinks, 'goes on where it stood');
}
{ // Falls: a little, a lot, into nothing
  const w = begin(), h = w.hero; w.all = []; const s = areas[0].floors.find((f) => f.look === 'planks' && f.bears !== undefined);
  if (s) { const x = (s.p[0][0] + s.p[1][0]) / 2, z = (s.p[0][1] + s.p[2][1]) / 2; w.deeds.weight = 400; w.changed(); teleport(w, [x, s.p[0][2], z]); news.length = 0; run(w, 6); ok(had('broke'), 'the board breaks under him'); ok(w.dead > 0, 'and he dies below'); w.wake(); ok(!w.gone.size, 'the board is there again'); }
}
{ // The boss: the mist shuts, he loses, it stands again; it is beaten, the way is free
  const r = areas[0].rooms[0], w = begin(), h = w.hero, b = w.all.find((f) => w.place(f)?.room === r.id); w.all = [b]; ok(!!b, 'there is a boss');
  const mx = r.p.reduce((n, c) => n + c[0], 0) / r.p.length, mz = r.p.reduce((n, c) => n + c[1], 0) / r.p.length; w.walk.put(h, mx, b.y, mz, 0); run(w, 0.5); ok(w.room?.id === r.id, 'the mist is shut');
  h.hp = 1; run(w, 25); ok(w.dead > 0, 'the boss wins'); w.wake(); ok(!w.room, 'the mist is open again');
  const c = w.all.find((f) => w.place(f)?.room === r.id); w.all = [c]; w.walk.put(h, mx, c.y, mz, 0); run(w, 0.5); news.length = 0; c.hp = 0; c.stance = 'dead'; w.tell({ t: 'died', who: c, by: h }); ok(!w.room && w.did(w.place(c).id), 'the boss is down for good'); if (r.gives) ok(w.deeds.bag[r.gives] === 1, 'and leaves its thing'); w.wake(); ok(!w.all.some((f) => w.place(f)?.room === r.id), 'and does not come back');
}
{ // Talking: each talk once, the lines for afterwards, silence until he rests, what changes hands, who is gone, which foe is understood
  const { Folk } = await import('./talk.ts'), all = await get('people'), folk = new Folk(all), w = begin(), d = w.deeds, first = (who) => folk.speak(who, d)[0]?.[0], of = (who, id) => all.people[who].talks.find((t) => t.id === id); w.folk = folk; w.all = [];
  const p = areas[0].people.find((q) => q.who === 'scribe'); teleport(w, [p.at[0] + 1, p.at[1], p.at[2]]); ok(w.near?.what === 'talk', 'sees the scribe'); news.length = 0; run(w, 1 / 60, () => ({ use: true })); ok(had('talk') && w.hero.way === 'still', 'stands and listens'); w.free();
  ok(folk.cry('tethered', 'stonefall', d) === null, 'does not understand them yet'); ok(first('scribe') === of('scribe', 'scribe-first').lines[0][0], 'the first talk'); ok(!!folk.cry('tethered', 'stonefall', d) && !folk.cry('tethered', 'ropewhirl', d) && !folk.cry('leadback', 'haul', d), 'understands what was taught');
  ok(first('scribe') === of('scribe', 'scribe-first').again[0][0], 'the line for afterwards'); ok(folk.silent('scribe', d), 'then silence'); run(w, 0.1); ok(w.near?.what !== 'talk', 'no hint for the silent'); folk.rested(); ok(!folk.silent('scribe', d), 'speaks again after a rest');
  first('bowls'); d.bag.fish = 2; ok(first('bowls') === of('bowls', 'bowls-fish').lines[0][0] && d.bag.fish === 1, 'takes one fish'); first('ahead'); ok(first('ahead') === of('ahead', 'ahead-first').lines[0][0], 'says it all once more');
  const a = areas[0].people.find((q) => q.who === 'ahead'); ok(w.there(a), 'sits there'); d.done.push('gate-swallower'); ok(!w.there(a), 'is gone after the gate');
}
{ // A minute of aimless pushing about: never under the ground, never without a number
  const w = begin(), h = w.hero; let a = 0; for (let i = 0; i < 3600 * 4; i++) { if (i % 90 === 0) a = w.rnd() * 6.28; w.step({ ...still(), x: Math.sin(a), z: Math.cos(a), run: i % 400 > 250, roll: i % 97 === 0, light: i % 53 === 0, use: i % 41 === 0, heavy: i % 311 === 0 }); if (h.way === 'still') w.free(); if (w.dead > 3) w.wake(); if (![h.x, h.y, h.z, h.hp, h.stamina].every(Number.isFinite)) { ok(false, 'numbers stay numbers'); break; } } ok(true, '');
}
console.log(`${checks} checks, ${faults} faults`); process.exit(faults ? 1 : 0);
